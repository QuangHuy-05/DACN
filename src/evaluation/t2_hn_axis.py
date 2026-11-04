"""T2 new -> old: a street axis for dual carriageways and branches, so the HN layer of A12 can run (package A13).

A12 (``t2_geo_combo``) projects neighbouring house numbers on the street only when the street's highway ways inside
the new ward merge into ONE line (``shapely.line_merge``); 161 of 600 Data 07 rows stopped there with
NON_LINEAR_STREET, among them 13 of the 24 silent errors of INDEX+GEOM.  A13 keeps every A12 rule and replaces only
that merge step, with one rule declared before scoring:

* pieces left by ``line_merge`` become edges of a graph whose nodes are piece end points clustered within
  ``AXIS_SNAP_M`` (small gaps at junctions, slightly offset end points of a dual carriageway);
* in every connected component, the axis is the shortest path (by length) between the two nodes farthest apart in
  straight line, so a dual carriageway gives one carriageway, not a loop folded back on itself, and a short side
  branch is left out;
* the longest such axis over the components is kept when at least ``AXIS_MIN_COVER`` of the street length in the
  ward lies within ``AXIS_COVER_BUFFER_M`` of it (the other carriageway and short branches are close to it; a
  second long branch or a disconnected far piece is not).  Otherwise the street stays NON_LINEAR_STREET.

Two rules on top of INDEX+GEOM (A8 v3) use the HN position directly, since 21 of the 24 errors are index answers
no other layer contradicts:

* HN-VETO: INDEX+GEOM, abstaining when the HN position lies in a different candidate (never adds an answer);
* HN-OVERRIDE: INDEX+GEOM, but an HN position replaces a disagreeing answer, or answers an abstained row, when it is
  compatible with the street geometry.

Nothing here reads gold.  Coordinates stay in memory.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace
import heapq
import math
from typing import Sequence

from src.evaluation import t2_geo_combo as C
from src.evaluation import t2_geo_reverse as G
from src.evaluation.t2_lookup import Candidate

RULE_VERSION = "t2-hn-axis-v1"

SYS_IG_HN_VETO = "T2-AXIS-INDEX+GEOM+HN-VETO"
SYS_IG_HN_OVERRIDE = "T2-AXIS-INDEX+GEOM+HN-OVERRIDE"
FAMILIES = (SYS_IG_HN_VETO, SYS_IG_HN_OVERRIDE)
AXIS_SUFFIX = "-AXIS"  # A12 families recomputed on the axis layers keep their name plus this suffix

# Declared before scoring (manifest).  One fixed geometry rule, no grid.
AXIS_SNAP_M = 15.0  # end points closer than this are one node
AXIS_COVER_BUFFER_M = 40.0  # street length within this distance of the axis counts as covered
AXIS_MIN_COVER = 0.9  # share of the street length in the ward that the axis must cover
AXIS_MAX_NODES = 500  # guard; larger graphs are AXIS_TOO_LARGE (not expected on one street in one ward)

SINGLE = "SINGLE_LINE"  # line_merge already gave one line (A12 behaviour, unchanged)
AXIS = "AXIS"  # several pieces, axis accepted
AXIS_LOW_COVER = "AXIS_LOW_COVER"
AXIS_NO_PATH = "AXIS_NO_PATH"
AXIS_TOO_LARGE = "AXIS_TOO_LARGE"


@dataclass(frozen=True)
class AxisInfo:
    kind: str  # SINGLE_LINE / AXIS / AXIS_LOW_COVER / AXIS_NO_PATH / AXIS_TOO_LARGE / an A12 status
    n_pieces: int = 0
    n_nodes: int = 0
    n_components: int = 0
    total_m: float = 0.0
    axis_m: float = 0.0
    cover: float | None = None


# ---------------------------------------------------------------------------
# Axis of a street from several pieces (metric coordinates)
# ---------------------------------------------------------------------------

def _cluster_endpoints(points: Sequence[tuple[float, float]], snap_m: float) -> tuple[list[int], list[tuple[float, float]]]:
    """Single-linkage clusters of end points within ``snap_m``: (cluster of each point, cluster centroids)."""
    parent = list(range(len(points)))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            if math.hypot(points[i][0] - points[j][0], points[i][1] - points[j][1]) <= snap_m:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[max(ri, rj)] = min(ri, rj)
    roots = sorted({find(i) for i in range(len(points))})
    index = {r: n for n, r in enumerate(roots)}
    label = [index[find(i)] for i in range(len(points))]
    sums: dict[int, list[float]] = defaultdict(lambda: [0.0, 0.0, 0])
    for (x, y), n in zip(points, label):
        s = sums[n]
        s[0] += x
        s[1] += y
        s[2] += 1
    centroids = [(sums[n][0] / sums[n][2], sums[n][1] / sums[n][2]) for n in range(len(roots))]
    return label, centroids


def _shortest_path(adj: dict[int, list[tuple[int, int, float]]], src: int, dst: int) -> list[tuple[int, int, int]] | None:
    """Dijkstra by length: list of (from node, to node, edge index), or None when dst is unreachable."""
    dist = {src: 0.0}
    back: dict[int, tuple[int, int]] = {}
    heap = [(0.0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if u == dst:
            break
        if d > dist.get(u, math.inf):
            continue
        for v, e, w in sorted(adj[u]):  # sorted: deterministic tie-break
            nd = d + w
            if nd < dist.get(v, math.inf) - 1e-9:
                dist[v] = nd
                back[v] = (u, e)
                heapq.heappush(heap, (nd, v))
    if dst not in dist:
        return None
    path, node = [], dst
    while node != src:
        u, e = back[node]
        path.append((u, node, e))
        node = u
    return path[::-1]


def street_axis(pieces: Sequence, snap_m: float = AXIS_SNAP_M, cover_buffer_m: float = AXIS_COVER_BUFFER_M,
                min_cover: float = AXIS_MIN_COVER):
    """(kind, axis LineString or None, AxisInfo) for several metric LineString pieces of one street in one ward."""
    import shapely

    pieces = [p for p in pieces if p.length > 0]
    total = float(sum(p.length for p in pieces))
    if not pieces:
        return AXIS_NO_PATH, None, AxisInfo(AXIS_NO_PATH)
    ends = []
    for p in pieces:
        coords = list(p.coords)
        ends.extend([coords[0][:2], coords[-1][:2]])
    if len(ends) > 2 * AXIS_MAX_NODES:
        return AXIS_TOO_LARGE, None, AxisInfo(AXIS_TOO_LARGE, len(pieces), total_m=total)
    label, nodes = _cluster_endpoints(ends, snap_m)
    adj: dict[int, list[tuple[int, int, float]]] = defaultdict(list)
    for e, p in enumerate(pieces):
        u, v = label[2 * e], label[2 * e + 1]
        if u == v:  # closed piece (roundabout, loop): no direction, kept for the coverage only
            continue
        adj[u].append((v, e, float(p.length)))
        adj[v].append((u, e, float(p.length)))
    # connected components over the nodes that have edges
    comp: dict[int, int] = {}
    for start in sorted(adj):
        if start in comp:
            continue
        stack = [start]
        while stack:
            x = stack.pop()
            if x in comp:
                continue
            comp[x] = start
            stack.extend(v for v, _, _ in adj[x])
    members: dict[int, list[int]] = defaultdict(list)
    for node, root in comp.items():
        members[root].append(node)
    best = None  # (axis length, coords, root)
    for root in sorted(members):
        nodes_c = sorted(members[root])
        far, pair = -1.0, None
        for a in range(len(nodes_c)):
            for b in range(a + 1, len(nodes_c)):
                (xa, ya), (xb, yb) = nodes[nodes_c[a]], nodes[nodes_c[b]]
                d = math.hypot(xa - xb, ya - yb)
                if d > far + 1e-9:
                    far, pair = d, (nodes_c[a], nodes_c[b])
        if pair is None:
            continue
        path = _shortest_path(adj, *pair)
        if not path:
            continue
        coords: list[tuple[float, float]] = []
        for u, v, e in path:
            c = [pt[:2] for pt in pieces[e].coords]
            if label[2 * e] != u:  # piece stored v -> u: reverse it
                c = c[::-1]
            if coords and c and coords[-1] == c[0]:
                c = c[1:]
            coords.extend(c)
        length = float(shapely.LineString(coords).length) if len(coords) >= 2 else 0.0
        if best is None or length > best[0] + 1e-9:
            best = (length, coords, root)
    n_comp = len(members)
    if best is None or len(best[1]) < 2:
        return AXIS_NO_PATH, None, AxisInfo(AXIS_NO_PATH, len(pieces), len(nodes), n_comp, total)
    axis = shapely.LineString(best[1])
    zone = axis.buffer(cover_buffer_m)
    covered = float(sum(p.intersection(zone).length for p in pieces))
    cover = covered / total if total > 0 else 0.0
    info = AxisInfo(AXIS, len(pieces), len(nodes), n_comp, total, float(axis.length), round(cover, 4))
    if cover < min_cover - 1e-12:
        return AXIS_LOW_COVER, None, replace(info, kind=AXIS_LOW_COVER)
    return AXIS, axis, info


def merge_street_axis(lines: Sequence, ctx: C.WardContext, clip_buffer_m: float = C.HN_CLIP_BUFFER_M):
    """(A12 line status, metric line or None, AxisInfo).  Same clipping as A12; the axis only replaces NON_LINEAR."""
    import shapely

    if not lines:
        return "NO_STREET_GEOMETRY", None, AxisInfo("NO_STREET_GEOMETRY")
    near = [ln for ln in lines if ln.intersects(ctx.new_poly.buffer(0.0005 + clip_buffer_m / 111_320))]
    if not near:
        return "STREET_NOT_IN_WARD", None, AxisInfo("STREET_NOT_IN_WARD")
    clipped = G._metric(shapely.union_all(near), ctx.lon0, ctx.lat0).intersection(ctx.new_m.buffer(clip_buffer_m))
    parts = [g for g in shapely.get_parts(clipped) if g.geom_type in ("LineString", "LinearRing") and g.length > 0]
    if not parts:
        return "STREET_NOT_IN_WARD", None, AxisInfo("STREET_NOT_IN_WARD")
    merged = shapely.line_merge(shapely.MultiLineString(parts))
    if merged.geom_type == "LineString":
        return C.OK, merged, AxisInfo(SINGLE, 1, 2, 1, float(merged.length), float(merged.length), 1.0)
    pieces = [g for g in shapely.get_parts(merged) if g.length > 0]
    kind, axis, info = street_axis(pieces)
    if axis is None:
        return "NON_LINEAR_STREET", None, info
    return C.OK, axis, info


def merge_street_line_axis(lines: Sequence, ctx: C.WardContext, clip_buffer_m: float = C.HN_CLIP_BUFFER_M):
    """Drop-in for ``t2_geo_combo.merge_street_line`` (same signature and return shape)."""
    status, line, _ = merge_street_axis(lines, ctx, clip_buffer_m)
    return status, line


# ---------------------------------------------------------------------------
# Rules on top of INDEX+GEOM
# ---------------------------------------------------------------------------

def _hn(L: C.RowLayers, p: dict) -> Candidate | None:
    return C.hn_answer(L.he, L.ev.decision.candidates, p["n_min"], p["rho_min"], p["d_max"])


def rule_ig_hn_veto(L: C.RowLayers, p: dict):
    """INDEX+GEOM; an answer is withdrawn when the HN position lies in another candidate.  Never adds an answer."""
    ans, reason = G.rule_index_geom(L.ev, L.ge, p["buffer"], p["min_len"])
    if ans is None or C.is_terminal(L.ev):
        return ans, reason
    hn = _hn(L, p)
    if hn is not None and hn.key != ans.key:
        return None, "HN_VETO"
    return ans, reason


def rule_ig_hn_override(L: C.RowLayers, p: dict):
    """INDEX+GEOM; an HN position compatible with the street geometry replaces a disagreeing answer or fills an abstention."""
    ans, reason = G.rule_index_geom(L.ev, L.ge, p["buffer"], p["min_len"])
    if C.is_terminal(L.ev):
        return ans, reason
    hn = _hn(L, p)
    if hn is None or (ans is not None and hn.key == ans.key):
        return ans, reason
    if not C._geom_compatible(L, p, hn):
        return (None, "HN_GEOM_CONFLICT") if ans is not None else (None, reason)
    return hn, "HN_OVERRIDE" if ans is not None else "HN_POSITION"


def param_grid(family: str) -> list[dict]:
    """A8 INDEX+GEOM grid (outer) x A12 HN gates (inner), in tie-break order."""
    if family not in FAMILIES:
        raise ValueError(f"unknown family {family!r}")
    return [{**g, "n_min": n, "rho_min": r, "d_max": dm} for g in G.param_grid(G.SYS_INDEX_GEOM)
            for n in C.HN_N_MIN for r in C.HN_RHO_MIN for dm in C.HN_D_MAX_M]


FIXED_POINTS = {fam: {**G.FIXED_POINTS_GADM[G.SYS_INDEX_GEOM], "n_min": C.FIXED_LAYERS["n_min"],
                      "rho_min": C.FIXED_LAYERS["rho_min"], "d_max": C.FIXED_LAYERS["d_max"]} for fam in FAMILIES}


def apply_family(L: C.RowLayers, family: str, params: dict):
    if family == SYS_IG_HN_VETO:
        return rule_ig_hn_veto(L, params)
    if family == SYS_IG_HN_OVERRIDE:
        return rule_ig_hn_override(L, params)
    raise ValueError(f"unknown family {family!r}")


DECIDED_BY = {"HN_OVERRIDE": "HN", "HN_POSITION": "HN", "GEOM_ONE_CANDIDATE": "GEOM", "STREET_EVIDENCE": "INDEX",
              "OK_UNIQUE": "UNIQUE"}


def to_resolution(system: str, L: C.RowLayers, answer: Candidate | None, reason: str, params: dict):
    res = C.to_resolution(system, L, answer, reason, params)
    if answer is not None:
        res.flags["decided_by"] = DECIDED_BY.get(reason, res.flags.get("decided_by"))
    return res

