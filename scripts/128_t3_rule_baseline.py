"""A5: conservative T3 rule baseline on positive/negative old-new pairs (declaration: docs/sprints/sprint_05/20).

Pairs and per-row results stay in data/interim/sprint05/a5/ (addresses); the public output holds counts only.
"""
import argparse
import csv
from collections import Counter
from datetime import datetime, timezone
import importlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation import t1_pipeline as P
from src.evaluation import t2_external_bank as K
from src.evaluation.leak_guard import normalize_for_overlap
from src.evaluation.s5_t3_rules import (DIFFERENT, MATCH, TYPES, UNKNOWN, allocate, counts, decide,
                                        eligible_pairs, parse, rates, select)
from src.evaluation.t2_lookup import T2Table

S121 = importlib.import_module("scripts.121_run_t2_s3")
SEED = 20261122
ANN = ROOT / "data/interim/annotation/sprint04"
SETS = {"tb729": ANN / "tb729_candidates_20261019_v2/candidates.csv", "a15": ANN / "bank_branches_s4_v1/candidates.csv",
        "a19": ANN / "bank2_branches_s4_v1/candidates.csv", "a24": ANN / "bank3_reserve_s4_v1/candidates.csv",
        "c1": ANN / "c1_rural_s4_v1/candidates.csv", "s3": ROOT / "data/interim/sprint05/s3/candidates.csv"}
