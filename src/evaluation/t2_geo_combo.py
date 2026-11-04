"""T2 new -> old: combining evidence layers and filters on Data 07 (package A12).

A8 v3 (``t2_geo_reverse``) left two kinds of rows: the street index (A2) answers a street that crosses
several candidate old wards and is wrong there, and rows with no index answer whose street touches
several candidates.  A12 adds, on top of the imported A2/A7/A8 code (nothing there is changed):

* POINT: snapshot elements (old view, 30/06/2025) on the same ``street_key``, after the same leak filters
  as the A2 index, inside the new ward polygon (buffered), each one located by point-in-polygon in the
  GADM polygons of the candidate old wards.  The location is the evidence; the element's own ward tag is
  never read as a label here (elements without a ward tag are used too).  Vote: the candidate of the
  nearest same-parity house number (distance in house numbers ``delta``), ties abstain.
* HN: the highway ways of the street inside the new ward merged into ONE line (else NON_LINEAR_STREET);
  same-parity POINT elements with a house number are projected on it (linear referencing); the query
  position is interpolated between the two bracketing numbers, or extrapolated from the nearest end with
  the least-squares slope; the point is moved to the side of the street where those elements lie and
  located in the candidate polygons with a tolerance.  Flags INTERPOLATED / EXTRAPOLATED.
* LEN-SHARE: share of the street length inside the new ward that lies in each candidate (best-fit %,
  ONS style), from ``GeoEvidence.lengths`` of A8.
* DENSITY: buildings per km2 of candidate ∩ new ward (diagnostic, and the filter for an XWALK vote).

Combination rules are declared in the manifest before scoring; thresholds are chosen out of fold on whole
new-ward clusters.  Systems read new-address text, OSM geometry and GADM polygons only; gold keys are read
by the scoring helpers in the run script.  Coordinates stay in memory: nothing here writes them.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import math
from typing import Iterable, Sequence

import numpy as np

from src.data import osm_boundaries as B
from src.evaluation import t2_geo_reverse as G
from src.evaluation import t2_reverse as R
from src.evaluation import t2_reverse_v2 as V
from src.evaluation.leak_guard import normalize_for_overlap
from src.evaluation.t2_lookup import Candidate, Resolution, street_key

RULE_VERSION = "t2-geo-combo-v1"

SYS_CONS = "T2-COMBO-CONSENSUS"
SYS_CONS_POINT = "T2-COMBO-CONSENSUS+POINT"
SYS_CONS_POINT_HN = "T2-COMBO-CONSENSUS+POINT+HN"
SYS_VOTE = "T2-COMBO-VOTE"
SYS_SCORE = "T2-COMBO-SCORE"
FAMILIES = (SYS_CONS, SYS_CONS_POINT, SYS_CONS_POINT_HN, SYS_VOTE)

# Declared before scoring (manifest).
POINT_WARD_BUFFER_M = 50.0  # a neighbour counts when it lies in the new ward polygon buffered by this
GEOM_GRID = ((0, 30.0), (50, 30.0), (0, 10.0), (50, 10.0))  # (street buffer m, min length m) for GEOM / LEN-SHARE
TAU_L = (0.6, 0.8, 0.9, 0.95, 0.99)
DELTA_MAX = (2, 6, 10, 20, 50)
HN_N_MIN = (3, 5)
HN_RHO_MIN = (0.6, 0.8)
HN_D_MAX_M = (50.0, 200.0)
HN_CLIP_BUFFER_M = 50.0  # street ways are clipped to the new ward buffered by this before merging
HN_MAX_OFFSET_M = 100.0  # elements farther than this from the street axis are not projected
HN_SIDE_MAX_M = 30.0  # cap of the side offset given to the placed query point
HN_LOCATE_TOL_M = 10.0  # the placed point must be this far from every other candidate polygon
VOTE_M = (1, 2, 3)
VOTE_BUFFERS = (0, 50)
XWALK_TAU = 0.8
DENSITY_MIN_AREA_KM2 = 0.01  # candidate parts smaller than this are ignored by the ward minimum density
DENSITY_THRESHOLDS: tuple = (None,)  # set by ``set_density_thresholds`` before the declaration is written
FIXED_LAYERS = {"buffer": 50, "min_len": 30.0, "tau_l": 0.9, "delta_max": 10, "n_min": 3, "rho_min": 0.6,
                "d_max": 50.0, "tau_x": XWALK_TAU, "density": None}
FIXED_POINTS = {
    SYS_CONS: {k: FIXED_LAYERS[k] for k in ("buffer", "min_len", "tau_l")},
    SYS_CONS_POINT: {k: FIXED_LAYERS[k] for k in ("buffer", "min_len", "tau_l", "delta_max")},
    SYS_CONS_POINT_HN: {k: FIXED_LAYERS[k] for k in ("buffer", "min_len", "tau_l", "delta_max", "n_min", "rho_min",
                                                     "d_max")},
    SYS_VOTE: {**FIXED_LAYERS, "m": 2},
}
LAYERS = ("INDEX", "GEOM", "POINT", "HN", "XWALK")
SCORE_FEATURES = ("index_purity", "log1p_index_support", "n_touched", "geometry_measurable", "len_share_answer",
                  "n_agree", "n_conflict", "has_point_delta", "log1p_point_delta", "hn_vote", "hn_extrapolated",
                  "building_share_answer")

INTERPOLATED = "INTERPOLATED"
EXTRAPOLATED = "EXTRAPOLATED"
OK = "OK"


def set_density_thresholds(values: Iterable) -> None:
    """Module state, set once at the start of a run (before the declaration is written)."""
    global DENSITY_THRESHOLDS
    DENSITY_THRESHOLDS = tuple(values)


# ---------------------------------------------------------------------------
# Snapshot neighbours (leak filters as in the A2 index, without the ward-tag requirement)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SnapshotPoint:
    element_id: str
    street: str
    house: int | None
    has_ward_tag: bool
    lon: float
    lat: float


def filter_snapshot_points(rows: Sequence[dict], coords: dict[str, tuple[float, float]], wanted_streets: set[str],
                           exclude_ids: set[str], exclude_texts: set[str],
                           exclude_pairs: set[tuple[str, str]] | None) -> tuple[list[SnapshotPoint], dict]:
    """Snapshot elements on the wanted streets that survive the leak filters, with their old-view point.

    Filters, in the order of ``t2_reverse.build_reverse_street_index`` (each counted): element id, normalised
    ``ChuoiDiaChi`` equal to a Data 07 address, (house number, street_key) equal to a Data 07 pair.  The ward
    tag is not required (and not used as a label).  Elements without a point are dropped last.
    """
    counters = Counter()
    out = []
    for row in rows:
        counters["rows_in"] += 1
        street = street_key(row.get("TenDuong", ""))
        if not street or street not in wanted_streets:
            counters["other_street"] += 1
            continue
        counters["on_query_streets"] += 1
        eid = R.element_id(row)
        if eid in exclude_ids:
            counters["dropped_id_overlap"] += 1
            continue
        if normalize_for_overlap(row.get("ChuoiDiaChi", "")) in exclude_texts:
            counters["dropped_text_overlap"] += 1
            continue
        if exclude_pairs is not None and (normalize_for_overlap(row.get("SoNha", "")), street) in exclude_pairs:
            counters["dropped_pair_overlap"] += 1
            continue
        counters["kept"] += 1
        house = R.house_int(row.get("SoNha"))
        has_ward = bool((row.get("PhuongXa") or "").strip())
        counters["kept_with_ward_tag" if has_ward else "kept_without_ward_tag"] += 1
        counters["kept_with_house_number"] += house is not None
        point = coords.get(eid)
        if point is None:
            counters["dropped_no_point"] += 1
            continue
        out.append(SnapshotPoint(eid, street, house, has_ward, point[0], point[1]))
    return out, dict(counters)


# ---------------------------------------------------------------------------
# Ward frame (metric, equirectangular as A8 ``_metric``)
# ---------------------------------------------------------------------------

@dataclass
class WardContext:
    lon0: float
    lat0: float
    new_poly: object
    new_m: object
    cand_m: dict  # candidate key -> metric polygon or None

    @classmethod
    def build(cls, new_poly, cand_polys: dict) -> "WardContext":
        lon0, lat0 = G.ward_frame(new_poly)
        return cls(lon0, lat0, new_poly, G._metric(new_poly, lon0, lat0),
                   {k: (G._metric(g, lon0, lat0) if g is not None else None) for k, g in cand_polys.items()})

    def _scales(self) -> tuple[float, float]:
        sy = math.radians(1.0) * B.EARTH_RADIUS_M
        return sy * math.cos(math.radians(self.lat0)), sy

    def to_xy(self, lon, lat) -> tuple[np.ndarray, np.ndarray]:
        sx, sy = self._scales()
        return (np.asarray(lon, dtype=float) - self.lon0) * sx, (np.asarray(lat, dtype=float) - self.lat0) * sy

    def to_lonlat(self, x: float, y: float) -> tuple[float, float]:
        sx, sy = self._scales()
        return self.lon0 + x / sx, self.lat0 + y / sy

    def containing(self, x: float, y: float) -> list[tuple]:
        import shapely

        return [k for k, g in self.cand_m.items() if g is not None and bool(shapely.contains_xy(g, x, y))]


@dataclass(frozen=True)
class LocatedPoint:
    point: SnapshotPoint
    x: float
    y: float
    located: tuple | None  # the only candidate polygon containing the point, else None
    n_containing: int


def locate_points(points: Sequence[SnapshotPoint], ctx: WardContext,
                  ward_buffer_m: float = POINT_WARD_BUFFER_M) -> list[LocatedPoint]:
    """Neighbours inside the buffered new ward, each located in the candidate old polygons (no buffer)."""
    import shapely

    if not points:
        return []
    x, y = ctx.to_xy([p.lon for p in points], [p.lat for p in points])
    inside = shapely.contains_xy(ctx.new_m.buffer(ward_buffer_m), x, y)
    hits = np.zeros((len(points), len(ctx.cand_m)), dtype=bool)
    keys = list(ctx.cand_m)
    for j, key in enumerate(keys):
        g = ctx.cand_m[key]
        if g is not None:
            hits[:, j] = shapely.contains_xy(g, x, y)
    out = []
    for i, p in enumerate(points):
        if not inside[i]:
            continue
        n = int(hits[i].sum())
        out.append(LocatedPoint(p, float(x[i]), float(y[i]), keys[int(np.flatnonzero(hits[i])[0])] if n == 1 else None, n))
    return out


# ---------------------------------------------------------------------------
# POINT layer
# ---------------------------------------------------------------------------

@dataclass
class PointEvidence:
    status: str  # OK or the reason no nearest neighbour exists
    n_in_ward: int = 0
    n_located: int = 0
    n_multi: int = 0  # in two or more candidate polygons (dropped)
    n_none: int = 0  # in no candidate polygon (dropped)
    n_without_ward_tag: int = 0  # located points without a ward tag (A2 never sees them)
    n_same_parity: int = 0  # located, with a house number of the query's parity
    shares: dict = field(default_factory=dict)  # candidate key -> share of located points
    nearest_key: tuple | None = None
    delta: int | None = None
    nearest_xy: tuple | None = None  # metric frame of the ward, in memory only


def point_evidence(located: Sequence[LocatedPoint], query: int | None, status_if_empty: str = "") -> PointEvidence:
    if status_if_empty:
        return PointEvidence(status_if_empty)
    kept = [lp for lp in located if lp.located is not None]
    pe = PointEvidence(OK, len(located), len(kept), sum(lp.n_containing >= 2 for lp in located),
                       sum(lp.n_containing == 0 for lp in located), sum(not lp.point.has_ward_tag for lp in kept))
    if kept:
        counts = Counter(lp.located for lp in kept)
        pe.shares = {k: v / len(kept) for k, v in counts.items()}
    if query is None:
        pe.status = "NO_QUERY_HOUSE"
        return pe
    if not kept:
        pe.status = "NO_LOCATED_POINT"
        return pe
    same = [lp for lp in kept if lp.point.house is not None and lp.point.house % 2 == query % 2]
    pe.n_same_parity = len(same)
    if not same:
        pe.status = "NO_SAME_PARITY_POINT"
        return pe
    best = min(abs(lp.point.house - query) for lp in same)
    winners = [lp for lp in same if abs(lp.point.house - query) == best]
    pe.delta = best
    if len({lp.located for lp in winners}) > 1:
        pe.status = "POINT_TIE"
        return pe
    pe.nearest_key = winners[0].located
    pe.nearest_xy = (winners[0].x, winners[0].y)
    return pe


def _cand(cands: Sequence[Candidate], key) -> Candidate | None:
    return next((c for c in cands if c.key == key), None)


def point_answer(pe: PointEvidence, cands: Sequence[Candidate], delta_max: int) -> Candidate | None:
    if pe.status != OK or pe.nearest_key is None or pe.delta is None or pe.delta > delta_max:
        return None
    return _cand(cands, pe.nearest_key)


# ---------------------------------------------------------------------------
# HN layer (house-number position along the street axis)
# ---------------------------------------------------------------------------

def spearman(x: Sequence[float], y: Sequence[float]) -> float | None:
    """Spearman rank correlation with average ranks for ties; None when undefined."""
    def ranks(values):
        v = np.asarray(values, dtype=float)
        order = np.argsort(v, kind="stable")
        r = np.empty(len(v))
        r[order] = np.arange(1, len(v) + 1)
        for value in np.unique(v):
            same = v == value
            r[same] = r[same].mean()
        return r

    if len(x) < 2:
        return None
    rx, ry = ranks(x), ranks(y)
    if rx.std() == 0 or ry.std() == 0:
        return None
    return float(np.corrcoef(rx, ry)[0, 1])


def estimate_position(numbers: Sequence[int], positions: Sequence[float], query: int) -> tuple[float, str, float]:
    """(position, INTERPOLATED/EXTRAPOLATED, metres beyond the end element) of a house number on the axis.

    Inside the observed number range: linear interpolation between the closest numbers below and above
    (equal numbers are averaged; an exact number takes its mean position).  Outside: from the end element
    on the query's side with the least-squares slope (metres per house number) of all elements.
    """
    n = np.asarray(numbers, dtype=float)
    s = np.asarray(positions, dtype=float)
    exact = n == query
    if exact.any():
        return float(s[exact].mean()), INTERPOLATED, 0.0
    below, above = n < query, n > query
    if below.any() and above.any():
        lo, hi = n[below].max(), n[above].min()
        s_lo, s_hi = s[n == lo].mean(), s[n == hi].mean()
        return float(s_lo + (query - lo) / (hi - lo) * (s_hi - s_lo)), INTERPOLATED, 0.0
    end = n.max() if below.any() else n.min()
    s_end = s[n == end].mean()
    slope = float(np.polyfit(n, s, 1)[0]) if len(np.unique(n)) >= 2 else 0.0
    step = slope * (query - end)
    return float(s_end + step), EXTRAPOLATED, abs(step)


def merge_street_line(lines: Sequence, ctx: WardContext, clip_buffer_m: float = HN_CLIP_BUFFER_M):
    """(status, metric LineString or None): the street's highway ways in the buffered ward merged into one line."""
    import shapely

    if not lines:
        return "NO_STREET_GEOMETRY", None
    near = [ln for ln in lines if ln.intersects(ctx.new_poly.buffer(0.0005 + clip_buffer_m / 111_320))]
    if not near:
        return "STREET_NOT_IN_WARD", None
    clipped = G._metric(shapely.union_all(near), ctx.lon0, ctx.lat0).intersection(ctx.new_m.buffer(clip_buffer_m))
    parts = [g for g in shapely.get_parts(clipped) if g.geom_type in ("LineString", "LinearRing") and g.length > 0]
    if not parts:
        return "STREET_NOT_IN_WARD", None
    merged = shapely.line_merge(shapely.MultiLineString(parts))
    if merged.geom_type != "LineString":
        return "NON_LINEAR_STREET", None
    return OK, merged


