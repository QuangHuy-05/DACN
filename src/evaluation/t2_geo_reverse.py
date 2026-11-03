"""T2 new -> old with street geometry and building-weighted crosswalk scores (package A8).

A2/A7 answered the reverse direction from an address index (neighbours tagged with old wards on the same
street).  A7 showed that index evidence has hit its ceiling: in all 24 silent errors the right old ward has
no index row on the street.  A8 adds two kinds of evidence that do not need anybody to have tagged an
address on that street:

* street geometry: highway ways of the query street (OSM state of 30/06/2025) clipped to the NEW ward
  polygon, then intersected with the polygons of the candidate OLD wards; one touched candidate answers;
* a building-weighted crosswalk (target-density weighting as in the NHGIS crosswalks): the share of OSM
  buildings of the new ward that lie in each candidate old ward.

Everything is rebuilt from the OSM full-history file in the P1 manner (``osm_boundaries`` is imported, not
changed).  Old ward relations are matched to ``edges.csv`` keys (province|district|ward) only by exact
names, the parent district/province relations at the cutoff, and a unique name; anything else is
UNRESOLVED.  Nothing is repaired silently: a missing polygon makes the geometry rules abstain, it does not
make them guess.

Systems see new-address text and OSM geometry only; gold keys are used by scoring helpers only.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
import functools
import math
from pathlib import Path
import sqlite3
from typing import Iterable, Sequence

import numpy as np

from src.data import osm_boundaries as B
from src.data.administrative_mapping import province_key, unit_key
from src.evaluation import t2_reverse as R
from src.evaluation import t2_reverse_v2 as V
from src.evaluation.t2_lookup import Candidate, Resolution, choose_default, street_key

RULE_VERSION = "t2-geo-reverse-v1"

SYS_ABSTAIN = V.SYS_ABSTAIN  # A2/A7 reference (index only)
SYS_GEOM = "T2-GEO-GEOM"
SYS_INDEX_GEOM = "T2-GEO-INDEX+GEOM"
SYS_XWALK = "T2-GEO-XWALK-SCORE"
SYS_FULL = "T2-GEO-FULL"
SYS_XWALK_ARGMAX = "T2-GEO-XWALK-ARGMAX"
FAMILIES = (SYS_GEOM, SYS_INDEX_GEOM, SYS_XWALK, SYS_FULL)

# Declared before scoring (manifest).
BUFFERS_M = (0, 10, 25)
MIN_LEN_M = (10.0, 30.0, 100.0)
TAU_X = (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
COVERAGE_FLOOR = V.COVERAGE_FLOOR
FIXED_POINTS = {
    SYS_GEOM: {"buffer": 10, "min_len": 30.0},
    SYS_INDEX_GEOM: {"buffer": 10, "min_len": 30.0},
    SYS_XWALK: {"tau": 0.8},
    SYS_FULL: {"buffer": 10, "min_len": 30.0, "tau": 0.8},
}

# v3 (GADM polygons, boundaries drawn independently of OSM and dated 2022): wider tolerances, declared before scoring.
BUFFERS_M_GADM = (0, 25, 50, 100)
FIXED_POINTS_GADM = {
    SYS_GEOM: {"buffer": 50, "min_len": 30.0},
    SYS_INDEX_GEOM: {"buffer": 50, "min_len": 30.0},
    SYS_XWALK: {"tau": 0.8},
    SYS_FULL: {"buffer": 50, "min_len": 30.0, "tau": 0.8},
}
GADM_COVERAGE_BUFFER_M = 50  # candidate union is buffered by this many metres (approximate degrees) when checking coverage
_PROFILE = {"name": "osm", "buffers": BUFFERS_M, "fixed": FIXED_POINTS}


def use_profile(name: str) -> None:
    """Select the declared grids: 'osm' (v1, v2) or 'gadm' (v3).  Module state, set once at start of a run."""
    if name == "gadm":
        _PROFILE.update(name="gadm", buffers=BUFFERS_M_GADM, fixed=FIXED_POINTS_GADM)
    elif name == "osm":
        _PROFILE.update(name="osm", buffers=BUFFERS_M, fixed=FIXED_POINTS)
    else:
        raise ValueError(name)


def buffers() -> tuple:
    return _PROFILE["buffers"]


def fixed_points() -> dict:
    return _PROFILE["fixed"]


# Polygon quality thresholds (declared; same spirit as P1).
OLD_OVERLAP_MAX = 0.05  # overlap among old wards of one district / own area
NEW_COVERAGE_MIN = 0.90  # share of the new polygon covered by the union of its candidate old polygons
PURE_MERGE_AREA_TOL = 0.25  # |sum(old areas)/new area - 1| for new wards fed only by "Hợp nhất toàn bộ"
PURE_MERGE_FORM = "Hợp nhất toàn bộ"
GATE_MIN_ROW_SHARE = 0.30

LEVEL_PREFIXES = {
    "8": ("Phường ", "Xã ", "Thị trấn "),
    "6": ("Quận ", "Huyện ", "Thị xã ", "Thành phố "),
    "4": ("Tỉnh ", "Thành phố "),
}
HIGHWAY_VALUES = frozenset({
    "motorway", "trunk", "primary", "secondary", "tertiary", "motorway_link", "trunk_link", "primary_link",
    "secondary_link", "tertiary_link", "unclassified", "residential", "living_street", "service", "pedestrian",
    "road"})

GEOMETRY_REASONS = frozenset({"GEOM_ONE_CANDIDATE", "XWALK_SHARE", "XWALK_ARGMAX"})  # answers that rest on geometry

UNRESOLVED = "UNRESOLVED_"
RESOLVED = "RESOLVED"


# ---------------------------------------------------------------------------
# Old administrative hierarchy at the cutoff
# ---------------------------------------------------------------------------

@dataclass
class OldRelation:
    rid: int
    level: str
    name: str
    timestamp: str
    members: list  # (type letter, ref, role)


def read_old_hierarchy(pbf: Path, ignore_deletions: bool = False) -> dict[int, OldRelation]:
    """Provinces (4), districts (6) and wards (8) in their last administrative version <= cutoff.

    Same view as ``osm_boundaries.read_relations`` (P1 wide rule): a later re-tag to ``boundary=historic``
    before the cutoff does not remove the relation, a deletion does.  ``ignore_deletions=True`` is a
    post-hoc DIAGNOSTIC view only (a deletion before the cutoff no longer removes the relation); the
    official run never uses it.
    """
    import osmium

    old: dict[int, OldRelation | None] = {}
    for rel in osmium.FileProcessor(str(pbf), osmium.osm.RELATION):
        if rel.timestamp > B.CUTOFF_TIME:
            continue
        tags = rel.tags
        qualifies = rel.visible and tags.get("boundary") == "administrative"
        level = tags.get("admin_level") if qualifies else None
        name = B.nfc(tags.get("name")) if qualifies else ""
        if qualifies and level in LEVEL_PREFIXES and name.startswith(LEVEL_PREFIXES[level]):
            old[rel.id] = OldRelation(rel.id, level, name, rel.timestamp.isoformat(),
                                      [(m.type, m.ref, m.role) for m in rel.members])
        elif not rel.visible and not ignore_deletions:
            old[rel.id] = None
    return {rid: rec for rid, rec in old.items() if rec is not None}


@dataclass
class OldResolution:
    status: str  # RESOLVED or UNRESOLVED_*
    key: tuple = ()
    basis: str = ""  # which evidence picked the unit: NAME, NAME+DISTRICT, NAME+DISTRICT+PROVINCE
    cause: str = ""


def resolve_old_keys(rels: dict[int, OldRelation], edge_keys: Iterable[tuple]) -> dict[int, OldResolution]:
    """Old ward relation -> (province, district, ward) key of ``edges.csv``.

    Exact names (unit type included, accents kept).  The parent district and province come from the
    ``r`` members of the district/province relations at the cutoff (any role).  A ward without a parent
    must have a ward name that occurs in exactly one edges key.  No fuzzy match, no alias.
    """
    by_ward: dict[str, set[tuple]] = defaultdict(set)
    for key in edge_keys:
        by_ward[key[2]].add(key)
    wards = {rid: r for rid, r in rels.items() if r.level == "8"}
    districts = {rid: r for rid, r in rels.items() if r.level == "6"}
    parent_district: dict[int, set[int]] = defaultdict(set)
    parent_province: dict[int, set[int]] = defaultdict(set)
    for rid, rel in rels.items():
        for mtype, ref, _ in rel.members:
            if mtype != "r":
                continue
            if rel.level == "6" and ref in wards:
                parent_district[ref].add(rid)
            elif rel.level == "4" and ref in districts:
                parent_province[ref].add(rid)
    out: dict[int, OldResolution] = {}
    for rid, ward in wards.items():
        cand = set(by_ward.get(unit_key(ward.name), ()))
        if not cand:
            out[rid] = OldResolution(UNRESOLVED + "NAME_NOT_IN_EDGES", cause="ward name not in edges")
            continue
        basis = "NAME"
        parents = parent_district.get(rid, set())
        if len(parents) > 1:
            out[rid] = OldResolution(UNRESOLVED + "MULTI_PARENT", cause=f"{len(parents)} district relations")
            continue
        if parents:
            district = districts[next(iter(parents))]
            cand = {k for k in cand if k[1] == unit_key(district.name)}
            basis = "NAME+DISTRICT"
            if not cand:
                out[rid] = OldResolution(UNRESOLVED + "DISTRICT_NOT_IN_EDGES", cause="parent district vs edges")
                continue
            provinces = parent_province.get(district.rid, set())
            if len(provinces) == 1:
                province = rels[next(iter(provinces))]
                cand = {k for k in cand if k[0] == province_key(province.name)}
                basis = "NAME+DISTRICT+PROVINCE"
                if not cand:
                    out[rid] = OldResolution(UNRESOLVED + "PROVINCE_NOT_IN_EDGES", cause="parent province vs edges")
                    continue
        if len(cand) != 1:
            out[rid] = OldResolution(UNRESOLVED + "AMBIGUOUS", cause=f"{len(cand)} edges keys, basis {basis}")
            continue
        out[rid] = OldResolution(RESOLVED, next(iter(cand)), basis)
    claims: dict[tuple, list[int]] = defaultdict(list)
    for rid, res in out.items():
        if res.status == RESOLVED:
            claims[res.key].append(rid)
    for key, rids in claims.items():
        if len(rids) > 1:
            for rid in rids:
                out[rid] = OldResolution(UNRESOLVED + "DUPLICATE", cause=f"{len(rids)} relations for one key")
    return out


# ---------------------------------------------------------------------------
# v3: GADM 4.1 level-3 polygons (GeoPackage, read only, not redistributed)
# ---------------------------------------------------------------------------

_GPKG_ENVELOPE_BYTES = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
DISTRICT_PREFIXES = ("thành phố ", "thị xã ", "quận ", "huyện ")
GADM_REQUIRED_COLUMNS = ("GID_3", "NAME_1", "NAME_2", "NAME_3", "TYPE_3", "geom")


def parse_gpkg_geometry(blob: bytes):
    """GeoPackage binary geometry ('GP', version, flags, srs id, optional envelope, then WKB) -> shapely geometry."""
    import shapely

    if blob is None or len(blob) < 8 or blob[:2] != b"GP":
        raise ValueError("not a GeoPackage geometry blob")
    flags = blob[3]
    if flags & 0x10:  # empty geometry flag
        return None
    envelope = (flags >> 1) & 0x07
    if envelope not in _GPKG_ENVELOPE_BYTES:
        raise ValueError(f"bad envelope indicator {envelope}")
    return shapely.from_wkb(bytes(blob[8 + _GPKG_ENVELOPE_BYTES[envelope]:]))


def read_gadm_adm3(path: Path) -> list[dict]:
    """Rows of the ADM_ADM_3 layer with a parsed ``geometry`` (None when empty); the file is opened read only."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    try:
        cur = con.execute("select * from ADM_ADM_3")
        columns = [d[0] for d in cur.description]
        missing = [c for c in GADM_REQUIRED_COLUMNS if c not in columns]
        if missing:
            raise ValueError(f"ADM_ADM_3 lacks columns {missing}")
        rows = []
        for values in cur:
            row = dict(zip(columns, values))
            row["geometry"] = parse_gpkg_geometry(row.pop("geom"))
            rows.append(row)
    finally:
        con.close()
    return rows


