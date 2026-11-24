"""Compare three T2 operating modes M1/M2/M3 from frozen answers (declaration 35). No system or model is run.

WSL:  python -B scripts/135_compare_modes.py
Reads row-level frozen answers from data/interim/sprint05 (gitignored); writes counts only to
data/processed/evaluation/sprint05/modes_20261124_v1/.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import s5_modes as M  # noqa: E402
from src.evaluation.s5_cv1 import informative  # noqa: E402

S1 = REPO / "data/interim/sprint05/s1/development_v7"
CV1 = REPO / "data/interim/sprint05/cv1"
LLM1 = REPO / "data/interim/sprint05/llm1"
OUT = REPO / "data/processed/evaluation/sprint05/modes_20261124_v1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify() -> dict:
    s1m, cvm, lm = load(S1 / "answers_manifest.json"), load(CV1 / "answers_manifest.json"), load(LLM1 / "decisions_manifest_v1.json")
    checks = {
        "s1_answers": (sha(S1 / "answers_without_gold.json"), s1m["answer_sha256"]),
        "cv1_answers": (sha(CV1 / "answers_without_gold.json"), cvm["answer_sha256"]),
        "cv1_frozen_s1": (cvm["frozen_s1_sha256"], s1m["answer_sha256"]),
        "cv1_metrics": (sha(CV1 / "metrics.json"), (CV1 / "metrics.json.sha256").read_text().strip()),
        "llm1_decisions": (sha(LLM1 / "decisions_v1.jsonl"), lm["decisions_sha256"]),
    }
    bad = [k for k, (a, b) in checks.items() if a != b]
    if bad:
        raise SystemExit("SHA mismatch: " + ", ".join(bad))
    return {k: v[0] for k, v in checks.items()}


def main() -> int:
    hashes = verify()
    cv1_rows = load(CV1 / "answers_without_gold.json")["rows"]
    s1_rows = {(r["dataset"], r["row_id"]): r for r in load(S1 / "answers_without_gold.json")["rows"]}
    gold_rows = {(r["dataset"], r["row_id"]): r for r in load(S1 / "scored_rows.json")}
    cv1_keys = [(r["dataset"], r["row_id"]) for r in cv1_rows]
    if len(set(cv1_keys)) != 2476 or set(cv1_keys) != set(gold_rows) or set(cv1_keys) != set(s1_rows):
        raise SystemExit("row universes differ between S1, CV1 and labels")
    for r in cv1_rows:  # CV1 baseline must be the frozen S1 v6 answer
        if r["base"] != s1_rows[(r["dataset"], r["row_id"])]["v6"]:
            raise SystemExit("CV1 base differs from S1 v6: " + r["row_id"])
    vrag = {}
    for line in (LLM1 / "decisions_v1.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if d["variant"] == "rag" and d["source"] in M.SOURCES and d["answer"] is not None:
            vrag[(d["source"], d["row_id"])] = d["answer"]
    if not set(vrag) <= set(cv1_keys):
        raise SystemExit("V-RAG rows outside the development universe")
    rows, vrag_filled = [], 0
    for r in cv1_rows:
        key = (r["dataset"], r["row_id"])
        ans = vrag.get(key)
        if ans is not None and informative(r["base"]):
            raise SystemExit("V-RAG answer on a row that already has base information: " + r["row_id"])
        modes = M.build_modes(r, ans)
        vrag_filled += modes["M3"] != modes["M2"]
        rows.append({"dataset": r["dataset"], "row_id": r["row_id"], "cluster": r["cluster"], "k": r["k"],
                     "gold": gold_rows[key]["gold"], "modes": modes})
    # Cross-check M2 against the scored CV1 metrics, and the never-overwrite invariant.
    cvm = load(CV1 / "metrics.json")["by_source"]
    for s in M.SOURCES:
        m = M.summarize([r for r in rows if r["dataset"] == s], "M2", with_ci=False)
        if (m["informative"], m["single"], m["correct"]) != (
                cvm[s]["coverage_after_h1_h2"]["informative"], cvm[s]["accuracy_after"]["single"],
                cvm[s]["accuracy_after"]["correct"]):
            raise SystemExit("M2 differs from CV1 metrics for " + s)
    for r, c in zip(rows, cv1_rows):
        for mode in M.MODES:
            if informative(c["base"]) and r["modes"][mode] != c["base"]:
                raise SystemExit("mode overwrote an existing answer: " + r["row_id"])
    results = {mode: M.evaluate_mode(rows, mode) for mode in M.MODES}
    conds = {mode: M.conditions(results[mode]) for mode in M.MODES}
    summary = {mode: {"coverage": results[mode]["pooled"]["coverage"], "spread": results[mode]["accuracy_spread"],
                      "eligible": conds[mode]["eligible"]} for mode in M.MODES}
    selection = M.select_mode(summary)
    out = {"stage": "MODES_SCORED", "rule": M.RULE,
           "bootstrap": {"resamples": M.BOOTSTRAP, "seed": M.SEED, "cluster": "dataset:new ward code"},
           "input_sha256": hashes, "rows": len(rows),
           "vrag": {"answered_on_five_sources": len(vrag), "filled_in_m3": vrag_filled},
           "modes": results, "conditions": conds, "selection": selection,
           "note": "Development evidence; five sources were used to develop the system. Counts only."}
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "modes_counts.json"
    target.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "modes_counts.json.sha256").write_text(sha(target) + "\n", encoding="utf-8")
    print(json.dumps({"selection": selection, "conditions": conds, "vrag": out["vrag"]}, ensure_ascii=False, indent=1))
    for mode in M.MODES:
        p = results[mode]["pooled"]
        print(mode, {k: p[k] for k in ("coverage", "accuracy", "set_hit_rate", "wrong", "U", "g_mean")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