def _tangent(line, s: float) -> tuple[float, float]:
    a = line.interpolate(max(0.0, s - 1.0))
    b = line.interpolate(min(line.length, s + 1.0))
    dx, dy = b.x - a.x, b.y - a.y
    norm = math.hypot(dx, dy) or 1.0
    return dx / norm, dy / norm


def signed_offset(line, x: float, y: float) -> tuple[float, float]:
    """(position along the line, signed perpendicular offset: positive on the left of the line direction)."""
    import shapely

    pt = shapely.Point(x, y)
    s = line.project(pt)
    base = line.interpolate(s)
    tx, ty = _tangent(line, s)
    dist = pt.distance(base)
    side = tx * (y - base.y) - ty * (x - base.x)
    return float(s), float(math.copysign(dist, side) if side != 0 else 0.0)


@dataclass
class HNEvidence:
    status: str  # OK or the reason no position exists
    n_points: int = 0  # same-parity elements projected on the axis
    n_far_from_axis: int = 0
    rho: float | None = None
    mode: str = ""
    extrap_m: float = 0.0
    position_m: float | None = None
    line_m: float | None = None
    side_offset_m: float = 0.0
    located: tuple | None = None
    locate_status: str = ""  # HN_ONE_CANDIDATE / HN_NO_CANDIDATE / HN_MULTI_CANDIDATE / HN_NEAR_OTHER_CANDIDATE
    placed_xy: tuple | None = None  # metric frame of the ward, in memory only


