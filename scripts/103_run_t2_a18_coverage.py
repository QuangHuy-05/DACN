"""A18: coverage-priority T2 new -> old (report 55: H3 coverage objective, H4 set answers, H2 union new-ward polygons).

Base = the A17 systems (GADM type-free polygons + street rewrite, B1 for village rows).  One process per
(configuration, dataset), then a summary:

    python -m scripts.103_run_t2_a18_coverage --config ref   --dataset tb729   # also writes Data 07 outcomes
    python -m scripts.103_run_t2_a18_coverage --config ref   --dataset bank
    ... configs: ref, h3r10, h3r05, h2, full (= h3r10 + h2)
    python -m scripts.103_run_t2_a18_coverage --summarise --out-dir data/processed/evaluation/sprint04/t2_a18_coverage_20261109_v1

Data 07: out-of-fold K = 5 (L2) under the configuration's selection objective.  TB729 and A15 are DEVELOPMENT sets
(A15 was used by report 49); nothing here is an external test.  Set answers (H4) are reported for every
configuration and never counted as single answers.  Per-row outcomes stay in data/interim; data/processed gets counts.
"""
from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import re
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S102 = importlib.import_module("scripts.102_run_t2_a17_pipeline_fixes")
S95, GS, RR, X, V, G, C, H, F, PS, P = (S102.S95, S102.GS, S102.RR, S102.X, S102.V, S102.G, S102.C, S102.H, S102.F,
                                        S102.PS, S102.P)

from src.evaluation import t2_a18_coverage as A  # noqa: E402

WORK = Path("data/interim/evaluation/a18_coverage_20261109")
CONFIGS = {"ref": (None, False), "h3r10": (0.10, False), "h3r05": (0.05, False), "h2": (None, True),
           "full": (0.10, True)}
A17_FIXES = {"gadm", "rewrite"}
B1_SYSTEMS = (G.SYS_INDEX_GEOM, C.SYS_VOTE + H.AXIS_SUFFIX)
MAIN = "L2-TB"


def set_for(ge, cands, gold_key):
    keys = C.touched_keys(ge, cands, A.SET_BUFFER_M, A.SET_MIN_LEN_M) if ge is not None else None
    s = A.set_answer(keys)
    return (len(s), int(gold_key in s)) if s else (0, 0)


def install_h2(run, log: Counter) -> None:
    """Wrap run.ward_geometry: pure-merge new wards without a usable P1 polygon get the union of old polygons."""
    orig = run.ward_geometry
    cov_deg = G.GADM_COVERAGE_BUFFER_M / 111_320

    def ward_geometry():
        rows = orig()
        geo, table = run.ax.geo, run.ax.base.table
        for code, cands in run.cmap.items():
            q = run.wq.get(code)
            if q is None or q.status in GS.USABLE_STATUSES or q.status not in ("NO_NEW_POLYGON", "NEW_NOT_COVERED"):
                continue
            polys = run.cand_polys(code)
            poly, reason = A.union_new_polygon(code, [c.key for c in cands], polys, table.edges)
            log[f"h2_{q.status}_{reason}"] += 1
            if poly is None:
                continue
            q2 = G.new_ward_quality(poly, polys, geo.overlap, True, cov_deg)
            log[f"h2_new_quality_{q2.status}"] += 1
            if q2.status in GS.USABLE_STATUSES:
                run.new_poly[code] = poly
                run.wq[code] = q2
        return rows
    run.ward_geometry = ward_geometry


def data07_outcomes(run) -> dict:
    ax, geo, base = run.ax, run.ax.geo, run.ax.base
    out = {}
    for name, _, _, refname in S95.TRANSFER:
        if refname is None:
            continue
        recs = ax.systems[("L2", refname)]["rec"]
        rows = {}
        for i, r in enumerate(recs):
            gold = base.gold07[i].old.key if base.gold07[i].old else None
            cands = geo.v2.evidence["L2"][i].decision.candidates
            size, hit = set_for(geo.ges["L2"][i], cands, gold) if not r["answered"] else (0, 0)
            rows[base.rows07[i]["ID_Node"]] = [int(r["answered"]), int(r["correct"]), r["cluster"], size, hit]
        out[name] = rows
    for name in B1_SYSTEMS:
        out[name + "+B1"] = out[name]
    return out


