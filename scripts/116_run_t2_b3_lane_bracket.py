"""B3: freeze label-free lane answers first, then score their verified digest."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import t2_lane_bracket as B

GATE = importlib.import_module("scripts.112_gate_t2_lane_anchors")
BUILDER = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
OUT = REPO / "data/interim/evaluation/b3_lane_bracket_20261115"
DATASETS = ("tb729", "a15", "a19", "a24")
FEATURE_FIELDS = ("dataset", "row_id", "cluster", "code", "kind", "house", "street", "province",
                  "cands", "lookup_reason", "scored", "L", "b1", "head")
CODE_FILES = ("src/evaluation/t2_lane_bracket.py", "scripts/116_run_t2_b3_lane_bracket.py",
              "tests/test_t2_b3_lane_bracket.py", "scripts/111_build_t2_dev_pooled_v2.py",
              "scripts/112_gate_t2_lane_anchors.py", "scripts/110_run_t2_a24_final_reserve.py")


def now():
    return datetime.now(timezone.utc).isoformat()


def dump_path(dataset):
    return REPO / (GATE.WORK / "v6" if dataset == "a24" else GATE.DEV) / f"dump_{dataset}.pkl"


def token(key):
    """Opaque code: never write administrative names into row-level answer tables."""
    if key is None:
        return ""
    return "K" + hashlib.sha256(json.dumps(key, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def label_free_data(data):
    # Explicit field projection: do not iterate row.items(), copy rows, or inspect stored outcomes.
    result = {"rows": [{key: row[key] for key in FEATURE_FIELDS} for row in data["rows"]],
              "geo": data["geo"], "lines": data["lines"]}
    return result


def read_feature_dumps():
    result, config = {}, None
    for dataset in DATASETS:
        raw = GATE._load_pickle(dump_path(dataset))
        result[dataset] = label_free_data(raw)
        if dataset == "a24":
            config = raw["frozen"]["systems"]["PRIMARY"]
    return result, config


def lane_anchors(street_keys, road_lines):
    """B1 cutoff extraction with new B3 name parser and mouth-distance filter."""
    import math
    import osmium
    from shapely.geometry import LineString, Point
    from shapely.ops import nearest_points
    from src.data import osm_boundaries as boundaries

    path = REPO / GATE.PBF
    if not path.is_file():
        raise FileNotFoundError(path)
    latest = {}
    for way in osmium.FileProcessor(str(path), osmium.osm.WAY):
        if way.timestamp > GATE.CUTOFF:
            continue
        parsed = B.parse_lane_way_name(way.tags.get("name") or "")
        matching = way.visible and way.tags.get("highway") and parsed and parsed[1] in street_keys
        if matching:
            latest[way.id] = ([n.ref for n in way.nodes], parsed[0], parsed[1])
        else:
            latest.pop(way.id, None)
    latest = {wid: item for wid, item in latest.items() if len(item[0]) >= 2}
    nodes = boundaries.read_nodes(path, (ref for item in latest.values() for ref in item[0]))
    result, counts = defaultdict(list), Counter()
    counts["cutoff_matching_ways"] = len(latest)
    for way_id, (refs, number, key) in latest.items():
        coords = nodes.coords(refs, "old")
        if coords is None:
            counts["missing_nodes"] += 1
            continue
        lane = LineString(coords)
        lat0, lon0 = float(coords[:, 1].mean()), float(coords[:, 0].mean())
        lane_m = boundaries.local_metric_geometry(lane, lat0, lon0)
        best = None
        for road in road_lines.get(key, []):
            road_m = boundaries.local_metric_geometry(road, lat0, lon0)
            p1, p2 = nearest_points(lane_m, road_m)
            distance = p1.distance(p2)
            if best is None or distance < best[0]:
                scale_y = boundaries.EARTH_RADIUS_M * math.pi / 180.0
                scale_x = scale_y * math.cos(math.radians(lat0))
                best = (distance, Point(lon0 + p1.x / scale_x, lat0 + p1.y / scale_y))
        if best is None:
            counts["no_main_road"] += 1
        elif B.mouth_is_near(best[0]):
            result[key].append({"number": number, "point": best[1], "source": "a", "way_id": int(way_id)})
            counts["kept_mouth_le30m"] += 1
        else:
            counts["rejected_mouth_gt30m"] += 1
    return result, dict(counts)


def run_row(row, primary, geometry, roads, anchors):
    """No gold access: local projection and pure decision on one input row."""
    from src.data.osm_boundaries import local_metric_geometry
    number = B.extract_query_number(row["house"], row["head"], row["kind"])
    if primary["answered"] or not row["street"] or number is None:
        return B.decide(primary, number, bool(row["street"]), [], [], {}, set())
    kept = [a for a in anchors if GATE._within_new_ward(a, geometry.get("new"))]
    lo, hi = B.bracket_anchors(number, kept)
    if lo is None or hi is None or not B.gap_is_valid(lo, hi):
        return B.decide(primary, number, True, kept, [], {}, set())
    origin = lo["point"]
    project = lambda geom: local_metric_geometry(geom, origin.y, origin.x)
    metric_anchors = [{**a, "point": project(a["point"])} for a in (lo, hi)]
    polygons = {key: project(poly) if poly is not None else None for key, poly in geometry.get("cands", {}).items()}
    return B.decide(primary, number, True, metric_anchors, [project(line) for line in roads],
                    polygons, {candidate.key for candidate in row["cands"]})


def write_csv(path, rows, fields):
    import csv
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path, required):
    import csv
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError("Missing required result columns")
        return list(reader)


def answers_only():
    started = now()
    OUT.mkdir(parents=True, exist_ok=False)
    inputs = {str(dump_path(ds).relative_to(REPO)): BUILDER.sha256(dump_path(ds)) for ds in DATASETS}
    inputs[str(GATE.PLACES)] = BUILDER.sha256(REPO / GATE.PLACES)
    for path in (GATE.PBF, GATE.SNAPSHOT, GATE.POINTS):
        inputs[str(path)] = BUILDER.sha256(REPO / path)
    codes = {path: BUILDER.sha256(REPO / path) for path in CODE_FILES}
    data, config = read_feature_dumps()
    places = GATE._load_pickle(REPO / GATE.PLACES)
    primary = {ds: BUILDER.resolve_dump_without_gold(data[ds], config, places) for ds in DATASETS}
    print(json.dumps({"stage": "primary_resolved_without_labels", "time": now()}), flush=True)
    keys = {importlib.import_module("src.evaluation.t2_lookup").street_key(row["street"])
            for ds in DATASETS for row, answer in zip(data[ds]["rows"], primary[ds])
            if row["scored"] and row["street"] and not answer["answered"]}
    roads = defaultdict(list)
    for dataset in DATASETS:
        for key, lines in data[dataset]["lines"].items():
            if key in keys:
                roads[key].extend(lines)
    roads = {key: list({line.wkb: line for line in lines}.values()) for key, lines in roads.items()}
    lane, anchor_counts = lane_anchors(keys, roads)
    house = GATE._snapshot_anchors(keys)
    print(json.dumps({"stage": "anchors_extracted", "counts": anchor_counts, "time": now()}), flush=True)
    answers, baseline = [], []
    for dataset in DATASETS:
        for row, old in zip(data[dataset]["rows"], primary[dataset]):
            if not row["scored"]:
                continue
            key = importlib.import_module("src.evaluation.t2_lookup").street_key(row["street"])
            result = run_row(row, old, data[dataset]["geo"].get(row["code"], {}),
                             roads.get(key, []), lane.get(key, []) + house.get(key, []))
            answers.append({"dataset": dataset, "row_id": row["row_id"], "cluster": row["cluster"],
                            "lane_answer": token(result["lane_answer"]), "step_failed": result["step_failed"]})
            baseline.append({"dataset": dataset, "row_id": row["row_id"], "cluster": row["cluster"],
                             "primary_answer": token(old["key"]) if old["answered"] else "",
                             "primary_set": json.dumps([token(k) for k in old["set_keys"]]),
                             "final_answer": token(result["key"]) if result["answered"] else ""})
    if len({(r["dataset"], r["row_id"]) for r in answers}) != len(answers):
        raise RuntimeError("Duplicate main-set row identifiers")
    write_csv(OUT / "lane_answers.csv", answers, ("dataset", "row_id", "cluster", "lane_answer", "step_failed"))
    write_csv(OUT / "primary_answers.csv", baseline,
              ("dataset", "row_id", "cluster", "primary_answer", "primary_set", "final_answer"))
    manifest = {"stage": "answers_frozen_without_labels", "started_utc": started, "frozen_utc": now(),
                "rows": len(answers), "input_sha256": inputs, "code_sha256": codes, "config": config,
                "answer_sha256": BUILDER.sha256(OUT / "lane_answers.csv"),
                "primary_sha256": BUILDER.sha256(OUT / "primary_answers.csv"), "anchor_counts": anchor_counts,
                "parameters": {"number_gap": B.MAX_NUMBER_GAP, "mouth_m": B.MAX_MOUTH_DISTANCE_M,
                               "segment_share": B.MIN_SEGMENT_SHARE, "new_ward_buffer_m": 50},
                "geometry_stops": dict(Counter(r["step_failed"] for r in answers if r["step_failed"].startswith("STEP3_"))),
                "geometry_policy": "Unique connected projected path only; stop ambiguous/disconnected rows. No gap repair.",
                "label_policy": "Only FEATURE_FIELDS projected from dump rows; stored outcomes not accessed."}
    manifest["pre_freeze_tests"] = {
        name: BUILDER.sha256(REPO / "data/interim/agent_logs" / name)
        for name in ("b3_pure_tests.log", "b3_targeted_tests.log")}
    (OUT / "answers_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"stage": manifest["stage"], "rows": len(answers), "sha256": manifest["answer_sha256"],
                      "steps": dict(Counter(r["step_failed"] or "LANE" for r in answers))}), flush=True)
    return 0


def verify_frozen(*, posthoc=False):
    manifest = json.loads((OUT / "answers_manifest.json").read_text(encoding="utf-8"))
    if manifest["stage"] != "answers_frozen_without_labels":
        raise RuntimeError("Answers were not frozen")
    for name, expected in (("lane_answers.csv", manifest["answer_sha256"]),
                           ("primary_answers.csv", manifest["primary_sha256"])):
        if BUILDER.sha256(OUT / name) != expected:
            raise RuntimeError("Frozen answer digest mismatch: " + name)
    for path, expected in {**manifest["input_sha256"], **manifest["code_sha256"]}.items():
        # Review changes only these two files; all frozen data and rule code still match.
        if posthoc and path in ("scripts/116_run_t2_b3_lane_bracket.py", "tests/test_t2_b3_lane_bracket.py"):
            continue
        if posthoc and path in manifest["input_sha256"] and path not in {str(dump_path(ds).relative_to(REPO)) for ds in DATASETS}:
            continue  # Posthoc consumes only frozen CSVs and gold dumps, never anchor sources.
        if BUILDER.sha256(REPO / path) != expected:
            raise RuntimeError("Frozen input/code digest mismatch: " + path)
    return manifest


def summarize_d6(rows):
    """Apply S1 to both systems, preserving B3's final single when present."""
    counts = {name: dict(single=0, correct=0, errors=0) for name in ("b3_s1", "primary_s1")}
    overlap = 0
    for row in rows:
        singleton = row["primary_set"][0] if len(row["primary_set"]) == 1 else ""
        overlap += int(bool(row["lane_answer"]) and row["lane_answer"] == singleton)
        for name, answer in (("b3_s1", row["final_answer"] or singleton),
                             ("primary_s1", row["primary_answer"] or singleton)):
            if answer:
                counts[name]["single"] += 1
                counts[name]["correct" if answer == row["gold"] else "errors"] += 1
    return {**{f"{name}_{key}": value for name, values in counts.items() for key, value in values.items()},
            **{f"delta_{key}": counts["b3_s1"][key] - counts["primary_s1"][key]
               for key in ("single", "correct", "errors")}, "lane_singleton_overlap": overlap}