def hn_evidence(ctx: WardContext, line_status: str, line, located: Sequence[LocatedPoint], query: int | None,
                status_if_empty: str = "") -> HNEvidence:
    import shapely

    if status_if_empty:
        return HNEvidence(status_if_empty)
    if query is None:
        return HNEvidence("NO_QUERY_HOUSE")
    if line_status != OK:
        return HNEvidence(line_status)
    numbers, positions, offsets, far = [], [], [], 0
    for lp in located:
        house = lp.point.house
        if house is None or house % 2 != query % 2:
            continue
        s, off = signed_offset(line, lp.x, lp.y)
        if abs(off) > HN_MAX_OFFSET_M:
            far += 1
            continue
        numbers.append(house)
        positions.append(s)
        offsets.append(off)
    he = HNEvidence(OK, len(numbers), far, line_m=float(line.length))
    if len(numbers) < 2:
        he.status = "TOO_FEW_POINTS"
        return he
    he.rho = spearman(numbers, positions)
    pos, mode, extrap = estimate_position(numbers, positions, query)
    he.position_m, he.mode, he.extrap_m = pos, mode, extrap
    if pos < 0.0 or pos > line.length:
        he.status = "OFF_LINE"
        return he
    he.side_offset_m = float(np.clip(np.median(offsets), -HN_SIDE_MAX_M, HN_SIDE_MAX_M))
    base = line.interpolate(pos)
    tx, ty = _tangent(line, pos)
    px, py = base.x - ty * he.side_offset_m, base.y + tx * he.side_offset_m  # left normal is (-ty, tx)
    he.placed_xy = (px, py)
    inside = ctx.containing(px, py)
    if not inside:
        he.locate_status = "HN_NO_CANDIDATE"
    elif len(inside) > 1:
        he.locate_status = "HN_MULTI_CANDIDATE"
    else:
        pt = shapely.Point(px, py)
        near_other = any(g is not None and k != inside[0] and g.distance(pt) < HN_LOCATE_TOL_M
                         for k, g in ctx.cand_m.items())
        he.locate_status = "HN_NEAR_OTHER_CANDIDATE" if near_other else "HN_ONE_CANDIDATE"
        if not near_other:
            he.located = inside[0]
    return he