def _strip_district_prefix(key: str) -> str:
    for prefix in DISTRICT_PREFIXES:
        if key.startswith(prefix):
            return key[len(prefix):]
    return key


def gadm_key(row: dict) -> tuple:
    """(province, district, ward) in the comparable form of ``edges.csv`` (district type prefix removed)."""
    return (province_key(row["NAME_1"]), _strip_district_prefix(unit_key(row["NAME_2"])),
            unit_key(f"{row['TYPE_3']} {row['NAME_3']}"))


def edge_compare_key(key: tuple) -> tuple:
    return (key[0], _strip_district_prefix(key[1]), key[2])


@dataclass
class GadmMatch:
    status: str  # RESOLVED or UNRESOLVED_*
    index: int | None = None  # row index in the GADM list


def match_edge_keys_to_gadm(edge_keys: Iterable[tuple], gadm_rows: Sequence[dict]) -> dict[tuple, GadmMatch]:
    """Exact (NFC, accents kept) match of edges.csv old keys to GADM rows; no fuzzy match, no alias.

    A key matching no row, several rows, or sharing its GADM row with another edges key is UNRESOLVED.
    Units created or renamed after GADM 4.1 (2022) therefore stay UNRESOLVED; GADM polygons are never merged.
    """
    by_key: dict[tuple, list[int]] = defaultdict(list)
    for i, row in enumerate(gadm_rows):
        by_key[gadm_key(row)].append(i)
    out: dict[tuple, GadmMatch] = {}
    claims: dict[int, list[tuple]] = defaultdict(list)
    for key in edge_keys:
        hits = by_key.get(edge_compare_key(key), [])
        if not hits:
            out[key] = GadmMatch(UNRESOLVED + "NOT_IN_GADM")
        elif len(hits) > 1:
            out[key] = GadmMatch(UNRESOLVED + "AMBIGUOUS_GADM")
        else:
            out[key] = GadmMatch(RESOLVED, hits[0])
            claims[hits[0]].append(key)
    for idx, keys in claims.items():
        if len(keys) > 1:
            for key in keys:
                out[key] = GadmMatch(UNRESOLVED + "SHARED_GADM_ROW")
    return out


