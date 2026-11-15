"""Count same-parity lane/house-number anchors for the pre-registered B1 gate (label-free)."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import importlib
import json
from pathlib import Path
import pickle
import re
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

WORK = Path("data/interim/evaluation/b0_dev_pooled_v2_20261112")
DEV = Path("data/interim/evaluation/a23_x6b_v6_20261110")
PLACES = Path("data/interim/evaluation/a21_dev_pooled_20261110/places.pkl")
SNAPSHOT = Path("data/interim/osm/osm_old_snapshot_full.csv")
POINTS = Path("data/interim/osm/boundaries_s4_v3/element_points.csv")
PBF = Path("data/raw/osm/vietnam-internal.osh.pbf")
OUT = Path("data/interim/evaluation/b1_lane_anchor_gate_20261112")
CUTOFF = importlib.import_module("src.data.osm_boundaries").CUTOFF_TIME
KIND_LANE = "STREET_LANE"
_NUMBER = re.compile(r"^\s*(\d+)(?:\s*/\s*\d+){0,2}(?!\d)")
_LANE_NAME = re.compile(r"^\s*(?:ngõ|ngo|ngách|ngach|hẻm|hem|kiệt|kiet)\s+(\d+)\s+(.+?)\s*$", re.IGNORECASE)
_LANE_NUMBER = re.compile(r"(?<!\w)(?:ngõ|ngo|ngách|ngach|hẻm|hem|kiệt|kiet)\s+(\d+)(?!\d)", re.IGNORECASE)


def extract_query_number(house: str, head: str, kind: str) -> tuple[int | None, str | None]:
    """Return a number and its source without retaining address text in output."""
    if kind == KIND_LANE and not str(house or "").strip():
        match = _LANE_NUMBER.search(str(head or ""))
        return (int(match.group(1)), "lane") if match else (None, None)
    match = _NUMBER.match(str(house or ""))
    if not match:
        return None, None
    return int(match.group(1)), ("slash_house" if "/" in match.group(0) else "house")


def parse_lane_way_name(name: str):
    match = _LANE_NAME.match(str(name or ""))
    if not match:
        return None
    from src.evaluation.t2_lookup import street_key
    return int(match.group(1)), street_key(match.group(2))


def bracket_anchors(query: int, anchors: list[dict]) -> tuple[dict | None, dict | None]:
    same = [a for a in anchors if a["number"] != query and a["number"] % 2 == query % 2]
    lower = [a for a in same if a["number"] < query]
    upper = [a for a in same if a["number"] > query]
    return (max(lower, key=lambda a: a["number"]) if lower else None,
            min(upper, key=lambda a: a["number"]) if upper else None)


def bracket_gap(query: int, anchors) -> int | None:
    """Return nearest same-parity bracketing gap."""
    vals = [{"number": int(n)} for n in anchors]
    lo, hi = bracket_anchors(query, vals)
    return hi["number"] - lo["number"] if lo and hi else None


def _load_pickle(path: Path):
    with path.open("rb") as stream:
        return pickle.load(stream)


def _primary_rows() -> list[dict]:
    """Re-run A24's frozen PRIMARY on all four sets, using label-free layers only."""
    builder = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
    frozen = _load_pickle(REPO / WORK / "v6/dump_a24.pkl")["frozen"]
    cfg = frozen["systems"]["PRIMARY"]
    place_data = _load_pickle(REPO / PLACES)
    result = []
    for ds in ("tb729", "a15", "a19", "a24"):
        data = _load_pickle(REPO / WORK / "v6" / f"dump_{ds}.pkl") if ds == "a24" else _load_pickle(REPO / DEV / f"dump_{ds}.pkl")
        resolved_rows = builder.resolve_dump_without_gold(data, cfg, place_data)
        for row, resolved in zip(data["rows"], resolved_rows):
            if not row["scored"] or not row["street"]:
                continue
            code = row["code"]
            g = data["geo"].get(code, {}) if code else {}
            poly = g.get("new")
            number, number_source = extract_query_number(row["house"], row["head"], row["kind"])
            result.append({"dataset": ds, "row_id": row["row_id"], "cluster": row["cluster"],
                           "code": row["code"], "kind": row["kind"], "number": number,
                           "number_source": number_source, "street_key": importlib.import_module(
                               "src.evaluation.t2_lookup").street_key(row["street"]),
                           "cands": g.get("cands") or {}, "new_poly": poly,
                           "answered": bool(resolved["answered"]), "set_size": resolved["set_size"],
                           "source": resolved["source"]})
    return result