def hn_gate(he: HNEvidence, n_min: int, rho_min: float, d_max: float) -> str:
    """'' when the HN position may vote at these thresholds, else the first failing check."""
    if he.status != OK:
        return he.status
    if he.n_points < n_min:
        return "HN_FEW_POINTS"
    if he.rho is None or abs(he.rho) < rho_min - 1e-12:
        return "HN_LOW_RHO"
    if he.mode == EXTRAPOLATED and he.extrap_m > d_max:
        return "HN_EXTRAPOLATION_TOO_FAR"
    if he.located is None:
        return he.locate_status or "HN_NOT_LOCATED"
    return ""


def hn_answer(he: HNEvidence, cands: Sequence[Candidate], n_min: int, rho_min: float, d_max: float) -> Candidate | None:
    return _cand(cands, he.located) if not hn_gate(he, n_min, rho_min, d_max) else None


# ---------------------------------------------------------------------------
# LEN-SHARE and DENSITY
# ---------------------------------------------------------------------------

def geometry_measurable(ge: G.GeoEvidence, buffer: int) -> bool:
    return ge.usable and ge.n_lines_any > 0 and ge.totals.get(buffer, 0.0) > 0.0


def len_share(ge: G.GeoEvidence, buffer: int) -> dict | None:
    """candidate key -> street metres in (candidate buffered by b) / street metres in the new ward; None if unmeasured."""
    if not geometry_measurable(ge, buffer):
        return None
    total = ge.totals[buffer]
    return {k: v / total for k, v in ge.lengths.get(buffer, {}).items()}


