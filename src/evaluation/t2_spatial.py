"""P1: spatial T2 (old -> new) from OSM polygons, plus the polygon quality checks that gate its reading.

The ORACLE systems use OSM coordinates of the element, i.e. information a text-only system never has; they
measure whether position explains the Data 07 labels, not how a deployable system would perform.  Polygon and
label both come from OSM, so agreement is not independent validation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from src.data.osm_boundaries import distance_to_boundary_m, project_geometry

RULE_VERSION = "t2-spatial-v1"

# Declared before scoring (run_manifest.json); a change needs a new run version.
BUFFER_MAIN_M = 10.0
BUFFER_SENSITIVITY_M = (0.0, 5.0, 20.0, 50.0)
AREA_ERR_PASS = 0.10  # relative area error of a qualified polygon
AREA_ERR_WARN = 0.25
OVERLAP_RATIO_PASS = 0.05  # overlap with other polygons / own area, qualified when <= this
NEIGHBOUR_BUFFER_M = 20.0  # polygons within this distance count as neighbours

SYSTEM_ANY = "T2-SPATIAL-ORACLE-ANY"
SYSTEM_CAND = "T2-SPATIAL-ORACLE-CAND"


def system_name(base: str, buffer_m: float) -> str:
    return base if buffer_m == 0 else f"{base}-B{int(buffer_m)}"


# ---------------------------------------------------------------------------
# Spatial index over resolved unit polygons
# ---------------------------------------------------------------------------

@dataclass
class UnitPolygon:
    code: str  # reference new-ward code, or '' for an unresolved polygon (kept so that points inside it abstain)
    geometry: object  # lon/lat


class PolygonIndex:
    def __init__(self, polygons: Sequence[UnitPolygon]) -> None:
        import shapely
        from shapely.strtree import STRtree

        self.polygons = list(polygons)
        self._tree = STRtree([p.geometry for p in self.polygons])
        self._shapely = shapely

    def containing(self, lon: float, lat: float) -> list[int]:
        point = self._shapely.Point(lon, lat)
        hits = self._tree.query(point, predicate="intersects")
        return sorted(int(i) for i in hits)


@dataclass
class SpatialAnswer:
    code: str | None
    reason: str  # '' when answered
    distance_m: float | None = None
    containing: tuple = ()


def resolve_point(index: PolygonIndex, lon: float, lat: float, candidate_codes: set[str] | None,
                  buffer_m: float) -> SpatialAnswer:
    """The unit whose polygon contains the point.

    Abstains when: no polygon contains it; several polygons do (overlap) or the only one is an unresolved
    polygon; ``candidate_codes`` is given and the unit is outside it; or the distance to the polygon's
    boundary is below ``buffer_m``.  The distance is always reported so the buffer can be swept afterwards.
    """
    hits = index.containing(lon, lat)
    codes = tuple(index.polygons[i].code for i in hits)
    if not hits:
        return SpatialAnswer(None, "NO_POLYGON", None, codes)
    if len(hits) > 1:
        return SpatialAnswer(None, "OVERLAP", None, codes)
    unit = index.polygons[hits[0]]
    dist = distance_to_boundary_m(unit.geometry, lon, lat)
    if not unit.code:
        return SpatialAnswer(None, "UNRESOLVED_POLYGON", dist, codes)
    if candidate_codes is not None and unit.code not in candidate_codes:
        return SpatialAnswer(None, "OUTSIDE_CANDIDATES", dist, codes)
    if dist < buffer_m:
        return SpatialAnswer(None, "WITHIN_BUFFER", dist, codes)
    return SpatialAnswer(unit.code, "", dist, codes)


# ---------------------------------------------------------------------------
# Polygon quality (independent of Data 07)
# ---------------------------------------------------------------------------

def relative_area_error(polygon_km2: float, reference_km2: float | None) -> float | None:
    return None if not reference_km2 or reference_km2 <= 0 else (polygon_km2 - reference_km2) / reference_km2


def area_error_summary(errors: Sequence[float]) -> dict:
    if not errors:
        return {"n": 0, "status": "NOT_EVALUABLE_NO_SUPPORT"}
    abs_err = np.abs(np.asarray(errors, dtype=float))
    return {
        "n": len(abs_err), "status": "OK",
        "median_abs": float(np.median(abs_err)), "p90_abs": float(np.percentile(abs_err, 90)),
        "mean_signed": float(np.mean(errors)),
        "over_10pct": int((abs_err > AREA_ERR_PASS).sum()), "over_25pct": int((abs_err > AREA_ERR_WARN).sum()),
    }


def overlap_and_neighbours(polygons: dict[str, object]) -> dict[str, dict]:
    """Per code: overlap area (km2) with other polygons, neighbour codes within ``NEIGHBOUR_BUFFER_M``.

    ``polygons`` are lon/lat geometries; the work is done in the equal-area plane (metres).
    """
    import shapely
    from shapely.strtree import STRtree

    codes = list(polygons)
    projected = [project_geometry(polygons[c]) for c in codes]
    tree = STRtree(projected)
    out = {c: {"overlap_km2": 0.0, "neighbours": [], "area_km2": projected[i].area / 1e6}
           for i, c in enumerate(codes)}
    for i, geom in enumerate(projected):
        near = tree.query(geom.buffer(NEIGHBOUR_BUFFER_M), predicate="intersects")
        for j in map(int, near):
            if j == i:
                continue
            out[codes[i]]["neighbours"].append(codes[j])
            if j > i:
                inter = geom.intersection(projected[j]).area / 1e6
                if inter > 0:
                    out[codes[i]]["overlap_km2"] += inter
                    out[codes[j]]["overlap_km2"] += inter
    del shapely
    return out


def province_gap(province_geom, ward_geoms: Sequence[object]) -> dict:
    """Area of the province not covered by the union of its wards and of the union outside the province (km2).

    The province polygon of OSM can be far larger than the reference extent (maritime area), so this gap is
    only meaningful where ``province_km2`` is close to the reference total; see ``ward_union_holes``.
    """
    import shapely

    prov = project_geometry(province_geom)
    if not ward_geoms:
        return {"province_km2": prov.area / 1e6, "union_km2": 0.0, "gap_km2": prov.area / 1e6, "outside_km2": 0.0}
    union = shapely.union_all([project_geometry(g) for g in ward_geoms])
    return {
        "province_km2": prov.area / 1e6, "union_km2": union.area / 1e6,
        "gap_km2": prov.difference(union).area / 1e6, "outside_km2": union.difference(prov).area / 1e6,
    }


def ward_union_holes(ward_geoms: Sequence[object]) -> dict:
    """Gaps enclosed by the union of the wards (interior rings, km2) and the union area; independent of any
    province polygon.  A seam between two wards that does not close a ring is not counted."""
    import shapely

    if not ward_geoms:
        return {"union_km2": 0.0, "enclosed_gap_km2": 0.0, "n_enclosed_gaps": 0}
    union = shapely.union_all([project_geometry(g) for g in ward_geoms])
    parts = list(union.geoms) if union.geom_type == "MultiPolygon" else [union]
    holes = [shapely.Polygon(r).area / 1e6 for p in parts for r in p.interiors]
    return {"union_km2": union.area / 1e6, "enclosed_gap_km2": float(sum(holes)), "n_enclosed_gaps": len(holes)}


def unit_quality(status: str, area_err: float | None, overlap_ratio: float | None) -> str:
    """QUALIFIED only with a valid polygon, area error <= 10% and overlap ratio <= 5%."""
    if status != "BUILT_VALID":
        return "NO_POLYGON"
    if area_err is None or overlap_ratio is None:
        return "UNASSESSED"
    if abs(area_err) <= AREA_ERR_PASS and overlap_ratio <= OVERLAP_RATIO_PASS:
        return "QUALIFIED"
    return "FAILED_WARN" if abs(area_err) <= AREA_ERR_WARN and overlap_ratio <= OVERLAP_RATIO_PASS else "FAILED"
