"""A5b: T3 rule baseline with PhoBERT-CRF components (declaration: docs/sprints/sprint_05/37).

    python scripts/136_t3_pcrf.py prepare   # unique old/new strings of the A5 pairs -> interim input
    (run scripts/136a_t3_pcrf_spans.py with the neural runtime)
    python scripts/136_t3_pcrf.py score     # apply the unchanged A5 rule, write counts only

Pairs, strings and spans stay in data/interim/sprint05/a5b/; the public output holds counts and rates only.
"""
import argparse
import csv
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.s5_t3_pcrf import combine_fields, spans_to_fields
from src.evaluation.s5_t3_rules import DIFFERENT, MATCH, TYPES, UNKNOWN, counts, decide, rates
from src.evaluation.stats import cluster_bootstrap_ci
from src.evaluation.t2_lookup import T2Table

A5_PAIRS = ROOT / "data/interim/sprint05/a5/pair_results.csv"
A5_METRICS = ROOT / "data/processed/evaluation/sprint05/a5_t3_rules_20261122_v1/metrics.csv"
PRIVATE = ROOT / "data/interim/sprint05/a5b"
GAZETTEER = ROOT / "data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2"
DECLARATION = ROOT / "docs/sprints/sprint_05/37_a5b_declaration.md"
OUT = ROOT / "data/processed/evaluation/sprint05/a5b_t3_pcrf_20261125_v1"
B, SEED = 10_000, 20261014
OLD_NEED, NEW_NEED = ('province', 'district', 'ward', 'house', 'street'), ('province', 'ward', 'house', 'street')