# ---------------------------------------------------------------------------
# Highway ways and building points at the cutoff (single pass over the ways)
# ---------------------------------------------------------------------------

def way_element_ids(element_ids: Iterable[str]) -> set[int]:
    return {int(e.split(":")[1]) for e in element_ids if e.startswith("way:")}


def read_street_and_building_ways(pbf: Path, wanted_streets: set[str], exclude_way_ids: set[int]):
    """One pass: highway ways named like a wanted street, and the first node of every building way.

    Both views use the last version <= cutoff (a deletion or tag removal drops the way).  Ways whose id is in
    ``exclude_way_ids`` (Data 07 elements and the OSM diff set) are dropped and counted: street geometry must
    not come from the address elements that produced the labels.
    Returns (streets {way_id: (street_key, node refs)}, building way ids, building first-node refs, report).
    """
    import osmium
    from array import array

    street_of = functools.lru_cache(maxsize=None)(street_key)
    streets: dict[int, tuple[str, np.ndarray]] = {}
    b_ids, b_first = array("q"), array("q")
    report = {"way_versions": 0, "streets_excluded_by_id": 0, "buildings_excluded_by_id": 0,
              "buildings_without_node": 0}
    cur = None
    best = None  # record of the last version <= cutoff for the current id

    def flush():
        if best is None or cur is None:
            return
        kind = best[0]
        if cur in exclude_way_ids:
            report["streets_excluded_by_id" if kind == "street" else "buildings_excluded_by_id"] += 1
        elif kind == "street":
            streets[cur] = best[1]
        elif best[1] is None:
            report["buildings_without_node"] += 1
        else:
            b_ids.append(cur)
            b_first.append(best[1])

    for way in osmium.FileProcessor(str(pbf), osmium.osm.WAY):
        report["way_versions"] += 1
        wid = way.id
        if wid != cur:
            flush()
            cur, best = wid, None
        if way.timestamp > B.CUTOFF_TIME:
            continue
        rec = None
        if way.visible:
            tags = way.tags
            if tags.get("highway") in HIGHWAY_VALUES:
                name = tags.get("name")
                if name:
                    key = street_of(B.nfc(name))
                    if key in wanted_streets:
                        rec = ("street", (key, np.fromiter((n.ref for n in way.nodes), dtype=np.int64)))
            building = tags.get("building")
            if rec is None and building and building != "no":
                first = next((n.ref for n in way.nodes), None)
                rec = ("building", first)
        best = rec
    flush()
    return streets, np.frombuffer(b_ids, dtype=np.int64), np.frombuffer(b_first, dtype=np.int64), report


