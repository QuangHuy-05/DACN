"""A16: house-number parity -> side of the street, for streets that run ALONG an old-ward boundary (report 51).

When a street inside a new ward is itself the boundary between two old wards, the old ward of an address is the
one on its side of the street.  Vietnamese numbering puts odd numbers on one side and even numbers on the other
(QĐ 05/2006/QĐ-BXD, replaced by TT 08/2024/TT-BXD: odd on the left, even on the right, in the numbering
direction).  This layer:

1. ``boundary_run``: samples the street axis every ``step`` m and probes ``probe`` m to each side; a sample is a
   boundary sample when the left and the right probe fall in two different candidate polygons.  The street is
   "along the boundary" when the boundary samples are >= ``gamma_min`` of all samples AND one (left, right) pair
   holds >= ``pair_min`` of them.
2. ``parity_mapping``: learns odd -> side from numbered points on the same street (any ward, within a buffer), as
   (side of odd majority, consistency); falls back to the regulation (odd = left of the increasing direction) when
   the street has a numbering direction (Spearman of number vs position) but too few points on both parities.
3. ``decide``: the candidate on the query's side, or a reason to abstain.

All thresholds are fixed here (declared in the A16 manifest); nothing is tuned on labelled data.  Pure geometry on
metric coordinates of ``t2_geo_combo.WardContext``; no gold is read.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math

from src.evaluation import t2_geo_combo as C

RULE_VERSION = "t2-parity-side-v1"

STEP_M = 10.0
PROBE_M = 20.0
GAMMA_MIN = 0.8
PAIR_MIN = 0.8
POINT_BUFFER_M = 300.0  # numbered points of the same street within the new ward buffered by this
POINT_MAX_OFFSET_M = 40.0
MAP_MIN_POINTS = 4  # learned mapping needs >= this many numbered points with >= 1 of each parity
MAP_MIN_CONSISTENCY = 0.9
DIR_MIN_POINTS = 3
DIR_MIN_RHO = 0.6

LEFT, RIGHT = 1, -1


@dataclass(frozen=True)
class BoundaryRun:
    status: str  # ALONG / NOT_ALONG / NO_SAMPLES
    gamma: float = 0.0
    pair: tuple | None = None  # (left candidate key, right candidate key)
    pair_share: float = 0.0
    samples: int = 0


def boundary_run(line, ctx: C.WardContext, step: float = STEP_M, probe: float = PROBE_M,
                 gamma_min: float = GAMMA_MIN, pair_min: float = PAIR_MIN) -> BoundaryRun:
    import shapely

    if line is None or line.length <= 0:
        return BoundaryRun("NO_SAMPLES")
    pairs, n = Counter(), 0
    s = step / 2
    while s < line.length:
        base = line.interpolate(s)
        if bool(shapely.contains_xy(ctx.new_m, base.x, base.y)):
            tx, ty = C._tangent(line, s)
            lx, ly = base.x - ty * probe, base.y + tx * probe  # left normal of the line direction
            rx, ry = base.x + ty * probe, base.y - tx * probe
            left, right = ctx.containing(lx, ly), ctx.containing(rx, ry)
            n += 1
            if len(left) == 1 and len(right) == 1 and left[0] != right[0]:
                pairs[(left[0], right[0])] += 1
        s += step
    if n == 0:
        return BoundaryRun("NO_SAMPLES")
    boundary = sum(pairs.values())
    gamma = boundary / n
    pair, cnt = pairs.most_common(1)[0] if pairs else (None, 0)
    share = cnt / boundary if boundary else 0.0
    ok = gamma >= gamma_min and share >= pair_min
    return BoundaryRun("ALONG" if ok else "NOT_ALONG", round(gamma, 4), pair, round(share, 4), n)


@dataclass(frozen=True)
class ParityMap:
    status: str  # LEARNED / REGULATION / NO_MAPPING / INCONSISTENT
    odd_side: int = 0  # LEFT or RIGHT relative to the line direction
    n_points: int = 0
    consistency: float = 0.0
    rho: float | None = None


def parity_mapping(points_xy_house, line, max_offset: float = POINT_MAX_OFFSET_M) -> ParityMap:
    """points_xy_house: iterable of (x, y, house int) in the ward's metric frame."""
    obs = []  # (position, side, parity)
    for x, y, h in points_xy_house:
        if h is None:
            continue
        s, off = C.signed_offset(line, x, y)
        if abs(off) > max_offset or off == 0 or s <= 0 or s >= line.length:
            continue
        obs.append((s, LEFT if off > 0 else RIGHT, h % 2, h))
    n = len(obs)
    odd = [o for o in obs if o[2] == 1]
    even = [o for o in obs if o[2] == 0]
    if n >= MAP_MIN_POINTS and odd and even:
        odd_left = sum(o[1] == LEFT for o in odd) + sum(o[1] == RIGHT for o in even)
        odd_right = n - odd_left
        side = LEFT if odd_left >= odd_right else RIGHT
        cons = max(odd_left, odd_right) / n
        if cons >= MAP_MIN_CONSISTENCY:
            return ParityMap("LEARNED", side, n, round(cons, 4))
        return ParityMap("INCONSISTENT", 0, n, round(cons, 4))
    if n >= DIR_MIN_POINTS:
        rho = C.spearman([o[0] for o in obs], [o[3] for o in obs])
        if rho is not None and abs(rho) >= DIR_MIN_RHO:
            # regulation: odd on the LEFT of the increasing-number direction; the line runs that way when rho > 0
            return ParityMap("REGULATION", LEFT if rho > 0 else RIGHT, n, 0.0, round(rho, 4))
        return ParityMap("NO_MAPPING", 0, n, 0.0, rho)
    return ParityMap("NO_MAPPING", 0, n)


def regulation_agreement(pm: ParityMap, points_xy_house, line) -> bool | None:
    """Label-free check of the regulation on a LEARNED street: is odd on the left of the increasing direction?"""
    if pm.status != "LEARNED":
        return None
    obs = [(C.signed_offset(line, x, y)[0], h) for x, y, h in points_xy_house if h is not None]
    if len(obs) < DIR_MIN_POINTS:
        return None
    rho = C.spearman([o[0] for o in obs], [o[1] for o in obs])
    if rho is None or abs(rho) < DIR_MIN_RHO:
        return None
    expected = LEFT if rho > 0 else RIGHT
    return pm.odd_side == expected


def decide(br: BoundaryRun, pm: ParityMap, query: int | None) -> tuple[tuple | None, str]:
    """(candidate key, reason): the old ward on the query's side of an along-boundary street."""
    if query is None:
        return None, "P2_NO_HOUSE"
    if br.status != "ALONG":
        return None, f"P2_{br.status}"
    if pm.status not in ("LEARNED", "REGULATION"):
        return None, f"P2_{pm.status}"
    side = pm.odd_side if query % 2 == 1 else -pm.odd_side
    return (br.pair[0] if side == LEFT else br.pair[1]), f"P2_{pm.status}"


def name_in_text(head: str, candidate_names: dict) -> tuple | None:
    """B1: the only candidate whose bare name (type prefix dropped) appears as a whole phrase in the head text.

    candidate_names: key -> bare normalised name.  Returns the key, or None for 0 or >= 2 matches.
    """
    import re

    text = f" {' '.join(head.lower().split())} "
    hits = [k for k, name in candidate_names.items()
            if name and not name.isdigit() and re.search(rf"(?<![\wÀ-ỹ]){re.escape(name)}(?![\wÀ-ỹ])", text)]
    return hits[0] if len(hits) == 1 else None
