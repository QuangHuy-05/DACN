"""A13: T2 new -> old with a street axis for dual carriageways and branches, so the HN layer of A12 can run.

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.94_run_t2_hn_axis --out-dir data/processed/evaluation/sprint04/t2_hn_axis_20261104_v1

The output directory must not exist.  Order of work (exit code 2 before anything is written when a step fails):
(1) A2 preflight, report-33/41 numbers and the A8 v3 run are rebuilt and checked (as A12 does); (2) the A12 run is
rebuilt in memory and compared with ``t2_geo_combo_20261104_v1`` (every system, filter and fold scheme: the counts
of ``a12_main.csv`` and every row of ``predictions.jsonl``); (3) the HN layer is rebuilt with the street axis of
``src/evaluation/t2_hn_axis.py`` (the only change; no gold) and its label-free status counts are recorded; (4) the
declaration is written to ``run_manifest.json`` as ``DECLARED_BEFORE_SCORING``; (5) thresholds are chosen on
training clusters and applied out of fold; only then the pooled numbers are computed.
"""

from __future__ import annotations

import argparse
from collections import Counter
import contextlib
import importlib
import json
from pathlib import Path
import platform
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S93 = importlib.import_module("scripts.93_run_t2_geo_combo")
GS, RR = S93.GS, S93.RR

from src.evaluation import t2_geo_combo as C  # noqa: E402
from src.evaluation import t2_geo_reverse as G  # noqa: E402
from src.evaluation import t2_hn_axis as H  # noqa: E402
from src.evaluation import t2_reverse_v2 as V  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_hn_axis_20261104_v2")
A12_RUN = Path("data/processed/evaluation/sprint04/t2_geo_combo_20261104_v1")
SCRIPT_VERSION = "94_run_t2_hn_axis v2"
VERSION_REASON = (
    "v1 (t2_hn_axis_20261104_v1, kept) had a naming bug in a12_counterpart: names of the new rules contain '-AXIS' "
    "(T2-AXIS-...), so their rows of the secondary table a13_vs_counterpart (reference INDEX+GEOM) were missing; the "
    "same comparison was already in a13_paired.  v2 fixes only that helper; rules, grids, folds and seeds are unchanged")
MAIN_LEAK, K_MAIN, K_SENS, LOCO = S93.MAIN_LEAK, S93.K_MAIN, S93.K_SENS, S93.LOCO
FOLD_SEED, CI_SEED = S93.FOLD_SEED, S93.CI_SEED
SOURCE_FILES = ("src/evaluation/t2_hn_axis.py", "scripts/94_run_t2_hn_axis.py", *S93.SOURCE_FILES)

# A12 families whose answers can depend on HN; recomputed on the axis layers with the suffix -AXIS.
HN_FAMILIES = (C.SYS_CONS_POINT_HN, C.SYS_VOTE, C.SYS_SCORE)
# A12 families that never read HN; recomputed too and required to be identical (a check, not a result).
NO_HN_FAMILIES = (C.SYS_CONS, C.SYS_CONS_POINT)

