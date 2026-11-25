"""ANN2: human-model agreement between the owner's labels and Codex blind labels (decision 36).

Reference = owner labels, prediction = Codex labels. Description only: no pass/fail
threshold. Reuses src.evaluation.intra_annotator (exact span, token kappa, T1 kappa).
This is NOT a two-human IAA. Nothing is relabelled; inputs are read-only.

Usage (WSL, ~/.venv_dacn):
    python -m scripts.138_ann2_agreement
Outputs: data/interim/sprint05/ann2/ (per-sample detail, may contain address text),
         data/processed/evaluation/sprint05/ann2_agreement_20261125_v1/ (counts only).
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from src.evaluation.intra_annotator import score_intra_annotator

ROOT = Path(__file__).resolve().parents[1]
S4 = ROOT / "data/interim/annotation/sprint04"
CODEX_DIR = ROOT / "data/interim/annotation/sprint05/ann2_codex_20261125"
CODEX = CODEX_DIR / "annotations.json"
R1 = S4 / "repeat_round1_export_20261020/project-11-at-2026-10-20-04-11-62b9bb50.json"
R2 = S4 / "repeat_round2_export_20261027/project-12-at-2026-11-02-08-20-5bfe9414.json"
PILOT = S4 / "pilot_export_20261020_v2/project-8-at-2026-10-20-02-57-51cc05e3.json"
MAPPING = S4 / "repeat_round2_20261027_v1/scorer_mapping_both_rounds.csv"
OUT_INTERIM = ROOT / "data/interim/sprint05/ann2"
OUT_PROC = ROOT / "data/processed/evaluation/sprint05/ann2_agreement_20261125_v1"
SEED, B = 20261014, 10000
FAR_PAST, FAR_FUTURE = "2026-01-01T00:00:00+00:00", "2026-02-01T00:00:00+00:00"
QUESTION_SAMPLES = ["r1_05", "r1_07", "r1_16", "r1_17", "r1_23", "r1_29"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_tasks(path: Path, key: str) -> dict[str, dict]:
    """Return {id: {text, spans, address_system, flags}} using convert_annotation; khac_type is dropped."""
    convert = importlib.import_module("scripts.17_convert_span_annotation_batch").convert_annotation
    out = {}
    for task in json.loads(path.read_text(encoding="utf-8-sig")):
        data = task["data"]
        tid = data.get(key) or data.get("sample_id") or data.get("display_id")
        anns = [a for a in task.get("annotations") or [] if not a.get("was_cancelled")]
        if len(anns) != 1:
            raise ValueError(f"{tid}: expected exactly one annotation, got {len(anns)}")
        ann = dict(anns[0])
        # khac_type exists only in the v3 config (Codex); the owner's v2 config has no such control.
        ann["result"] = [r for r in ann["result"] if r.get("from_name") != "khac_type"]
        conv = convert(ann, data["text"], tid)
        out[tid] = {"text": data["text"], "spans": conv["spans"], "address_system": conv["address_system"]}
    return out


def load_mapping() -> dict[int, dict[str, str]]:
    m = {1: {}, 2: {}}
    with MAPPING.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            m[int(row["round"])][row["display_id"]] = row["sample_id"]
    return m


def rekey(records: dict[str, dict], mapping: dict[str, str]) -> dict[str, dict]:
    missing = set(records) - set(mapping)
    if missing:
        raise SystemExit(f"STOP: unmapped display IDs {sorted(missing)}")
    return {mapping[k]: v for k, v in records.items()}


def micro_f1(rows: list[dict]) -> float | None:
    tp = sum(r["tp"] for r in rows); fp = sum(r["fp"] for r in rows); fn = sum(r["fn"] for r in rows)
    return 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else None


def bootstrap_ci(rows: list[dict]) -> list[float | None]:
    rng = random.Random(SEED)
    n = len(rows)
    vals = []
    for _ in range(B):
        sample = [rows[rng.randrange(n)] for _ in range(n)]
        v = micro_f1(sample)
        if v is not None:
            vals.append(v)
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)]


def classify(owner: list[dict], codex: list[dict]) -> list[dict]:
    """Classify non-exact spans. Exact = same (start, end, label); greedy overlap pairing for the rest."""
    key = lambda s: (s["start"], s["end"], s["label"])
    cset = {key(s) for s in codex}
    oset = {key(s) for s in owner}
    o_left = [s for s in owner if key(s) not in cset]
    c_left = [s for s in codex if key(s) not in oset]
    pairs = []
    for o in o_left:
        for c in c_left:
            ov = min(o["end"], c["end"]) - max(o["start"], c["start"])
            if ov > 0:
                pairs.append((ov, o, c))
    pairs.sort(key=lambda p: -p[0])
    used_o, used_c, events = set(), set(), []
    for ov, o, c in pairs:
        if id(o) in used_o or id(c) in used_c:
            continue
        used_o.add(id(o)); used_c.add(id(c))
        same_range = (o["start"], o["end"]) == (c["start"], c["end"])
        if o["label"] == c["label"]:
            kind = "boundary"
        elif same_range:
            kind = "label_swap_same_range"
        else:
            kind = "label_and_boundary"
        events.append({"type": kind, "owner_label": o["label"], "codex_label": c["label"],
                       "owner_range": [o["start"], o["end"]], "codex_range": [c["start"], c["end"]],
                       "start_diff": c["start"] - o["start"], "end_diff": c["end"] - o["end"]})
    for o in o_left:
        if id(o) not in used_o:
            events.append({"type": "codex_missing_span", "owner_label": o["label"], "codex_label": None,
                           "owner_range": [o["start"], o["end"]], "codex_range": None})
    for c in c_left:
        if id(c) not in used_c:
            events.append({"type": "codex_extra_span", "owner_label": None, "codex_label": c["label"],
                           "owner_range": None, "codex_range": [c["start"], c["end"]]})
    return events


def score_set(name: str, owner: dict, codex: dict, with_tokens_excl: bool = True) -> tuple[dict, list[dict]]:
    ids = sorted(set(owner) & set(codex))
    if set(owner) != set(codex):
        raise SystemExit(f"STOP: {name}: owner/codex id sets differ {sorted(set(owner) ^ set(codex))}")
    stamps = {i: (FAR_PAST, FAR_FUTURE) for i in ids}
    report, per = score_intra_annotator({i: owner[i] for i in ids}, {i: codex[i] for i in ids}, stamps,
                                        min_gap_hours=0.0)
    valid = [r for r in per if r["status"] == "valid"]
    summary = {
        "set": name, "n_samples": len(ids), "n_valid": len(valid),
        "status_counts": report["sample_coverage"]["status_counts"],
        "f1_micro": report["t0_exact_span"]["micro"],
        "f1_ci95_bootstrap_by_sample": bootstrap_ci(valid), "bootstrap_B": B, "bootstrap_seed": SEED,
        "per_label": {k: {m: v.get(m) for m in ("precision", "recall", "f1", "tp", "fp", "fn", "support")}
                      for k, v in report["t0_exact_span"]["per_label"].items()},
        "token_kappa": {k: v for k, v in report["t0_token_kappa"].items() if k != "alignment_errors"},
        "token_alignment_error_count": len(report["t0_token_kappa"].get("alignment_errors", [])),
        "t1": {k: report["t1_agreement"][k] for k in (
            "eligible", "agree", "agreement", "kappa", "null_round1_only", "null_round2_only", "null_both",
            "support_round1", "support_round2", "disagreement_sample_ids")},
        "identical_span_samples": sum(1 for r in valid if r.get("fp") == 0 and r.get("fn") == 0),
    }
    if with_tokens_excl and report["t0_token_kappa"]["reason"] is not None:
        bad = sorted({e["sample_id"] for e in report["t0_token_kappa"].get("alignment_errors", [])})
        keep = [i for i in ids if i not in bad]
        if keep:
            r2, _ = score_intra_annotator({i: owner[i] for i in keep}, {i: codex[i] for i in keep},
                                          {i: stamps[i] for i in keep}, min_gap_hours=0.0)
            summary["token_kappa_excluding_misaligned_samples_posthoc"] = {
                "excluded_samples": bad, "n_samples": len(keep), "kappa": r2["t0_token_kappa"].get("kappa"),
                "reason": r2["t0_token_kappa"].get("reason")}
    return summary, per


def main() -> int:
    for d in (OUT_INTERIM, OUT_PROC):
        if d.exists():
            raise SystemExit(f"STOP: output exists, refusing to overwrite: {d}")
    mapping = load_mapping()
    codex_all = json.loads(CODEX.read_text(encoding="utf-8-sig"))
    codex_ids = {t["data"].get("display_id") or t["data"].get("sample_id") for t in codex_all}
    codex = load_tasks(CODEX, "display_id")
    codex_repeat = {k: v for k, v in codex.items() if k.startswith("r1_")}  # keyed by round-1 display id
    codex_pilot = {k: v for k, v in codex.items() if not k.startswith("r1_")}
    if len(codex_repeat) != 30 or len(codex_pilot) != 19:
        raise SystemExit(f"STOP: expected 30+19 Codex samples, got {len(codex_repeat)}+{len(codex_pilot)}")

    own_r1 = rekey(load_tasks(R1, "sample_id"), mapping[1])
    own_r2 = rekey(load_tasks(R2, "sample_id"), mapping[2])
    own_pilot = load_tasks(PILOT, "sample_id")
    cdx_repeat = rekey(codex_repeat, mapping[1])  # Codex ids are round-1 display IDs
    # Codex saw the same text under the round-1 display id; text equality is verified by the scorer.

    sets = {
        "repeat_round2_30": (own_r2, cdx_repeat),
        "repeat_round1_30": (own_r1, cdx_repeat),
        "pilot_19": (own_pilot, codex_pilot),
        "pooled_49_round2_plus_pilot": ({**own_r2, **own_pilot}, {**cdx_repeat, **codex_pilot}),
    }
    summaries, details = {}, []
    for name, (o, c) in sets.items():
        summaries[name], per = score_set(name, o, c)
        # Disagreement typing is run on the pooled/round-2 view and the pilot, not twice on repeat.
        if name in ("repeat_round2_30", "repeat_round1_30", "pilot_19"):
            for sid in sorted(o):
                row = next(r for r in per if r["sample_id"] == sid)
                for ev in classify(o[sid]["spans"], c[sid]["spans"]):
                    details.append({"set": name, "sample_id": sid, **ev})
                details.append({"set": name, "sample_id": sid, "type": "_sample_summary",
                                "tp": row.get("tp"), "fp": row.get("fp"), "fn": row.get("fn"),
                                "owner_system": o[sid]["address_system"], "codex_system": c[sid]["address_system"]})

    # Disagreement counts for the pooled set (round 2 + pilot).
    pooled_events = [d for d in details if d["set"] in ("repeat_round2_30", "pilot_19") and d["type"] != "_sample_summary"]
    by_type = Counter(d["type"] for d in pooled_events)
    by_pair = Counter(f"{d['owner_label']}->{d['codex_label']}" for d in pooled_events)
    by_type_r1 = Counter(d["type"] for d in details if d["set"] == "repeat_round1_30" and d["type"] != "_sample_summary")
    one_person = json.loads((S4 / "intra_annotator_round2_20261102_all_v1/intra_annotator_report.json")
                            .read_text(encoding="utf-8"))
    summaries["owner_round1_vs_round2_report38"] = {
        "f1_micro": one_person["t0_exact_span"]["micro"], "token_kappa": one_person["t0_token_kappa"]["reason"],
        "t1_agreement": one_person["t1_agreement"]["agreement"], "t1_kappa": one_person["t1_agreement"]["kappa"]["kappa"],
        "source": "intra_annotator_round2_20261102_all_v1/intra_annotator_report.json"}

    # Per-sample table for the question samples: labels and ranges only.
    qrows = []
    for q in QUESTION_SAMPLES:
        sid = mapping[1][q]
        for who, rec in (("owner_r1", own_r1[sid]), ("owner_r2", own_r2[sid]), ("codex", cdx_repeat[sid])):
            qrows.append({"display_id_r1": q, "who": who, "address_system": rec["address_system"],
                          "spans": [[s["start"], s["end"], s["label"], s.get("system")] for s in rec["spans"]]})

    OUT_INTERIM.mkdir(parents=True); OUT_PROC.mkdir(parents=True)
    (OUT_INTERIM / "disagreements.json").write_text(json.dumps(details, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT_INTERIM / "question_samples.json").write_text(json.dumps(qrows, ensure_ascii=False, indent=1), encoding="utf-8")
    result = {
        "run_type": "ann2_human_model_agreement", "metric_version": "s5-ann2-v1",
        "pass_fail_threshold": None, "reference": "owner", "prediction": "codex_blind",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "sets": summaries,
        "disagreement_counts_pooled_round2_plus_pilot": {"by_type": dict(by_type), "by_label_pair": dict(by_pair)},
        "disagreement_counts_repeat_round1": dict(by_type_r1),
        "inputs_sha256": {str(p.relative_to(ROOT)): sha(p) for p in (CODEX, R1, R2, PILOT, MAPPING)},
        "code_sha256": {"scripts/138_ann2_agreement.py": sha(Path(__file__))},
        "limits": ["human-model agreement, not two-human IAA", "49 samples", "guideline v2 (owner) vs v3 (Codex)"],
    }
    (OUT_PROC / "ann2_agreement.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with (OUT_PROC / "summary.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "n", "f1", "ci_lo", "ci_hi", "token_kappa", "t1_agree", "t1_kappa"])
        for n, s in summaries.items():
            if "n_samples" in s:
                w.writerow([n, s["n_samples"], s["f1_micro"]["f1"], *s["f1_ci95_bootstrap_by_sample"],
                            s["token_kappa"].get("kappa"), s["t1"]["agreement"], s["t1"]["kappa"]["kappa"]])
    print(json.dumps({k: (v if k != "sets" else {n: {"f1": s.get("f1_micro"), "ci": s.get("f1_ci95_bootstrap_by_sample"),
          "tk": s.get("token_kappa"), "t1": s.get("t1")} for n, s in v.items()}) for k, v in result.items()
          if k in ("sets", "disagreement_counts_pooled_round2_plus_pilot", "disagreement_counts_repeat_round1")},
          ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