def external_outcomes(run, b1: dict | None) -> dict:
    out = {}
    names = [n for n, _, _, _ in S95.TRANSFER] + [n + "+B1" for n in B1_SYSTEMS]
    for name in names:
        if (MAIN, name) in run.results:
            recs = run.results[(MAIN, name)]
        else:  # TB729: B1 added here (the bank run adds it in BankRunA17.score)
            base_recs = run.results[(MAIN, name[:-3])]
            recs = []
            for i, r in enumerate(base_recs):
                r = dict(r)
                k = (b1 or {}).get(i)
                if not r["answered"] and k is not None:
                    ok = run.gold[i].key == k
                    r.update({"answered": True, "correct": ok, "silent": not ok})
                recs.append(r)
        rows = {}
        for i in run.scored:
            r = recs[i]
            size, hit = (0, 0)
            if not r["answered"]:
                size, hit = set_for(run.layers[MAIN][i].ge, run.cands[i][0], run.gold[i].key)
            rows[run.tb[i]["row_id"]] = [int(r["answered"]), int(r["correct"]), run.clusters[i], size, hit]
        out[name] = rows
    return out


def tb729_b1(run) -> dict:
    b1 = {}
    for i in range(len(run.tb)):
        q, cands = run.queries[i], run.cands[i][0]
        if q.kind == X.KIND_NO_STREET and len(cands) >= 2:
            text = run.tb[i]["new_address_part"]
            ms = list(X.NEW_WARD_RE.finditer(text))
            names = {c.key: re.sub(r"^(phường|xã|thị trấn)\s+", "", c.key[2]) for c in cands}
            k = PS.name_in_text(text[:ms[-1].start()] if ms else "", names)
            if k is not None:
                b1[i] = k
    return b1


def run_one(config: str, dataset: str, resamples: int) -> int:
    risk, h2 = CONFIGS[config]
    out = REPO / WORK / f"{config}_{dataset}.json"
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    t0 = time.time()
    if risk is not None:
        V.choose_operating_point = A.make_selector(risk)  # every OOF selection and the final freeze
    log = Counter()
    uni = S102.universe()
    if dataset == "tb729":
        GS.INTERIM_V3 = S102.GADM_V4
        S95.STREETS_INTERIM = S102.TB_STREETS_REWRITE
        run = S95.ExternalRun(argparse.Namespace(out_dir=REPO / WORK / "_unused", resamples=resamples, layers_only=False))
        run.t0 = run.ax.t0 = run.ax.geo.t0 = t0
        _, _, _, usable, frozen, _ = S102.rebuild_data07(run, A17_FIXES, uni, log)
        X.parse_new = S102.lane_aware_parse(X.parse_new, uni, True, False, log)
        if h2:
            install_h2(run, log)
        run.load_tb729()
        run.build_streets()
        run.ward_geometry()
        run.build_layers()
        run.score()
        result = {"data07": data07_outcomes(run), "external": external_outcomes(run, tb729_b1(run))}
    else:
        S99 = importlib.import_module("scripts.99_run_t2_bank_external")
        run = S99.BankRunA17(argparse.Namespace(out_dir=REPO / WORK / "_unused", resamples=resamples,
                                                answers_only=True, layers_only=False, system_set="a17"))
        if h2:
            install_h2(run, log)
        frozen = run.prepare()[0]
        usable = None
        run.score()
        result = {"external": external_outcomes(run, None)}
    out.parent.mkdir(parents=True, exist_ok=True)
    RR.dump_json(out, {"config": config, "dataset": dataset, "risk_max": risk, "h2": h2,
                       "elapsed_s": round(time.time() - t0, 1), "frozen": frozen, "log": dict(log),
                       "data07_geometry_usable": usable, **result})
    print(json.dumps({"config": config, "dataset": dataset, "elapsed_s": round(time.time() - t0, 1), "log": dict(log)},
                     ensure_ascii=False))
    return 0