SYSTEMS_DECLARED = {
    **{k: v for k, v in S93.SYSTEMS_DECLARED.items() if k in (V.SYS_ABSTAIN, G.SYS_INDEX_GEOM, G.SYS_GEOM)},
    **{fam + H.AXIS_SUFFIX: f"A12 {fam} unchanged, except that the HN layer uses the street axis (A13)"
       for fam in HN_FAMILIES},
    H.SYS_IG_HN_VETO: "A8 v3 INDEX+GEOM (same grid); an answer is withdrawn (HN_VETO) when the HN-AXIS position passes "
                      "its gates and lies in another candidate; never adds an answer",
    H.SYS_IG_HN_OVERRIDE: "A8 v3 INDEX+GEOM (same grid); an HN-AXIS position that passes its gates and is compatible "
                          "with the street geometry (A12 rule) replaces a disagreeing answer (HN_OVERRIDE) or answers an "
                          "abstained row (HN_POSITION); a disagreeing HN position incompatible with the geometry -> "
                          "abstain (HN_GEOM_CONFLICT)",
    "references": "A12 systems as stored (same names), rebuilt and checked row by row",
}
IMPROVEMENT_CRITERION = {
    **S93.IMPROVEMENT_CRITERION,
    "a13_secondary": "Each -AXIS family is also compared with its A12 counterpart (same name without -AXIS), and "
                     "HN-VETO / HN-OVERRIDE with INDEX+GEOM, by the same rule (C.improvement_verdict with that system as "
                     "reference): this isolates the effect of the axis.  5 A13 systems on the main filter, no "
                     "multiplicity correction (none is needed if nothing is IMPROVED).",
}
AXIS_RULE = {
    "status": "DECLARED_BEFORE_SCORING",
    "changed_step": "t2_geo_combo.merge_street_line (A12): only when line_merge leaves several pieces",
    "snap_m": H.AXIS_SNAP_M, "cover_buffer_m": H.AXIS_COVER_BUFFER_M, "min_cover": H.AXIS_MIN_COVER,
    "text": "pieces after line_merge -> graph, nodes = end points clustered within snap_m (single linkage), closed pieces "
            "kept only for coverage; in each component the axis is the shortest path between the two nodes farthest "
            "apart in straight line; the longest axis over components is kept iff >= min_cover of the street length in "
            "the ward lies within cover_buffer_m of it, else NON_LINEAR_STREET.  Everything after (projection, gates, "
            "location) is A12's hn_evidence, unchanged.  No grid over the axis rule.",
}


@contextlib.contextmanager
def axis_merge():
    """Swap A12's merge step for the axis rule while the layers are rebuilt (restored afterwards)."""
    original = C.merge_street_line
    C.merge_street_line = H.merge_street_line_axis
    try:
        yield
    finally:
        C.merge_street_line = original


def axis_name(name: str) -> str:
    """'T2-COMBO-VOTE' -> 'T2-COMBO-VOTE-AXIS'; keeps '-FIXED' and '@LOCO23' at the end."""
    for fam in HN_FAMILIES:
        if name == fam or name.startswith(fam + "-FIXED") or name.startswith(fam + "@"):
            return fam + H.AXIS_SUFFIX + name[len(fam):]
    return name


def family_of(name: str) -> str | None:
    for fam in (*HN_FAMILIES, *NO_HN_FAMILIES):
        if name == fam or name.startswith(fam + "-FIXED") or name.startswith(fam + "@"):
            return fam
    return None


def a12_counterpart(name: str) -> str | None:
    """A12 system an A13 system is compared with: the same family without -AXIS, or INDEX+GEOM for the new rules."""
    for fam in HN_FAMILIES:
        if name.startswith(fam + H.AXIS_SUFFIX):
            return fam + name[len(fam + H.AXIS_SUFFIX):]
    for fam in H.FAMILIES:
        if name.startswith(fam):
            return G.SYS_INDEX_GEOM + name[len(fam):] if name[len(fam):] in ("", LOCO) else None
    return None


