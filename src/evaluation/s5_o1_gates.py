"""Pure helpers for the Sprint 5 O1 unlabeled counting gates (Overture roads, Open Buildings)."""

import math

import numpy as np
import shapely

from src.evaluation.t2_lookup import street_key

# Declared in advance (report 23a): building quality filter.
MIN_CONFIDENCE, MIN_AREA, MAX_AREA = 0.7, 15.0, 1000.0
BUFFER_M = 40.0
CELL_DEG = 0.005
MIN_BUILDINGS = 20
TOP_SHARE_GATE = 0.8
SHARE_THRESHOLDS = (0.6, 0.7, 0.8, 0.9)


def overture_street_keys(primary, common_vi) -> set[str]:
    """Normalized street keys of one segment: names.primary and names.common.vi (both exact-match keys)."""
    keys = {street_key(name) for name in (primary, common_vi) if isinstance(name, str) and name.strip()}
    keys.discard("")
    return keys


def building_mask(confidence, area):
    """Boolean mask: confidence >= 0.7 and 15 <= area <= 1000 m2."""
    confidence, area = np.asarray(confidence), np.asarray(area)
    return (confidence >= MIN_CONFIDENCE) & (area >= MIN_AREA) & (area <= MAX_AREA)


def cell_ids(lon, lat, cell: float = CELL_DEG):
    """Integer id of the lon/lat grid cell; used only to pre-filter the building scan."""
    ix = np.floor(np.asarray(lon, dtype="float64") / cell).astype("int64")
    iy = np.floor(np.asarray(lat, dtype="float64") / cell).astype("int64")
    return ix * 100000 + iy


def line_parts(geometry) -> list:
    """Non-empty line parts of an intersection result (drops points and polygons)."""
    if geometry is None or geometry.is_empty:
        return []
    return [part for part in shapely.get_parts(geometry)
            if part.geom_type == "LineString" and not part.is_empty and part.length > 0]


def cells_along(geometry, step_deg: float = 0.002, cell: float = CELL_DEG) -> set[int]:
    """Cells (with 8 neighbours) touched by sample points along the lines of a geometry."""
    out: set[int] = set()
    for part in line_parts(geometry):
        count = max(2, int(part.length / step_deg) + 2)
        points = shapely.line_interpolate_point(part, np.linspace(0.0, 1.0, count), normalized=True)
        ids = cell_ids(shapely.get_x(points), shapely.get_y(points), cell)
        for base in set(ids.tolist()):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    out.add(base + dx * 100000 + dy)
    return out


def local_xy(lon, lat, lat0: float):
    """Equirectangular metres around lat0 (negligible error at a 40 m scale)."""
    kx = 111320.0 * math.cos(math.radians(lat0))
    return np.asarray(lon, dtype="float64") * kx, np.asarray(lat, dtype="float64") * 110574.0


def project_geometry(geometry, lat0: float):
    kx = 111320.0 * math.cos(math.radians(lat0))
    return shapely.transform(geometry, lambda xy: xy * [kx, 110574.0])


def assign_buildings(pieces_local: dict, points_xy, radius: float = BUFFER_M) -> dict:
    """Count buildings per candidate: each building goes to the nearest candidate piece within radius.

    pieces_local maps candidate key -> projected line geometry; points_xy is an (n, 2) array.
    """
    counts = {key: 0 for key in pieces_local}
    if not pieces_local or len(points_xy) == 0:
        return counts
    keys = list(pieces_local)
    points = shapely.points(points_xy[:, 0], points_xy[:, 1])
    dist = np.stack([shapely.distance(points, pieces_local[key]) for key in keys])
    best = dist.argmin(axis=0)
    within = dist.min(axis=0) <= radius
    for index in best[within]:
        counts[keys[index]] += 1
    return counts


def top_share(counts: dict) -> tuple[int, float | None]:
    """(total, share of the leading candidate); share is None when there are no buildings."""
    total = sum(counts.values())
    return total, (max(counts.values()) / total if total else None)


def share_distribution(shares: list[float], thresholds=SHARE_THRESHOLDS) -> dict:
    return {f">={t}": sum(s >= t for s in shares) for t in thresholds}