def _snapshot_anchors(street_keys: set[str]) -> dict[str, list[dict]]:
    import shapely
    from src.evaluation.t2_lookup import street_key

    anchors = defaultdict(list)
    with (REPO / POINTS).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"element_id", "source", "lon", "lat"}.issubset(reader.fieldnames or []):
            raise ValueError("Existing snapshot point index missing columns")
        coords = {row["element_id"]: (float(row["lon"]), float(row["lat"])) for row in reader
                  if row["source"] == "snapshot" and row["lon"] and row["lat"]}
    with (REPO / SNAPSHOT).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"SoNha", "TenDuong", "OSM_Type", "OSM_ID"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Snapshot missing anchor columns")
        for row in reader:
            if not row.get("SoNha") or not row.get("TenDuong"):
                continue
            key = street_key(row["TenDuong"])
            if key not in street_keys:
                continue
            m = _NUMBER.match(row["SoNha"])
            if not m:
                continue
            coordinate = coords.get(f"{row['OSM_Type']}:{row['OSM_ID']}")
            if coordinate is None:
                continue
            # Reuse the existing old-view point index, including its documented way proxies.
            point = shapely.Point(*coordinate)
            anchors[key].append({"number": int(m.group(1)), "point": point, "source": "b"})
    return anchors


def _lane_anchors(street_keys: set[str], road_lines: dict[str, list]):
    """Read cutoff-visible named lane ways and locate their mouth nearest the named main road."""
    import osmium
    import shapely
    from shapely.ops import nearest_points
    from src.data import osm_boundaries as B
    from src.evaluation.t2_lookup import street_key

    if not (REPO / PBF).is_file():
        raise FileNotFoundError(REPO / PBF)
    latest = {}
    for way in osmium.FileProcessor(str(REPO / PBF), osmium.osm.WAY):
        ts = way.timestamp
        name = way.tags.get("name")
        parsed = parse_lane_way_name(name or "")
        if ts > CUTOFF:
            continue
        matching = bool(way.visible and way.tags.get("highway") and parsed and parsed[1] in street_keys)
        # A later deletion, rename or removal of highway invalidates the earlier match.
        if matching:
            latest[way.id] = (True, [n.ref for n in way.nodes], parsed[0], parsed[1])
        elif way.id in latest:
            latest.pop(way.id)
    latest = {wid: x for wid, x in latest.items() if len(x[1]) >= 2}
    nodes = B.read_nodes(REPO / PBF, (ref for item in latest.values() for ref in item[1]))
    anchors = defaultdict(list)
    for way_id, (_, refs, number, key) in latest.items():
        coords = nodes.coords(refs, "old")
        if coords is None:
            continue
        lane = shapely.LineString(coords)
        best = None
        for road in road_lines.get(key, []):
            # Local metric geometry makes the nearest mouth comparison meaningful in metres.
            lat0 = sum(coords[:, 1]) / len(coords)
            lon0 = sum(coords[:, 0]) / len(coords)
            lane_m = B.local_metric_geometry(lane, lat0, lon0)
            road_m = B.local_metric_geometry(road, lat0, lon0)
            p1, p2 = nearest_points(lane_m, road_m)
            distance = p1.distance(p2)
            if best is None or distance < best[0]:
                scale_y = 6_371_007.2 * 3.141592653589793 / 180.0
                scale_x = scale_y * __import__("math").cos(__import__("math").radians(lat0))
                lon = lon0 + p1.x / scale_x
                lat = lat0 + p1.y / scale_y
                best = (distance, shapely.Point(lon, lat))
        if best is not None:
            anchors[key].append({"number": number, "point": best[1], "source": "a", "way_id": int(way_id)})
    return anchors


def _within_new_ward(anchor: dict, new_poly) -> bool:
    if new_poly is None:
        return False
    from src.data.osm_boundaries import local_metric_geometry
    import shapely

    point = anchor["point"]
    local_poly = local_metric_geometry(new_poly, point.y, point.x)
    return shapely.Point(0, 0).distance(local_poly) <= 50


def _same_old_polygon(lo: dict, hi: dict, candidates: dict) -> bool:
    for poly in candidates.values():
        if poly is None:
            continue
        if poly.covers(lo["point"]) and poly.covers(hi["point"]):
            return True
    return False