class AxisRun(S93.ComboRun):
    def __init__(self, args: argparse.Namespace) -> None:
        super().__init__(args)

    # -- 2. A12 reproduction ---------------------------------------------------------------------------

    def reproduce_a12(self) -> dict:
        stored = {(r["system"], r["leak_filter"]): r for r in S93.read_rows(REPO / A12_RUN / "tables" / "a12_main.csv")}
        checks = {}
        for (leak, name), sysd in sorted(self.systems.items()):
            row = stored.get((name, leak))
            want = (int(row["answered"]), int(row["correct"]), int(row["silent_errors"])) if row else None
            got = S93.counts_of(sysd["rec"])
            checks[f"table:{name}@{leak}"] = {"expected": list(want) if want else None, "observed": list(got),
                                              "ok": want == got}
        missing = {k for k in stored if (k[1], k[0]) not in self.systems}
        checks["table:systems_missing"] = {"expected": 0, "observed": len(missing), "ok": not missing}
        pred = {}
        with (REPO / A12_RUN / "predictions.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                rec = json.loads(line)
                pred[(rec["system"], rec["leak_filter"], rec["ID_Node"])] = (rec["answer"], rec["abstain"], rec["reason"])
        diff = n = 0
        for (leak, name), sysd in self.systems.items():
            for i, r in enumerate(sysd["res"]):
                n += 1
                diff += pred.get((name, leak, self.base.rows07[i]["ID_Node"])) != \
                    (r.answer.cid if r.answer else None, r.status != "ANSWER", r.reason)
        checks["rows:all_systems"] = {"expected": [len(pred), 0], "observed": [n, diff], "ok": n == len(pred) and diff == 0}
        return checks

    # -- 3. axis layers (no gold) --------------------------------------------------------------------------

    def build_axis_layers(self) -> list[dict]:
        self.layers_a12 = self.layers
        self.located_a12 = self.located
        with axis_merge():
            self.build_layers()
        rows, info = [], {}
        for i, (La, Lx) in enumerate(zip(self.layers_a12[MAIN_LEAK], self.layers[MAIN_LEAK])):
            if La.he.status in ("NOT_NEEDED", "GEOMETRY_UNUSABLE"):
                continue
            code = self.base.rows07[i]["MaPhuongXaMoi"]
            street = street_key(self.base.house_street_new[i][1])
            if (code, street) not in info:
                info[(code, street)] = H.merge_street_axis(self.geo.lines.get(street, []) if street else [],
                                                            self.ctx[code])[2]
            rows.append({"i": i, "a12_status": La.he.status, "axis_status": Lx.he.status,
                         "axis_kind": info[(code, street)].kind, "pair": (code, street)})
        self.axis_rows, self.axis_info = rows, info
        return self.axis_count_rows()

    def axis_count_rows(self) -> list[dict]:
        """Label-free: how the A12 line status of the rows needing an old ward changes with the axis (L2)."""
        out = []
        cnt = Counter((r["a12_status"] if r["a12_status"] in ("NON_LINEAR_STREET",) else "A12_OTHER",
                       r["axis_kind"] if r["a12_status"] == "NON_LINEAR_STREET" else "-", r["axis_status"])
                      for r in self.axis_rows)
        for (a, k, x), v in sorted(cnt.items()):
            out.append({"scope": "rows (L2, needing an old ward, ward geometry usable)", "a12_hn_status": a,
                        "axis_kind": k, "a13_hn_status": x, "rows": v})
        pairs = {r["pair"] for r in self.axis_rows if r["a12_status"] == "NON_LINEAR_STREET"}
        kinds = Counter(self.axis_info[p].kind for p in pairs)
        for k, v in sorted(kinds.items()):
            covers = sorted(self.axis_info[p].cover for p in pairs if self.axis_info[p].kind == k
                            and self.axis_info[p].cover is not None)
            out.append({"scope": "(new ward, street) pairs that were NON_LINEAR_STREET in A12", "a12_hn_status":
                        "NON_LINEAR_STREET", "axis_kind": k, "a13_hn_status": "", "rows": v,
                        "median_pieces": float(np.median([self.axis_info[p].n_pieces for p in pairs
                                                          if self.axis_info[p].kind == k])),
                        "median_components": float(np.median([self.axis_info[p].n_components for p in pairs
                                                              if self.axis_info[p].kind == k])),
                        "min_cover": covers[0] if covers else None,
                        "median_cover": float(np.median(covers)) if covers else None})
        return out

    # -- 4. declaration ----------------------------------------------------------------------------------

    def declared_manifest_a13(self, preflight, repro, a8, a12, gate, point_counts, axis_counts) -> dict:
        manifest = self.declared_manifest(preflight, repro, a8, gate, point_counts)  # A12 fields (frozen inputs)
        manifest.update({
            "stage": "DECLARED_BEFORE_SCORING", "script_version": SCRIPT_VERSION, "created_at": RR.now_iso(),
            "python": platform.python_version(),
            "rule_versions": {**manifest["rule_versions"], "t2_hn_axis": H.RULE_VERSION},
            "package": "A13 (prompt in the opening note of this worktree, 04/11/2026); report 45",
            "version": {"version_reason": VERSION_REASON},
            "systems_declared": SYSTEMS_DECLARED,
            "axis_rule": AXIS_RULE,
            "axis_status_counts_label_free": axis_counts,
            "grids_a13": {fam: {"index_geom_grid": G.param_grid(G.SYS_INDEX_GEOM), "n_min": list(C.HN_N_MIN),
                                "rho_min": list(C.HN_RHO_MIN), "d_max_m": list(C.HN_D_MAX_M),
                                "size": len(H.param_grid(fam)), "order": "INDEX+GEOM grid outer, HN gates inner"}
                          for fam in H.FAMILIES},
            "fixed_points_a13": H.FIXED_POINTS,
            "improvement_criterion": IMPROVEMENT_CRITERION,
            "reproduction_a12": a12,
            "a12_run_sha256": {str(A12_RUN / n): RR.sha256_file(REPO / A12_RUN / n)
                               for n in ("tables/a12_main.csv", "predictions.jsonl", "run_manifest.json")},
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        })
        RR.dump_json(self.out / "run_manifest.json", manifest)
        return manifest

    # -- 5. systems --------------------------------------------------------------------------------------

    def oof_new(self, leak: str, k: int) -> dict:
        layers = self.layers[leak]
        n = len(layers)
        clusters = self.geo.v2.clusters
        folds = V.assign_cluster_folds(dict(Counter(clusters)), k, FOLD_SEED)
        fold_of = np.array([folds[c] for c in clusters])
        abst = np.array([V.rule_abstain(L.ev)[0] is not None for L in layers])
        answers = {fam: [None] * n for fam in H.FAMILIES}
        params_of = {fam: [{}] * n for fam in H.FAMILIES}
        log = []
        for f in range(k):
            test = fold_of == f
            train = ~test
            n_train = int(train.sum())
            floor = min(G.COVERAGE_FLOOR, float(abst[train].mean()))
            for fam in H.FAMILIES:
                answered, correct = self.matrices_new[leak][fam]
                silent = answered & ~correct
                gi = V.choose_operating_point(answered[:, train].sum(axis=1), silent[:, train].sum(axis=1), n_train, floor)
                params = H.param_grid(fam)[gi]
                log.append({"leak_filter": leak, "k": k, "fold": f, "family": fam, "params": json.dumps(params, sort_keys=True),
                            "train_rows": n_train, "train_answered": int(answered[gi, train].sum()),
                            "train_silent": int(silent[gi, train].sum()), "coverage_floor": round(floor, 4),
                            "test_rows": int(test.sum())})
                for i in np.flatnonzero(test):
                    answers[fam][i] = H.apply_family(layers[i], fam, params)
                    params_of[fam][i] = params
        return {"answers": answers, "params": params_of, "log": log, "folds": folds}

    def _store_new(self, leak: str, name: str, answers: list, params: list, k, kind: str) -> None:
        layers = self.layers[leak]
        res = [H.to_resolution(name, L, a, r, {**C.FIXED_LAYERS, **p}) for L, (a, r), p in zip(layers, answers, params)]
        self.systems[(leak, name)] = {"res": res, "rec": [self.base._score(i, x) for i, x in enumerate(res)],
                                      "k": k, "kind": kind}

    def build_all_systems(self) -> dict:
        a12 = self.a12_systems
        log_a12 = self.selection_log
        self.build_systems()  # all A12 families on the axis layers
        axis = self.systems
        checks = {}
        systems: dict[tuple, dict] = {}
        for (leak, name), sysd in a12.items():  # references, stored names
            systems[(leak, name)] = {**sysd, "kind": sysd["kind"] if sysd["kind"] == "reference_a8" else "reference_a12"}
        for (leak, name), sysd in axis.items():
            fam = family_of(name)
            if fam in NO_HN_FAMILIES:
                ref = a12[(leak, name)]
                same = all((a.answer.cid if a.answer else None, a.reason) == (b.answer.cid if b.answer else None, b.reason)
                           for a, b in zip(sysd["res"], ref["res"]))
                checks[f"unchanged:{name}@{leak}"] = {"expected": True, "observed": same, "ok": same}
            elif fam in HN_FAMILIES:
                systems[(leak, axis_name(name))] = {**sysd, "kind": sysd["kind"] + "_axis"}
        self.selection_log = [dict(r, layers="A12") for r in log_a12] + [dict(r, layers="AXIS") for r in self.selection_log]
        self.oof_results_axis = self.oof_results
        self.matrices_new = {}
        for leak in self.layers:
            layers = self.layers[leak]
            self.matrices_new[leak] = {}
            for fam in H.FAMILIES:
                grid = H.param_grid(fam)
                answered = np.zeros((len(grid), len(layers)), dtype=bool)
                correct = np.zeros((len(grid), len(layers)), dtype=bool)
                for gi, params in enumerate(grid):
                    for i, L in enumerate(layers):
                        ans, _ = H.apply_family(L, fam, params)
                        if ans is not None:
                            answered[gi, i] = True
                            correct[gi, i] = self.gold(i) is not None and ans.key == self.gold(i)
                self.matrices_new[leak][fam] = (answered, correct)
        self.systems = systems
        for leak in self.layers:
            n = len(self.layers[leak])
            for fam, params in H.FIXED_POINTS.items():
                ans = [H.apply_family(L, fam, params) for L in self.layers[leak]]
                self._store_new(leak, fam + "-FIXED", ans, [params] * n, None, "fixed_a13")
            for k, suffix in ((K_MAIN, ""), (K_SENS, LOCO)):
                res = self.oof_new(leak, k)
                self.selection_log.extend(dict(r, layers="AXIS") for r in res["log"])
                for fam in H.FAMILIES:
                    self._store_new(leak, fam + suffix, res["answers"][fam], res["params"][fam], k, "oof_a13")
        # sanity: with every HN gate failing, both A13 rules reduce to INDEX+GEOM (checked on the fixed point)
        self.step("systems_a13", "DONE", systems=len(self.systems))
        return checks

    # -- tables ----------------------------------------------------------------------------------------------

    def a13_names(self, leak: str = MAIN_LEAK) -> list[str]:
        return [name for (lk, name), s in self.systems.items() if lk == leak and s["kind"].endswith(("_axis", "_a13"))]

    def counterpart_rows(self) -> list[dict]:
        S = self.base.S
        rows = []
        for (leak, name), sysd in self.systems.items():
            if not sysd["kind"].endswith(("_axis", "_a13")):
                continue
            ref_name = a12_counterpart(name)
            if ref_name is None or (leak, ref_name) not in self.systems:
                continue
            recs, ref = sysd["rec"], self.systems[(leak, ref_name)]["rec"]
            clusters = {"new_ward": [r["cluster"] for r in recs]}
            out = {"system": name, "leak_filter": leak, "counterpart": ref_name}
            a, c, s = S93.counts_of(recs)
            ra, rc, rs = S93.counts_of(ref)
            out.update({"answered": a, "correct": c, "silent": s, "cp_answered": ra, "cp_correct": rc, "cp_silent": rs,
                        "rows_changed": sum((x.answer.cid if x.answer else None) != (y.answer.cid if y.answer else None)
                                            for x, y in zip(sysd["res"], self.systems[(leak, ref_name)]["res"]))})
            for metric, fld in (("silent", "silent"), ("coverage", "answered")):
                cmp_ = S.paired_comparison([r[fld] for r in recs], [r[fld] for r in ref], clusters, CI_SEED,
                                           self.args.resamples)
                ci = cmp_.get("delta_ci_new_ward", {})
                out.update({f"delta_{metric}": cmp_.get("delta"), f"delta_{metric}_ci_low": ci.get("ci_low"),
                            f"delta_{metric}_ci_high": ci.get("ci_high")})
            abst = S93.counts_of(self.systems[(leak, V.SYS_ABSTAIN)]["rec"])
            out["verdict_vs_counterpart"] = C.improvement_verdict(a, s, ra, rs, abst[0], out["delta_silent_ci_high"],
                                                                  out["delta_coverage_ci_low"])
            rows.append(out)
        return rows

    def hn_status_compare_rows(self) -> list[dict]:
        rows = []
        for label, layers in (("A12", self.layers_a12[MAIN_LEAK]), ("AXIS", self.layers[MAIN_LEAK])):
            idx = [i for i, L in enumerate(layers) if not C.is_terminal(L.ev)]
            for gates, gp in (("fixed gates (n_min 3, rho 0.6, d_max 50)", (3, 0.6, 50.0)),
                              ("loosest grid gates (n_min 3, rho 0.6, d_max 200)", (3, 0.6, 200.0))):
                cnt = Counter(C.hn_gate(layers[i].he, *gp) or "PASS" for i in idx)
                for status, v in sorted(cnt.items()):
                    rows.append({"layers": label, "gates": gates, "status": status, "rows": v, "of": len(idx)})
        return rows

    def error_rows_a13(self) -> tuple[list[dict], list[dict]]:
        """Rows in the silent errors of INDEX+GEOM, CONSENSUS (A12) or any A13 system (L2): HN before/after (uses gold)."""
        import shapely

        rec = lambda name: self.systems[(MAIN_LEAK, name)]["rec"]  # noqa: E731
        sets = {"INDEX+GEOM": G.SYS_INDEX_GEOM, "CONSENSUS": C.SYS_CONS}
        idx = sorted({i for name in [*sets.values(), *self.a13_names()] for i, r in enumerate(rec(name)) if r["silent"]})
        ig = {i for i, r in enumerate(rec(G.SYS_INDEX_GEOM)) if r["silent"]}
        p = C.FIXED_LAYERS
        rows = []
        for i in idx:
            La, Lx = self.layers_a12[MAIN_LEAK][i], self.layers[MAIN_LEAK][i]
            row = self.base.rows07[i]
            gold = self.gold(i)
            ctx = self.ctx.get(row["MaPhuongXaMoi"])
            gold_m = ctx.cand_m.get(gold) if ctx else None

            def dist(xy):
                return round(float(gold_m.distance(shapely.Point(*xy))), 1) if (xy is not None and gold_m is not None) else None

            out = {"ID_Node": row["ID_Node"], "cluster": row["MaPhuongXaMoi"], "in_index_geom_errors": i in ig,
                   "hn_status_a12": La.he.status, "hn_status_axis": Lx.he.status,
                   "hn_gate_fixed_axis": C.hn_gate(Lx.he, p["n_min"], p["rho_min"], p["d_max"]) or "PASS",
                   "hn_gate_loose_axis": C.hn_gate(Lx.he, 3, 0.6, 200.0) or "PASS",
                   "hn_points_axis": Lx.he.n_points, "hn_rho_axis": round(Lx.he.rho, 3) if Lx.he.rho is not None else None,
                   "hn_mode_axis": Lx.he.mode or None,
                   "hn_extrapolation_m_axis": round(Lx.he.extrap_m, 1) if Lx.he.mode else None,
                   "hn_locate_status_axis": Lx.he.locate_status or None,
                   "hn_located_is_gold_axis": (Lx.he.located == gold) if Lx.he.located else None,
                   "hn_placed_dist_to_gold_m_axis": dist(Lx.he.placed_xy)}
            for name in [*sets.values(), *self.a13_names()]:
                r = rec(name)[i]
                out[f"outcome:{name}"] = "RIGHT" if r["correct"] else ("WRONG" if r["answered"] else "ABSTAIN")
            rows.append(out)
        causes = []
        for name in [G.SYS_INDEX_GEOM, *self.a13_names()]:
            errs = [r for r in rows if r[f"outcome:{name}"] == "WRONG"]
            cnt = Counter()
            for r in errs:
                cnt["silent_errors"] += 1
                cnt[f"hn_status_a12={r['hn_status_a12']}"] += 1
                cnt[f"hn_gate_loose_axis={r['hn_gate_loose_axis']}"] += 1
                if r["hn_located_is_gold_axis"] is not None:
                    cnt[f"hn_axis_located_is_gold={r['hn_located_is_gold_axis']}"] += 1
            for c, v in sorted(cnt.items()):
                causes.append({"system": name, "count": c, "rows": v})
        return rows, causes

    # -- execute ------------------------------------------------------------------------------------------------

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
        if any(not v["ok"] for v in a8.values()):
            print("A8 v3 REPRODUCTION MISMATCH: stop.", file=sys.stderr)
            print(json.dumps({k: v for k, v in a8.items() if not v["ok"]}, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        self.step("reproduce_a8_v3", "PASS", checks=len(a8))
        self.build_layers()
        point_counts = self.point_count_rows()
        self.build_systems()
        a12 = self.reproduce_a12()
        if any(not v["ok"] for v in a12.values()):
            print("A12 REPRODUCTION MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps({k: v for k, v in a12.items() if not v["ok"]}, ensure_ascii=False, indent=2)[:4000],
                  file=sys.stderr)
            return 2
        self.step("reproduce_a12", "PASS", checks=len(a12))
        self.a12_systems = self.systems
        axis_counts = self.build_axis_layers()
        self.step("axis_layers", "DONE", pairs=len(self.axis_info))
        if self.args.layers_only:
            for r in axis_counts:
                print(r)
            for r in self.hn_status_compare_rows():
                print(r)
            return 0
        self.out.mkdir(parents=True)
        manifest = self.declared_manifest_a13(checks, repro, a8, a12, gate, point_counts, axis_counts)
        self.step("declared", "DONE")

        unchanged = self.build_all_systems()
        if any(not v["ok"] for v in unchanged.values()):
            print("FAMILIES WITHOUT HN CHANGED ON THE AXIS LAYERS: stop.", file=sys.stderr)
            print(json.dumps({k: v for k, v in unchanged.items() if not v["ok"]}, indent=2), file=sys.stderr)
            return 2
        metrics = self.metric_rows()
        paired = self.paired_rows()
        verdicts = self.verdict_rows(metrics, paired)
        counterpart = self.counterpart_rows()
        self.step("metrics", "DONE")
        errors, causes = self.error_rows_a13()
        metric_cols = ["system", "leak_filter", "kind", "k_folds", *RR.METRIC_COLUMNS[2:]]
        tables = {
            "a13_reproduction": ([{"check": k, **{kk: json.dumps(vv) if isinstance(vv, list) else vv for kk, vv in v.items()}}
                                  for k, v in {**a12, **unchanged}.items()], None),
            "a13_axis_status": (axis_counts, None),
            "a13_hn_status": (self.hn_status_compare_rows(), None),
            "a13_metrics": (metrics, metric_cols),
            "a13_main": ([r for r in metrics if r["slice_type"] == "ALL"], metric_cols),
            "a13_paired": (paired, None),
            "a13_verdicts": (verdicts, None),
            "a13_vs_counterpart": (counterpart, None),
            "a13_selection_log": (self.selection_log, ["layers", *[c for c in self.selection_log[0] if c != "layers"]]),
            "a13_error_sets": (self.error_set_rows(), None),
            "a13_splits": (self.split_rows(), None),
            "a13_error_analysis": (errors, None),
            "a13_cause_counts": (causes, None),
        }
        counts = {name: RR.write_csv(self.out / "tables" / f"{name}.csv", rows,
                                     cols or list(dict.fromkeys(k for r in rows for k in r)) or ["empty"])
                  for name, (rows, cols) in tables.items()}
        n_pred = 0
        with (self.out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for (leak, name), sysd in sorted(self.systems.items()):
                if not sysd["kind"].endswith(("_axis", "_a13")):
                    continue
                for i, (res, rec) in enumerate(zip(sysd["res"], sysd["rec"])):
                    item = {"ID_Node": self.base.rows07[i]["ID_Node"], "system": name, "leak_filter": leak,
                            "k_folds": sysd["k"], "answer": res.answer.cid if res.answer else None,
                            "abstain": res.status != "ANSWER", "reason": res.reason, "correct": rec["correct"],
                            "silent_error": rec["silent"]}
                    if leak == MAIN_LEAK:
                        item["flags"] = res.flags
                    stream.write(json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
                    n_pred += 1
        RR.dump_json(self.out / "metrics.json", {
            "label": "A13 T2 new->old: A12 with a street axis for the HN layer, plus HN-VETO / HN-OVERRIDE on INDEX+GEOM "
                     "(Data 07; labels, points, streets and new polygons from OSM; old polygons GADM 4.1); see report 45",
            "metrics": [r for r in metrics if r["slice_type"] == "ALL"], "verdicts": verdicts,
            "vs_counterpart": counterpart})
        manifest.update({
            "stage": "completed", "finished_at": RR.now_iso(), "elapsed_seconds": round(time.time() - started, 1),
            "max_rss_gb": round(GS.rss_gb(), 2), "build_log": self.log,
            "rows_out": {"predictions": n_pred, **{f"table:{k}": v for k, v in counts.items()}},
            "output_sha256": {str(p.relative_to(self.out)).replace("\\", "/"): RR.sha256_file(p)
                              for p in sorted(self.out.rglob("*")) if p.is_file() and p.name != "run_manifest.json"}})
        RR.dump_json(self.out / "run_manifest.json", manifest)
        print(f"done: {n_pred} predictions -> {self.out}")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--layers-only", action="store_true",
                        help="reproduce A8 and A12, build the axis layers, print label-free counts, write nothing")
    args = parser.parse_args(argv)
    return AxisRun(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