def touched_keys(ge: G.GeoEvidence, cands: Sequence[Candidate], buffer: int, min_len: float) -> set | None:
    if not geometry_measurable(ge, buffer):
        return None
    return {c.key for c in G.touched(ge, cands, buffer, min_len)}


def ward_density(new_poly, cand_polys: dict, counts: dict, min_area_km2: float = DENSITY_MIN_AREA_KM2) -> dict:
    """Per candidate: area of candidate ∩ new ward, buildings there and buildings/km2; plus the ward minimum."""
    parts = {}
    for key, geom in cand_polys.items():
        if geom is None:
            parts[key] = {"area_km2": None, "buildings": None, "density": None}
            continue
        inter = geom.intersection(new_poly)
        area = B.area_km2(inter) if not inter.is_empty else 0.0
        n = int(counts.get(key, 0))
        parts[key] = {"area_km2": area, "buildings": n, "density": (n / area) if area >= min_area_km2 else None}
    dens = [p["density"] for p in parts.values() if p["density"] is not None]
    return {"parts": parts, "min_density": min(dens) if dens else None,
            "median_density": float(np.median(dens)) if dens else None}


# ---------------------------------------------------------------------------
# Row layers and rules (each rule returns (answer or None, reason))
# ---------------------------------------------------------------------------

