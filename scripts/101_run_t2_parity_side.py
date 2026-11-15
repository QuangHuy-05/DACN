"""A16: experiments of report 51 that need no new data, on Data 07 (out-of-fold bases) and TB729 (development set).

Layers added on top of the frozen A14 systems (INDEX+GEOM, VOTE-AXIS; CONSENSUS as reference):

* P2 parity -> side of the street for streets that run along an old-ward boundary (src/evaluation/t2_parity_side.py);
* B1 name-in-text for addresses without a street (TB729 villages);
* GADM 7a: label-free count of old keys that a type-free match would add (not used by any system here).

Combinations (declared, no tuning): X+VETO (P2 answer differs -> abstain), X+P2 (veto, and P2 answers rows X
leaves), X+P2+B1.  A15 is NOT used.  TB729 is a development set: its numbers are diagnostic, not an external test.

    python -m scripts.101_run_t2_parity_side --out-dir data/processed/evaluation/sprint04/t2_parity_side_20261104_v1
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import importlib
import json
from pathlib import Path
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S95 = importlib.import_module("scripts.95_run_t2_tb729_external")
RR, GS, X, V, G, C, H = S95.RR, S95.GS, S95.X, S95.V, S95.G, S95.C, S95.H

from src.evaluation import t2_parity_side as PS  # noqa: E402
from src.evaluation import t2_transfer_posthoc as P  # noqa: E402
from src.evaluation.t2_lookup import Resolution, street_key  # noqa: E402

CI_SEED = S95.CI_SEED
PROBE = {"m": PS.PROBE_M}  # declared 20 m; --probe-m changes it and marks the run POST_HOC
BASES = (G.SYS_INDEX_GEOM, C.SYS_VOTE + H.AXIS_SUFFIX)
REFERENCE = C.SYS_CONS
RULES = {"status": "DECLARED_BEFORE_SCORING (fixed constants, no grid)", "rule_version": PS.RULE_VERSION,
         "boundary_run": {"step_m": PS.STEP_M, "probe_m": PS.PROBE_M, "gamma_min": PS.GAMMA_MIN, "pair_min": PS.PAIR_MIN},
         "parity_map": {"point_buffer_m": PS.POINT_BUFFER_M, "max_offset_m": PS.POINT_MAX_OFFSET_M,
                        "min_points": PS.MAP_MIN_POINTS, "min_consistency": PS.MAP_MIN_CONSISTENCY,
                        "regulation_fallback": "odd on the left of the increasing direction (QĐ 05/2006, TT 08/2024)",
                        "dir_min_points": PS.DIR_MIN_POINTS, "dir_min_rho": PS.DIR_MIN_RHO},
         "combinations": {"VETO": "base answer != P2 answer -> abstain", "P2": "VETO, and P2 answers where the base "
                          "abstains", "P2+B1": "P2, and B1 name-in-text answers village rows the others leave"},
         "data": "Data 07 L2 out-of-fold base records (K = 5); TB729 L2-TB frozen A14 systems; A15 not used"}


def p2_for(ctx, lines, pts, query):
    """(BoundaryRun, ParityMap, key or None, reason) of one row."""
    import shapely

    status, line = H.merge_street_line_axis(lines, ctx)
    if line is None:
        return None, None, None, f"P2_AXIS_{status}"
    br = PS.boundary_run(line, ctx, probe=PROBE["m"])
    if br.status != "ALONG":
        return br, None, None, f"P2_{br.status}"
    xy = []
    if pts:
        x, y = ctx.to_xy([p.lon for p in pts], [p.lat for p in pts])
        inside = shapely.contains_xy(ctx.new_m.buffer(PS.POINT_BUFFER_M), x, y)
        xy = [(float(a), float(b), p.house) for a, b, p, ok in zip(x, y, pts, inside) if ok]
    pm = PS.parity_mapping(xy, line)
    key, reason = PS.decide(br, pm, query)
    return br, (pm, xy, line), key, reason


def combine(base_res: Resolution, p2_key, b1_key, mode: str) -> tuple[tuple | None, str]:
    """Answer key and reason of a combination; candidates come from the base resolution."""
    ans = base_res.answer.key if base_res.status == "ANSWER" else None
    if ans is not None:
        if p2_key is not None and p2_key != ans:
            return None, "P2_VETO"
        return ans, base_res.reason
    if mode in ("P2", "P2+B1") and p2_key is not None:
        return p2_key, "P2_FILL"
    if mode == "P2+B1" and b1_key is not None:
        return b1_key, "B1_FILL"
    return None, base_res.reason


def score_rows(base_recs, keys_reasons, gold_keys, clusters):
    out = []
    for rec, (key, reason), gk, cl in zip(base_recs, keys_reasons, gold_keys, clusters):
        answered = key is not None
        correct = bool(answered and gk is not None and key == gk)
        out.append({"answered": answered, "correct": correct, "silent": answered and not correct, "cluster": cl,
                    "reason": reason})
    return out


def summary(name, dataset, recs, base_recs, resamples):
    a, c, s = sum(r["answered"] for r in recs), sum(r["correct"] for r in recs), sum(r["silent"] for r in recs)
    cl = [r["cluster"] for r in recs]
    row = {"dataset": dataset, "system": name, "rows": len(recs), "answered": a, "correct": c, "silent_errors": s,
           "coverage": round(a / len(recs), 4), "accuracy_when_answered": round(c / a, 4) if a else None,
           "macro_cluster_accuracy": None if not a else round(P.macro_accuracy([r["correct"] for r in recs],
                                                                               [r["answered"] for r in recs], cl), 4)}
    if base_recs is not None:
        for metric in ("silent", "answered", "correct"):
            t = P.cluster_sign_flip([r[metric] for r in recs], [r[metric] for r in base_recs], cl, seed=CI_SEED)
            row[f"delta_{metric}"] = int(sum(r[metric] for r in recs) - sum(r[metric] for r in base_recs))
            row[f"signflip_p_{metric}"] = round(t["p_value"], 4)
            row[f"clusters_changed_{metric}"] = t["nonzero_clusters"]
    return row


def gadm_7a_counts(table) -> dict:
    """Label-free: old keys that a type-free match (ward type dropped, unique within the district) would add.

    v1 of this function read old_wards.csv, whose unmatched GADM rows carry no province/district key, so it always
    returned 0 (measurement bug, kept in the v1/v2 manifests).  This version reads the GADM rows themselves.
    """
    import re

    strip = re.compile(r"^(?:phường|xã|thị trấn)\s+")
    rows = G.read_gadm_adm3(REPO / GS.GADM_GPKG)
    exact, bare = defaultdict(list), defaultdict(list)
    for r in rows:
        k = G.gadm_key(r)
        exact[k].append(r["GID_3"])
        bare[(k[0], k[1], strip.sub("", k[2]))].append(r["GID_3"])
    out = Counter()
    for key in {e.old_key for e in table.edges}:
        ck = G.edge_compare_key(key)
        if len(exact.get(ck, [])) == 1:
            out["exact"] += 1
        elif len(bare.get((ck[0], ck[1], strip.sub("", ck[2])), [])) == 1:
            out["type_free_unique_gain"] += 1
        else:
            out["unmatched"] += 1
    return dict(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--resamples", type=int, default=10_000)
    ap.add_argument("--probe-m", type=float, default=PS.PROBE_M,
                    help="POST_HOC sensitivity only: side probe distance (declared 20 m)")
    args = ap.parse_args(argv)
    PROBE["m"] = args.probe_m
    out = args.out_dir if args.out_dir.is_absolute() else REPO / args.out_dir
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    t0 = time.time()
    run = S95.ExternalRun(argparse.Namespace(out_dir=out / "_unused", resamples=args.resamples, layers_only=False))
    run.t0 = run.ax.t0 = run.ax.geo.t0 = t0
    if run.data07():
        print("Data 07 reproduction mismatch", file=sys.stderr)
        return 2
    run.freeze_parameters()
    run.load_tb729()
    run.build_streets()
    run.ward_geometry()
    run.build_layers()
    ax, base, geo = run.ax, run.ax.base, run.ax.geo
    coords = {r["element_id"]: (float(r["lon"]), float(r["lat"]))
              for r in GS.read_rows(REPO / GS.P1_INTERIM / "element_points.csv") if r["source"] == "snapshot" and r["lon"]}

    # ---- Data 07: P2 per row (label-free), on the L2 leak filter -------------------------------------------
    wanted07 = {street_key(s) for _, s in base.house_street_new} - {""}
    ids07 = {r["ID_Node"] for r in base.rows07}
    texts07 = {base.L.normalize_for_overlap(r["DiaChi_Cu"]) for r in base.rows07} | \
              {base.L.normalize_for_overlap(r["DiaChi_Moi"]) for r in base.rows07}
    pts07, _ = C.filter_snapshot_points(base.snapshot, coords, wanted07, ids07, texts07, base.data07_pairs())
    by07 = defaultdict(list)
    for p in pts07:
        by07[p.street].append(p)
    p2_07, diag, reg_checks = [], Counter(), []
    for i, row in enumerate(base.rows07):
        code, ev, ge = row["MaPhuongXaMoi"], geo.v2.evidence["L2"][i], geo.ges["L2"][i]
        street = street_key(base.house_street_new[i][1])
        if len(ev.decision.candidates) < 2 or not ge.usable or code not in ax.ctx or not street:
            p2_07.append((None, "P2_NOT_APPLICABLE"))
            diag["data07:P2_NOT_APPLICABLE"] += 1
            continue
        br, extra, key, reason = p2_for(ax.ctx[code], geo.lines.get(street, []), by07.get(street, []), ev.query)
        p2_07.append((key, reason))
        diag[f"data07:{reason}"] += 1
        if extra is not None:
            reg_checks.append(PS.regulation_agreement(*extra))

    # ---- TB729: P2 and B1 per row (label-free), on L2-TB --------------------------------------------------
    wanted_tb = {street_key(q.street) for q in run.queries if q.street} - {""}
    pts_tb, _ = C.filter_snapshot_points(base.snapshot, coords, wanted_tb, set(), run.leak_texts, run.leak_pairs)
    by_tb = defaultdict(list)
    for p in pts_tb:
        by_tb[p.street].append(p)
    import re
    p2_tb, b1_tb, ctx_cache = [], [], {}
    for i, q in enumerate(run.queries):
        L = run.layers[S95.MAIN_LEAK][i]
        code, cands = run.codes[i], run.cands[i][0]
        # B1 (village rows only): bare candidate names in the head before the new ward
        b1 = None
        if q.kind == X.KIND_NO_STREET and len(cands) >= 2:
            text = run.tb[i]["new_address_part"]
            ms = list(X.NEW_WARD_RE.finditer(text))
            head = text[:ms[-1].start()] if ms else ""
            names = {c.key: re.sub(r"^(phường|xã|thị trấn)\s+", "", c.key[2]) for c in cands}
            b1 = PS.name_in_text(head, names)
        b1_tb.append(b1)
        diag[f"tb729:B1_{'ANSWER' if b1 else 'NONE'}"] += q.kind == X.KIND_NO_STREET
        street = street_key(q.street) if q.street else ""
        usable = L.ge.usable and code in run.new_poly and run.wq.get(code) is not None \
            and run.wq[code].status in GS.USABLE_STATUSES
        if len(cands) < 2 or not usable or not street:
            p2_tb.append((None, "P2_NOT_APPLICABLE"))
            diag["tb729:P2_NOT_APPLICABLE"] += 1
            continue
        if code not in ctx_cache:
            ctx_cache[code] = C.WardContext.build(run.new_poly[code], run.cand_polys(code))
        br, extra, key, reason = p2_for(ctx_cache[code], run.lines.get(street, []), by_tb.get(street, []), L.ev.query)
        p2_tb.append((key, reason))
        diag[f"tb729:{reason}"] += 1
        if extra is not None:
            reg_checks.append(PS.regulation_agreement(*extra))
    reg = Counter("AGREE" if r else "DISAGREE" for r in reg_checks if r is not None)
    gadm7a = gadm_7a_counts(base.table)
    label_free = {"diag": dict(diag), "regulation_on_learned_streets": dict(reg), "gadm_7a": gadm7a,
                  "elapsed_s": round(time.time() - t0, 1)}
    print(json.dumps(label_free, ensure_ascii=False))

    # ---- scoring (gold read here) -------------------------------------------------------------------------
    out.mkdir(parents=True)
    rows_out, p2_rows = [], []
    gold07 = [g.old.key if g.old else None for g in base.gold07]
    cl07 = [g.new_cluster for g in base.gold07]
    for name in BASES:
        brecs = ax.systems[("L2", name)]["rec"]
        bres = ax.systems[("L2", name)]["res"]
        rows_out.append(summary(name, "Data 07 (L2, OOF)", brecs, None, args.resamples))
        for mode in ("VETO", "P2"):
            kr = [combine(r, p2[0], None, mode) for r, p2 in zip(bres, p2_07)]
            rows_out.append(summary(f"{name}+{mode}", "Data 07 (L2, OOF)", score_rows(brecs, kr, gold07, cl07),
                                    brecs, args.resamples))
    rows_out.append(summary(REFERENCE, "Data 07 (L2, OOF)", ax.systems[("L2", REFERENCE)]["rec"], None, args.resamples))
    run.score()
    sc = run.scored
    goldtb = [run.gold[i].key for i in sc]
    cltb = [run.clusters[i] for i in sc]
    for name in BASES + (REFERENCE,):
        recs = [run.results[(S95.MAIN_LEAK, name)][i] for i in sc]
        rows_out.append(summary(name, "TB729 (L2-TB, dev)", recs, None, args.resamples))
        if name == REFERENCE:
            continue
        for mode in ("VETO", "P2", "P2+B1"):
            kr = [combine(recs[j]["res"], p2_tb[i][0], b1_tb[i], mode) for j, i in enumerate(sc)]
            rows_out.append(summary(f"{name}+{mode}", "TB729 (L2-TB, dev)", score_rows(recs, kr, goldtb, cltb),
                                    recs, args.resamples))
    # P2 and B1 alone where they answer
    for ds, keys, golds, cls in (("Data 07", p2_07, gold07, cl07),
                                 ("TB729", [p2_tb[i] for i in sc], goldtb, cltb)):
        for status in ("P2_LEARNED", "P2_REGULATION"):
            sel = [(k, g, c) for (k, r), g, c in zip(keys, golds, cls) if k is not None and r == status]
            p2_rows.append({"dataset": ds, "layer": status, "answered": len(sel),
                            "correct": sum(k == g for k, g, _ in sel), "clusters": len({c for _, _, c in sel})})
    sel = [(b1_tb[i], run.gold[i].key) for i in sc if b1_tb[i] is not None]
    p2_rows.append({"dataset": "TB729", "layer": "B1_NAME_IN_TEXT", "answered": len(sel),
                    "correct": sum(k == g for k, g in sel), "clusters": len({run.clusters[i] for i in sc if b1_tb[i]})})
    RR.write_csv(out / "a16_systems.csv", rows_out, list(dict.fromkeys(k for r in rows_out for k in r)))
    RR.write_csv(out / "a16_layers_alone.csv", p2_rows, list(p2_rows[0]))
    RR.dump_json(out / "run_manifest.json", {
        "package": "A16 (report 51)", "status": "DEV_EXPERIMENT" if PROBE["m"] == PS.PROBE_M else "POST_HOC_SENSITIVITY",
        "probe_m": PROBE["m"], "rules": RULES, "label_free": label_free,
        "elapsed_s": round(time.time() - t0, 1),
        "outputs": {p.name: RR.sha256_file(p) for p in sorted(out.glob("*.csv"))},
        "source_sha256": {p: RR.sha256_file(REPO / p) for p in ("src/evaluation/t2_parity_side.py",
                                                                "scripts/101_run_t2_parity_side.py",
                                                                "src/evaluation/t2_transfer_posthoc.py")}})
    for r in rows_out:
        print({k: r[k] for k in ("dataset", "system", "answered", "correct", "silent_errors", "coverage")},
              {k: v for k, v in r.items() if k.startswith(("delta", "signflip"))})
    for r in p2_rows:
        print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
