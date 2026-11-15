"""Pure, pre-declared B3 lane bracket rules; no labels or file access."""
from __future__ import annotations

import heapq
import re

from shapely.geometry import Point
from shapely.ops import substring, unary_union

from src.evaluation.t2_lookup import street_key

MAX_NUMBER_GAP = 100
MAX_MOUTH_DISTANCE_M = 30.0
MIN_SEGMENT_SHARE = 0.90
_NUMBER = re.compile(r"^\s*(\d+)")
_LANE = re.compile(r"^\s*(?:ngõ|ngo|hẻm|hem|kiệt|kiet)\s+(\d+)\s+(.+?)\s*$", re.I)
_LANE_QUERY = re.compile(r"(?<!\w)(?:ngõ|ngo|hẻm|hem|kiệt|kiet)\s+(\d+)(?!\d)", re.I)


def extract_query_number(house: str, head: str = "", kind: str = "") -> int | None:
    match = _NUMBER.match(house or "")
    if not match and not (house or "").strip() and kind == "STREET_LANE":
        match = _LANE_QUERY.search(head or "")
    return int(match.group(1)) if match else None


def parse_lane_way_name(name: str) -> tuple[int, str] | None:
    match = _LANE.match(name or "")
    return (int(match.group(1)), street_key(match.group(2))) if match else None


def mouth_is_near(distance_m: float) -> bool:
    return 0 <= distance_m <= MAX_MOUTH_DISTANCE_M


def bracket_anchors(query: int, anchors: list[dict]) -> tuple[dict | None, dict | None]:
    # Preserve B1 source order on tied numbers; do not search for a more favourable pair.
    same = [a for a in anchors if a["number"] % 2 == query % 2 and a["number"] != query]
    lo = max((a for a in same if a["number"] < query), key=lambda a: a["number"], default=None)
    hi = min((a for a in same if a["number"] > query), key=lambda a: a["number"], default=None)
    return lo, hi


def gap_is_valid(lo: dict, hi: dict) -> bool:
    return 0 < hi["number"] - lo["number"] <= MAX_NUMBER_GAP


def road_segment(lo_point, hi_point, roads: list) -> tuple[object | None, str]:
    """Unique connected path between nearest projections, in a metric frame.

    Never bridge gaps, snap separate carriageways, or choose among alternative paths.
    A non-unique main-road segment has no declared tie rule, so stop that row.
    """
    if not roads:
        return None, "NO_ROAD"
    network = unary_union(roads)
    parts = [network] if network.geom_type == "LineString" else list(network.geoms)
    parts = [p for p in parts if p.geom_type == "LineString" and p.length > 0]
    if not parts:
        return None, "NO_ROAD"
    projections = []
    for point in (lo_point, hi_point):
        choices = [(line.distance(point), line.interpolate(line.project(point))) for line in parts]
        minimum = min(d for d, _ in choices)
        nearest = {tuple(p.coords)[0] for d, p in choices if abs(d - minimum) <= 1e-7}
        if len(nearest) != 1:
            return None, "AMBIGUOUS_PROJECTION"
        projections.append(Point(next(iter(nearest))))
    if projections[0].equals(projections[1]):
        return None, "ZERO_SEGMENT"
    edges, graph = [], {}
    for line in parts:
        cuts = {0.0, line.length}
        for point in projections:
            if line.distance(point) <= 1e-7:
                cuts.add(line.project(point))
        cuts = sorted(cuts)
        for start, end in zip(cuts, cuts[1:]):
            if end <= start:
                continue
            segment = substring(line, start, end)
            # Only numerical equality at existing vertices, no spatial gap repair.
            a, b = tuple(segment.coords)[0], tuple(segment.coords)[-1]
            index = len(edges)
            edges.append(segment)
            graph.setdefault(a, []).append((b, index))
            graph.setdefault(b, []).append((a, index))
    vertices = list(graph)
    ends = [min(vertices, key=lambda v: Point(v).distance(p)) for p in projections]
    source, target = ends

    def find_path(blocked=None):
        heap, seen = [(0.0, source, ())], set()
        while heap:
            distance, vertex, path = heapq.heappop(heap)
            if vertex in seen:
                continue
            seen.add(vertex)
            if vertex == target:
                return path
            for other, index in graph[vertex]:
                if index != blocked and other not in seen:
                    heapq.heappush(heap, (distance + edges[index].length, other, path + (index,)))
        return None

    path = find_path()
    if path is None:
        return None, "DISCONNECTED_ROAD"
    if any(find_path(index) is not None for index in path):
        return None, "AMBIGUOUS_ROAD_PATH"
    return unary_union([edges[index] for index in path]), ""


def same_polygon_segment(lo: dict, hi: dict, roads: list, polygons: dict) -> tuple[object | None, str]:
    """Points and road geometry must use the same metric coordinate frame."""
    common = {key: poly for key, poly in polygons.items() if poly is not None
              and poly.covers(lo["point"]) and poly.covers(hi["point"])}
    if not common:
        return None, "STEP3_POINTS"
    segment, reason = road_segment(lo["point"], hi["point"], roads)
    if segment is None:
        return None, "STEP3_" + reason
    hits = [key for key, poly in common.items()
            if segment.intersection(poly).length / segment.length >= MIN_SEGMENT_SHARE]
    if not hits:
        return None, "STEP3_SEGMENT_SHARE"
    if len(hits) != 1:
        return None, "STEP3_AMBIGUOUS_POLYGON"
    return hits[0], ""


def decide(primary: dict, query: int | None, has_street: bool, anchors: list[dict],
           roads: list, polygons: dict, candidate_keys: set) -> dict:
    """Return an independent outcome plus the first failing stage; preserve PRIMARY."""
    unchanged = {**primary, "lane_answer": None}
    if primary["answered"]:
        return {**unchanged, "step_failed": "PRIMARY_SINGLE"}
    if not has_street:
        return {**unchanged, "step_failed": "NO_STREET"}
    if query is None:
        return {**unchanged, "step_failed": "NO_NUMBER"}
    lo, hi = bracket_anchors(query, anchors)
    if lo is None or hi is None:
        return {**unchanged, "step_failed": "STEP1_NO_BRACKET"}
    if not gap_is_valid(lo, hi):
        return {**unchanged, "step_failed": "STEP2_NUMBER_GAP"}
    key, reason = same_polygon_segment(lo, hi, roads, polygons)
    if key is None:
        return {**unchanged, "step_failed": reason}
    if key not in candidate_keys:
        return {**unchanged, "step_failed": "STEP4_NOT_CANDIDATE"}
    if primary["set_keys"] and key not in primary["set_keys"]:
        return {**unchanged, "step_failed": "CONFLICT"}
    return {**primary, "answered": 1, "key": key, "set_keys": (), "set_size": 0,
            "source": "LANE", "lane_answer": key, "step_failed": ""}