def read_node_points_old(pbf: Path, sorted_ids: np.ndarray):
    """(lon, lat) arrays aligned with ``sorted_ids`` in the cutoff view (NaN when absent or deleted)."""
    import osmium

    lon = np.full(len(sorted_ids), np.nan)
    lat = np.full(len(sorted_ids), np.nan)
    if len(sorted_ids) == 0:
        return lon, lat
    processor = osmium.FileProcessor(str(pbf), osmium.osm.NODE).with_filter(
        osmium.filter.IdFilter(sorted_ids.tolist()))
    k = 0
    n = len(sorted_ids)
    for node in processor:
        nid = node.id
        while k < n and sorted_ids[k] < nid:
            k += 1
        if k >= n or sorted_ids[k] != nid:
            continue
        if node.timestamp > B.CUTOFF_TIME:
            continue
        if node.visible and node.location.valid():
            lon[k], lat[k] = node.location.lon, node.location.lat
        else:
            lon[k], lat[k] = np.nan, np.nan
    return lon, lat


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------

def _metric(geom, lon0: float, lat0: float):
    return B.local_metric_geometry(geom, lat0, lon0)


def ward_frame(ward_poly) -> tuple[float, float]:
    p = ward_poly.representative_point()
    return p.x, p.y


def polygon_overlap_ratios(polys: dict[object, object]) -> dict[object, float]:
    """For each polygon: sum over the others of area(intersection) / own area, in equal-area metres."""
    from shapely.strtree import STRtree

    keys = list(polys)
    projected = {k: B.project_geometry(polys[k]) for k in keys}
    tree = STRtree([projected[k] for k in keys])
    out = {k: 0.0 for k in keys}
    for i, k in enumerate(keys):
        own = projected[k].area
        if own <= 0:
            continue
        total = 0.0
        for j in tree.query(projected[k], predicate="intersects"):
            if int(j) == i:
                continue
            total += projected[k].intersection(projected[keys[int(j)]]).area
        out[k] = total / own
    return out


