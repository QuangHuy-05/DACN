"""A12: T2 new -> old combining evidence layers (INDEX, GEOM, POINT, HN, XWALK) and filters on Data 07.

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.93_run_t2_geo_combo --out-dir data/processed/evaluation/sprint04/t2_geo_combo_20261104_v1

The output directory must not exist.  Order of work (exit code 2 before anything is written when a step
fails): (1) the A2 preflight, the report-33/41 numbers and the A8 v3 run (ABSTAIN, GEOM, INDEX+GEOM on L1-L3,
K=5 and LOCO 23) are rebuilt in memory and compared with the stored ``t2_geo_reverse_20261103_v3`` tables and
predictions row by row; (2) the POINT / HN / LEN-SHARE / DENSITY evidence is built from the snapshot, the
A8 street cache and the GADM polygons (no gold); (3) the declaration (systems, grids, fixed points, folds,
objective, criteria) is written to ``run_manifest.json`` as ``DECLARED_BEFORE_SCORING``; (4) thresholds are
chosen on training clusters and applied out of fold; only then the pooled numbers are computed.
Gold is read only by scoring/selection helpers (training clusters only for selection).
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import importlib
import json
import math
from pathlib import Path
import platform
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

GS = importlib.import_module("scripts.92_run_t2_geo_reverse")
RR, V2S = GS.RR, GS.V2S

from src.evaluation import t2_geo_combo as C  # noqa: E402
from src.evaluation import t2_geo_reverse as G  # noqa: E402
from src.evaluation import t2_reverse_v2 as V  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_geo_combo_20261104_v1")
A8_RUN = Path("data/processed/evaluation/sprint04/t2_geo_reverse_20261103_v3")
SCRIPT_VERSION = "93_run_t2_geo_combo v1"
MAIN_LEAK = GS.MAIN_LEAK
K_MAIN, K_SENS = GS.K_MAIN, GS.K_SENS
LOCO = f"@LOCO{K_SENS}"
FOLD_SEED = GS.FOLD_SEED
CI_SEED = GS.CI_SEED
PARTIAL_FORM = GS.PARTIAL_FORM
BIG_CLUSTER = "00004"
BOUNDARY_DIAG_M = 30.0  # diagnostic only: a point this close to the gold polygon boundary counts as "near the boundary"
MAX_SECONDS = 90 * 60
MAX_RSS_GB = 8.0
# Declared before scoring from the UNLABELLED distribution of the ward minimum density of the 23 Data 07 wards
# (buildings per km2 of candidate ∩ new ward, printed by --layers-only): 00070 634.7, 00190 268.6, all other usable
# wards < 25, 00004 0.0 (a candidate part without any OSM building); no gold was read to set them.
DENSITY_THRESHOLDS = (None, 100.0, 500.0)
REF_NAMES = (V.SYS_ABSTAIN, G.SYS_GEOM, G.SYS_INDEX_GEOM, G.SYS_GEOM + LOCO, G.SYS_INDEX_GEOM + LOCO)
# Numbers measured by the coordinator on 04/11/2026 with the A8 code (prompt 17q); compared, not required.
COORDINATOR_COUNTS = {
    "L2:on_query_streets": 4057, "L2:kept": 2951, "L2:kept_with_ward_tag": 2359, "L2:kept_without_ward_tag": 592,
    "L2:kept_with_house_number": 2661, "rows_ward_geometry_unusable": 87,
    "L2:rows_with_point_in_exactly_one_candidate": 326, "L2:rows_with_point_in_two_or_more_candidates": 56,
    "L2:rows_with_same_parity_located_point": 224}

SOURCE_FILES = ("src/evaluation/t2_geo_combo.py", "scripts/93_run_t2_geo_combo.py", *GS.SOURCE_FILES)

SYSTEMS_DECLARED = {
    V.SYS_ABSTAIN: "A2 ABSTAIN reference (index only), as rebuilt by A8",
    G.SYS_INDEX_GEOM: "A8 v3 INDEX+GEOM, K=5 out of fold: the reference of the A12 criterion",
    G.SYS_GEOM: "A8 v3 GEOM, K=5 out of fold (context)",
    C.SYS_CONS: "INDEX+GEOM, but the index answer is kept only when LEN-SHARE of that candidate at buffer b >= tau_l, "
                "or when the street is not measurable (ward geometry unusable, or no street geometry in the ward: "
                "reason STREET_EVIDENCE_LEN_SHARE_NA); otherwise abstain with INDEX_MULTI_TOUCH.  INDEX and GEOM "
                "answering different units -> abstain.  No index answer -> GEOM (one touched candidate)",
    C.SYS_CONS_POINT: "CONSENSUS; a row still without answer (not a failed lookup) is answered by POINT when the nearest "
                      "same-parity located neighbour has delta <= delta_max and its candidate is among the GEOM-touched "
                      "candidates (when the street is measured and touches any); else POINT_GEOM_CONFLICT",
    C.SYS_CONS_POINT_HN: "CONSENSUS+POINT; HN answers rows still without answer (same GEOM compatibility check); an HN "
                         "position that passes its gates and names another unit than an existing answer -> abstain "
                         "(HN_CONFLICT)",
    C.SYS_VOTE: "one vote per layer: INDEX (A2 ABSTAIN answer), GEOM (one touched candidate), POINT (delta <= 10), "
                "HN (fixed gates), XWALK (top share >= 0.8, only when the ward minimum density >= threshold); answer "
                "iff >= m votes agree and no layer names another unit",
    C.SYS_SCORE: "candidate answer = first vote in INDEX -> GEOM -> POINT -> HN at the fixed layer parameters, else the "
                 "XWALK top (no tie); confidence = L2 logistic (fit_logistic of t2_reverse_v2, L2=1) on the declared "
                 "features, fitted on training-cluster rows with a candidate; threshold by the selection objective on "
                 "training rows; unique-candidate rows always answered",
}

IMPROVEMENT_CRITERION = {
    "status": "DECLARED_BEFORE_SCORING",
    "reference": f"{G.SYS_INDEX_GEOM} of the same leak filter and fold scheme (L2, K=5: 378 answered / 24 silent)",
    "text": "Pooled out-of-fold numbers, K=5 clusters, main filter L2, cluster CI k=23, B=10,000, seed as A8.  "
            "IMPROVED_RISK: answered >= ABSTAIN's answered (260/600) and silent errors < INDEX+GEOM's (24), and the "
            "cluster CI of the paired delta in silent errors vs INDEX+GEOM excludes 0.  IMPROVED_COVERAGE: answered > "
            "INDEX+GEOM's (378) with silent errors <= 24, and the CI of the paired delta in coverage excludes 0.  "
            "Better on the point estimate with a CI containing 0: INDISTINGUISHABLE.  Anything else: NOT_IMPROVED.  "
            "Also reported: A8's criterion against ABSTAIN.  L1 and L3 are sensitivity only; the conclusion rests on L2.",
}
SELECTION_OBJECTIVE = {
    "status": "DECLARED_BEFORE_SCORING",
    "text": GS.SELECTION_OBJECTIVE["text"] + "  SCORE: the threshold is chosen by the same objective over the training "
            "rows (unique-candidate rows count as answered), on the scores of a logistic fitted on those rows.",
}


def read_rows(path: Path) -> list[dict]:
    return GS.read_rows(path)


def counts_of(recs: list[dict]) -> tuple[int, int, int]:
    return (sum(r["answered"] for r in recs), sum(r["correct"] for r in recs), sum(r["silent"] for r in recs))


class ComboRun:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        geo_args = argparse.Namespace(out_dir=args.out_dir, gadm=True, complement=False, resamples=args.resamples,
                                      build_only=False, diagnostic_ignore_deletions=False)
        self.geo = GS.GeoRun(geo_args)  # sets the GADM profile of t2_geo_reverse
        self.base = self.geo.base
        self.out = self.base.out
        C.set_density_thresholds(DENSITY_THRESHOLDS)
        self.log: list[dict] = []

    def step(self, name: str, status: str, **info) -> None:
        self.geo.step(name, status, **info)
        self.log.append(self.geo.log[-1])
        elapsed, rss = time.time() - self.t0, GS.rss_gb()
        if elapsed > MAX_SECONDS or rss > MAX_RSS_GB:
            raise SystemExit(f"STOP: limit exceeded (elapsed {elapsed:.0f}s, rss {rss:.2f} GiB) at step {name}")

    # -- 1. reproduce A8 v3 ------------------------------------------------------------------------

    def reproduce_a8(self) -> dict:
        stored = {(r["system"], r["leak_filter"]): r for r in read_rows(REPO / A8_RUN / "tables" / "t2g_main.csv")}
        checks = {}
        for leak in ("L1", "L2", "L3"):
            for name in REF_NAMES:
                got = counts_of(self.geo.systems[(leak, name)]["rec"])
                row = stored.get((name, leak))
                want = (int(row["answered"]), int(row["correct"]), int(row["silent_errors"])) if row else None
                checks[f"table:{name}@{leak}"] = {"expected": list(want) if want else None, "observed": list(got),
                                                  "ok": want == got}
        stored_pred = {}
        with (REPO / A8_RUN / "predictions.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                rec = json.loads(line)
                if rec["system"] in REF_NAMES:
                    stored_pred[(rec["system"], rec["leak_filter"], rec["ID_Node"])] = (rec["answer"], rec["abstain"],
                                                                                         rec["reason"])
        for leak in ("L1", "L2", "L3"):
            for name in REF_NAMES:
                res = self.geo.systems[(leak, name)]["res"]
                diff = sum(stored_pred.get((name, leak, self.base.rows07[i]["ID_Node"])) !=
                           (r.answer.cid if r.answer else None, r.status != "ANSWER", r.reason) for i, r in enumerate(res))
                checks[f"rows:{name}@{leak}"] = {"expected": 0, "observed": diff, "ok": diff == 0}
        return checks

    # -- 2. layers (no gold) -----------------------------------------------------------------------

    def build_layers(self) -> None:
        base, geo = self.base, self.geo
        coords = {r["element_id"]: (float(r["lon"]), float(r["lat"]))
                  for r in read_rows(REPO / GS.P1_INTERIM / "element_points.csv") if r["source"] == "snapshot" and r["lon"]}
        wanted = {street_key(s) for _, s in base.house_street_new} - {""}
        ids07 = {r["ID_Node"] for r in base.rows07}
        texts = {base.L.normalize_for_overlap(r["DiaChi_Cu"]) for r in base.rows07} | \
                {base.L.normalize_for_overlap(r["DiaChi_Moi"]) for r in base.rows07}
        pairs = base.data07_pairs()
        # Same three filters as the A2 index (scripts/86 build_indexes), without the ward-tag requirement.
        excl = {"L1": (ids07, texts, None), "L2": (ids07, texts, pairs), "L3": (ids07 | base.diff_ids, texts, pairs)}
        cmap = geo.candidate_map()
        self.ctx: dict[str, C.WardContext] = {}
        self.density: dict[str, dict] = {}
        for i, row in enumerate(base.rows07):
            code = row["MaPhuongXaMoi"]
            ge = geo.ges[MAIN_LEAK][i]
            if code in self.density or not ge.usable:
                continue
            polys = geo.cand_polys(code, cmap[code])
            self.ctx[code] = C.WardContext.build(geo.new_poly[code], polys)
            self.density[code] = C.ward_density(geo.new_poly[code], polys, ge.counts)
        lines: dict[tuple, tuple] = {}
        self.point_counters: dict[str, dict] = {}
        self.layers: dict[str, list] = {}
        self.located: dict[str, dict] = {}  # leak -> (code, street) -> located points (in memory only)
        for leak, (ids, tx, pr) in excl.items():
            pts, counters = C.filter_snapshot_points(base.snapshot, coords, wanted, ids, tx, pr)
            self.point_counters[leak] = counters
            by_street = defaultdict(list)
            for p in pts:
                by_street[p.street].append(p)
            located_cache = self.located[leak] = {}
            out = []
            for i, row in enumerate(base.rows07):
                code = row["MaPhuongXaMoi"]
                street = street_key(base.house_street_new[i][1])
                ev, ge = geo.v2.evidence[leak][i], geo.ges[leak][i]
                if C.is_terminal(ev):
                    pe, he = C.PointEvidence("NOT_NEEDED"), C.HNEvidence("NOT_NEEDED")
                elif not ge.usable:
                    pe, he = C.PointEvidence("GEOMETRY_UNUSABLE"), C.HNEvidence("GEOMETRY_UNUSABLE")
                else:
                    ctx = self.ctx[code]
                    if (code, street) not in located_cache:
                        located_cache[(code, street)] = C.locate_points(by_street.get(street, []), ctx)
                    located = located_cache[(code, street)]
                    if (code, street) not in lines:
                        lines[(code, street)] = C.merge_street_line(geo.lines.get(street, []) if street else [], ctx)
                    status, line = lines[(code, street)]
                    pe = C.point_evidence(located, ev.query)
                    he = C.hn_evidence(ctx, status, line, located, ev.query)
                dens = self.density.get(code, {}).get("min_density") if ge.usable else None
                out.append(C.RowLayers(ev, ge, pe, he, dens))
            self.layers[leak] = out

    def point_count_rows(self) -> list[dict]:
        rows = []
        observed = {}
        for leak, counters in self.point_counters.items():
            layers = self.layers[leak]
            extra = {
                "rows_with_point_in_exactly_one_candidate": sum(L.pe.n_located > 0 for L in layers),
                "rows_with_point_in_two_or_more_candidates": sum(L.pe.n_multi > 0 for L in layers),
                "rows_with_same_parity_located_point": sum(L.pe.n_same_parity > 0 for L in layers),
                "rows_with_located_point_without_ward_tag": sum(L.pe.n_without_ward_tag > 0 for L in layers)}
            for name, value in {**counters, **extra}.items():
                observed[f"{leak}:{name}"] = value
        observed["rows_ward_geometry_unusable"] = sum(1 for L in self.layers[MAIN_LEAK]
                                                      if L.pe.status == "GEOMETRY_UNUSABLE")
        for name, value in sorted(observed.items()):
            want = COORDINATOR_COUNTS.get(name)
            rows.append({"count": name, "observed": value, "coordinator_04_11": want,
                         "matches_coordinator": None if want is None else value == want})
        return rows

    # -- 3. declaration ------------------------------------------------------------------------------

    def declared_manifest(self, preflight: dict, repro: dict, a8: dict, gate: dict, point_counts: list[dict]) -> dict:
        sizes = Counter(self.geo.v2.clusters)
        dens = {c: d["min_density"] for c, d in sorted(self.density.items())}
        manifest = {
            "stage": "DECLARED_BEFORE_SCORING", "script_version": SCRIPT_VERSION, "created_at": RR.now_iso(),
            "python": platform.python_version(),
            "rule_versions": {"t2_geo_combo": C.RULE_VERSION, "t2_geo_reverse": G.RULE_VERSION,
                              "t2_reverse_v2": V.RULE_VERSION, "t2_reverse": self.base.R.RULE_VERSION,
                              "t2_lookup": self.base.L.RULE_VERSION},
            "direction": "moi_to_cu (new -> old), oracle segmentation, N2; Data 07 (600 rows, 23 new-ward clusters)",
            "systems_declared": SYSTEMS_DECLARED,
            "layers": {
                "POINT": f"snapshot elements (old view) whose street_key equals the query's, after the A2 leak filters of "
                         f"the same filter (L1 id+text, L2 +pair, L3 +OSM diff ids) but without the ward-tag requirement; "
                         f"point from boundaries_s4_v3/element_points.csv (source=snapshot); kept when inside the new ward "
                         f"polygon buffered by {C.POINT_WARD_BUFFER_M} m; located iff exactly one candidate GADM polygon "
                         f"(complement included) contains it; the element's ward tag is never read as a label.  Vote = "
                         f"candidate of the nearest same-parity house number (delta in numbers), ties abstain",
                "HN": f"highway ways of the street (A8 cache) intersecting the new ward, clipped to the ward buffered by "
                      f"{C.HN_CLIP_BUFFER_M} m and merged with shapely.line_merge; more than one piece -> NON_LINEAR_STREET.  "
                      f"Same-parity POINT elements with a house number (located or not) within {C.HN_MAX_OFFSET_M} m of "
                      f"the axis are projected; |Spearman(number, position)| >= rho_min and >= n_min elements; inside "
                      f"the number range: interpolation between the closest numbers below and above; outside: from the "
                      f"end element with the least-squares slope, at most d_max metres; the point is moved to the "
                      f"median signed side offset of those elements (capped at {C.HN_SIDE_MAX_M} m) and must lie in "
                      f"exactly one candidate polygon and >= {C.HN_LOCATE_TOL_M} m from every other",
                "LEN_SHARE": "street metres in (candidate buffered by b) / street metres in the new ward buffered by b "
                             "(GeoEvidence.lengths/totals of A8); best-fit % of the answer is written to the flags",
                "DENSITY": f"buildings (A8 first-node points) per km2 of candidate ∩ new ward; parts below "
                           f"{C.DENSITY_MIN_AREA_KM2} km2 ignored; the ward minimum gates the XWALK vote of VOTE",
            },
            "grids": {
                C.SYS_CONS: {"geom_buffer_min_len": [list(x) for x in C.GEOM_GRID], "tau_l": list(C.TAU_L),
                             "size": len(C.param_grid(C.SYS_CONS))},
                C.SYS_CONS_POINT: {"plus_delta_max": list(C.DELTA_MAX), "size": len(C.param_grid(C.SYS_CONS_POINT))},
                C.SYS_CONS_POINT_HN: {"plus_n_min": list(C.HN_N_MIN), "plus_rho_min": list(C.HN_RHO_MIN),
                                      "plus_d_max_m": list(C.HN_D_MAX_M), "size": len(C.param_grid(C.SYS_CONS_POINT_HN))},
                C.SYS_VOTE: {"m": list(C.VOTE_M), "geom_buffer": list(C.VOTE_BUFFERS),
                             "density_threshold": list(DENSITY_THRESHOLDS), "other_layers": C.FIXED_LAYERS,
                             "size": len(C.param_grid(C.SYS_VOTE))},
                "order": "nested loops in the order listed (outer first); earlier entries win ties",
            },
            "fixed_points": C.FIXED_POINTS, "fixed_layers": C.FIXED_LAYERS,
            "score": {"features": list(C.SCORE_FEATURES), "l2": V.LOGISTIC_L2, "candidate_order": list(C.LAYERS)},
            "density_thresholds": {"values": list(DENSITY_THRESHOLDS),
                                   "how_chosen": "from the unlabelled ward minimum densities below, before scoring",
                                   "ward_min_density_per_km2": dens},
            "selection": {"folds": {"K_main": K_MAIN, "K_sensitivity": K_SENS, "seed": FOLD_SEED,
                                    "method": "largest-first greedy balancing of whole MaPhuongXaMoi clusters (A7/A8)",
                                    "main_fold_of_cluster": V.assign_cluster_folds(dict(sizes), K_MAIN, FOLD_SEED),
                                    "cluster_sizes": dict(sizes)},
                          "objective": SELECTION_OBJECTIVE,
                          "no_selection_on": "the held-out fold; Sprint 3 test (not touched)"},
            "improvement_criterion": IMPROVEMENT_CRITERION,
            "a8_criterion": GS.IMPROVEMENT_CRITERION,
            "reporting": {"main_filter": MAIN_LEAK, "sensitivity_filters": ["L1", "L3"],
                          "ci": f"cluster bootstrap percentile B={self.args.resamples} seed={CI_SEED}",
                          "aurc": "V.risk_coverage on pooled out-of-fold SCORE values",
                          "boundary_diagnostic_m": BOUNDARY_DIAG_M,
                          "no_coordinates": "data/processed holds counts, unit codes and ID_Node only (GADM terms)"},
            "feasibility_gate_a8": gate["summary"],
            "reproduction_a8_v3": a8, "reproduction_of_report_33_41": repro, "a2_preflight": preflight,
            "point_counts": point_counts,
            "input_sha256": {str(p): RR.sha256_file(REPO / p) for p in (RR.DATA07, RR.OSM_OLD_SNAPSHOT, RR.OSM_DIFF_PAIRS)},
            "interim_sha256": {
                **{f"{GS.INTERIM_V3}/{p.name}": RR.sha256_file(p) for p in sorted((REPO / GS.INTERIM_V3).glob("*"))
                   if p.is_file()},
                **{f"{GS.INTERIM}/{n}": RR.sha256_file(REPO / GS.INTERIM / n) for n in ("streets.csv", "buildings_bbox.npy")},
                **{str(p): RR.sha256_file(REPO / p) for p in (GS.P1_INTERIM / "ward_relations.csv",
                                                               GS.P1_INTERIM / "element_points.csv",
                                                               GS.P1_RUN / "tables" / "polygon_quality_units.csv")}},
            "a8_run_sha256": {str(A8_RUN / n): RR.sha256_file(REPO / A8_RUN / n)
                              for n in ("tables/t2g_main.csv", "predictions.jsonl", "run_manifest.json")},
            "gadm": {"file": str(GS.GADM_GPKG), "sha256": GS.GADM_EXPECTED_SHA256,
                     "terms": "academic use only, no redistribution; polygons only in data/interim"},
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        }
        RR.dump_json(self.out / "run_manifest.json", manifest)
        return manifest

    # -- 4. systems ------------------------------------------------------------------------------------

    def gold(self, i: int):
        return self.geo.v2.gold_keys[i]

    def outcome_matrices(self, leak: str) -> dict:
        layers = self.layers[leak]
        n = len(layers)
        out = {}
        for fam in C.FAMILIES:
            grid = C.param_grid(fam)
            answered = np.zeros((len(grid), n), dtype=bool)
            correct = np.zeros((len(grid), n), dtype=bool)
            for gi, params in enumerate(grid):
                for i, L in enumerate(layers):
                    ans, _ = C.apply_family(L, fam, params)
                    if ans is not None:
                        answered[gi, i] = True
                        correct[gi, i] = self.gold(i) is not None and ans.key == self.gold(i)
            out[fam] = (answered, correct)
        return out

    def oof(self, leak: str, k: int) -> dict:
        layers, mats = self.layers[leak], self.matrices[leak]
        n = len(layers)
        clusters = self.geo.v2.clusters
        folds = V.assign_cluster_folds(dict(Counter(clusters)), k, FOLD_SEED)
        fold_of = np.array([folds[c] for c in clusters])
        abst = np.array([V.rule_abstain(L.ev)[0] is not None for L in layers])
        answers = {fam: [None] * n for fam in (*C.FAMILIES, C.SYS_SCORE)}
        params_of = {fam: [{}] * n for fam in (*C.FAMILIES, C.SYS_SCORE)}
        log = []
        # SCORE inputs (gold only in the label, used on training rows)
        cand = [C.score_candidate(L) for L in layers]
        feats = np.vstack([C.score_features(L, a) for L, (a, _) in zip(layers, cand)])
        terminal = np.array([C.is_terminal(L.ev) for L in layers])
        unique = np.array([terminal[i] and cand[i][0] is not None for i in range(n)])
        has_cand = np.array([not terminal[i] and cand[i][0] is not None for i in range(n)])
        label = np.array([cand[i][0] is not None and self.gold(i) is not None and cand[i][0].key == self.gold(i)
                          for i in range(n)])
        scores = np.full(n, V.NEVER)
        for f in range(k):
            test = fold_of == f
            train = ~test
            n_train = int(train.sum())
            floor = min(G.COVERAGE_FLOOR, float(abst[train].mean()))
            for fam in C.FAMILIES:
                answered, correct = mats[fam]
                silent = answered & ~correct
                gi = V.choose_operating_point(answered[:, train].sum(axis=1), silent[:, train].sum(axis=1), n_train, floor)
                params = C.param_grid(fam)[gi]
                log.append({"leak_filter": leak, "k": k, "fold": f, "family": fam, "params": json.dumps(params, sort_keys=True),
                            "train_rows": n_train, "train_answered": int(answered[gi, train].sum()),
                            "train_silent": int(silent[gi, train].sum()), "coverage_floor": round(floor, 4),
                            "test_rows": int(test.sum())})
                for i in np.flatnonzero(test):
                    answers[fam][i] = C.apply_family(layers[i], fam, params)
                    params_of[fam][i] = params
            fit_rows = train & has_cand
            u_ans = int((train & unique).sum())
            u_bad = int((train & unique & ~label).sum())
            thr = math.inf
            if fit_rows.sum() >= 2 and 0 < label[fit_rows].sum() < fit_rows.sum():
                model = V.fit_logistic(feats[fit_rows], label[fit_rows].astype(float))
                p = V.predict_logistic(model, feats)
                thresholds = np.unique(p[fit_rows])
                ans_t = np.array([u_ans + (fit_rows & (p >= t)).sum() for t in thresholds])
                sil_t = np.array([u_bad + (fit_rows & (p >= t) & ~label).sum() for t in thresholds])
                ti = V.choose_operating_point(ans_t, sil_t, n_train, floor)
                thr = float(thresholds[ti])
                tr_ans, tr_sil = int(ans_t[ti]), int(sil_t[ti])
            else:
                p, tr_ans, tr_sil = np.zeros(n), u_ans, u_bad
            log.append({"leak_filter": leak, "k": k, "fold": f, "family": C.SYS_SCORE,
                        "params": json.dumps({"threshold": thr}), "train_rows": n_train, "train_answered": tr_ans,
                        "train_silent": tr_sil, "coverage_floor": round(floor, 4), "test_rows": int(test.sum())})
            for i in np.flatnonzero(test):
                a, layer = cand[i]
                if unique[i]:
                    scores[i] = 2.0
                    answers[C.SYS_SCORE][i] = (a, "OK_UNIQUE")
                elif has_cand[i]:
                    scores[i] = p[i]
                    answers[C.SYS_SCORE][i] = (a, f"SCORE:{layer}") if p[i] >= thr else (None, "LOW_SCORE")
                else:
                    answers[C.SYS_SCORE][i] = (None, layer)
        wrong = np.array([has_cand[i] and not label[i] for i in range(n)])
        return {"answers": answers, "params": params_of, "log": log, "folds": folds, "scores": scores, "wrong": wrong}

    def _store(self, leak: str, name: str, answers: list, params: list, k, kind: str) -> None:
        layers = self.layers[leak]
        res = [C.to_resolution(name, L, a, r, p) for L, (a, r), p in zip(layers, answers, params)]
        self.systems[(leak, name)] = {"res": res, "rec": [self.base._score(i, x) for i, x in enumerate(res)],
                                      "k": k, "kind": kind}

    def build_systems(self) -> None:
        self.matrices = {leak: self.outcome_matrices(leak) for leak in self.layers}
        self.step("matrices", "DONE")
        self.systems: dict[tuple, dict] = {}
        self.selection_log: list[dict] = []
        self.oof_results: dict[tuple, dict] = {}
        for leak in self.layers:
            for name in REF_NAMES:
                ref = self.geo.systems[(leak, name)]
                self.systems[(leak, name)] = {**ref, "kind": "reference_a8"}
            n = len(self.layers[leak])
            for fam, params in C.FIXED_POINTS.items():
                ans = [C.apply_family(L, fam, params) for L in self.layers[leak]]
                self._store(leak, fam + "-FIXED", ans, [params] * n, None, "fixed")
            for k, suffix in ((K_MAIN, ""), (K_SENS, LOCO)):
                res = self.oof(leak, k)
                self.oof_results[(leak, k)] = res
                self.selection_log.extend(res["log"])
                for fam in (*C.FAMILIES, C.SYS_SCORE):
                    self._store(leak, fam + suffix, res["answers"][fam], res["params"][fam], k, "oof")
        self.step("systems", "DONE", systems=len(self.systems))

    # -- tables ------------------------------------------------------------------------------------------

    def metric_rows(self) -> list[dict]:
        S = self.base.S
        rows = []
        for (leak, name), sysd in self.systems.items():
            for slice_type, value, subset in S.slice_defs(sysd["rec"]):
                if (leak != MAIN_LEAK or LOCO in name or sysd["kind"] == "fixed") and slice_type != "ALL":
                    continue
                cell = S.summarize_cell(subset, True, CI_SEED, self.args.resamples)
                cell.update(self.base.accepted_ci(subset))
                rows.append({"system": name, "leak_filter": leak, "kind": sysd["kind"], "k_folds": sysd["k"],
                             "slice_type": slice_type, "slice": value, **cell})
        return rows

    @staticmethod
    def reference_of(name: str) -> str:
        return G.SYS_INDEX_GEOM + LOCO if name.endswith(LOCO) else G.SYS_INDEX_GEOM

    def paired_rows(self) -> list[dict]:
        S = self.base.S
        rows = []
        for (leak, name), sysd in self.systems.items():
            for ref_name in dict.fromkeys((self.reference_of(name), V.SYS_ABSTAIN)):  # ordered, no duplicates
                if ref_name == name or name == V.SYS_ABSTAIN:
                    continue
                recs, ref = sysd["rec"], self.systems[(leak, ref_name)]["rec"]
                clusters = {"new_ward": [r["cluster"] for r in recs]}
                for metric, fld in (("silent", "silent"), ("coverage", "answered"), ("accuracy", "correct")):
                    cmp_ = S.paired_comparison([r[fld] for r in recs], [r[fld] for r in ref], clusters, CI_SEED,
                                               self.args.resamples)
                    ci = cmp_.get("delta_ci_new_ward", {})
                    rows.append({"system": name, "leak_filter": leak, "reference": ref_name, "metric": metric,
                                 "n": cmp_["n"], "status": cmp_["status"], "system_value": cmp_.get("accuracy_a"),
                                 "reference_value": cmp_.get("accuracy_b"), "delta": cmp_.get("delta"),
                                 "system_only": cmp_.get("a_right_b_wrong"), "reference_only": cmp_.get("a_wrong_b_right"),
                                 "mcnemar_p": RR._pfmt((cmp_.get("mcnemar") or {}).get("p_value")),
                                 "delta_ci_low": ci.get("ci_low"), "delta_ci_high": ci.get("ci_high"),
                                 "n_clusters": ci.get("n_clusters"), "ci_status": ci.get("status")})
        return rows

    def verdict_rows(self, metrics: list[dict], paired: list[dict]) -> list[dict]:
        main = {(r["system"], r["leak_filter"]): r for r in metrics if r["slice_type"] == "ALL"}
        pair = {(r["system"], r["leak_filter"], r["reference"], r["metric"]): r for r in paired}
        out = []
        for (name, leak), row in main.items():
            if name in (V.SYS_ABSTAIN, G.SYS_INDEX_GEOM, G.SYS_INDEX_GEOM + LOCO):
                continue
            ref_name = self.reference_of(name)
            ref, abst = main[(ref_name, leak)], main[(V.SYS_ABSTAIN, leak)]
            ds, dc = pair[(name, leak, ref_name, "silent")], pair[(name, leak, ref_name, "coverage")]
            ads, adc = pair[(name, leak, V.SYS_ABSTAIN, "silent")], pair[(name, leak, V.SYS_ABSTAIN, "coverage")]
            out.append({
                "system": name, "leak_filter": leak, "kind": row["kind"], "answered": row["answered"],
                "correct": row["correct"], "silent_errors": row["silent_errors"], "reference": ref_name,
                "reference_answered": ref["answered"], "reference_silent": ref["silent_errors"],
                "delta_silent_vs_ref": ds["delta"], "delta_silent_ci_low": ds["delta_ci_low"],
                "delta_silent_ci_high": ds["delta_ci_high"], "delta_coverage_vs_ref": dc["delta"],
                "delta_coverage_ci_low": dc["delta_ci_low"], "delta_coverage_ci_high": dc["delta_ci_high"],
                "verdict_a12": C.improvement_verdict(row["answered"], row["silent_errors"], ref["answered"],
                                                     ref["silent_errors"], abst["answered"], ds["delta_ci_high"],
                                                     dc["delta_ci_low"]),
                "abstain_answered": abst["answered"], "abstain_silent": abst["silent_errors"],
                "delta_silent_vs_abstain_ci": f"[{RR._fmt(ads['delta_ci_low'])}; {RR._fmt(ads['delta_ci_high'])}]",
                "delta_coverage_vs_abstain_ci": f"[{RR._fmt(adc['delta_ci_low'])}; {RR._fmt(adc['delta_ci_high'])}]",
                "verdict_a8_criterion": C.a8_verdict(row["answered"], row["silent_errors"], abst["answered"],
                                                     abst["silent_errors"], ads["delta_ci_high"], adc["delta_ci_low"])})
        return out

    def curve_rows(self) -> tuple[list[dict], list[dict]]:
        n = len(self.base.rows07)
        curves, summary = [], []
        for (leak, k), res in self.oof_results.items():
            label = f"{C.SYS_SCORE} (K={k})"
            rows, aurc = V.risk_coverage(res["scores"], res["wrong"], n)
            for r in rows:
                curves.append({"leak_filter": leak, "score": label, **r})
            rec = self.systems[(leak, C.SYS_SCORE + ("" if k == K_MAIN else LOCO))]["rec"]
            a, c, s = counts_of(rec)
            summary.append({"leak_filter": leak, "score": label, "aurc": aurc, "points": len(rows),
                            "max_coverage": max((r["coverage"] for r in rows), default=None),
                            "selected_answered": a, "selected_silent": s,
                            "rows_with_candidate_or_unique": int((res["scores"] > V.NEVER / 2).sum())})
        return curves, summary

    def main_systems(self, leak: str = MAIN_LEAK) -> list[str]:
        return [name for (lk, name), sysd in self.systems.items() if lk == leak and LOCO not in name]

    def error_set_rows(self) -> list[dict]:
        a2 = {i for i, r in enumerate(self.systems[(MAIN_LEAK, V.SYS_ABSTAIN)]["rec"]) if r["silent"]}
        ig = {i for i, r in enumerate(self.systems[(MAIN_LEAK, G.SYS_INDEX_GEOM)]["rec"]) if r["silent"]}
        rows = []
        for name in self.main_systems():
            recs = self.systems[(MAIN_LEAK, name)]["rec"]
            silent = {i for i, r in enumerate(recs) if r["silent"]}
            for label, errs in (("24 silent errors of A2 ABSTAIN (L2)", a2), ("24 silent errors of INDEX+GEOM (L2, K=5)", ig)):
                rows.append({"system": name, "error_set": label, "rows": len(errs),
                             "now_correct": sum(recs[i]["correct"] for i in errs),
                             "now_abstain": sum(not recs[i]["answered"] for i in errs),
                             "still_wrong": sum(recs[i]["silent"] for i in errs),
                             "new_errors_outside_set": len(silent - errs), "silent_total": len(silent)})
        return rows

    def split_rows(self) -> list[dict]:
        rows = []
        for name in self.main_systems():
            recs = self.systems[(MAIN_LEAK, name)]["rec"]
            for label, pred in ((f"HinhThucSapNhap = {PARTIAL_FORM}", lambda r: r["hinhthuc"] == PARTIAL_FORM),
                                (f"cluster {BIG_CLUSTER}", lambda r: r["cluster"] == BIG_CLUSTER),
                                (f"other 22 clusters", lambda r: r["cluster"] != BIG_CLUSTER)):
                sub = [r for r in recs if pred(r)]
                a, c, s = counts_of(sub)
                rows.append({"system": name, "subset": label, "rows": len(sub), "answered": a, "correct": c,
                             "silent_errors": s, "accuracy_answered": round(c / a, 4) if a else "NOT_EVALUABLE_NO_SUPPORT",
                             "coverage": round(a / len(sub), 4) if sub else None})
        return rows

    def hn_status_rows(self) -> list[dict]:
        rows = []
        cp = self.systems[(MAIN_LEAK, C.SYS_CONS_POINT + "-FIXED")]["rec"]
        for scope, keep in (("rows needing an old ward (not unique, lookup ok)", lambda i: True),
                            ("of which not answered by CONSENSUS+POINT-FIXED", lambda i: not cp[i]["answered"])):
            idx = [i for i, L in enumerate(self.layers[MAIN_LEAK]) if not C.is_terminal(L.ev) and keep(i)]
            for label, gate_params in (("fixed gates (n_min 3, rho 0.6, d_max 50)", (3, 0.6, 50.0)),
                                       ("loosest grid gates (n_min 3, rho 0.6, d_max 200)", (3, 0.6, 200.0))):
                cnt = Counter(C.hn_gate(self.layers[MAIN_LEAK][i].he, *gate_params) or "PASS" for i in idx)
                for status, v in sorted(cnt.items()):
                    rows.append({"scope": scope, "gates": label, "status": status, "rows": v, "of": len(idx)})
        return rows

    def layer_rows(self) -> list[dict]:
        """Descriptive (uses gold): each layer's vote at the fixed parameters, on the main filter."""
        rows = []
        a2 = {i for i, r in enumerate(self.systems[(MAIN_LEAK, V.SYS_ABSTAIN)]["rec"]) if r["silent"]}
        p = {**C.FIXED_LAYERS, "density": DENSITY_THRESHOLDS[-1]}
        votes = [C.layer_votes(L, p) for L in self.layers[MAIN_LEAK]]
        for layer in C.LAYERS:
            idx = [i for i, v in enumerate(votes) if v[layer] is not None]
            right = [i for i in idx if v_ok(votes[i][layer], self.gold(i))]
            rows.append({"layer": layer, "params": "fixed layers; XWALK with density >= " + str(DENSITY_THRESHOLDS[-1]),
                         "votes": len(idx), "right": len(right), "wrong": len(idx) - len(right),
                         "votes_on_a2_errors": sum(i in a2 for i in idx),
                         "right_on_a2_errors": sum(i in a2 for i in right)})
        return rows

    def error_analysis_rows(self) -> tuple[list[dict], list[dict]]:
        import shapely

        recs = {name: self.systems[(MAIN_LEAK, name)]["rec"] for name in self.main_systems()}
        a2 = {i for i, r in enumerate(recs[V.SYS_ABSTAIN]) if r["silent"]}
        ig = {i for i, r in enumerate(recs[G.SYS_INDEX_GEOM]) if r["silent"]}
        combos = [n for n in recs if n.startswith("T2-COMBO")]
        idx = sorted(a2 | ig | {i for n in combos for i, r in enumerate(recs[n]) if r["silent"]})
        d07 = self.geo.data07_points()
        cmap = self.geo.candidate_map()
        p = C.FIXED_LAYERS
        rows = []
        for i in idx:
            L = self.layers[MAIN_LEAK][i]
            row = self.base.rows07[i]
            code, gold = row["MaPhuongXaMoi"], self.gold(i)
            ctx = self.ctx.get(code)
            gold_m = ctx.cand_m.get(gold) if ctx else None
            located = self.located[MAIN_LEAK].get((code, street_key(self.base.house_street_new[i][1])), [])
            gold_pts = sum(lp.located == gold for lp in located)
            shares = C.len_share(L.ge, p["buffer"])
            index_ans = V.rule_abstain(L.ev)[0]

            def dist_to_gold(xy):
                if xy is None or gold_m is None:
                    return None
                return round(float(gold_m.distance(shapely.Point(*xy))), 1)

            def dist_to_gold_boundary(xy):
                if xy is None or gold_m is None:
                    return None
                return round(float(gold_m.boundary.distance(shapely.Point(*xy))), 1)

            d07_xy = None
            if ctx is not None and row["ID_Node"] in d07:
                x, y = ctx.to_xy([d07[row["ID_Node"]][0]], [d07[row["ID_Node"]][1]])
                d07_xy = (float(x[0]), float(y[0]))
            out = {
                "ID_Node": row["ID_Node"], "cluster": code, "hinhthuc": row["HinhThucSapNhap"],
                "in_a2_errors": i in a2, "in_index_geom_errors": i in ig, "n_candidates": len(cmap[code]),
                "geometry_usable": L.ge.usable, "gold_has_polygon": gold_m is not None,
                "point_status": L.pe.status, "points_in_ward": L.pe.n_in_ward, "points_located": L.pe.n_located,
                "points_located_without_ward_tag": L.pe.n_without_ward_tag, "points_located_in_gold": gold_pts,
                "point_nearest_is_gold": (L.pe.nearest_key == gold) if L.pe.nearest_key else None,
                "point_delta": L.pe.delta,
                "point_nearest_dist_to_gold_m": dist_to_gold(L.pe.nearest_xy),
                "hn_status": L.he.status, "hn_gate_fixed": C.hn_gate(L.he, p["n_min"], p["rho_min"], p["d_max"]) or "PASS",
                "hn_points": L.he.n_points, "hn_rho": round(L.he.rho, 3) if L.he.rho is not None else None,
                "hn_mode": L.he.mode or None, "hn_extrapolation_m": round(L.he.extrap_m, 1) if L.he.mode else None,
                "hn_located_is_gold": (L.he.located == gold) if L.he.located else None,
                "hn_placed_dist_to_gold_m": dist_to_gold(L.he.placed_xy),
                "index_answer_is_gold": (index_ans.key == gold) if index_ans is not None else None,
                "len_share_gold": round(shares.get(gold, 0.0), 4) if shares is not None else None,
                "len_share_index_answer": round(shares.get(index_ans.key, 0.0), 4) if (shares and index_ans) else None,
                "oracle_data07_point_dist_to_gold_m": dist_to_gold(d07_xy),
                "oracle_data07_point_dist_to_gold_boundary_m": dist_to_gold_boundary(d07_xy),
            }
            for name in recs:
                r, res = recs[name][i], self.systems[(MAIN_LEAK, name)]["res"][i]
                out[f"outcome:{name}"] = "RIGHT" if r["correct"] else ("WRONG" if r["answered"] else "ABSTAIN")
                if r["silent"] and name.startswith("T2-COMBO"):
                    out[f"wrong_decided_by:{name}"] = C.decided_by(res.reason)
            rows.append(out)
        # cause counts of the silent errors of each A12 system (declared checks, counts only)
        cause_rows = []
        for name in [V.SYS_ABSTAIN, G.SYS_INDEX_GEOM, *combos]:
            errs = [r for r in rows if r[f"outcome:{name}"] == "WRONG"]
            cnt = Counter()
            for r in errs:
                cnt["silent_errors"] += 1
                cnt["gold_has_no_located_point_on_street"] += r["points_located_in_gold"] == 0
                cnt["ward_geometry_unusable"] += not r["geometry_usable"]
                cnt["gold_without_polygon"] += not r["gold_has_polygon"]
                db = r.get(f"wrong_decided_by:{name}", "")
                cnt[f"decided_by_{db or 'INDEX_or_A8'}"] += 1
                if db == "POINT" and r["point_nearest_dist_to_gold_m"] is not None:
                    cnt["point_decided_nearest_within_30m_of_gold"] += r["point_nearest_dist_to_gold_m"] <= BOUNDARY_DIAG_M
                if db == "HN" and r["hn_placed_dist_to_gold_m"] is not None:
                    cnt["hn_decided_placed_within_30m_of_gold"] += r["hn_placed_dist_to_gold_m"] <= BOUNDARY_DIAG_M
                b = r["oracle_data07_point_dist_to_gold_boundary_m"]
                if b is not None:
                    cnt["oracle_data07_point_within_30m_of_gold_boundary"] += b <= BOUNDARY_DIAG_M
                d = r["oracle_data07_point_dist_to_gold_m"]
                if d is not None:
                    cnt["oracle_data07_point_outside_gold_polygon"] += d > 0
                cnt["index_answer_wrong"] += r["index_answer_is_gold"] is False
                cnt["len_share_index_answer_ge_0.99"] += (r["len_share_index_answer"] or 0) >= 0.99
            for c, v in sorted(cnt.items()):
                cause_rows.append({"system": name, "count": c, "rows": v})
        return rows, cause_rows

    def density_rows(self) -> list[dict]:
        sizes = Counter(r["MaPhuongXaMoi"] for r in self.base.rows07)
        cmap = self.geo.candidate_map()
        rows = []
        for code in sorted(cmap):
            d = self.density.get(code)
            parts = d["parts"].values() if d else []
            rows.append({"new_ward_code": code, "rows": sizes[code], "candidates": len(cmap[code]),
                         "geometry_usable": d is not None,
                         "buildings_in_ward": sum(p["buildings"] or 0 for p in parts) if d else None,
                         "area_km2_candidate_parts": round(sum(p["area_km2"] or 0 for p in parts), 3) if d else None,
                         "min_density_per_km2": round(d["min_density"], 1) if d and d["min_density"] is not None else None,
                         "median_density_per_km2": round(d["median_density"], 1) if d and d["median_density"] is not None else None,
                         "candidate_parts_below_min_area": sum(p["density"] is None for p in parts) if d else None,
                         "xwalk_vote_allowed_at": ";".join(str(t) for t in DENSITY_THRESHOLDS[1:]
                                                           if d and d["min_density"] is not None and d["min_density"] >= t)})
        return rows

    # -- execute -------------------------------------------------------------------------------------------

    def execute(self) -> int:
        self.t0 = self.geo.t0 = started = time.time()
        if self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        checks, repro, bad = self.geo.setup_and_reproduce()
        if bad:
            print("A2 PREFLIGHT / REPORT 33-41 MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(bad, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        self.step("reproduce_a2", "PASS", checks=len(checks) + len(repro))
        if not self.geo.interim.exists():
            print(f"STOP: A8 v3 interim {self.geo.interim} missing (run scripts/92 --gadm first)", file=sys.stderr)
            return 2
        self.geo.load_geometry()
        gate = self.geo.gate()
        if not gate["summary"]["gate_pass"]:
            print("STOP: A8 v3 feasibility gate does not pass", file=sys.stderr)
            return 2
        self.geo.build_systems()
        a8 = self.reproduce_a8()
        bad = {k: v for k, v in a8.items() if not v["ok"]}
        if bad:
            print("A8 v3 REPRODUCTION MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(bad, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        self.step("reproduce_a8_v3", "PASS", checks=len(a8))
        self.build_layers()
        point_counts = self.point_count_rows()
        self.step("layers", "DONE", density=len(self.density))
        if self.args.layers_only:
            for r in point_counts:
                print(r)
            for r in self.density_rows():
                print({k: r[k] for k in ("new_ward_code", "rows", "min_density_per_km2", "median_density_per_km2")})
            return 0
        self.out.mkdir(parents=True)
        manifest = self.declared_manifest(checks, repro, a8, gate, point_counts)  # frozen from here on
        self.step("declared", "DONE")

        self.build_systems()
        metrics = self.metric_rows()
        paired = self.paired_rows()
        verdicts = self.verdict_rows(metrics, paired)
        self.step("metrics", "DONE")
        curves, aurc = self.curve_rows()
        errors, causes = self.error_analysis_rows()
        metric_cols = ["system", "leak_filter", "kind", "k_folds", *RR.METRIC_COLUMNS[2:]]
        fold_rows = [{"k": k, "leak_filter": lk, "cluster": c, "fold": f, "rows": Counter(self.geo.v2.clusters)[c]}
                     for (lk, k), res in self.oof_results.items() if lk == MAIN_LEAK for c, f in sorted(res["folds"].items())]
        err_cols = sorted({k for r in errors for k in r}, key=lambda c: (list(errors[0]).index(c) if c in errors[0] else 999, c))
        tables = {
            "a12_reproduction_a8": ([{"check": k, **{kk: json.dumps(vv) if isinstance(vv, list) else vv
                                                     for kk, vv in v.items()}} for k, v in a8.items()], None),
            "a12_point_counts": (point_counts, None),
            "a12_density_clusters": (self.density_rows(), None),
            "a12_metrics": (metrics, metric_cols),
            "a12_main": ([r for r in metrics if r["slice_type"] == "ALL"], metric_cols),
            "a12_paired": (paired, None),
            "a12_verdicts": (verdicts, None),
            "a12_risk_coverage": (curves, None),
            "a12_aurc": (aurc, None),
            "a12_selection_log": (self.selection_log, None),
            "a12_folds": (fold_rows, None),
            "a12_error_sets": (self.error_set_rows(), None),
            "a12_splits": (self.split_rows(), None),
            "a12_hn_status": (self.hn_status_rows(), None),
            "a12_layer_votes": (self.layer_rows(), None),
            "a12_error_analysis": (errors, err_cols),
            "a12_cause_counts": (causes, None),
        }
        counts = {name: RR.write_csv(self.out / "tables" / f"{name}.csv", rows, cols or list(rows[0]))
                  for name, (rows, cols) in tables.items()}
        n_pred = 0
        with (self.out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for (leak, name), sysd in sorted(self.systems.items()):
                with_flags = leak == MAIN_LEAK and sysd["kind"] != "reference_a8"
                for i, (res, rec) in enumerate(zip(sysd["res"], sysd["rec"])):
                    item = {"ID_Node": self.base.rows07[i]["ID_Node"], "system": name, "leak_filter": leak,
                            "k_folds": sysd["k"], "answer": res.answer.cid if res.answer else None,
                            "abstain": res.status != "ANSWER", "reason": res.reason, "correct": rec["correct"],
                            "silent_error": rec["silent"]}
                    if with_flags:
                        item["flags"] = res.flags
                    stream.write(json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
                    n_pred += 1
        RR.dump_json(self.out / "metrics.json", {
            "label": "A12 T2 new->old combining INDEX, GEOM, POINT, HN, XWALK with LEN-SHARE/DENSITY filters on Data 07 "
                     "(labels, points, streets and new polygons from OSM; old polygons GADM 4.1); see report 44",
            "metrics": [r for r in metrics if r["slice_type"] == "ALL"], "verdicts": verdicts, "aurc": aurc})
        manifest.update({
            "stage": "completed", "finished_at": RR.now_iso(), "elapsed_seconds": round(time.time() - started, 1),
            "max_rss_gb": round(GS.rss_gb(), 2), "build_log": self.log,
            "rows_out": {"predictions": n_pred, **{f"table:{k}": v for k, v in counts.items()}},
            "output_sha256": {str(p.relative_to(self.out)).replace("\\", "/"): RR.sha256_file(p)
                              for p in sorted(self.out.rglob("*")) if p.is_file() and p.name != "run_manifest.json"}})
        RR.dump_json(self.out / "run_manifest.json", manifest)
        print(f"done: {n_pred} predictions -> {self.out}")
        return 0


def v_ok(cand, gold) -> bool:
    return cand is not None and gold is not None and cand.key == gold


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--layers-only", action="store_true",
                        help="reproduce A8 and build the label-free layers, print counts and densities, write nothing")
    args = parser.parse_args(argv)
    return ComboRun(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
