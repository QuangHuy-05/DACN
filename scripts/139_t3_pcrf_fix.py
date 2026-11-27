"""A5c: house-number fix for PhoBERT-CRF in T3 rules (declaration: docs/sprints/sprint_05/42).

    python scripts/139_t3_pcrf_fix.py stats   # label-free count of Ngo/Hem span shapes (stdout)
    python scripts/139_t3_pcrf_fix.py score   # A5c on the A5 pairs; counts only in the public output

Strings and spans stay in data/interim/sprint05/a5b/. The stats step reads no pair labels.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.s5_t3_pcrf import combine_fields
from src.evaluation.s5_t3_pcrf_fix import alley_span_kind, spans_to_fields_fixed
from src.evaluation.s5_t3_rules import DIFFERENT, MATCH, TYPES, UNKNOWN, decide
from src.evaluation.t2_lookup import T2Table

_spec = importlib.util.spec_from_file_location("a5b136", ROOT / "scripts/136_t3_pcrf.py")
a5b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a5b)

PRIVATE = a5b.PRIVATE
DECLARATION = ROOT / "docs/sprints/sprint_05/42_a5c_declaration.md"
OUT = ROOT / "data/processed/evaluation/sprint05/a5c_t3_fix_20261127_v1"
GATE_MIN_SPANS = 100


def load_spans():
    spans = {}
    for line in (PRIVATE / "pcrf_spans.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            spans[rec["key"]] = rec
    return spans


def stats(output):
    spans = load_spans()
    texts = {}
    for line in (PRIVATE / "pcrf_input.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            texts[r["key"]] = r["text"]
    shape, position, strings = Counter(), Counter(), Counter()
    total = 0
    for key, rec in spans.items():
        sp = sorted(rec["spans"], key=lambda s: (s["start"], s["end"]))
        has_house = any(s["label"] == "SoNha" for s in sp)
        alley = [s for s in sp if s["label"] == "Ngo/Hem"]
        strings["strings"] += 1
        strings["with_SoNha"] += has_house
        strings["with_NgoHem"] += bool(alley)
        strings["no_SoNha_with_NgoHem"] += (not has_house and bool(alley))
        for i, s in enumerate(alley):
            total += 1
            kind = alley_span_kind(texts[key][s["start"]:s["end"]])
            shape[kind] += 1
            pos = "head" if s["start"] == 0 else ("after_alley_span" if i > 0 else "later")
            position[(kind, pos, "string_has_SoNha" if has_house else "string_no_SoNha")] += 1
    print("Ngo/Hem spans", total, dict(shape), dict(strings))
    if output is not None:
        output.mkdir(parents=True, exist_ok=True)
        a5b.write_csv(output / "ngohem_shape_counts.csv",
                      [dict(kind=k, pos=p, sonha=h, count=n) for (k, p, h), n in sorted(position.items())],
                      ["kind", "pos", "sonha", "count"])
        a5b.write_csv(output / "ngohem_totals.csv",
                      [dict(item=k, count=n) for k, n in list(shape.items()) + list(strings.items()) + [("ngohem_spans", total)]],
                      ["item", "count"])
    return total, shape, position, strings


def score(output):
    if output.exists():
        raise FileExistsError("Output already exists; refuse overwrite")
    total, *_ = stats(None)
    if total < GATE_MIN_SPANS:
        print("GATE_FAIL", total)
        return
    table = T2Table.load(a5b.GAZETTEER)
    spans = load_spans()
    status = Counter()
    rows = []
    for r in a5b.read(a5b.A5_PAIRS):
        side = {}
        for name, key in (("old", "old_text"), ("new", "new_text")):
            rec = spans[a5b.sha_text(r[key])]
            status[rec["status"]] += 1
            side[name] = spans_to_fields_fixed(r[key], rec["spans"])
        heur = dict(old=json.loads(r["old_fields"]), new=json.loads(r["new_fields"]))
        fix_pred, fix_reason = decide(table, side["old"], side["new"])
        comb_pred, comb_reason = decide(table, combine_fields(side["old"], heur["old"]),
                                        combine_fields(side["new"], heur["new"]))
        rows.append(dict(r, heur=r["prediction"], fix=fix_pred, fix_reason=fix_reason, comb=comb_pred,
                         comb_reason=comb_reason,
                         fix_old_missing="|".join(k for k in a5b.OLD_NEED if not side["old"][k]),
                         fix_new_missing="|".join(k for k in a5b.NEW_NEED if not side["new"][k])))
    # A5b results on the same pairs (private file written by script 136)
    prev = {r["pair_id"]: r for r in a5b.read(PRIVATE / "pair_results_pcrf.csv")}
    for r in rows:
        r["pcrf"] = prev[r["pair_id"]]["pcrf"]
        r["pcrf_comb"] = prev[r["pair_id"]]["comb"]
    output.mkdir(parents=True)
    a5b.write_csv(PRIVATE / "pair_results_fix.csv", rows, list(rows[0]))
    systems = ("heur", "pcrf", "pcrf_comb", "fix", "comb")
    sources = sorted({r["source"] for r in rows})
    kinds = ("pos",) + TYPES
    metrics, by_kind, by_source_kind = [], [], []
    for sysname in systems:
        view = [dict(r, prediction=r[sysname]) for r in rows]
        for group, subset in [("ALL", view)] + [(s, [r for r in view if r["source"] == s]) for s in sources]:
            metrics.append(dict(system=sysname, group=group, **a5b.metrics_block(subset)))
        for k in kinds:
            sub = [r for r in view if r["kind"] == k]
            by_kind.append(dict(system=sysname, kind=k, n=len(sub), matched=sum(r["prediction"] == MATCH for r in sub),
                                separated=sum(r["prediction"] == DIFFERENT for r in sub),
                                unknown=sum(r["prediction"] == UNKNOWN for r in sub)))
        for s in sources:
            for k in kinds:
                sub = [r for r in view if r["source"] == s and r["kind"] == k]
                by_source_kind.append(dict(system=sysname, source=s, kind=k, n=len(sub),
                                           matched=sum(r["prediction"] == MATCH for r in sub),
                                           separated=sum(r["prediction"] == DIFFERENT for r in sub),
                                           unknown=sum(r["prediction"] == UNKNOWN for r in sub)))
    a5b.write_csv(output / "metrics.csv", metrics, list(metrics[0]))
    a5b.write_csv(output / "by_pair_kind.csv", by_kind, list(by_kind[0]))
    a5b.write_csv(output / "by_source_kind.csv", by_source_kind, list(by_source_kind[0]))
    reasons = Counter((s, r["kind"] == "pos", r[s], r[s + "_reason"]) for r in rows for s in ("fix", "comb"))
    a5b.write_csv(output / "reasons.csv", [dict(system=s, positive=p, prediction=pr, reason=q, count=n)
                                           for (s, p, pr, q), n in sorted(reasons.items())],
                  ["system", "positive", "prediction", "reason", "count"])
    missing = Counter()
    for r in rows:
        for part, col in (("old", "fix_old_missing"), ("new", "fix_new_missing")):
            for k in r[col].split("|") if r[col] else []:
                missing[(r["kind"] == "pos", part, k)] += 1
    a5b.write_csv(output / "fix_missing_fields.csv", [dict(positive=p, side=s, field=k, count=n)
                                                      for (p, s, k), n in sorted(missing.items())],
                  ["positive", "side", "field", "count"])
    cis = [x for s in systems for x in a5b.ci_rows(rows, s)]
    a5b.write_csv(output / "bootstrap_ci.csv", cis, list(cis[0]))
    stats(output)
    manifest = dict(status="MEASURED_ONCE_ON_USED_SETS", created_utc=datetime.now(timezone.utc).isoformat(),
                    bootstrap=dict(B=a5b.B, seed=a5b.SEED, cluster="source|old_row"), pairs=len(rows),
                    span_status=dict(status), declaration_sha256=a5b.sha_file(DECLARATION),
                    pcrf_spans_sha256=a5b.sha_file(PRIVATE / "pcrf_spans.jsonl"),
                    private_results_sha256=a5b.sha_file(PRIVATE / "pair_results_fix.csv"),
                    code_sha256={str(p.relative_to(ROOT)): a5b.sha_file(p) for p in
                                 (Path(__file__).resolve(), ROOT / "src/evaluation/s5_t3_pcrf_fix.py")})
    (output / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({m["system"]: {k: m[k] for k in ("precision", "recall", "f1", "unknown_rate")}
                      for m in metrics if m["group"] == "ALL"}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("stats", "score"))
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    stats(None) if args.step == "stats" else score(args.output)