def summarise(out_dir: Path) -> int:
    out = REPO / out_dir
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    res = {}
    for cfg in CONFIGS:
        for ds in ("tb729", "bank"):
            p = REPO / WORK / f"{cfg}_{ds}.json"
            if p.exists():
                res[(cfg, ds)] = json.loads(p.read_text(encoding="utf-8"))
    rows = []
    for (cfg, ds), r in sorted(res.items()):
        parts = [("data07", r["data07"])] if "data07" in r else []
        parts.append(("tb729" if ds == "tb729" else "a15", r["external"]))
        for dataset, systems in parts:
            ref = res.get(("ref", ds), {}).get("data07" if dataset == "data07" else "external", {})
            for name, v in systems.items():
                ids = sorted(v)
                recs = [{"answered": v[i][0], "correct": v[i][1], "set_size": v[i][3], "set_hit": v[i][4]} for i in ids]
                m = A.set_metrics(recs)
                a, c = m["single"], m["single_correct"]
                row = {"config": cfg, "dataset": dataset, "system": name, "rows": len(ids), "answered": a, "correct": c,
                       "silent_errors": a - c, "coverage": round(a / len(ids), 4),
                       "accuracy_when_answered": round(c / a, 4) if a else None,
                       "set_rows": m["set_rows"], "set_hits": m["set_hits"], "mean_set_size": m["mean_set_size"],
                       "informative_coverage": m["informative_coverage"],
                       "informative_correct_rate": m["informative_correct_rate"]}
                if cfg != "ref" and name in ref:
                    cl = [v[i][2] for i in ids]
                    for metric, k in (("answered", 0), ("correct", 1)):
                        new = [v[i][k] for i in ids]
                        old = [ref[name][i][k] for i in ids]
                        t = P.cluster_sign_flip(new, old, cl, seed=S95.CI_SEED)
                        row[f"delta_{metric}"] = sum(new) - sum(old)
                        row[f"signflip_p_{metric}"] = round(t["p_value"], 4)
                    sil_new = [v[i][0] - v[i][1] for i in ids]
                    sil_old = [ref[name][i][0] - ref[name][i][1] for i in ids]
                    row["delta_silent"] = sum(sil_new) - sum(sil_old)
                rows.append(row)
    out.mkdir(parents=True)
    RR.write_csv(out / "a18_systems.csv", rows, list(dict.fromkeys(k for r in rows for k in r)))
    lf = [{"config": c, "dataset": d, "count": k, "value": v} for (c, d), r in sorted(res.items())
          for k, v in sorted(r["log"].items()) if k.startswith("h2_")]
    RR.write_csv(out / "a18_h2_counts.csv", lf or [{"config": "", "dataset": "", "count": "none", "value": 0}],
                 ["config", "dataset", "count", "value"])
    fr = [{"config": c, "dataset": d, "system": x["system"], "params": x["params"]} for (c, d), r in sorted(res.items())
          for x in r["frozen"]]
    RR.write_csv(out / "a18_frozen_parameters.csv", fr, ["config", "dataset", "system", "params"])
    RR.dump_json(out / "run_manifest.json", {
        "package": "A18 (report 56)", "status": "DEV_EXPERIMENT", "rule_version": A.RULE_VERSION,
        "configs": {k: {"risk_max": v[0], "h2_union_new_polygons": v[1]} for k, v in CONFIGS.items()},
        "set_answer": {"buffer_m": A.SET_BUFFER_M, "min_len_m": A.SET_MIN_LEN_M, "k_max": A.SET_K_MAX,
                       "counted": "only when the system abstains; never as a single answer"},
        "base": "A17 (GADM type-free polygons + street rewrite; B1 on village rows)",
        "data": "Data 07 L2 OOF K = 5; TB729 L2-TB and A15 L2-TB are development sets (A15 used by report 49)",
        "outputs": {p.name: RR.sha256_file(p) for p in sorted(out.glob("*.csv"))},
        "source_sha256": {p: RR.sha256_file(REPO / p) for p in ("src/evaluation/t2_a18_coverage.py",
                                                                "scripts/103_run_t2_a18_coverage.py")}})
    for r in rows:
        if r["system"] in ("T2-COMBO-VOTE-AXIS+B1", "T2-GEO-INDEX+GEOM+B1", "T2-COMBO-CONSENSUS"):
            print({k: r.get(k) for k in ("config", "dataset", "system", "answered", "correct", "silent_errors",
                                         "coverage", "set_rows", "set_hits", "informative_coverage",
                                         "informative_correct_rate", "delta_correct", "signflip_p_correct")})
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", choices=sorted(CONFIGS))
    ap.add_argument("--dataset", choices=("tb729", "bank"))
    ap.add_argument("--summarise", action="store_true")
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--resamples", type=int, default=10_000)
    args = ap.parse_args(argv)
    if args.summarise:
        return summarise(args.out_dir)
    if args.config and args.dataset:
        return run_one(args.config, args.dataset, args.resamples)
    ap.error("choose --config and --dataset, or --summarise")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