@dataclass
class WardQuality:
    status: str  # QUALIFIED or a failure reason
    coverage: float | None = None
    area_ratio: float | None = None
    max_overlap: float | None = None
    detail: str = ""


def new_ward_quality(new_poly, cand_polys: dict[tuple, object], overlap: dict[tuple, float], pure_merge: bool,
                     coverage_buffer_deg: float = 0.0) -> WardQuality:
    """Quality of the polygon set of one new ward (declared thresholds, independent of Data 07 labels)."""
    if new_poly is None:
        return WardQuality("NO_NEW_POLYGON")
    missing = [k for k, g in cand_polys.items() if g is None]
    if missing:
        return WardQuality("INCOMPLETE_OLD_POLYGONS", detail=f"{len(missing)}/{len(cand_polys)} missing")
    import shapely

    union = shapely.union_all(list(cand_polys.values()))
    if coverage_buffer_deg:
        union = union.buffer(coverage_buffer_deg)  # absorbs boundary offsets between two independently drawn sources
    new_m = B.project_geometry(new_poly)
    cover = B.project_geometry(union).intersection(new_m).area / new_m.area if new_m.area else 0.0
    ratio = sum(B.project_geometry(g).area for g in cand_polys.values()) / new_m.area if new_m.area else None
    worst = max((overlap.get(k, 0.0) for k in cand_polys), default=0.0)
    q = WardQuality("QUALIFIED", cover, ratio, worst)
    if worst > OLD_OVERLAP_MAX:
        q.status = "OLD_OVERLAP"
    elif cover < NEW_COVERAGE_MIN:
        q.status = "NEW_NOT_COVERED"
    elif pure_merge and (ratio is None or abs(ratio - 1.0) > PURE_MERGE_AREA_TOL):
        q.status = "PURE_MERGE_AREA_MISMATCH"
    return q


# ---------------------------------------------------------------------------
# v2: complement polygon for exactly one missing candidate
# ---------------------------------------------------------------------------

