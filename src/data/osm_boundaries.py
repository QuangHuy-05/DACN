"""Rebuild ward polygons and element coordinates from the OSM full-history file (package P1).

Only the standard library, numpy, shapely and pyosmium are used (no pyproj).  The history file is read in
passes over the needed ids: relations first, then member ways, then member nodes; node coordinates are kept
in arrays so the whole node table is never loaded.  Two views of every object are kept:

* ``cur`` - last version in the file (valid up to the largest timestamp in the file);
* ``old`` - last version with timestamp <= CUTOFF_TIME (the version that produced the old addresses).

A version that is deleted (``visible`` false) makes the object absent in that view.  Nothing is repaired
silently: an open ring, a missing node or an invalid polygon is a status, not a fix (``make_valid`` is only
used by diagnostics that count how many invalid polygons would have been recoverable).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import datetime, timezone
import math
from pathlib import Path
from typing import Iterable, Sequence
import unicodedata

import numpy as np

CUTOFF_TIME = datetime(2025, 6, 30, 23, 59, 59, tzinfo=timezone.utc)  # same as src/data/osm_extractor.py

EARTH_RADIUS_M = 6_371_007.2  # authalic radius: area-preserving sphere used by the equal-area projection
LAEA_CENTER_LON, LAEA_CENTER_LAT = 106.0, 16.0  # roughly the centre of Vietnam; distortion is irrelevant to area

STATUS_BUILT = "BUILT_VALID"
STATUS_UNCLOSED = "UNCLOSED_RING"
STATUS_INVALID = "INVALID_POLYGON"
STATUS_MISSING_WAY = "MISSING_WAY"
STATUS_MISSING_NODE = "MISSING_NODE"
STATUS_NO_OUTER = "NO_OUTER_MEMBER"

UNRESOLVED_PREFIX = "UNRESOLVED_"
RESOLVED = "RESOLVED"

REFERENCE_COLUMNS = ("Tỉnh/TP mới", "Phường/Xã mới (từ 1/7/2025)", "Mã phường/xã mới", "Diện tích mới (km²)")


def nfc(text: object) -> str:
    return unicodedata.normalize("NFC", str(text or "")).strip()


# ---------------------------------------------------------------------------
# Equal-area projection (spherical Lambert azimuthal equal-area) and local metric frame
# ---------------------------------------------------------------------------

def laea_project(lon, lat, lon0: float = LAEA_CENTER_LON, lat0: float = LAEA_CENTER_LAT):
    """Metres (x, y) of lon/lat degrees; preserves area exactly on the sphere of radius ``EARTH_RADIUS_M``."""
    lam, phi = np.radians(np.asarray(lon, dtype=float) - lon0), np.radians(np.asarray(lat, dtype=float))
    phi0 = math.radians(lat0)
    cos_c = math.sin(phi0) * np.sin(phi) + math.cos(phi0) * np.cos(phi) * np.cos(lam)
    k = np.sqrt(2.0 / (1.0 + cos_c))
    x = EARTH_RADIUS_M * k * np.cos(phi) * np.sin(lam)
    y = EARTH_RADIUS_M * k * (math.cos(phi0) * np.sin(phi) - math.sin(phi0) * np.cos(phi) * np.cos(lam))
    return x, y


def _transform(geom, func):
    import shapely

    return shapely.transform(geom, func)


def project_geometry(geom):
    """Geometry in lon/lat degrees -> equal-area metres."""
    def func(coords):
        x, y = laea_project(coords[:, 0], coords[:, 1])
        return np.column_stack([x, y])
    return _transform(geom, func)


def area_km2(geom) -> float:
    return project_geometry(geom).area / 1e6


def local_metric_geometry(geom, lat0: float, lon0: float):
    """Equirectangular frame centred on (lat0, lon0): metric to <1 cm over the few km that matter for a buffer."""
    scale_y = math.radians(1.0) * EARTH_RADIUS_M
    scale_x = scale_y * math.cos(math.radians(lat0))

    def func(coords):
        return np.column_stack([(coords[:, 0] - lon0) * scale_x, (coords[:, 1] - lat0) * scale_y])
    return _transform(geom, func)


def distance_to_boundary_m(geom, lon: float, lat: float) -> float:
    """Metric distance from a point to the boundary (shell and holes) of a lon/lat polygon."""
    import shapely

    local = local_metric_geometry(geom, lat, lon)
    return float(shapely.Point(0.0, 0.0).distance(local.boundary))


# ---------------------------------------------------------------------------
# Polygon assembly from member way geometries
# ---------------------------------------------------------------------------

@dataclass
class Assembly:
    status: str
    geometry: object | None = None  # shapely (Multi)Polygon in lon/lat when status == STATUS_BUILT
    detail: str = ""
    recoverable_by_make_valid: bool | None = None  # diagnostic only, never used for scoring


def _rings(lines: Sequence[np.ndarray]):
    """Merge way coordinate arrays into closed rings; returns (rings, n_unclosed)."""
    import shapely
    from shapely.ops import linemerge

    parts = [shapely.LineString(c) for c in lines if len(c) >= 2]
    if not parts:
        return [], 0
    merged = linemerge(shapely.union_all(parts)) if len(parts) > 1 else parts[0]
    pieces = list(merged.geoms) if merged.geom_type == "MultiLineString" else [merged]
    rings, unclosed = [], 0
    for piece in pieces:
        if piece.is_closed and len(piece.coords) >= 4:
            rings.append(piece)
        else:
            unclosed += 1
    return rings, unclosed


def assemble_multipolygon(outer: Sequence[np.ndarray], inner: Sequence[np.ndarray]) -> Assembly:
    """Boundary relation -> polygon.  Outer rings are unioned, inner rings are cut out as holes."""
    import shapely

    if not outer:
        return Assembly(STATUS_NO_OUTER)
    outer_rings, open_outer = _rings(outer)
    inner_rings, open_inner = _rings(inner) if inner else ([], 0)
    if open_outer or not outer_rings:
        return Assembly(STATUS_UNCLOSED, detail=f"open outer pieces={open_outer}")
    if open_inner:
        return Assembly(STATUS_UNCLOSED, detail=f"open inner pieces={open_inner}")
    polys = [shapely.Polygon(r) for r in outer_rings]
    holes = [shapely.Polygon(r) for r in inner_rings]
    bad = [p for p in polys + holes if not p.is_valid]
    if bad:
        fixable = all(shapely.make_valid(p).area > 0 for p in bad)
        return Assembly(STATUS_INVALID, detail=f"invalid rings={len(bad)}", recoverable_by_make_valid=fixable)
    geom = shapely.union_all(polys)
    if holes:
        geom = geom.difference(shapely.union_all(holes))
    if not geom.is_valid or geom.is_empty or geom.geom_type not in ("Polygon", "MultiPolygon"):
        fixable = (not geom.is_empty) and shapely.make_valid(geom).area > 0
        return Assembly(STATUS_INVALID, detail="invalid result", recoverable_by_make_valid=fixable)
    return Assembly(STATUS_BUILT, geom)


# ---------------------------------------------------------------------------
# Reference units and unit resolution
# ---------------------------------------------------------------------------

def load_reference_units(path: Path) -> dict[str, dict]:
    """New ward code -> {province, name, area_km2}; one entry per code (the CSV has one row per old unit)."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    units: dict[str, dict] = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = [c for c in REFERENCE_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing reference columns {missing}")
        for row in reader:
            code = row["Mã phường/xã mới"].strip()
            raw_area = row["Diện tích mới (km²)"].strip()  # blank for a few units: no reference area, not zero
            entry = {"province": nfc(row["Tỉnh/TP mới"]), "name": nfc(row["Phường/Xã mới (từ 1/7/2025)"]),
                     "area_km2": float(raw_area) if raw_area else None}
            known = units.setdefault(code, entry)
            if known != entry:
                raise ValueError(f"inconsistent reference rows for code {code}")
    return units