DEV_ROWS = ROOT / "data/interim/sprint05/s1/development_v7/scored_rows.json"
S3_ROWS = ROOT / "data/interim/sprint05/s3/scored_rows_v1.json"
DECLARATION = ROOT / "docs/sprints/sprint_05/20_a5_declaration.md"
GAZETTEER = ROOT / "data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2"
OUT = ROOT / "data/processed/evaluation/sprint05/a5_t3_rules_20261122_v1"
PRIVATE = ROOT / "data/interim/sprint05/a5"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, records, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def load_items(table):
    dev = json.loads(DEV_ROWS.read_text(encoding="utf-8"))
    s3 = json.loads(S3_ROWS.read_text(encoding="utf-8"))["PRIMARY-v3"]
    wanted = {name: {r["row_id"] for r in dev if r["dataset"] == name} for name in SETS if name != "s3"}
    wanted["s3"] = {r["row_id"] for r in s3}
    items, missing = [], Counter()
    for name, path in SETS.items():
        tb = name == "tb729"
        new_col, old_col = ("new_address_part", "old_address_part") if tb else ("new_text", "old_text")
        found = set()
        for row in read(path):
            if row["row_id"] not in wanted[name]: continue
            found.add(row["row_id"])
            old, new = row[old_col].strip(), row[new_col].strip()
            if not old or not new:
                missing[name] += 1
                continue
            q, p, cands, reason, code, _ = S121.new_site(table, new, tb=tb)
            gold, po, _ = S121.old_site(table, old)
            items.append(dict(source=name, row_id=row["row_id"], old_text=old, new_text=new,
                              old_norm=normalize_for_overlap(old), new_norm=normalize_for_overlap(new),
                              code=code or "", street=K.street_cmp_key(p.street), house=K.house_key(p.house),
                              old_key="|".join(gold.key) if gold.status == "RESOLVED" else ""))
        if found != wanted[name]:
            raise ValueError(f"scored rows not found in candidates: {name}")
    return items, missing


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--heur-repo", type=Path, default=ROOT, help="repo holding byte-exact locked HEUR-JW resources")
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--private-output", type=Path, default=PRIVATE)
    args = parser.parse_args()
    if args.output.exists() or args.private_output.exists():
        raise FileExistsError("Output already exists; refuse overwrite")
    table = T2Table.load(GAZETTEER)
    heur = P.load_locked_heur(args.heur_repo)
    items, missing = load_items(table)
    positives = [dict(pair_id=f"P{index:05d}", kind="pos", source=x["source"], old_idx=index, new_idx=index)
                 for index, x in enumerate(items)]
    eligible = eligible_pairs(items)
    capacity = {t: sum(len(v) for v in eligible[t].values()) for t in TYPES}
    quota, shortfall = allocate(len(positives), capacity)
    chosen = select(eligible, quota, random.Random(SEED))
    pairs = list(positives)
    for t in TYPES:
        for i, j in chosen[t]:
            pairs.append(dict(pair_id=f"N{t}{len(pairs):05d}", kind=t, source=items[i]["source"], old_idx=i, new_idx=j))
    cache = {}

    def parsed(text):
        if text not in cache: cache[text] = parse(heur, text)
        return cache[text]

    rows = []
    for pair in pairs:
        old, new = items[pair["old_idx"]], items[pair["new_idx"]]
        (fo, so), (fn, sn) = parsed(old["old_text"]), parsed(new["new_text"])
        prediction, reason = decide(table, fo, fn)
        rows.append(dict(pair, gold=MATCH if pair["kind"] == "pos" else DIFFERENT, prediction=prediction, reason=reason,
                         old_row=old["row_id"], new_row=new["row_id"], old_text=old["old_text"], new_text=new["new_text"],
                         old_fields=json.dumps(fo, ensure_ascii=False), new_fields=json.dumps(fn, ensure_ascii=False)))
    args.output.mkdir(parents=True)
    args.private_output.mkdir(parents=True)
    private_fields = list(rows[0])
    write_csv(args.private_output / "pair_results.csv", rows, private_fields)
    sources = sorted(SETS)
    kinds = ("pos",) + TYPES
    pair_counts = [dict(source=s, kind=k, count=sum(r["source"] == s and r["kind"] == k for r in rows))
                   for s in sources for k in kinds]
    write_csv(args.output / "pair_counts.csv", pair_counts, ["source", "kind", "count"])
    overall = counts(rows)
    summary = [dict(group="ALL", **overall, **rates(overall))]
    for s in sources:
        c = counts([r for r in rows if r["source"] == s])
        summary.append(dict(group=s, **c, **rates(c)))
    write_csv(args.output / "metrics.csv", summary, list(summary[0]))
    by_kind = []
    for k in kinds:
        subset = [r for r in rows if r["kind"] == k]
        c = counts(subset)
        by_kind.append(dict(kind=k, n=c["n"], false_match=c["fp"], separated=c["correct_negative"] if k != "pos" else c["separated_positive"],
                            unknown=c["unknown"], matched=c["tp"] if k == "pos" else c["fp"]))
    write_csv(args.output / "by_pair_kind.csv", by_kind, list(by_kind[0]))
    by_source_kind = []
    for s in sources:
        for k in kinds:
            subset = [r for r in rows if r["source"] == s and r["kind"] == k]
            c = counts(subset)
            by_source_kind.append(dict(source=s, kind=k, n=c["n"], matched=sum(r["prediction"] == MATCH for r in subset),
                                       separated=sum(r["prediction"] == DIFFERENT for r in subset), unknown=c["unknown"]))
    write_csv(args.output / "by_source_kind.csv", by_source_kind, list(by_source_kind[0]))
    reasons = Counter((r["kind"], r["prediction"], r["reason"]) for r in rows)
    write_csv(args.output / "reasons.csv", [dict(kind=k, prediction=p, reason=q, count=n) for (k, p, q), n in sorted(reasons.items())],
              ["kind", "prediction", "reason", "count"])
    manifest = dict(status="MEASURED_ONCE_ON_USED_SETS", created_utc=datetime.now(timezone.utc).isoformat(), seed=SEED,
                    declaration_sha256=P.sha256_file(DECLARATION), positives=len(positives), dropped_missing_text=dict(missing),
                    capacity=capacity, quota=quota, shortfall=shortfall, overall=dict(overall, **rates(overall)),
                    input_sha256={n: P.sha256_file(p) for n, p in SETS.items()} | {"dev_rows": P.sha256_file(DEV_ROWS),
                                                                                  "s3_rows": P.sha256_file(S3_ROWS)},
                    private_results_sha256=P.sha256_file(args.private_output / "pair_results.csv"),
                    code_sha256={str(p.relative_to(ROOT)): P.sha256_file(p) for p in
                                 (Path(__file__).resolve(), ROOT / "src/evaluation/s5_t3_rules.py")},
                    note="HEUR-JW resources read from --heur-repo because the Windows worktree has CRLF-altered gazetteer JSON.")
    (args.output / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(dict(pairs=len(rows), capacity=capacity, quota=quota, shortfall=shortfall, dropped=dict(missing),
                          overall=manifest["overall"]), ensure_ascii=False))


if __name__ == "__main__":
    main()