def descriptive_groups(rows):
    result = []
    for dimension, groups in (("dataset", DATASETS),
                              ("answer_source", ("refusal_to_single", "set_to_single"))):
        for group in groups:
            selected = [r for r in rows if r[dimension] == group]
            correct = sum(r["lane_answer"] == r["gold"] for r in selected)
            result.append(dict(dimension=dimension, group=group, singles=len(selected), correct=correct,
                               errors=len(selected) - correct))
    return result


def posthoc_d6():
    destination = OUT / "posthoc"
    manifest = verify_frozen(posthoc=True)  # Before loading any dump containing labels.
    lane = read_csv(OUT / "lane_answers.csv", ("dataset", "row_id", "cluster", "lane_answer"))
    primary = read_csv(OUT / "primary_answers.csv",
                       ("dataset", "row_id", "cluster", "primary_answer", "primary_set", "final_answer"))
    baseline = {(r["dataset"], r["row_id"]): r for r in primary}
    identities = {(r["dataset"], r["row_id"]) for r in lane}
    if len(identities) != len(lane) or len(baseline) != len(primary) or identities != set(baseline):
        raise RuntimeError("Frozen row universes differ")
    joined = []
    for row in lane:
        identity = row["dataset"], row["row_id"]
        old = baseline[identity]
        if row["cluster"] != old["cluster"]:
            raise RuntimeError("Frozen clusters differ")
        if old["final_answer"] != (row["lane_answer"] or old["primary_answer"]):
            raise RuntimeError("Frozen final answer is inconsistent")
        item = {**old, **row, "primary_set": json.loads(old["primary_set"])}
        if row["lane_answer"]:
            item["answer_source"] = "set_to_single" if item["primary_set"] else "refusal_to_single"
        joined.append(item)
    # No rule inference or answer rewriting: join labels only after integrity checks.
    labels = {}
    for ds in DATASETS:
        for row in GATE._load_pickle(dump_path(ds))["rows"]:
            if row["scored"]:
                if row["gold_status"] != "RESOLVED" or row["gold"] is None:
                    raise RuntimeError("Main-set gold is not resolved")
                labels[ds, str(row["row_id"])] = token(row["gold"])
    if set(labels) != identities:
        raise RuntimeError("Gold and frozen row universes differ")
    for row in joined:
        row["gold"] = labels[row["dataset"], row["row_id"]]
    d6 = [dict(dataset=ds, **summarize_d6([r for r in joined if ds == "pooled" or r["dataset"] == ds]))
          for ds in (*DATASETS, "pooled")]
    groups = descriptive_groups([r for r in joined if r["lane_answer"]])
    destination.mkdir(exist_ok=True)
    # Resume safely: retain identical output from an interrupted invocation.
    for name, rows in (("d6_b3_s1.csv", d6), ("by_dataset_source.csv", groups)):
        path = destination / name
        if path.exists():
            existing = read_csv(path, tuple(rows[0]))
            if existing != [{k: str(v) for k, v in row.items()} for row in rows]:
                raise RuntimeError("Existing posthoc output differs: " + name)
        else:
            write_csv(path, rows, tuple(rows[0]))
    print(json.dumps({"d6": d6, "descriptive": groups}), flush=True)
    return 0