@dataclass
class RowLayers:
    ev: V.RowEvidence
    ge: G.GeoEvidence
    pe: PointEvidence
    he: HNEvidence
    density_min: float | None = None


def _head(ev: V.RowEvidence):
    d = ev.decision
    if d.reason:
        return None, d.reason, True
    if d.evidence == R.EVIDENCE_UNIQUE:
        return d.answer, "OK_UNIQUE", True
    return None, "", False


def is_terminal(ev: V.RowEvidence) -> bool:
    return _head(ev)[2]


def rule_consensus(L: RowLayers, p: dict):
    """INDEX+GEOM, but the index answer stays only when LEN-SHARE of that candidate >= tau_l (or no street geometry)."""
    ans, reason, done = _head(L.ev)
    if done:
        return ans, reason
    b, ml = p["buffer"], p["min_len"]
    index_ans, _ = V.rule_abstain(L.ev)
    geom_ans, geom_reason = G.rule_geom(L.ev, L.ge, b, ml)
    if index_ans is not None:
        if geom_ans is not None and geom_ans.key != index_ans.key:
            return None, "INDEX_GEOM_CONFLICT"
        shares = len_share(L.ge, b)
        if shares is None:  # unusable ward or street geometry absent: nothing measures the street against the index
            return index_ans, "STREET_EVIDENCE_LEN_SHARE_NA"
        if shares.get(index_ans.key, 0.0) >= p["tau_l"] - 1e-12:
            return index_ans, "STREET_EVIDENCE"
        return None, "INDEX_MULTI_TOUCH"
    return (geom_ans, geom_reason) if geom_ans is not None else (None, geom_reason)


def _geom_compatible(L: RowLayers, p: dict, ans: Candidate) -> bool:
    """A layer answer contradicts GEOM when the street is measured, touches some candidate, and not this one."""
    keys = touched_keys(L.ge, L.ev.decision.candidates, p["buffer"], p["min_len"])
    return not keys or ans.key in keys


def rule_consensus_point(L: RowLayers, p: dict):
    ans, reason = rule_consensus(L, p)
    if ans is not None or is_terminal(L.ev):
        return ans, reason
    pt = point_answer(L.pe, L.ev.decision.candidates, p["delta_max"])
    if pt is None:
        return None, reason
    if not _geom_compatible(L, p, pt):
        return None, "POINT_GEOM_CONFLICT"
    return pt, "POINT_NEAREST"


def rule_consensus_point_hn(L: RowLayers, p: dict):
    ans, reason = rule_consensus_point(L, p)
    if is_terminal(L.ev):
        return ans, reason
    hn = hn_answer(L.he, L.ev.decision.candidates, p["n_min"], p["rho_min"], p["d_max"])
    if ans is not None:
        if hn is not None and hn.key != ans.key:
            return None, "HN_CONFLICT"
        return ans, reason
    if hn is None:
        return None, reason
    if not _geom_compatible(L, p, hn):
        return None, "HN_GEOM_CONFLICT"
    return hn, "HN_POSITION"


def layer_votes(L: RowLayers, p: dict) -> dict[str, Candidate | None]:
    """One vote per layer at the given parameters (None = no vote).  Terminal rows have no layer votes."""
    if is_terminal(L.ev):
        return {name: None for name in LAYERS}
    cands = L.ev.decision.candidates
    votes = {"INDEX": V.rule_abstain(L.ev)[0],
             "GEOM": G.rule_geom(L.ev, L.ge, p["buffer"], p["min_len"])[0],
             "POINT": point_answer(L.pe, cands, p["delta_max"]),
             "HN": hn_answer(L.he, cands, p["n_min"], p["rho_min"], p["d_max"]),
             "XWALK": None}
    thr = p.get("density")
    if thr is not None and L.density_min is not None and L.density_min >= thr:
        votes["XWALK"] = G.rule_xwalk(L.ev, L.ge, p["tau_x"])[0]
    return votes