@dataclass
class WardResolution:
    status: str  # RESOLVED or UNRESOLVED_*
    code: str = ""
    province: str = ""
    cause: str = ""


def resolve_ward_units(
    wards: dict[int, dict], units: dict[str, dict], parent_province: dict[int, str],
    province_by_point: dict[int, str],
) -> dict[int, WardResolution]:
    """Match OSM ward relations to reference codes.

    Rule (declared in the run manifest before scoring): the relation name must equal the reference name
    (NFC, exact, unit type included).  A name that occurs once in the reference identifies one unit; a
    name that occurs in several provinces needs a province, taken from the parent province relation
    (``subarea`` membership) or else from the province polygon containing the ward's representative point,
    and the province must be one of the reference provinces having that name.  When both sources exist and
    disagree the ward is UNRESOLVED.  Two relations claiming one unit make both UNRESOLVED.  No fuzzy match.
    """
    by_name: dict[str, list[str]] = {}
    for code, unit in units.items():
        by_name.setdefault(unit["name"], []).append(code)
    result: dict[int, WardResolution] = {}
    claims: dict[str, list[int]] = {}
    for rid, ward in wards.items():
        codes = by_name.get(ward["name"], [])
        if not codes:
            result[rid] = WardResolution(UNRESOLVED_PREFIX + "NAME", cause="name not in reference")
            continue
        candidates = {units[c]["province"] for c in codes}
        parent, polygon = parent_province.get(rid), province_by_point.get(rid)
        if parent and polygon and parent != polygon:
            result[rid] = WardResolution(UNRESOLVED_PREFIX + "PROVINCE_CONFLICT", cause="parent vs polygon province")
            continue
        province = parent or polygon
        if province and province not in candidates:
            result[rid] = WardResolution(UNRESOLVED_PREFIX + "PROVINCE_MISMATCH", cause="province lacks this name")
            continue
        if province:
            pick = [c for c in codes if units[c]["province"] == province]
        elif len(codes) == 1:
            pick = codes
        else:
            result[rid] = WardResolution(UNRESOLVED_PREFIX + "NO_PROVINCE", cause="duplicate name, no province evidence")
            continue
        if len(pick) != 1:
            result[rid] = WardResolution(UNRESOLVED_PREFIX + "AMBIGUOUS", cause=f"{len(pick)} units")
            continue
        result[rid] = WardResolution(RESOLVED, pick[0], units[pick[0]]["province"])
        claims.setdefault(pick[0], []).append(rid)
    for code, rids in claims.items():
        if len(rids) > 1:
            for rid in rids:
                result[rid] = WardResolution(UNRESOLVED_PREFIX + "DUPLICATE", cause=f"{len(rids)} relations for one unit")
    return result


