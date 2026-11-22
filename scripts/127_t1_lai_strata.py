"""Freeze text-only strata, then score existing WP2 predictions; no model inference."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.s5_lai_strata import StrataTagger, metrics
from src.evaluation.t1_pipeline import sha256_file
from src.evaluation.adapters.heur_jw_adapter import HeuristicJaroWinklerAdapter

WP2 = ROOT / "data/processed/evaluation/sprint04/t1_h5_20261015_v1"
DECLARATION = ROOT / "docs/sprints/sprint_05/18_a4_declaration.md"
OUT = ROOT / "data/processed/evaluation/sprint05/a4_lai_strata_20261122_v1"
PRIVATE = ROOT / "data/interim/evaluation/sprint05/a4_lai_strata_20261122_v1"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def jsonl(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_csv(path, records, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--wp2", type=Path, default=WP2)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--private-output", type=Path, default=PRIVATE)
    args = parser.parse_args()
    manifest_path = args.wp2 / "run_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    gold_path = args.wp2 / "tables/scoring_gold.csv"
    predictions_path = args.wp2 / "predictions.jsonl"
    for name, path in (("predictions.jsonl", predictions_path), ("tables/scoring_gold.csv", gold_path)):
        if sha256_file(path) != manifest["outputs"][name]["sha256"]:
            raise ValueError(f"WP2 hash mismatch: {name}")
    if args.output.exists() or args.private_output.exists():
        raise FileExistsError("Output already exists; refuse overwrite")
    gaz = HeuristicJaroWinklerAdapter(gazetteer_dir=ROOT / "data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2")
    tagger = StrataTagger(gaz)
    text_manifest = json.loads((args.wp2 / "tier2_inputs/tier2_inputs.json").read_text(encoding="utf-8"))
    args.output.mkdir(parents=True)
    args.private_output.mkdir(parents=True)
    inputs = {}
    tags = []
    for dataset in ("synth_eval", "data06", "s3_test"):
        path = args.wp2 / "tier2_inputs" / f"{dataset}.jsonl"
        inputs[dataset] = sha256_file(path)
        if inputs[dataset] != text_manifest["files"][dataset]["sha256"]:
            raise ValueError(f"Text input hash mismatch: {dataset}")
        seen = set()
        for row in jsonl(path):
            if set(row) != {"key", "text"} or row["key"] in seen:
                raise ValueError(f"Invalid text-only input or duplicate ID: {dataset}")
            seen.add(row["key"])
            tags.append({"dataset": dataset, "key": row["key"], "stratum": tagger.tag(row["text"])})
    tag_path = args.private_output / "text_strata.csv"
    write_csv(tag_path, tags, ["dataset", "key", "stratum"])
    frozen = {"status": "STRATA_FROZEN_BEFORE_LABEL_JOIN", "frozen_at_utc": datetime.now(timezone.utc).isoformat(),
              "tag_sha256": sha256_file(tag_path), "declaration_sha256": sha256_file(DECLARATION),
              "text_inputs_sha256": inputs, "gazetteer_sha256": gaz.resource_hashes,
              "wp2_manifest_sha256": sha256_file(manifest_path), "gold_sha256": sha256_file(gold_path),
              "predictions_sha256": sha256_file(predictions_path),
              "code_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in
                              (Path(__file__).resolve(), ROOT / "src/evaluation/s5_lai_strata.py")}}
    (args.output / "freeze_manifest.json").write_text(json.dumps(frozen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # This is deliberately the first point where labels and predictions are read.
    tag_map = {(r["dataset"], r["key"]): r["stratum"] for r in rows(tag_path)}
    gold = rows(gold_path)
    groups = defaultdict(list)
    strata_counts = Counter()
    for row in gold:
        key = (row["dataset"], row["key"])
        if key not in tag_map:
            raise ValueError(f"Missing frozen stratum: {key}")
        strata_counts[(row["dataset"], tag_map[key], row["gold_system"])] += 1
    by_gold = {(r["dataset"], r["key"]): r["gold_system"] for r in gold}
    if len(by_gold) != len(gold):
        raise ValueError("Duplicate gold key")
    seen = set()
    for p in jsonl(predictions_path):
        key = (p["dataset"], p["key"])
        identity = (p["system"],) + key
        if identity in seen or key not in tag_map or p["predicted_system"] not in ("cu", "moi", "Lai", "khong_ro"):
            raise ValueError(f"Invalid prediction key or label: {identity}")
        seen.add(identity)
        if key not in by_gold:
            continue  # WP2's frozen eligible T1 mask excludes some test rows.
        for layer in (tag_map[key], "ALL"):
            groups[(p["dataset"], p["system"], layer)].append((by_gold[key], p["predicted_system"]))
    for (dataset, system, layer), pairs in groups.items():
        if layer == "ALL" and len(pairs) != sum(r["dataset"] == dataset for r in gold):
            raise ValueError(f"Incomplete prediction coverage: {dataset}, {system}")
    counts = [{"dataset": d, "stratum": s, "gold": g, "count": n}
              for (d, s, g), n in sorted(strata_counts.items())]
    write_csv(args.output / "strata_counts.csv", counts, ["dataset", "stratum", "gold", "count"])
    confusion = []
    summary = []
    for (dataset, system, layer), pairs in sorted(groups.items()):
        m = metrics([p[0] for p in pairs], [p[1] for p in pairs])
        summary.append({"dataset": dataset, "system": system, "stratum": layer, "n": m["n"],
                        "correct": m["correct"], "accuracy": m["accuracy"], "macro_f1": m["macro_f1"],
                        "lai_f1": m["per_class"]["Lai"]["f1"], "lai_support": m["per_class"]["Lai"]["support"],
                        "silent_errors": m["silent_errors"], "abstain": m["abstain_count"]})
        for (g, p), n in sorted(Counter(pairs).items()):
            confusion.append({"dataset": dataset, "system": system, "stratum": layer, "gold": g, "prediction": p, "count": n})
    write_csv(args.output / "metrics.csv", summary, list(summary[0]))
    write_csv(args.output / "confusion_counts.csv", confusion, ["dataset", "system", "stratum", "gold", "prediction", "count"])
    print(f"Frozen {len(tags)} text strata; scored {len(gold)} gold rows; {len(summary)} system-stratum rows")


if __name__ == "__main__":
    main()
