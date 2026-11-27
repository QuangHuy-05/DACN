"""A1-IAA scorer: second human annotator vs the project owner on the 49 shared samples.

Owner labels: round 2 of the repeat set (30 samples) and the v2 pilot export (19).
The second annotator's export comes from the iaa_tung_package (task.data.item_id).
The `khac_type` control is dropped before comparison (owner labels were made
without it). Output: JSON report, no pass/fail threshold.
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.evaluation.intra_annotator import (  # noqa: E402
    cohen_kappa, score_intra_annotator, to_character_spans, token_labels,
)
from src.evaluation.stats import bootstrap_ci, micro_f1_from_counts  # noqa: E402

S4 = ROOT / "data" / "interim" / "annotation" / "sprint04"
PKG = ROOT / "data" / "interim" / "annotation" / "sprint05" / "iaa_tung_package"
OWNER_REPEAT = S4 / "repeat_round2_export_20261027"
OWNER_PILOT = S4 / "pilot_export_20261020_v2"
REPEAT_MAPPING = S4 / "repeat_round2_20261027_v1" / "scorer_mapping_both_rounds.csv"
SEED = 20261014
RESAMPLES = 10_000
# IAA has no isolation gap: dummy timestamps keep the intra-annotator scorer's gate open.
T_FIRST, T_SECOND = "2026-01-01T00:00:00+00:00", "2026-02-01T00:00:00+00:00"


def _convert(task: dict, key: str):
    convert = importlib.import_module("scripts.17_convert_span_annotation_batch").convert_annotation
    anns = [a for a in task.get("annotations") or [] if not a.get("was_cancelled")]
    if len(anns) != 1:
        return None
    ann = copy.deepcopy(anns[0])
    # khac_type is not part of the T0/T1 comparison and the converter rejects it.
    ann["result"] = [r for r in ann.get("result", []) if r.get("from_name") != "khac_type"]
    text = task["data"]["text"]
    conv = convert(ann, text, key)
    return {"text": text, "spans": conv["spans"], "address_system": conv["address_system"]}


def _load(path: Path) -> list[dict]:
    files = sorted(path.glob("*.json")) if path.is_dir() else [path]
    files = [f for f in files if f.name != "export_freeze_manifest.json"]
    if len(files) != 1:
        raise FileNotFoundError(f"expected exactly one export JSON in {path}, found {len(files)}")
    return json.loads(files[0].read_text(encoding="utf-8-sig"))


def load_owner(repeat_dir: Path, pilot_dir: Path, mapping_csv: Path) -> dict[str, dict]:
    with mapping_csv.open(encoding="utf-8-sig", newline="") as f:
        m2 = {r["display_id"]: r["sample_id"] for r in csv.DictReader(f) if r["round"] == "2"}
    out = {}
    for task in _load(repeat_dir):
        sid = m2[task["data"]["sample_id"]]
        rec = _convert(task, sid)
        if rec:
            out[sid] = rec
    for task in _load(pilot_dir):
        sid = task["data"]["sample_id"]
        rec = _convert(task, sid)
        if rec:
            out[sid] = rec
    return out


def load_second(export: Path, mapping_csv: Path) -> dict[str, dict]:
    with mapping_csv.open(encoding="utf-8-sig", newline="") as f:
        m = {r["item_id"]: r["sample_id"] for r in csv.DictReader(f)}
    out = {}
    for task in _load(export):
        item = task["data"]["item_id"]
        if item not in m:
            raise ValueError(f"unknown item_id {item!r}")
        rec = _convert(task, item)
        if rec:
            out[m[item]] = rec
    return out


def _kappa_ci(per_sample_pairs: list[list[tuple[str, str]]]) -> dict:
    """Percentile CI of token kappa, resampling whole samples."""
    rng = np.random.default_rng(SEED)
    n = len(per_sample_pairs)
    draws = []
    for _ in range(RESAMPLES):
        pairs = [p for i in rng.integers(0, n, size=n) for p in per_sample_pairs[i]]
        k = cohen_kappa(pairs)["kappa"]
        if k is not None:
            draws.append(k)
    if not draws:
        return {"ci_low": None, "ci_high": None}
    return {"ci_low": float(np.percentile(draws, 2.5)), "ci_high": float(np.percentile(draws, 97.5)),
            "n_resamples": RESAMPLES, "seed": SEED}


def score_subset(owner: dict, second: dict, ids: list[str]) -> dict:
    r1 = {i: owner[i] for i in ids if i in owner}
    r2 = {i: second[i] for i in ids if i in second}
    stamps = {i: (T_FIRST, T_SECOND) for i in ids}
    report, per_sample = score_intra_annotator(r1, r2, stamps)
    rows = {r["sample_id"]: r for r in per_sample if r["status"] == "valid"}
    units = np.array([[r["tp"], r["fp"], r["fn"]] for r in rows.values()], dtype=float)
    f1_ci = bootstrap_ci(micro_f1_from_counts, units, RESAMPLES, seed=SEED) if len(units) else None
    pairs = []
    for sid in rows:
        a = token_labels(r1[sid]["text"], to_character_spans(r1[sid]["spans"], r1[sid]["text"]))[0]
        b = token_labels(r2[sid]["text"], to_character_spans(r2[sid]["spans"], r2[sid]["text"]))[0]
        pairs.append(list(zip(a, b)))
    return {"n_samples": len(rows), "coverage": report["sample_coverage"]["status_counts"],
            "t0_exact_span_micro": report["t0_exact_span"].get("micro"),
            "t0_exact_span_f1_bootstrap_ci": f1_ci,
            "t0_token_kappa": report["t0_token_kappa"],
            "t0_token_kappa_bootstrap_ci": _kappa_ci(pairs) if pairs else None,
            "t1_agreement": report["t1_agreement"]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--export", type=Path, default=PKG / "export")
    ap.add_argument("--mapping", type=Path, default=PKG / "id_mapping.csv")
    ap.add_argument("--output", type=Path, default=PKG / "iaa_report.json")
    args = ap.parse_args(argv)
    owner = load_owner(OWNER_REPEAT, OWNER_PILOT, REPEAT_MAPPING)
    second = load_second(args.export, args.mapping)
    with args.mapping.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    subsets = {"all": [r["sample_id"] for r in rows],
               "repeat30": [r["sample_id"] for r in rows if r["source"] == "repeat"],
               "pilot19": [r["sample_id"] for r in rows if r["source"] == "pilot"]}
    export_files = sorted(args.export.glob("*.json")) if args.export.is_dir() else [args.export]
    report = {"metric_version": "s5-iaa-v1", "reference": "owner", "prediction": "second_annotator",
              "khac_type_dropped": True, "pass_fail_threshold": None,
              "export_sha256": hashlib.sha256(b"".join(p.read_bytes() for p in export_files)).hexdigest(),
              "subsets": {k: score_subset(owner, second, ids) for k, ids in subsets.items()}}
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: {"n": v["n_samples"], "f1": (v["t0_exact_span_micro"] or {}).get("f1")}
                      for k, v in report["subsets"].items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