# ---------------------------------------------------------------------------
# Reading the history file
# ---------------------------------------------------------------------------

def _ts_le_cutoff(ts) -> bool:
    return ts <= CUTOFF_TIME


@dataclass
class RelationRecord:
    rid: int
    name: str
    admin_level: str
    timestamp: str
    members: list  # (type letter, ref, role)


def read_relations(pbf: Path, ward_names: set[str], province_names: set[str], old_name_prefixes: tuple[str, ...]):
    """One pass over relations.

    Returns (cur_wards, cur_provinces, old_wards, stats).  ``cur_*`` use the last version of each relation
    (a deleted or re-tagged last version removes it).  ``old_wards`` is the last version <= cutoff that was
    ``boundary=administrative``, admin_level 8, name starting with one of ``old_name_prefixes``; a later
    re-tag to ``boundary=historic`` before the cutoff does not remove it, a deletion does.  The strict view
    (the last version <= cutoff must itself be administrative) is reported in ``stats['old_strict_ids']``.
    """
    import osmium

    cur_wards: dict[int, RelationRecord] = {}
    cur_prov: dict[int, RelationRecord] = {}
    old: dict[int, RelationRecord | None] = {}
    old_strict: dict[int, bool] = {}
    max_ts = None
    versions = 0
    for rel in osmium.FileProcessor(str(pbf), osmium.osm.RELATION):
        versions += 1
        if max_ts is None or rel.timestamp > max_ts:
            max_ts = rel.timestamp
        tags = rel.tags
        qualifies = rel.visible and tags.get("boundary") == "administrative"
        name = nfc(tags.get("name")) if qualifies else ""
        level = tags.get("admin_level") if qualifies else None
        rid = rel.id
        record = None
        if qualifies and ((level == "6" and name in ward_names) or (level == "4" and name in province_names)):
            record = RelationRecord(rid, name, level, rel.timestamp.isoformat(),
                                    [(m.type, m.ref, m.role) for m in rel.members])
        cur_wards.pop(rid, None)
        cur_prov.pop(rid, None)
        if record is not None:
            (cur_wards if level == "6" else cur_prov)[rid] = record
        if _ts_le_cutoff(rel.timestamp):
            is_old_ward = qualifies and level == "8" and name.startswith(old_name_prefixes)
            old_strict[rid] = bool(is_old_ward)
            if is_old_ward:
                old[rid] = RelationRecord(rid, name, level, rel.timestamp.isoformat(),
                                          [(m.type, m.ref, m.role) for m in rel.members])
            elif not rel.visible:
                old[rid] = None
    old_wards = {rid: rec for rid, rec in old.items() if rec is not None}
    return cur_wards, cur_prov, old_wards, {
        "relation_versions": versions, "max_timestamp": max_ts.isoformat(),
        "old_strict_ids": sorted(rid for rid, ok in old_strict.items() if ok)}


@dataclass
class WayView:
    cur: np.ndarray | None = None
    old: np.ndarray | None = None


def read_ways(pbf: Path, ids: Iterable[int]) -> dict[int, WayView]:
    """Node reference arrays of the wanted ways in the ``cur`` and ``old`` views."""
    import osmium

    wanted = set(ids)
    views: dict[int, WayView] = {i: WayView() for i in wanted}
    if not wanted:
        return views
    processor = osmium.FileProcessor(str(pbf), osmium.osm.WAY).with_filter(osmium.filter.IdFilter(list(wanted)))
    for way in processor:
        view = views[way.id]
        refs = np.fromiter((n.ref for n in way.nodes), dtype=np.int64) if way.visible else None
        view.cur = refs
        if _ts_le_cutoff(way.timestamp):
            view.old = refs
    return views