def summarize(rows):
    import numpy as np
    from src.evaluation.stats import cluster_bootstrap_ci
    lane = [r for r in rows if r["lane_answer"]]
    correct = sum(r["lane_answer"] == r["gold"] for r in lane)
    ci = cluster_bootstrap_ci(lambda values: float(np.mean(values)),
                              [int(r["lane_answer"] == r["gold"]) for r in lane],
                              [r["cluster"] for r in lane], n_resamples=10000, seed=20261014)
    changed = sum(bool(r["primary_answer"]) and r["primary_answer"] != r["final_answer"] for r in rows)
    clusters = len({r["cluster"] for r in lane if r["lane_answer"] == r["gold"]})
    counts = {}
    for name in ("primary", "b3", "s1"):
        answers = [(r["primary_answer"] if name == "primary" else r["final_answer"] if name == "b3"
                    else r["primary_answer"] or (r["primary_set"][0] if len(r["primary_set"]) == 1 else ""), r["gold"]) for r in rows]
        counts[name] = {"single": sum(bool(a) for a, _ in answers),
                        "correct": sum(bool(a) and a == g for a, g in answers),
                        "errors": sum(bool(a) and a != g for a, g in answers)}
    steps = dict(sorted(Counter(r["step_failed"] or "LANE" for r in rows).items()))
    eligible = sum(r["step_failed"] not in ("PRIMARY_SINGLE", "NO_STREET", "NO_NUMBER") for r in rows)
    accuracy = correct / len(lane) if lane else None
    passes = {"D1": correct >= 20, "D2": accuracy is not None and accuracy >= .90,
              "D3": changed == 0, "D4": clusters >= 5}
    # Declaration has no label for D1/D2 passing while D3/D4 fail: do not invent one.
    conclusion = "SUPPORTED_ON_DEV" if all(passes.values()) else "NEGATIVE" if not passes["D1"] or not passes["D2"] else "UNSPECIFIED_STOP"
    return {"rows": len(rows), "clusters": len({r["cluster"] for r in rows}),
            "D1_new_correct": correct, "new_singles": len(lane), "new_errors": len(lane) - correct,
            "D2_accuracy": accuracy, "D2_cluster_ci": ci, "D3_old_changed": changed,
            "D4_correct_clusters": clusters, "D5_steps": steps, "eligible_after_inputs": eligible,
            "D5_from_set": sum(bool(r["primary_set"]) for r in lane),
            "D5_from_set1": sum(len(r["primary_set"]) == 1 for r in lane),
            "D5_from_refusal": sum(not r["primary_set"] for r in lane),
            "D5_conflict": steps.get("CONFLICT", 0), "systems": counts,
            "D6_delta_correct": counts["b3"]["correct"] - counts["s1"]["correct"],
            "D6_delta_errors": counts["b3"]["errors"] - counts["s1"]["errors"],
            "passes": passes, "conclusion": conclusion}