COMPLEMENT_RULE_VERSION = "t2-geo-reverse-complement-v1"
COMPLEMENT_MIN_AREA_KM2 = 0.01  # declared before scoring
COMPLEMENT_MIN_SHARE_OF_NEW = 0.01  # complement area / new ward area
COMPLEMENT_MIN_LARGEST_PIECE = 0.80  # largest connected piece / complement area (else FRAGMENTED)
COMPLEMENT_MAX_PRESENT_OVERLAP = 0.05  # sum of pairwise overlaps of the present candidates inside the ward / ward area
COMPLEMENT_VALID = "VALID"


@dataclass
class Complement:
    status: str  # VALID or the reason
    geometry: object | None = None
    area_km2: float | None = None
    share_of_new: float | None = None
    largest_piece_share: float | None = None
    present_overlap: float | None = None


def build_complement(new_poly, present: dict, present_buffer_deg: float = 0.0) -> Complement:
    """Part of the new ward not covered by the present candidate old polygons.

    Assumption (measured separately, never assumed true): the old wards feeding the new ward cover it.  The part is
    rejected when the present polygons overlap each other too much inside the ward, when it is empty or too small, or
    when it is shattered into slivers (largest piece below the declared share).
    """
    import shapely

    if new_poly is None:
        return Complement("NO_NEW_POLYGON")
    if not present:
        return Complement("NO_PRESENT_POLYGONS")
    new_m = B.project_geometry(new_poly)
    if new_m.area <= 0:
        return Complement("NO_NEW_POLYGON")
    parts = [g.intersection(new_poly) for g in present.values()]
    parts_m = [B.project_geometry(p) for p in parts]
    pair = 0.0
    for i in range(len(parts_m)):
        for j in range(i + 1, len(parts_m)):
            pair += parts_m[i].intersection(parts_m[j]).area
    overlap = pair / new_m.area
    if overlap > COMPLEMENT_MAX_PRESENT_OVERLAP:
        return Complement("PRESENT_OVERLAP", present_overlap=overlap)
    covered = shapely.union_all(parts)
    rest = new_poly.difference(covered.buffer(present_buffer_deg) if present_buffer_deg else covered)
    pieces = [p for p in shapely.get_parts(rest) if p.geom_type == "Polygon" and not p.is_empty]
    if not pieces:
        return Complement("EMPTY", present_overlap=overlap)
    areas = [B.project_geometry(p).area for p in pieces]
    total = sum(areas)
    area_km2, share = total / 1e6, total / new_m.area
    largest = max(areas) / total if total else 0.0
    if area_km2 < COMPLEMENT_MIN_AREA_KM2 or share < COMPLEMENT_MIN_SHARE_OF_NEW:
        return Complement("TOO_SMALL", None, area_km2, share, largest, overlap)
    if largest < COMPLEMENT_MIN_LARGEST_PIECE:
        return Complement("FRAGMENTED", None, area_km2, share, largest, overlap)
    return Complement(COMPLEMENT_VALID, shapely.union_all(pieces), area_km2, share, largest, overlap)


def complement_for(new_poly, cand_polys: dict, present_buffer_deg: float = 0.0) -> tuple[tuple | None, Complement]:
    """(key of the single missing candidate, complement); (None, MISSING_NOT_ONE) unless exactly one is missing."""
    missing = [k for k, g in cand_polys.items() if g is None]
    if len(missing) != 1:
        return None, Complement("MISSING_NOT_ONE")
    present = {k: g for k, g in cand_polys.items() if g is not None}
    return missing[0], build_complement(new_poly, present, present_buffer_deg)


def new_ward_coverage(new_poly, cand_polys: Iterable) -> float:
    """Share of the new ward area covered by the union of the given old polygons (equal-area metres)."""
    import shapely

    new_m = B.project_geometry(new_poly)
    union = B.project_geometry(shapely.union_all(list(cand_polys)))
    return union.intersection(new_m).area / new_m.area if new_m.area else 0.0


# ---------------------------------------------------------------------------
# Row evidence from geometry
# ---------------------------------------------------------------------------

@dataclass
class GeoEvidence:
    usable: bool  # new polygon and every candidate old polygon exist and the ward passed quality
    unusable_reason: str = ""
    n_lines_any: int = 0  # highway ways of the street key in the whole country (cutoff view)
    n_lines_near: int = 0  # of those, ways that intersect the (unbuffered) new polygon
    lengths: dict = field(default_factory=dict)  # buffer -> {candidate key: metres of street in ward and candidate}
    totals: dict = field(default_factory=dict)  # buffer -> metres of street in the (buffered) new ward
    counts: dict = field(default_factory=dict)  # candidate key -> buildings in old polygon ∩ new polygon
    total_count: int = 0
    complement_key: tuple | None = None  # v2: candidate whose polygon is the complement (flag COMPLEMENT)