@dataclass
class NodeTable:
    index: dict[int, int]
    lat_cur: np.ndarray
    lon_cur: np.ndarray
    lat_old: np.ndarray
    lon_old: np.ndarray

    def coords(self, refs: np.ndarray, view: str):
        """(n, 2) array of (lon, lat) or None when a node has no location in this view."""
        lat, lon = (self.lat_cur, self.lon_cur) if view == "cur" else (self.lat_old, self.lon_old)
        idx = np.fromiter((self.index.get(int(r), -1) for r in refs), dtype=np.int64, count=len(refs))
        if (idx < 0).any():
            return None
        out = np.column_stack([lon[idx], lat[idx]])
        return None if np.isnan(out).any() else out

    def point(self, node_id: int, view: str):
        i = self.index.get(int(node_id))
        if i is None:
            return None
        lat, lon = (self.lat_cur, self.lon_cur) if view == "cur" else (self.lat_old, self.lon_old)
        return None if math.isnan(lat[i]) else (float(lon[i]), float(lat[i]))


def read_nodes(pbf: Path, ids: Iterable[int]) -> NodeTable:
    import osmium

    ordered = sorted(set(int(i) for i in ids))
    index = {nid: k for k, nid in enumerate(ordered)}
    size = len(ordered)
    table = NodeTable(index, *(np.full(size, np.nan) for _ in range(4)))
    if not ordered:
        return table
    processor = osmium.FileProcessor(str(pbf), osmium.osm.NODE).with_filter(osmium.filter.IdFilter(ordered))
    for node in processor:
        k = index[node.id]
        valid = node.visible and node.location.valid()
        lat, lon = (node.location.lat, node.location.lon) if valid else (math.nan, math.nan)
        table.lat_cur[k], table.lon_cur[k] = lat, lon
        if _ts_le_cutoff(node.timestamp):
            table.lat_old[k], table.lon_old[k] = lat, lon
    return table


# ---------------------------------------------------------------------------
# Relation -> polygon, element -> point
# ---------------------------------------------------------------------------

def build_relation_polygon(members: Sequence[tuple], ways: dict[int, WayView], nodes: NodeTable, view: str) -> Assembly:
    outer, inner = [], []
    for mtype, ref, role in members:
        if mtype != "w" or role not in ("outer", "inner", ""):
            continue
        wv = ways.get(ref)
        refs = None if wv is None else (wv.cur if view == "cur" else wv.old)
        if refs is None:
            return Assembly(STATUS_MISSING_WAY, detail=f"way {ref}")
        coords = nodes.coords(refs, view)
        if coords is None:
            return Assembly(STATUS_MISSING_NODE, detail=f"way {ref}")
        (inner if role == "inner" else outer).append(coords)
    return assemble_multipolygon(outer, inner)


def representative_point_of_way(coords: np.ndarray):
    """Closed way: shapely representative_point of the ring as an area; open way: midpoint along the line."""
    import shapely

    if len(coords) < 2:
        return None
    if len(coords) >= 4 and np.allclose(coords[0], coords[-1]):
        ring = shapely.Polygon(coords)
        if ring.is_valid and not ring.is_empty:
            p = ring.representative_point()
            return float(p.x), float(p.y)
    line = shapely.LineString(coords)
    p = line.interpolate(0.5, normalized=True)
    return float(p.x), float(p.y)


def element_point(element_id: str, ways: dict[int, WayView], nodes: NodeTable, view: str = "old"):
    """``(lon, lat, reason)`` of 'node:123' / 'way:456' in the chosen view; point is None with a reason when absent."""
    kind, _, raw = element_id.partition(":")
    ident = int(raw)
    if kind == "node":
        p = nodes.point(ident, view)
        return (p[0], p[1], "") if p else (None, None, "NODE_NO_LOCATION_AT_CUTOFF")
    if kind == "way":
        wv = ways.get(ident)
        refs = None if wv is None else (wv.cur if view == "cur" else wv.old)
        if refs is None:
            return None, None, "WAY_ABSENT_AT_CUTOFF"
        coords = nodes.coords(refs, view)
        if coords is None:
            return None, None, "WAY_NODE_MISSING_AT_CUTOFF"
        p = representative_point_of_way(coords)
        return (p[0], p[1], "") if p else (None, None, "WAY_TOO_SHORT")
    return None, None, "UNKNOWN_ELEMENT_TYPE"