def score():
    if (OUT / "metrics.json").exists() or (OUT / "tables").exists():
        raise FileExistsError("Scored outputs already exist")
    manifest = verify_frozen()  # Must precede every label read and join.
    lane = read_csv(OUT / "lane_answers.csv", ("dataset", "row_id", "cluster", "lane_answer", "step_failed"))
    primary = read_csv(OUT / "primary_answers.csv", ("dataset", "row_id", "primary_answer", "primary_set", "final_answer"))
    baseline = {(r["dataset"], r["row_id"]): r for r in primary}
    labels = {}
    for dataset in DATASETS:
        data = GATE._load_pickle(dump_path(dataset))
        for row in data["rows"]:
            if row["scored"]:
                if row["gold_status"] != "RESOLVED" or row["gold"] is None:
                    raise RuntimeError("Main-set gold is not resolved")
                labels[dataset, row["row_id"]] = token(row["gold"])
    identities = [(r["dataset"], r["row_id"]) for r in lane]
    if len(identities) != len(set(identities)) or set(identities) != set(labels) or set(baseline) != set(labels):
        raise RuntimeError("Frozen and scored row universes differ")
    joined = []
    for row in lane:
        identity = row["dataset"], row["row_id"]
        old = baseline[identity]
        if row["cluster"] != old["cluster"]:
            raise RuntimeError("Frozen clusters differ")
        joined.append({**old, **row, "primary_set": json.loads(old["primary_set"]), "gold": labels[identity]})
    metrics = {dataset: summarize([r for r in joined if r["dataset"] == dataset]) for dataset in DATASETS}
    metrics["pooled"] = summarize(joined)
    output = {"scored_utc": now(), "answer_sha256": manifest["answer_sha256"], "resamples": 10000,
              "seed": 20261014, "results": metrics}
    (OUT / "tables").mkdir()
    write_csv(OUT / "tables/d1_d6.csv", [
        {"dataset": ds, **{k: result[k] for k in ("rows", "new_singles", "D1_new_correct", "new_errors",
          "D2_accuracy", "D3_old_changed", "D4_correct_clusters", "D5_conflict", "D5_from_set", "D5_from_set1",
          "D5_from_refusal", "D6_delta_correct", "D6_delta_errors")}} for ds, result in metrics.items()],
        ("dataset", "rows", "new_singles", "D1_new_correct", "new_errors", "D2_accuracy", "D3_old_changed",
         "D4_correct_clusters", "D5_conflict", "D5_from_set", "D5_from_set1", "D5_from_refusal", "D6_delta_correct", "D6_delta_errors"))
    write_csv(OUT / "tables/steps.csv", [{"dataset": ds, "step": step, "rows": count}
              for ds, result in metrics.items() for step, count in result["D5_steps"].items()], ("dataset", "step", "rows"))
    write_csv(OUT / "tables/systems.csv", [{"dataset": ds, "system": system, **counts}
              for ds, result in metrics.items() for system, counts in result["systems"].items()],
              ("dataset", "system", "single", "correct", "errors"))
    (OUT / "metrics.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False), flush=True)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--answers-only", action="store_true")
    group.add_argument("--score", action="store_true")
    group.add_argument("--posthoc-d6", action="store_true")
    args = parser.parse_args(argv)
    return posthoc_d6() if args.posthoc_d6 else answers_only() if args.answers_only else score()


if __name__ == "__main__":
    raise SystemExit(main())