def run(out_dir: Path = OUT) -> int:
    import shapely
    from src.evaluation.t2_lookup import street_key

    rows = _primary_rows()
    query_rows = [r for r in rows if not r["answered"] and r["street_key"]]
    keys = {r["street_key"] for r in query_rows}
    road_lines = defaultdict(list)
    for ds in ("tb729", "a15", "a19", "a24"):
        path = REPO / (WORK / "v6" if ds == "a24" else DEV) / f"dump_{ds}.pkl"
        for key, lines in _load_pickle(path)["lines"].items():
            if key in keys:
                road_lines[key].extend(lines)
    road_lines = {key: list({line.wkb: line for line in lines}.values()) for key, lines in road_lines.items()}
    # Include set and refusal rows only; single answers are outside the declared gate denominator.
    street_keys = {r["street_key"] for r in query_rows}
    a_anchors = _lane_anchors(street_keys, road_lines)
    b_anchors = _snapshot_anchors(street_keys)
    details, counts = [], {}
    for ds in ("tb729", "a15", "a19", "a24", "pooled"):
        subset = query_rows if ds == "pooled" else [r for r in query_rows if r["dataset"] == ds]
        c = Counter({k: 0 for k in ("rows", "with_number", "number_source_house", "number_source_lane",
                                  "number_source_slash_house", "a_bracket", "b_bracket", "ab_bracket",
                                  "a_same_old_polygon", "b_same_old_polygon", "same_old_polygon")})
        gaps = Counter()
        gaps_a, gaps_b = Counter(), Counter()
        for row in subset:
            c["rows"] += 1
            if row["number"] is None:
                if ds != "pooled":
                    details.append({"dataset": row["dataset"], "row_id": row["row_id"], "code": row["code"], "has_number": 0,
                                "a_bracket": 0, "b_bracket": 0, "ab_bracket": 0,
                                "a_same_old_polygon": 0, "b_same_old_polygon": 0, "same_old_polygon": 0, "gap": ""})
                continue
            c["with_number"] += 1
            c[f"number_source_{row['number_source']}"] += 1
            aa = [a for a in a_anchors.get(row["street_key"], [])
                  if _within_new_ward(a, row["new_poly"])]
            bb = [a for a in b_anchors.get(row["street_key"], [])
                  if _within_new_ward(a, row["new_poly"])]
            al, au = bracket_anchors(row["number"], aa)
            bl, bu = bracket_anchors(row["number"], bb)
            abl, abu = bracket_anchors(row["number"], aa + bb)
            hit_a, hit_b, hit_ab = bool(al and au), bool(bl and bu), bool(abl and abu)
            gap = abu["number"] - abl["number"] if hit_ab else None
            same_old = bool(hit_ab and _same_old_polygon(abl, abu, row["cands"]))
            c["a_bracket"] += int(hit_a)
            c["b_bracket"] += int(hit_b)
            c["ab_bracket"] += int(hit_ab)
            c["same_old_polygon"] += int(same_old)
            same_a = bool(hit_a and _same_old_polygon(al, au, row["cands"]))
            same_b = bool(hit_b and _same_old_polygon(bl, bu, row["cands"]))
            c["a_same_old_polygon"] += int(same_a)
            c["b_same_old_polygon"] += int(same_b)
            if gap is not None:
                gaps[str(gap)] += 1
            if hit_a:
                gaps_a[str(au["number"] - al["number"])] += 1
            if hit_b:
                gaps_b[str(bu["number"] - bl["number"])] += 1
            if ds != "pooled":
                details.append({"dataset": row["dataset"], "row_id": row["row_id"], "code": row["code"], "has_number": 1,
                            "a_bracket": int(hit_a), "b_bracket": int(hit_b), "ab_bracket": int(hit_ab),
                            "a_same_old_polygon": int(same_a), "b_same_old_polygon": int(same_b),
                            "same_old_polygon": int(same_old), "gap": gap or ""})
        counts[ds] = {**dict(c), "gap_distribution": dict(sorted(gaps.items(), key=lambda x: int(x[0]))),
                      "a_gap_distribution": dict(sorted(gaps_a.items(), key=lambda x: int(x[0]))),
                      "b_gap_distribution": dict(sorted(gaps_b.items(), key=lambda x: int(x[0])))}
    pooled = counts["pooled"]["ab_bracket"]
    counts["status"] = "GATE_PASS" if pooled >= 40 else "GATE_FAIL"
    counts["declared_threshold"] = 40
    counts["sources"] = {"lane_ways": str(PBF), "house_points": str(SNAPSHOT),
                         "point_coordinates": str(POINTS),
                         "road_lines": "v6 dumps of all four datasets", "cutoff": CUTOFF.isoformat()}
    out_dir = REPO / out_dir
    out_dir.mkdir(parents=True, exist_ok=False)
    with (out_dir / "rows.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=("dataset", "row_id", "code", "has_number", "a_bracket", "b_bracket",
                                                     "ab_bracket", "a_same_old_polygon", "b_same_old_polygon", "same_old_polygon", "gap"))
        writer.writeheader()
        writer.writerows(details)
    (out_dir / "counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUT)
    args = parser.parse_args(argv)
    return run(args.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
