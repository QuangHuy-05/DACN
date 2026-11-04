"""A14b: post-hoc addendum to A14 (report 46): two-sided comparison of Data 07 and TB729, answer overlap, operating points.

POST-HOC, added after the A14 review (report 47, P0).  It reads only frozen predictions and does not change any A14
number or verdict:

* Data 07: pooled out-of-fold (K = 5, L2) per-row predictions of the runs that A14 reproduced, cluster = MaPhuongXaMoi;
* TB729: A14 predictions, main filter L2-TB, scored rows, cluster = new-ward code of the document.

The counts of both sides are checked against `a14_main.csv` before anything is written.

    python -m scripts.97_run_t2_tb729_posthoc --out-dir data/processed/evaluation/sprint04/t2_tb729_posthoc_20261104_v1
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from src.evaluation import t2_transfer_posthoc as P  # noqa: E402

RUNS = Path("data/processed/evaluation/sprint04")
A14_RUN = RUNS / "t2_tb729_external_20261104_v1"
DATA07 = Path("data/processed/benchmark/07_bidirectional_pairs_verified.csv")
TB_LEAK = "L2-TB"
D07_LEAK = "L2"
CI_SEED = 20261014  # seed of A2 / A14
RESAMPLES = 10_000
DROP_CLUSTER = "00004"  # sensitivity: the Data 07 cluster with 58% of the rows

# TB729 system -> (Data 07 run, system name, k_folds) of the reference used by A14 (`data07_oof_*` of a14_main.csv).
DATA07_SOURCE = {
    "T2-REV2-ABSTAIN": ("t2_reverse_v2_20261103_v1", "T2-REV2-ABSTAIN", None),
    "T2-GEO-GEOM": ("t2_geo_reverse_20261103_v3", "T2-GEO-GEOM", 5),
    "T2-GEO-INDEX+GEOM": ("t2_geo_reverse_20261103_v3", "T2-GEO-INDEX+GEOM", 5),
    "T2-COMBO-CONSENSUS": ("t2_geo_combo_20261104_v1", "T2-COMBO-CONSENSUS", 5),
    "T2-COMBO-CONSENSUS+POINT+HN-AXIS": ("t2_hn_axis_20261104_v2", "T2-COMBO-CONSENSUS+POINT+HN-AXIS", 5),
    "T2-COMBO-VOTE-AXIS": ("t2_hn_axis_20261104_v2", "T2-COMBO-VOTE-AXIS", 5),
    "T2-AXIS-INDEX+GEOM+HN-OVERRIDE": ("t2_hn_axis_20261104_v2", "T2-AXIS-INDEX+GEOM+HN-OVERRIDE", 5),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def jsonl(path: Path):
    if not path.exists():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def outcome(rec: dict) -> str:
    if rec["abstain"]:
        return P.ABSTAIN
    return P.RIGHT if rec["correct"] else P.WRONG


def load_data07(clusters: dict[str, str]) -> dict[str, dict[str, str]]:
    wanted: dict[str, list[tuple[str, int | None, str]]] = {}
    for tb, (run, system, k) in DATA07_SOURCE.items():
        wanted.setdefault(run, []).append((system, k, tb))
    out: dict[str, dict[str, str]] = {tb: {} for tb in DATA07_SOURCE}
    for run, items in wanted.items():
        for rec in jsonl(REPO / RUNS / run / "predictions.jsonl"):
            if rec.get("leak_filter") != D07_LEAK:
                continue
            for system, k, tb in items:
                if rec["system"] == system and rec.get("k_folds") == k:
                    if rec["ID_Node"] in out[tb]:
                        raise ValueError(f"duplicate {rec['ID_Node']} for {system} in {run}")
                    out[tb][rec["ID_Node"]] = outcome(rec)
    for tb, rows in out.items():
        if set(rows) != set(clusters):
            raise ValueError(f"{tb}: Data 07 rows {len(rows)} do not match the 600 benchmark rows")
    return out


def load_tb729() -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    rows = read_csv(REPO / A14_RUN / "tables" / "a14_rows.csv")
    clusters = {r["row_id"]: r["cluster"] for r in rows if r["scored"] == "True"}
    out: dict[str, dict[str, str]] = {tb: {} for tb in DATA07_SOURCE}
    for rec in jsonl(REPO / A14_RUN / "predictions.jsonl"):
        if rec["leak_filter"] == TB_LEAK and rec["scored"] and rec["system"] in out:
            out[rec["system"]][rec["row_id"]] = outcome(rec)
    for tb, r in out.items():
        if set(r) != set(clusters):
            raise ValueError(f"{tb}: TB729 scored rows {len(r)} != {len(clusters)}")
    return out, clusters


def counts(rows: dict[str, str]) -> tuple[int, int, int]:
    a = sum(o != P.ABSTAIN for o in rows.values())
    c = sum(o == P.RIGHT for o in rows.values())
    return a, c, a - c


def units_of(rows: dict[str, str], clusters: dict[str, str], keep=lambda c: True):
    ids = [r for r in sorted(rows) if keep(clusters[r])]
    units = np.array([[float(rows[r] == P.RIGHT), float(rows[r] != P.ABSTAIN)] for r in ids]).reshape(-1, 2)
    return units, [clusters[r] for r in ids]


def check_against_a14(d07: dict, tb: dict) -> list[dict]:
    main = {r["system"]: r for r in read_csv(REPO / A14_RUN / "tables" / "a14_main.csv")
            if r["leak_filter"] == TB_LEAK and r["subset"] == "all scored"}
    checks = []
    for name in DATA07_SOURCE:
        m = main[name]
        for side, got, want in (("data07", counts(d07[name]), (int(m["data07_oof_answered"]), None,
                                                                 int(m["data07_oof_silent"]))),
                                ("tb729", counts(tb[name]), (int(m["answered"]), int(m["correct"]),
                                                             int(m["silent_errors"])))):
            ok = got[0] == want[0] and got[2] == want[2] and (want[1] is None or got[1] == want[1])
            checks.append({"system": name, "side": side, "expected": "/".join("-" if x is None else str(x) for x in want),
                           "observed": "/".join(map(str, got)), "ok": ok})
    return checks


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--resamples", type=int, default=RESAMPLES)
    args = ap.parse_args()
    out = REPO / args.out_dir
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"refuse to overwrite {out}; choose a new --out-dir")
    t0 = time.time()

    bench = read_csv(REPO / DATA07)
    for col in ("ID_Node", "MaPhuongXaMoi"):
        if col not in bench[0]:
            raise SystemExit(f"missing column {col} in {DATA07}")
    d07_clusters = {r["ID_Node"]: r["MaPhuongXaMoi"] for r in bench}
    d07 = load_data07(d07_clusters)
    tb, tb_clusters = load_tb729()
    checks = check_against_a14(d07, tb)
    if not all(c["ok"] for c in checks):
        raise SystemExit("counts differ from a14_main.csv: " + json.dumps([c for c in checks if not c["ok"]]))

    two_sided, points = [], []
    for name in DATA07_SOURCE:
        a7, c7, s7 = counts(d07[name])
        at, ct, st = counts(tb[name])
        for scope, keep in (("all Data 07 clusters", lambda c: True),
                            (f"Data 07 without {DROP_CLUSTER}", lambda c: c != DROP_CLUSTER)):
            ua, ca = units_of(d07[name], d07_clusters, keep)
            ub, cb = units_of(tb[name], tb_clusters)
            res = P.two_sample_cluster_delta(ua, ca, ub, cb, args.resamples, seed=CI_SEED)
            e7, n7 = int(ua[:, 1].sum() - ua[:, 0].sum()), int(ua[:, 1].sum())
            two_sided.append({
                "system": name, "data07_scope": scope,
                "data07_answered": n7, "data07_silent": e7,
                "data07_accuracy": round((n7 - e7) / n7, 6) if n7 else None,
                "tb729_answered": at, "tb729_silent": st, "tb729_accuracy": round(ct / at, 6) if at else None,
                "delta": None if res["estimate"] is None else round(res["estimate"], 6),
                "delta_ci_low": None if res["ci_low"] is None else round(res["ci_low"], 6),
                "delta_ci_high": None if res["ci_high"] is None else round(res["ci_high"], 6),
                "nonfinite_resamples": res["n_nonfinite_resamples"],
                "clusters_data07": res["n_clusters_a"], "clusters_tb729": res["n_clusters_b"],
                "two_sided_verdict": P.two_sided_verdict(res["ci_low"], res["ci_high"]),
                "fisher_p_naive": round(P.fisher_exact_two_sided(e7, n7, st, at), 6),
            })
        for ds, (a, c, s), n in (("Data 07 (OOF K=5, L2)", (a7, c7, s7), len(d07[name])),
                                 ("TB729 (L2-TB)", (at, ct, st), len(tb[name]))):
            points.append({"system": name, "dataset": ds, "rows": n, "answered": a, "silent_errors": s,
                           "coverage": round(a / n, 6), "risk": round(s / a, 6) if a else None,
                           "silent_per_row": round(s / n, 6)})

    ov = P.answer_overlap(tb)
    union_rows = [{"row_id": r, "cluster": tb_clusters[r],
                   "answered_by": sum(tb[s][r] != P.ABSTAIN for s in tb),
                   "wrong_by": sum(tb[s][r] == P.WRONG for s in tb),
                   "right_by": sum(tb[s][r] == P.RIGHT for s in tb)} for r in ov["union_answered"]]
    summary = {"systems": len(tb), "union_answered_rows": len(ov["union_answered"]),
               "union_answered_clusters": len({tb_clusters[r] for r in ov["union_answered"]}),
               "union_wrong_rows": len(ov["union_wrong"]), "wrong_rows_by_system": ov["wrong_rows_by_system"],
               "rows_right_for_some_wrong_for_other": sum(1 for u in union_rows if u["wrong_by"] and u["right_by"])}

    out.mkdir(parents=True)
    (out / "tables").mkdir()
    write_csv(out / "tables" / "a14b_two_sided.csv", two_sided)
    write_csv(out / "tables" / "a14b_operating_points.csv", points)
    write_csv(out / "tables" / "a14b_union_rows.csv", union_rows)
    write_csv(out / "tables" / "a14b_overlap_pairs.csv", ov["pairs"])
    write_csv(out / "tables" / "a14b_reproduction.csv", checks)
    (out / "metrics.json").write_text(json.dumps({"overlap": summary, "two_sided": two_sided}, ensure_ascii=False,
                                                 indent=2), encoding="utf-8")
    inputs = [DATA07, A14_RUN / "tables" / "a14_rows.csv", A14_RUN / "tables" / "a14_main.csv",
              A14_RUN / "predictions.jsonl", *sorted({RUNS / r / "predictions.jsonl" for r, _, _ in DATA07_SOURCE.values()})]
    manifest = {
        "package": "A14b", "status": "POST_HOC", "stage": "completed", "rule_version": P.RULE_VERSION,
        "purpose": "addendum to A14 after review (report 47, P0); does not change the declared A14 verdicts",
        "comparison": "two-sample cluster bootstrap of accuracy-when-answered Data 07 minus TB729; clusters of each set "
                      "resampled independently; percentile CI; DATA07_HIGHER when the CI is above 0",
        "sensitivity": f"Data 07 without cluster {DROP_CLUSTER}",
        "reference_only": "Fisher exact two-sided on (errors, answered); ignores clusters",
        "resamples": args.resamples, "seed": CI_SEED, "data07_leak_filter": D07_LEAK, "tb729_leak_filter": TB_LEAK,
        "data07_source": {k: {"run": r, "system": s, "k_folds": kf} for k, (r, s, kf) in DATA07_SOURCE.items()},
        "gold_check": "TB729 rows answered by any system checked by the owner, 41/41 correct (report 46, 3a)",
        "inputs": {str(p): sha256(REPO / p) for p in inputs},
        "outputs": {str(p.relative_to(out)): sha256(p) for p in sorted(out.rglob("*")) if p.is_file()},
        "seconds": round(time.time() - t0, 1),
    }
    (out / "run_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    for r in two_sided:
        print(r["system"], r["data07_scope"], r["delta"], r["delta_ci_low"], r["delta_ci_high"],
              r["two_sided_verdict"], r["fisher_p_naive"])


if __name__ == "__main__":
    main()