def street_lengths(lines: Sequence, new_poly, cand_polys: dict[tuple, object], buffers: Sequence[int]):
    """Metres of the street inside the new ward and each candidate, per buffer; also the number of near ways."""
    import shapely

    if not lines or new_poly is None:
        return {b: {k: 0.0 for k in cand_polys} for b in buffers}, {b: 0.0 for b in buffers}, 0
    near = [ln for ln in lines if ln.intersects(new_poly.buffer(0.0005 + max(buffers) / 111_320))]  # margin >= largest buffer
    if not near:
        return {b: {k: 0.0 for k in cand_polys} for b in buffers}, {b: 0.0 for b in buffers}, 0
    lon0, lat0 = ward_frame(new_poly)
    street_m = _metric(shapely.union_all(near), lon0, lat0)
    new_m = _metric(new_poly, lon0, lat0)
    cand_m = {k: _metric(g, lon0, lat0) for k, g in cand_polys.items() if g is not None}
    lengths: dict[int, dict] = {}
    totals: dict[int, float] = {}
    for b in buffers:
        inside = street_m.intersection(new_m.buffer(b) if b > 0 else new_m)
        totals[b] = inside.length
        lengths[b] = {k: (inside.intersection(g.buffer(b) if b > 0 else g).length if not inside.is_empty else 0.0)
                      for k, g in cand_m.items()}
    return lengths, totals, len(near)


def building_counts(points_lonlat: np.ndarray, new_poly, cand_polys: dict[tuple, object]) -> dict[tuple, int]:
    """Buildings (first-node points) in old polygon ∩ new polygon, per candidate (old overlap < 5% by quality)."""
    import shapely

    counts = {}
    if new_poly is None or len(points_lonlat) == 0:
        return {k: 0 for k in cand_polys}
    minx, miny, maxx, maxy = new_poly.bounds
    box = (points_lonlat[:, 0] >= minx) & (points_lonlat[:, 0] <= maxx) & (points_lonlat[:, 1] >= miny) \
        & (points_lonlat[:, 1] <= maxy)
    pts = points_lonlat[box]
    for key, geom in cand_polys.items():
        if geom is None or len(pts) == 0:
            counts[key] = 0
            continue
        inter = geom.intersection(new_poly)
        counts[key] = int(shapely.contains_xy(inter, pts[:, 0], pts[:, 1]).sum()) if not inter.is_empty else 0
    return counts


# ---------------------------------------------------------------------------
# Rules (each returns (answer or None, reason))
# ---------------------------------------------------------------------------

def _head(ev: V.RowEvidence):
    d = ev.decision
    if d.reason:
        return None, d.reason, True
    if d.evidence == R.EVIDENCE_UNIQUE:
        return d.answer, "OK_UNIQUE", True
    return None, "", False


def touched(ge: GeoEvidence, cands: Sequence[Candidate], buffer: int, min_len: float) -> list[Candidate]:
    row = ge.lengths.get(buffer, {})
    return [c for c in cands if row.get(c.key, 0.0) >= min_len]


def rule_geom(ev: V.RowEvidence, ge: GeoEvidence, buffer: int, min_len: float):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    if not ge.usable:
        return None, ge.unusable_reason or "GEOMETRY_UNUSABLE"
    if ge.n_lines_any == 0:
        return None, "NO_STREET_GEOMETRY"
    if ge.totals.get(buffer, 0.0) <= 0.0:
        return None, "STREET_NOT_IN_WARD"
    hits = touched(ge, ev.decision.candidates, buffer, min_len)
    if len(hits) == 1:
        return hits[0], "GEOM_ONE_CANDIDATE"
    return None, "GEOM_NO_CANDIDATE" if not hits else "GEOM_MULTI_CANDIDATE"


def rule_index_geom(ev: V.RowEvidence, ge: GeoEvidence, buffer: int, min_len: float):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    index_ans, _ = V.rule_abstain(ev)
    geom_ans, geom_reason = rule_geom(ev, ge, buffer, min_len)
    if index_ans is not None:
        if geom_ans is not None and geom_ans.key != index_ans.key:
            return None, "INDEX_GEOM_CONFLICT"
        return index_ans, "STREET_EVIDENCE"
    return (geom_ans, geom_reason) if geom_ans is not None else (None, geom_reason)