def rule_vote(L: RowLayers, p: dict):
    ans, reason, done = _head(L.ev)
    if done:
        return ans, reason
    votes = [v for v in layer_votes(L, p).values() if v is not None]
    if not votes:
        return None, "VOTE_NO_LAYER"
    if len({v.key for v in votes}) > 1:
        return None, "VOTE_CONFLICT"
    if len(votes) >= p["m"]:
        return votes[0], f"VOTE_{len(votes)}"
    return None, "VOTE_TOO_FEW"


def param_grid(family: str) -> list[dict]:
    """Declared grids in tie-break order (earlier wins on an equal objective)."""
    cons = [{"buffer": b, "min_len": m, "tau_l": t} for b, m in GEOM_GRID for t in TAU_L]
    if family == SYS_CONS:
        return cons
    point = [{**g, "delta_max": d} for g in cons for d in DELTA_MAX]
    if family == SYS_CONS_POINT:
        return point
    if family == SYS_CONS_POINT_HN:
        return [{**g, "n_min": n, "rho_min": r, "d_max": dm} for g in point for n in HN_N_MIN for r in HN_RHO_MIN
                for dm in HN_D_MAX_M]
    if family == SYS_VOTE:
        return [{**FIXED_LAYERS, "buffer": b, "m": m, "density": d} for m in VOTE_M for b in VOTE_BUFFERS
                for d in DENSITY_THRESHOLDS]
    raise ValueError(f"unknown family {family!r}")


def apply_family(L: RowLayers, family: str, params: dict):
    if family == SYS_CONS:
        return rule_consensus(L, params)
    if family == SYS_CONS_POINT:
        return rule_consensus_point(L, params)
    if family == SYS_CONS_POINT_HN:
        return rule_consensus_point_hn(L, params)
    if family == SYS_VOTE:
        return rule_vote(L, params)
    raise ValueError(f"unknown family {family!r}")


# ---------------------------------------------------------------------------
# SCORE (selective classification over a layered candidate)
# ---------------------------------------------------------------------------

def score_candidate(L: RowLayers) -> tuple[Candidate | None, str]:
    """First layer vote in the order INDEX -> GEOM -> POINT -> HN (fixed parameters), else the XWALK top."""
    if is_terminal(L.ev):
        ans, reason, _ = _head(L.ev)
        return ans, reason
    votes = layer_votes(L, FIXED_LAYERS)
    for name in LAYERS[:4]:
        if votes[name] is not None:
            return votes[name], name
    top, _ = G.xwalk_top(L.ev, L.ge)
    return (top, "XWALK") if top is not None else (None, "NO_LAYER")


def score_features(L: RowLayers, answer: Candidate | None) -> np.ndarray:
    d = L.ev.decision
    votes = layer_votes(L, FIXED_LAYERS)
    key = answer.key if answer is not None else None
    b, ml = FIXED_LAYERS["buffer"], FIXED_LAYERS["min_len"]
    touched = touched_keys(L.ge, d.candidates, b, ml)
    shares = len_share(L.ge, b)
    hn_vote = votes["HN"] is not None
    share_b = (L.ge.counts.get(key, 0) / L.ge.total_count) if (L.ge.usable and L.ge.total_count > 0 and key) else 0.0
    return np.array([
        d.purity if d.evidence in (R.EVIDENCE_STREET, R.EVIDENCE_PLURALITY) else 0.0,
        math.log1p(d.support),
        float(len(touched)) if touched is not None else 0.0,
        1.0 if touched is not None else 0.0,
        shares.get(key, 0.0) if (shares is not None and key) else 0.0,
        float(sum(v is not None and v.key == key for v in votes.values())),
        float(sum(v is not None and v.key != key for v in votes.values())),
        1.0 if L.pe.delta is not None else 0.0,
        math.log1p(L.pe.delta) if L.pe.delta is not None else 0.0,
        1.0 if hn_vote else 0.0,
        1.0 if hn_vote and L.he.mode == EXTRAPOLATED else 0.0,
        share_b,
    ], dtype=float)


# ---------------------------------------------------------------------------
# Flags and verdicts
# ---------------------------------------------------------------------------

DECIDED_BY = {"OK_UNIQUE": "UNIQUE", "STREET_EVIDENCE": "INDEX", "STREET_EVIDENCE_LEN_SHARE_NA": "INDEX",
              "GEOM_ONE_CANDIDATE": "GEOM", "POINT_NEAREST": "POINT", "HN_POSITION": "HN"}