def sha_text(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, records, fields):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def prepare():
    PRIVATE.mkdir(parents=True, exist_ok=True)
    texts = {}
    for r in read(A5_PAIRS):
        for t in (r["old_text"], r["new_text"]):
            texts[sha_text(t)] = t
    with (PRIVATE / "pcrf_input.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for k, t in sorted(texts.items()):
            f.write(json.dumps({"key": k, "text": t}, ensure_ascii=False) + "\n")
    print("unique strings", len(texts))


def classify(table, old, new):
    return decide(table, old, new)


def metrics_block(rows):
    c = counts(rows)
    return dict(c, **rates(c))


def ci_rows(rows, system):
    """Cluster bootstrap (source + old row) of precision, recall, F1, unknown rate on all pairs."""
    units = np.array([[r["gold"] == MATCH, r[system] == MATCH, r["gold"] == DIFFERENT and r[system] == MATCH,
                       r[system] == UNKNOWN] for r in rows], dtype=float)
    clusters = [f"{r['source']}|{r['old_row']}" for r in rows]

    def stat(name):
        def fn(u):
            tp = (u[:, 0] * u[:, 1]).sum()
            fp = u[:, 2].sum()
            fn_ = (u[:, 0] * (1 - u[:, 1])).sum()
            if name == "unknown_rate": return u[:, 3].mean()
            den = {"precision": tp + fp, "recall": tp + fn_, "f1": 2 * tp + fp + fn_}[name]
            num = tp if name != "f1" else 2 * tp
            return num / den if den else float("nan")
        return fn
    out = []
    for name in ("precision", "recall", "f1", "unknown_rate"):
        r = cluster_bootstrap_ci(stat(name), units, clusters, B, seed=SEED)
        out.append(dict(system=system, metric=name, estimate=r.get("estimate"), ci_low=r.get("ci_low"),
                        ci_high=r.get("ci_high"), n_clusters=r.get("n_clusters"), status=r.get("status")))
    return out


def score(output):
    if output.exists():
        raise FileExistsError("Output already exists; refuse overwrite")
    table = T2Table.load(GAZETTEER)
    spans = {}
    for line in (PRIVATE / "pcrf_spans.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            spans[rec["key"]] = rec
    pairs = read(A5_PAIRS)
    status = Counter()
    rows = []
    for r in pairs:
        side = {}
        for name, text_key in (("old", "old_text"), ("new", "new_text")):
            rec = spans[sha_text(r[text_key])]
            status[rec["status"]] += 1
            side[name] = spans_to_fields(r[text_key], rec["spans"])
        heur = dict(old=json.loads(r["old_fields"]), new=json.loads(r["new_fields"]))
        pcrf_pred, pcrf_reason = decide(table, side["old"], side["new"])
        comb_pred, comb_reason = decide(table, combine_fields(side["old"], heur["old"]),
                                        combine_fields(side["new"], heur["new"]))
        rows.append(dict(r, heur=r["prediction"], heur_reason=r["reason"], pcrf=pcrf_pred, pcrf_reason=pcrf_reason,
                         comb=comb_pred, comb_reason=comb_reason,
                         pcrf_old_missing="|".join(k for k in OLD_NEED if not side["old"][k]),
                         pcrf_new_missing="|".join(k for k in NEW_NEED if not side["new"][k])))
    output.mkdir(parents=True)
    keep = ["pair_id", "kind", "source", "gold", "heur", "heur_reason", "pcrf", "pcrf_reason", "comb", "comb_reason",
            "pcrf_old_missing", "pcrf_new_missing"]
    write_csv(PRIVATE / "pair_results_pcrf.csv", rows, list(rows[0]))
    systems = ("heur", "pcrf", "comb")
    sources = sorted({r["source"] for r in rows})
    kinds = ("pos",) + TYPES
    metrics, by_kind, by_source_kind = [], [], []
    for sysname in systems:
        view = [dict(r, prediction=r[sysname]) for r in rows]
        for group, subset in [("ALL", view)] + [(s, [r for r in view if r["source"] == s]) for s in sources]:
            metrics.append(dict(system=sysname, group=group, **metrics_block(subset)))
        for k in kinds:
            sub = [r for r in view if r["kind"] == k]
            by_kind.append(dict(system=sysname, kind=k, n=len(sub),
                                matched=sum(r["prediction"] == MATCH for r in sub),
                                separated=sum(r["prediction"] == DIFFERENT for r in sub),
                                unknown=sum(r["prediction"] == UNKNOWN for r in sub)))
        for s in sources:
            for k in kinds:
                sub = [r for r in view if r["source"] == s and r["kind"] == k]
                by_source_kind.append(dict(system=sysname, source=s, kind=k, n=len(sub),
                                           matched=sum(r["prediction"] == MATCH for r in sub),
                                           separated=sum(r["prediction"] == DIFFERENT for r in sub),
                                           unknown=sum(r["prediction"] == UNKNOWN for r in sub)))
    write_csv(output / "metrics.csv", metrics, list(metrics[0]))
    write_csv(output / "by_pair_kind.csv", by_kind, list(by_kind[0]))
    write_csv(output / "by_source_kind.csv", by_source_kind, list(by_source_kind[0]))
    reasons = Counter((s, r["kind"] == "pos", r[s], r[s + "_reason"]) for r in rows for s in systems)
    write_csv(output / "reasons.csv", [dict(system=s, positive=p, prediction=pr, reason=q, count=n)
                                       for (s, p, pr, q), n in sorted(reasons.items())],
              ["system", "positive", "prediction", "reason", "count"])
    missing = Counter()
    for r in rows:
        for part, col in (("old", "pcrf_old_missing"), ("new", "pcrf_new_missing")):
            for k in r[col].split("|") if r[col] else []:
                missing[(r["kind"] == "pos", part, k)] += 1
    write_csv(output / "pcrf_missing_fields.csv", [dict(positive=p, side=s, field=k, count=n)
                                                   for (p, s, k), n in sorted(missing.items())],
              ["positive", "side", "field", "count"])
    cis = [x for s in systems for x in ci_rows(rows, s)]
    write_csv(output / "bootstrap_ci.csv", cis, list(cis[0]))
    manifest = dict(status="MEASURED_ONCE_ON_USED_SETS", created_utc=datetime.now(timezone.utc).isoformat(),
                    bootstrap=dict(B=B, seed=SEED, cluster="source|old_row"), pairs=len(rows),
                    span_status=dict(status), declaration_sha256=sha_file(DECLARATION),
                    a5_pairs_sha256=sha_file(A5_PAIRS), a5_metrics_sha256=sha_file(A5_METRICS),
                    pcrf_spans_sha256=sha_file(PRIVATE / "pcrf_spans.jsonl"),
                    private_results_sha256=sha_file(PRIVATE / "pair_results_pcrf.csv"),
                    code_sha256={str(p.relative_to(ROOT)): sha_file(p) for p in
                                 (Path(__file__).resolve(), ROOT / "src/evaluation/s5_t3_pcrf.py",
                                  ROOT / "src/evaluation/s5_t3_rules.py")})
    (output / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(status=dict(status), overall={m["system"]: {k: m[k] for k in ("precision", "recall", "f1", "unknown_rate")}
                                                       for m in metrics if m["group"] == "ALL"}), ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("prepare", "score"))
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    prepare() if args.step == "prepare" else score(args.output)