def xwalk_top(ev: V.RowEvidence, ge: GeoEvidence):
    """(top candidate or None, its share, margin) from building counts; None on ties or no counts."""
    cands = ev.decision.candidates
    if not ge.usable or ge.total_count <= 0:
        return None, 0.0
    ranked = sorted(((ge.counts.get(c.key, 0), c) for c in cands), key=lambda t: -t[0])
    if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
        return None, ranked[0][0] / ge.total_count
    return ranked[0][1], ranked[0][0] / ge.total_count


def rule_xwalk(ev: V.RowEvidence, ge: GeoEvidence, tau: float):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    if not ge.usable:
        return None, ge.unusable_reason or "GEOMETRY_UNUSABLE"
    if ge.total_count <= 0:
        return None, "NO_BUILDINGS"
    top, share = xwalk_top(ev, ge)
    if top is not None and share >= tau - 1e-12:
        return top, "XWALK_SHARE"
    return None, "XWALK_LOW_SHARE"


def rule_full(ev: V.RowEvidence, ge: GeoEvidence, buffer: int, min_len: float, tau: float):
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    index_ans, _ = V.rule_abstain(ev)
    if index_ans is not None:
        return index_ans, "STREET_EVIDENCE"
    geom_ans, _ = rule_geom(ev, ge, buffer, min_len)
    if geom_ans is not None:
        return geom_ans, "GEOM_ONE_CANDIDATE"
    return rule_xwalk(ev, ge, tau)


def rule_xwalk_argmax(ev: V.RowEvidence, ge: GeoEvidence):
    """Reference: always answer; the candidate with most buildings, else DEFAULT-MAIN order."""
    ans, reason, done = _head(ev)
    if done:
        return ans, reason
    cands = list(ev.decision.candidates)
    if ge.usable and ge.total_count > 0:
        top = max(ge.counts.get(c.key, 0) for c in cands)
        tied = [c for c in cands if ge.counts.get(c.key, 0) == top]
        return choose_default(tied, "main"), "XWALK_ARGMAX"
    return choose_default(cands, "main"), "DEFAULT_PICK_MAIN"


def param_grid(family: str) -> list[dict]:
    geom = [{"buffer": b, "min_len": m} for b in buffers() for m in MIN_LEN_M]
    if family in (SYS_GEOM, SYS_INDEX_GEOM):
        return geom
    if family == SYS_XWALK:
        return [{"tau": t} for t in TAU_X]
    if family == SYS_FULL:
        return [{**g, "tau": t} for g in geom for t in TAU_X]
    raise ValueError(f"unknown family {family!r}")


def apply_family(ev: V.RowEvidence, ge: GeoEvidence, family: str, params: dict):
    if family == SYS_ABSTAIN:
        return V.rule_abstain(ev)
    if family == SYS_GEOM:
        return rule_geom(ev, ge, params["buffer"], params["min_len"])
    if family == SYS_INDEX_GEOM:
        return rule_index_geom(ev, ge, params["buffer"], params["min_len"])
    if family == SYS_XWALK:
        return rule_xwalk(ev, ge, params["tau"])
    if family == SYS_FULL:
        return rule_full(ev, ge, params["buffer"], params["min_len"], params["tau"])
    if family == SYS_XWALK_ARGMAX:
        return rule_xwalk_argmax(ev, ge)
    raise ValueError(f"unknown family {family!r}")


def to_resolution(system: str, ev: V.RowEvidence, ge: GeoEvidence, answer: Candidate | None, reason: str) -> Resolution:
    flags = {"evidence": ev.decision.evidence, "geometry_usable": ge.usable, "lines_near": ge.n_lines_near,
             "buildings_in_ward": ge.total_count,
             "COMPLEMENT": ge.complement_key is not None,  # the ward's geometry includes a complement polygon
             "COMPLEMENT_USED": ge.complement_key is not None and answer is not None
             and reason in GEOMETRY_REASONS}
    cands = list(ev.decision.candidates)
    if answer is None:
        return Resolution(system, "ABSTAIN", reason, cands, None, True, flags)
    return Resolution(system, "ANSWER", reason, cands, answer, False, flags)