def decided_by(reason: str) -> str:
    if reason.startswith("VOTE_"):
        return "VOTE"
    if reason.startswith("SCORE:"):
        return reason.split(":", 1)[1]
    return DECIDED_BY.get(reason, "")


def answer_flags(L: RowLayers, answer: Candidate | None, reason: str, params: dict) -> dict:
    """Which layer decided, which agree / disagree (at the system's parameters), best-fit % of the answer."""
    p = {**FIXED_LAYERS, **params}
    votes = layer_votes(L, p)
    key = answer.key if answer is not None else None
    shares = len_share(L.ge, p["buffer"])
    flags = {
        "evidence": L.ev.decision.evidence, "geometry_usable": L.ge.usable, "point_status": L.pe.status,
        "point_delta": L.pe.delta, "point_located": L.pe.n_located, "point_located_without_ward_tag": L.pe.n_without_ward_tag,
        "hn_status": L.he.status, "hn_gate": hn_gate(L.he, p["n_min"], p["rho_min"], p["d_max"]) or "PASS",
        "hn_mode": L.he.mode or None, "hn_extrapolation_m": round(L.he.extrap_m, 1) if L.he.mode else None,
        "hn_points": L.he.n_points, "density_min_per_km2": round(L.density_min, 1) if L.density_min is not None else None,
        "decided_by": decided_by(reason) if answer is not None else None,
        "agree": sorted(n for n, v in votes.items() if v is not None and key is not None and v.key == key),
        "conflict": sorted(n for n, v in votes.items() if v is not None and key is not None and v.key != key),
        "len_share_answer": round(shares.get(key, 0.0), 4) if (shares is not None and key) else None,
        "building_share_answer": (round(L.ge.counts.get(key, 0) / L.ge.total_count, 4)
                                  if (key and L.ge.usable and L.ge.total_count > 0) else None),
    }
    return flags


def to_resolution(system: str, L: RowLayers, answer: Candidate | None, reason: str, params: dict) -> Resolution:
    flags = answer_flags(L, answer, reason, params)
    cands = list(L.ev.decision.candidates)
    if answer is None:
        return Resolution(system, "ABSTAIN", reason, cands, None, True, flags)
    return Resolution(system, "ANSWER", reason, cands, answer, False, flags)


def improvement_verdict(answered: int, silent: int, ref_answered: int, ref_silent: int, min_answered: int,
                        d_silent_ci_high: float | None, d_cov_ci_low: float | None) -> str:
    """Declared A12 criterion against INDEX+GEOM (same filter, same folds).

    IMPROVED_RISK: answered >= min_answered (ABSTAIN's answered rows) and fewer silent errors than the
    reference, with the cluster CI of the paired delta in silent errors below 0.  IMPROVED_COVERAGE: more
    answered rows than the reference with silent errors <= the reference's, CI of the coverage delta above 0.
    A point-estimate improvement whose CI contains 0 is INDISTINGUISHABLE; anything else NOT_IMPROVED.
    """
    cond_risk = answered >= min_answered and silent < ref_silent
    cond_cov = answered > ref_answered and silent <= ref_silent
    ci_risk = d_silent_ci_high is not None and d_silent_ci_high < 0
    ci_cov = d_cov_ci_low is not None and d_cov_ci_low > 0
    got = [name for name, ok in (("IMPROVED_RISK", cond_risk and ci_risk), ("IMPROVED_COVERAGE", cond_cov and ci_cov)) if ok]
    if got:
        return "+".join(got)
    return "INDISTINGUISHABLE" if (cond_risk or cond_cov) else "NOT_IMPROVED"


def a8_verdict(answered: int, silent: int, abs_answered: int, abs_silent: int, d_silent_ci_high: float | None,
               d_cov_ci_low: float | None) -> str:
    """A8's criterion against ABSTAIN (same logic as ``scripts/91`` ``V2Run.verdicts``)."""
    cond_a = answered >= abs_answered and silent < abs_silent
    cond_b = answered > abs_answered and silent <= abs_silent
    ci_a = d_silent_ci_high is not None and d_silent_ci_high < 0
    ci_b = d_cov_ci_low is not None and d_cov_ci_low > 0
    if (cond_a and ci_a) or (cond_b and ci_b):
        return "IMPROVED"
    return "INDISTINGUISHABLE" if (cond_a or cond_b) else "NOT_IMPROVED"
