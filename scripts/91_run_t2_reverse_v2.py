"""A7: T2 new -> old with house-number range, margin and a continuous score, selected out of fold.

Run from the repository root in the main runtime (``~/.venv_dacn``):

    python -m scripts.91_run_t2_reverse_v2 --out-dir data/processed/evaluation/sprint04/t2_reverse_v2_20261103_v1

The output directory must not exist.  Order of work (stops with exit code 2 before writing anything
if a step fails): (1) the A2 preflight of ``scripts/86`` and the report-33 numbers of STRICT,
DEFAULT-MAIN, STREET-REV-MAIN/ABSTAIN/STRONG/HN-ABSTAIN are re-measured; (2) the declaration
(folds, grids, objective, criterion, fixed points) is written to ``run_manifest.json`` as
``DECLARED_BEFORE_SCORING``; (3) thresholds are chosen on training clusters and applied to the
held-out cluster fold; (4) only then are the pooled out-of-fold numbers computed.
Gold is read only by scoring/selection helpers (training clusters only for selection).
"""

from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import platform
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

RR = importlib.import_module("scripts.86_run_t2_reverse")  # reuse loading, preflight, index build, scoring

from src.evaluation import stats  # noqa: E402
from src.evaluation import t2_reverse_v2 as V  # noqa: E402

DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_reverse_v2_20261103_v1")
SCRIPT_VERSION = "91_run_t2_reverse_v2 v1"
FOLD_SEED = 20261103
K_MAIN = 5
K_SENS = 23
CI_SEED = RR.CI_SEED
MAIN_LEAK = "L2"
BASELINE_COVERAGE = 260 / 600  # ABSTAIN coverage of report 33 (criterion threshold)

# Report 33 (run t2_reverse_20261021_v2), leak filter L2: (answered, correct, silent errors).
EXPECTED_V1_L2 = {
    "T2-LOOKUP-STRICT": (0, 0, 0),
    "T2-LOOKUP-DEFAULT-MAIN": (600, 46, 554),
    "T2-STREET-REV-MAIN": (600, 336, 264),
    "T2-STREET-REV-ABSTAIN": (260, 236, 24),
    "T2-STREET-REV-STRONG": (144, 130, 14),
    "T2-STREET-REV-HN-ABSTAIN": (344, 285, 59),
}
EXPECTED_V1_ABSTAIN_OTHER = {"L1": (261, None, 25), "L3": (210, None, 23)}

SOURCE_FILES = ("src/evaluation/t2_reverse_v2.py", "scripts/91_run_t2_reverse_v2.py", "src/evaluation/t2_reverse.py",
                "src/evaluation/t2_lookup.py", "src/evaluation/t2_scorer.py", "src/evaluation/stats.py",
                "scripts/86_run_t2_reverse.py")

IMPROVEMENT_CRITERION = {
    "status": "DECLARED_BEFORE_SCORING",
    "text": "IMPROVED if, on pooled out-of-fold numbers, a system has (a) fewer silent errors than ABSTAIN with answered "
            ">= 260/600 (coverage >= 0.433) and the cluster CI (k=23) of the paired delta in silent errors excludes 0, "
            "or (b) more answered than ABSTAIN with silent errors <= 24 and the cluster CI of the paired delta in "
            "coverage excludes 0.  Better on the point estimate with a CI containing 0 is reported as "
            "INDISTINGUISHABLE.  Anything else is NOT_IMPROVED.  McNemar is reference only.",
}

SELECTION_OBJECTIVE = {
    "status": "DECLARED_BEFORE_SCORING",
    "text": "On the training clusters: minimise silent errors subject to coverage >= min(0.40, ABSTAIN coverage on the "
            "same training rows); ties -> more answered rows, then earlier position in the declared grid.  If no combo "
            "meets the floor, take the combo with most answered rows.  SCORE-OOF: threshold chosen by the same "
            "objective on the training-row scores of a logistic fitted on those rows.",
}


def declare_grids() -> dict:
    return {
        "RANGE": {"grid": V.param_grid(V.SYS_RANGE), "rule": "answer iff the query house number lies within delta of "
                  "exactly one candidate's same-parity [min,max] interval on the street; gate=False keeps ABSTAIN's "
                  "street-decisive answers, gate=True also requires the interval check there"},
        "MARGIN": {"grid": V.param_grid(V.SYS_MARGIN), "rule": "answer top candidate iff top support >= tau_s, "
                   "s1 > s2 and (s1-s2)/total_support >= tau_m"},
        "RANGE+MARGIN": {"grid": V.param_grid(V.SYS_RANGE_MARGIN), "rule": "MARGIN rule first; else rescue by a "
                         "unique interval at delta"},
        "SCORE-OOF": {"features": list(V.FEATURE_NAMES), "model": f"logistic, L2={V.LOGISTIC_L2}, standardised "
                      "features, Newton steps, fitted on training-cluster rows with an answer; label = plurality "
                      "answer equals gold; threshold by the selection objective"},
        "FIXED_POINTS": V.FIXED_POINTS,
    }


def aggregate_counts(recs: list[dict]) -> tuple[int, int, int]:
    return (sum(r["answered"] for r in recs), sum(r["correct"] for r in recs), sum(r["silent"] for r in recs))


class V2Run:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.base = RR.ReverseRun(args)
        self.out = self.base.out

    # -- step 1: reproduce --------------------------------------------------------------------

    def reproduce(self) -> dict:
        base = self.base
        checks = {}
        for leak_system, want in EXPECTED_V1_L2.items():
            key = (leak_system, "NA") if leak_system in (base.L.STRICT, base.L.DEFAULT_MAIN) else (leak_system, MAIN_LEAK)
            got = aggregate_counts(base.cells[key])
            checks[f"{leak_system}@{key[1]}"] = {"expected": list(want), "observed": list(got), "ok": got == want}
        for leak, (answered, _, silent) in EXPECTED_V1_ABSTAIN_OTHER.items():
            got = aggregate_counts(base.cells[(base.R.STREET_REV_ABSTAIN, leak)])
            checks[f"ABSTAIN@{leak}"] = {"expected": [answered, None, silent], "observed": list(got),
                                         "ok": got[0] == answered and got[2] == silent}
        # The v2 re-implementation of ABSTAIN must equal v1 ABSTAIN row by row.
        for leak in base.indexes:
            same = True
            for i, ev in enumerate(self.evidence[leak]):
                ans, _ = V.rule_abstain(ev)
                v1 = base.cells[(base.R.STREET_REV_ABSTAIN, leak)][i]
                same &= (ans is not None) == v1["answered"]
            checks[f"v2_abstain_equals_v1@{leak}"] = {"expected": True, "observed": same, "ok": same}
        return checks

    # -- inputs per leak filter ----------------------------------------------------------------

    def prepare(self) -> None:
        base = self.base
        self.gold_keys = [g.old.key if g.old else None for g in base.gold07]
        self.clusters = [g.new_cluster for g in base.gold07]
        self.evidence = {}
        for leak, index in base.indexes.items():
            self.evidence[leak] = [V.build_evidence(index, base.decisions[leak][i], *base.house_street_new[i])
                                   for i in range(len(base.rows07))]

    # -- step 3: selection out of fold ----------------------------------------------------------

    def outcome_matrices(self, evs: list) -> dict:
        n = len(evs)
        out = {}
        for fam in V.FAMILIES:
            grid = V.param_grid(fam)
            answered = np.zeros((len(grid), n), dtype=bool)
            correct = np.zeros((len(grid), n), dtype=bool)
            for gi, params in enumerate(grid):
                for i, ev in enumerate(evs):
                    ans, _ = V.apply_family(ev, fam, params)
                    if ans is not None:
                        answered[gi, i] = True
                        correct[gi, i] = self.gold_keys[i] is not None and ans.key == self.gold_keys[i]
            out[fam] = (answered, correct)
        return out

    def oof(self, leak: str, k: int) -> dict:
        """Out-of-fold answers for the three families and SCORE; selection log and folds."""
        evs = self.evidence[leak]
        n = len(evs)
        sizes = Counter(self.clusters)
        folds = V.assign_cluster_folds(dict(sizes), k, FOLD_SEED)
        fold_of = np.array([folds[c] for c in self.clusters])
        mats = self.matrices[leak]
        abst = np.array([V.rule_abstain(ev)[0] is not None for ev in evs])
        feats = np.vstack([V.score_features(ev) for ev in evs])
        has_answer = np.array([ev.decision.answer is not None and not ev.decision.reason for ev in evs])
        label = np.array([has_answer[i] and self.gold_keys[i] is not None and evs[i].decision.answer.key == self.gold_keys[i]
                          for i in range(n)])
        answers: dict[str, list] = {fam: [None] * n for fam in V.FAMILIES}
        answers[V.SYS_SCORE] = [None] * n
        scores = np.full(n, V.NEVER)
        log = []
        for f in range(k):
            test = fold_of == f
            train = ~test
            n_train = int(train.sum())
            floor = min(V.COVERAGE_FLOOR, float(abst[train].mean()))
            for fam in V.FAMILIES:
                answered, correct = mats[fam]
                silent = answered & ~correct
                gi = V.choose_operating_point(answered[:, train].sum(axis=1), silent[:, train].sum(axis=1), n_train, floor)
                params = V.param_grid(fam)[gi]
                log.append({"leak_filter": leak, "k": k, "fold": f, "family": fam, "params": params,
                            "train_rows": n_train, "train_answered": int(answered[gi, train].sum()),
                            "train_silent": int(silent[gi, train].sum()), "coverage_floor": round(floor, 4),
                            "test_rows": int(test.sum())})
                for i in np.flatnonzero(test):
                    answers[fam][i] = V.apply_family(evs[i], fam, params)
            fit_rows = train & has_answer
            model = V.fit_logistic(feats[fit_rows], label[fit_rows].astype(float))
            p = V.predict_logistic(model, feats)
            thresholds = np.unique(p[fit_rows])
            ans_t = np.array([(fit_rows & (p >= t)).sum() for t in thresholds])
            sil_t = np.array([(fit_rows & (p >= t) & ~label).sum() for t in thresholds])
            ti = V.choose_operating_point(ans_t, sil_t, n_train, floor)
            thr = float(thresholds[ti])
            log.append({"leak_filter": leak, "k": k, "fold": f, "family": V.SYS_SCORE, "params": {"threshold": thr},
                        "train_rows": n_train, "train_answered": int(ans_t[ti]), "train_silent": int(sil_t[ti]),
                        "coverage_floor": round(floor, 4), "test_rows": int(test.sum())})
            for i in np.flatnonzero(test):
                if has_answer[i]:
                    scores[i] = p[i]
                    answers[V.SYS_SCORE][i] = ((evs[i].decision.answer, "SCORE_ABOVE_THRESHOLD") if p[i] >= thr
                                               else (None, "LOW_SCORE"))
                else:
                    answers[V.SYS_SCORE][i] = (None, evs[i].decision.reason or "NO_ANSWER")
        return {"answers": answers, "scores": scores, "log": log, "folds": folds, "has_answer": has_answer}

    # -- systems and records ---------------------------------------------------------------------

    def resolutions(self, system: str, evs: list, answers: list) -> list:
        return [V.to_resolution(system, ev, ans, reason) for ev, (ans, reason) in zip(evs, answers)]

    def records(self, resolutions: list) -> list[dict]:
        return [self.base._score(i, res) for i, res in enumerate(resolutions)]

    def build_systems(self) -> None:
        """systems[(leak, name)] = {'res': [...], 'rec': [...], 'k': ..., 'kind': ...}"""
        self.matrices = {leak: self.outcome_matrices(evs) for leak, evs in self.evidence.items()}
        self.systems: dict[tuple, dict] = {}
        self.selection_log: list[dict] = []
        self.oof_results: dict[tuple, dict] = {}
        for leak, evs in self.evidence.items():
            abst = [V.rule_abstain(ev) for ev in evs]
            self._store(leak, V.SYS_ABSTAIN, evs, abst, None, "reference")
            for fam, params in V.FIXED_POINTS.items():
                self._store(leak, fam + "-FIXED", evs, [V.apply_family(ev, fam, params) for ev in evs], None, "fixed")
            for k, suffix in ((K_MAIN, ""), (K_SENS, f"@LOCO{K_SENS}")):
                res = self.oof(leak, k)
                self.oof_results[(leak, k)] = res
                self.selection_log.extend(res["log"])
                for name in (*V.FAMILIES, V.SYS_SCORE):
                    self._store(leak, name + suffix, evs, res["answers"][name], k, "oof")

    def _store(self, leak: str, name: str, evs: list, answers: list, k, kind: str) -> None:
        res = self.resolutions(name, evs, answers)
        self.systems[(leak, name)] = {"res": res, "rec": self.records(res), "k": k, "kind": kind}

    # -- tables -----------------------------------------------------------------------------------

    def metric_rows(self) -> list[dict]:
        S = self.base.S
        rows = []
        for (leak, name), sysd in self.systems.items():
            for slice_type, value, subset in S.slice_defs(sysd["rec"]):
                if (leak != MAIN_LEAK or "@LOCO" in name) and slice_type != "ALL":
                    continue  # strata only for the main filter and the K=5 systems
                cell = S.summarize_cell(subset, True, CI_SEED, self.args.resamples)
                cell.update(self.base.accepted_ci(subset))
                rows.append({"system": name, "leak_filter": leak, "kind": sysd["kind"], "k_folds": sysd["k"],
                             "slice_type": slice_type, "slice": value, **cell})
        return rows

    def paired_rows(self) -> list[dict]:
        S = self.base.S
        rows = []
        for (leak, name), sysd in self.systems.items():
            if name == V.SYS_ABSTAIN:
                continue
            ref = self.systems[(leak, V.SYS_ABSTAIN)]["rec"]
            recs = sysd["rec"]
            for slice_type, value, subset in S.slice_defs(recs):
                if (leak != MAIN_LEAK or "@LOCO" in name) and slice_type != "ALL":
                    continue
                idx = [i for i, r in enumerate(recs) if r in subset]
                if not idx:
                    continue
                clusters = {"new_ward": [recs[i]["cluster"] for i in idx]}
                for metric, field in (("silent", "silent"), ("coverage", "answered"), ("accuracy", "correct")):
                    cmp_ = S.paired_comparison([recs[i][field] for i in idx], [ref[i][field] for i in idx], clusters,
                                               CI_SEED, self.args.resamples)
                    ci = cmp_.get("delta_ci_new_ward", {})
                    rows.append({
                        "system": name, "leak_filter": leak, "slice_type": slice_type, "slice": value, "metric": metric,
                        "n": cmp_["n"], "status": cmp_["status"], "system_value": cmp_.get("accuracy_a"),
                        "abstain_value": cmp_.get("accuracy_b"), "delta": cmp_.get("delta"),
                        "system_only": cmp_.get("a_right_b_wrong"), "abstain_only": cmp_.get("a_wrong_b_right"),
                        "mcnemar_p": RR._pfmt((cmp_.get("mcnemar") or {}).get("p_value")),
                        "delta_ci_low": ci.get("ci_low"), "delta_ci_high": ci.get("ci_high"),
                        "n_clusters": ci.get("n_clusters"), "ci_status": ci.get("status"),
                    })
        return rows

    def verdicts(self, metrics: list[dict], paired: list[dict]) -> list[dict]:
        """Apply the declared improvement criterion to every system (ALL slice)."""
        out = []
        for row in metrics:
            if row["slice_type"] != "ALL" or row["system"] == V.SYS_ABSTAIN:
                continue
            leak, name = row["leak_filter"], row["system"]
            base_row = next(r for r in metrics if r["system"] == V.SYS_ABSTAIN and r["leak_filter"] == leak
                            and r["slice_type"] == "ALL")

            def delta(metric):
                return next(p for p in paired if p["system"] == name and p["leak_filter"] == leak
                            and p["slice_type"] == "ALL" and p["metric"] == metric)

            d_silent, d_cov = delta("silent"), delta("coverage")
            answered, silent = row["answered"], row["silent_errors"]
            b_answered, b_silent = base_row["answered"], base_row["silent_errors"]
            cond_a = answered >= b_answered and silent < b_silent
            cond_b = answered > b_answered and silent <= b_silent
            ci_a = d_silent["delta_ci_high"] is not None and d_silent["delta_ci_high"] < 0
            ci_b = d_cov["delta_ci_low"] is not None and d_cov["delta_ci_low"] > 0
            if (cond_a and ci_a) or (cond_b and ci_b):
                verdict = "IMPROVED"
            elif cond_a or cond_b:
                verdict = "INDISTINGUISHABLE"
            else:
                verdict = "NOT_IMPROVED"
            out.append({"system": name, "leak_filter": leak, "kind": row["kind"], "answered": answered,
                        "abstain_answered": b_answered, "silent_errors": silent, "abstain_silent_errors": b_silent,
                        "delta_silent": d_silent["delta"], "delta_silent_ci_low": d_silent["delta_ci_low"],
                        "delta_silent_ci_high": d_silent["delta_ci_high"], "delta_coverage": d_cov["delta"],
                        "delta_coverage_ci_low": d_cov["delta_ci_low"], "delta_coverage_ci_high": d_cov["delta_ci_high"],
                        "condition_a_point": cond_a, "condition_b_point": cond_b, "ci_excludes_zero_a": ci_a,
                        "ci_excludes_zero_b": ci_b, "verdict": verdict})
        return out

    # -- risk-coverage ------------------------------------------------------------------------------

    def tuple_scores(self, leak: str) -> np.ndarray:
        """v1 lexicographic confidence tuple turned into a rank (higher = more confident)."""
        confs = [ev.decision.confidence() if ev.decision.answer is not None and not ev.decision.reason else None
                 for ev in self.evidence[leak]]
        order = {c: r for r, c in enumerate(sorted({c for c in confs if c is not None}))}
        return np.array([float(order[c]) if c is not None else V.NEVER for c in confs])

    def plurality_wrong(self, leak: str) -> np.ndarray:
        evs = self.evidence[leak]
        return np.array([not (ev.decision.answer is not None and not ev.decision.reason and self.gold_keys[i] is not None
                              and ev.decision.answer.key == self.gold_keys[i]) for i, ev in enumerate(evs)])

    def curve_rows(self) -> tuple[list[dict], list[dict]]:
        n = len(self.base.rows07)
        main_silent = {leak: aggregate_counts(self.systems[(leak, V.SYS_ABSTAIN)]["rec"])[2] for leak in self.evidence}
        rev_main = {leak: aggregate_counts(self.base.cells[(self.base.R.STREET_REV_MAIN, leak)])[2]
                    for leak in self.evidence}
        curves, summary = [], []
        units = {}
        for leak in self.evidence:
            wrong = self.plurality_wrong(leak)
            variants = {"TUPLE-CONFIDENCE (v1)": self.tuple_scores(leak),
                        f"{V.SYS_SCORE} (K={K_MAIN})": self.oof_results[(leak, K_MAIN)]["scores"],
                        f"{V.SYS_SCORE} (LOCO{K_SENS})": self.oof_results[(leak, K_SENS)]["scores"]}
            for label, scores in variants.items():
                rows, aurc = V.risk_coverage(scores, wrong, n)
                for r in rows:
                    curves.append({"leak_filter": leak, "score": label, **r,
                                   "silent_if_random_abstention_street_rev_main": rev_main[leak] * r["coverage"]})
                summary.append({"leak_filter": leak, "score": label, "aurc": aurc,
                                "max_coverage": rows[0]["coverage"] if False else max(r["coverage"] for r in rows),
                                "points": len(rows)})
                units[(leak, label)] = np.column_stack([scores, wrong.astype(float)])
        # Paired cluster bootstrap of the AURC difference (score - tuple) on the main filter.
        def aurc_stat(u):
            return V.risk_coverage(u[:, 0], u[:, 1] > 0.5, len(u))[1]

        for leak in self.evidence:
            ref = units[(leak, "TUPLE-CONFIDENCE (v1)")]
            for label in (f"{V.SYS_SCORE} (K={K_MAIN})", f"{V.SYS_SCORE} (LOCO{K_SENS})"):
                res = stats.paired_bootstrap_delta(aurc_stat, units[(leak, label)], ref, self.args.resamples,
                                                   cluster_ids=self.clusters, seed=CI_SEED)
                for row in summary:
                    if row["leak_filter"] == leak and row["score"] == label:
                        row.update({"delta_aurc_vs_tuple": res.get("estimate"), "delta_aurc_ci_low": res.get("ci_low"),
                                    "delta_aurc_ci_high": res.get("ci_high"), "delta_aurc_ci_status": res.get("status")})
        return curves, summary

    # -- error analysis ------------------------------------------------------------------------------

    def error_rows(self) -> list[dict]:
        base = self.base
        leak = MAIN_LEAK
        index = base.indexes[leak]
        evs = self.evidence[leak]
        abstain_errors = {i for i, r in enumerate(self.systems[(leak, V.SYS_ABSTAIN)]["rec"]) if r["silent"]}
        rows = []
        for (lk, name), sysd in self.systems.items():
            if lk != leak or "@LOCO" in name:
                continue
            for i, rec in enumerate(sysd["rec"]):
                if not rec["silent"]:
                    continue
                ev, gold, res = evs[i], self.gold_keys[i], sysd["res"][i]
                ans_key = res.answer.key
                street = base.house_street_new[i][1]
                all_rows = index.by_street.get(V.street_key(street), [])
                gold_rows_all = sum(1 for key, _ in all_rows if key == gold)
                gold_in_cands = any(c.key == gold for c in ev.decision.candidates)
                dist_ans, dist_gold = ev.distance(ans_key), ev.distance(gold) if gold else None
                support_gold = ev.support.get(gold, 0)
                if not gold_in_cands:
                    cat = "GOLD_NOT_CANDIDATE"
                elif ev.query is None:
                    cat = "HOUSE_NUMBER_MISSING"
                elif support_gold == 0:
                    cat = ("ANSWER_HAS_NO_SAME_PARITY_RANGE" if dist_ans is None else
                           "GOLD_UNSEEN_QUERY_INSIDE_ANSWER_RANGE" if dist_ans == 0 else
                           "GOLD_UNSEEN_QUERY_OUTSIDE_ANSWER_RANGE")
                else:
                    cat = ("GOLD_SEEN_QUERY_INSIDE_GOLD_RANGE_WRONG_PICK" if dist_gold == 0 else
                           "GOLD_SEEN_QUERY_OUTSIDE_GOLD_RANGE")
                rows.append({
                    "system": name, "ID_Node": base.rows07[i]["ID_Node"], "cluster": self.clusters[i],
                    "hinhthuc": base.rows07[i]["HinhThucSapNhap"], "loai": base.rows07[i]["LoaiAnhXa"],
                    "in_abstain_errors": i in abstain_errors, "n_candidates": len(ev.decision.candidates),
                    "n_narrowed": ev.narrowed, "street_index_rows": len(all_rows),
                    "answer_unit": "|".join(ans_key), "gold_unit": "|".join(gold) if gold else "",
                    "answer_rows_with_house_number": sum(1 for key, num in all_rows if key == ans_key and num is not None),
                    "answer_rows_same_parity": sum(1 for key, num in all_rows if key == ans_key and num is not None
                                                   and ev.query is not None and num % 2 == ev.query % 2),
                    "answer_support_rows": ev.support.get(ans_key, 0), "gold_support_rows_same_street": gold_rows_all,
                    "gold_support_in_candidate_scope": support_gold, "query_house": ev.query,
                    "answer_range": list(ev.ranges.get(ans_key, ())) or None,
                    "gold_range": list(ev.ranges.get(gold, ())) or None,
                    "distance_to_answer_range": dist_ans, "distance_to_gold_range": dist_gold,
                    "category": cat,
                })
        return rows

    def gate_tradeoff_rows(self) -> list[dict]:
        """Price of the interval gate on ABSTAIN's own answers: which wrong/right answers each delta would reject."""
        rows = []
        for leak, evs in self.evidence.items():
            for delta in V.DELTAS:
                kept_ok = kept_bad = rej_ok = rej_bad = 0
                for i, ev in enumerate(evs):
                    ans, _ = V.rule_abstain(ev)
                    if ans is None or ev.decision.evidence == V.R.EVIDENCE_UNIQUE:
                        continue
                    ok = self.gold_keys[i] is not None and ans.key == self.gold_keys[i]
                    dist = ev.distance(ans.key)
                    accept = dist is not None and dist <= delta
                    if accept:
                        kept_ok += ok
                        kept_bad += not ok
                    else:
                        rej_ok += ok
                        rej_bad += not ok
                rows.append({"leak_filter": leak, "delta": delta, "abstain_street_answers": kept_ok + kept_bad + rej_ok + rej_bad,
                             "kept_correct": kept_ok, "kept_wrong": kept_bad, "rejected_correct": rej_ok,
                             "rejected_wrong": rej_bad})
        return rows

    # -- manifest and execution -----------------------------------------------------------------------

    def declared_manifest(self, preflight: dict, repro: dict) -> dict:
        sizes = Counter(self.clusters)
        main_folds = V.assign_cluster_folds(dict(sizes), K_MAIN, FOLD_SEED)
        manifest = {
            "stage": "DECLARED_BEFORE_SCORING", "script_version": SCRIPT_VERSION, "created_at": RR.now_iso(),
            "python": platform.python_version(),
            "rule_versions": {"t2_reverse_v2": V.RULE_VERSION, "t2_reverse": self.base.R.RULE_VERSION,
                              "t2_lookup": self.base.L.RULE_VERSION},
            "direction": "moi_to_cu (new -> old), oracle segmentation, N2; Data 07 (600 rows, 23 new-ward clusters)",
            "selection": {"folds": {"K_main": K_MAIN, "K_sensitivity": K_SENS, "seed": FOLD_SEED,
                                    "method": "largest-first greedy balancing of whole MaPhuongXaMoi clusters",
                                    "main_fold_of_cluster": main_folds, "cluster_sizes": dict(sizes)},
                          "objective": SELECTION_OBJECTIVE, "systems_and_grids": declare_grids(),
                          "no_selection_on": "the held-out fold; Sprint 3 test (not touched by this package)"},
            "improvement_criterion": IMPROVEMENT_CRITERION,
            "reporting": {"main_filter": MAIN_LEAK, "sensitivity_filters": ["L1", "L3"],
                          "ci": f"cluster bootstrap percentile B={self.args.resamples} seed={CI_SEED}",
                          "aurc": "sum over distinct thresholds of coverage gain x risk (wrong answers / answered), "
                                  "pooled out-of-fold scores; compared with the v1 tuple confidence ranking on the "
                                  "same plurality answers",
                          "random_abstention_reference": "silent errors of T2-STREET-REV-MAIN x coverage"},
            "reproduction_of_report_33": repro, "a2_preflight": preflight,
            "input_sha256": {str(p): RR.sha256_file(REPO / p) for p in (RR.DATA07, RR.OSM_OLD_SNAPSHOT, RR.OSM_DIFF_PAIRS)},
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        }
        RR.dump_json(self.out / "run_manifest.json", manifest)
        return manifest

    def execute(self) -> int:
        started = time.time()
        if self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        base = self.base
        base.load_inputs()
        checks = base.preflight()
        failed = {k: v for k, v in checks.items() if not v["ok"]}
        if failed:
            print("A2 PREFLIGHT MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(failed, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        base.indexes = base.build_indexes()
        base.default_main_silent = base.baseline_main_summary["silent_errors"]
        base.run()
        self.prepare()
        repro = self.reproduce()
        bad = {k: v for k, v in repro.items() if not v["ok"]}
        if bad:
            print("REPORT-33 REPRODUCTION MISMATCH: stop before writing anything.", file=sys.stderr)
            print(json.dumps(bad, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        self.out.mkdir(parents=True)
        manifest = self.declared_manifest(checks, repro)  # frozen from here on

        self.build_systems()
        metrics = self.metric_rows()
        paired = self.paired_rows()
        verdicts = self.verdicts(metrics, paired)
        curves, aurc = self.curve_rows()
        errors = self.error_rows()
        gate = self.gate_tradeoff_rows()
        selection = [{**r, "params": json.dumps(r["params"], sort_keys=True)} for r in self.selection_log]
        fold_rows = [{"k": k, "leak_filter": lk, "cluster": c, "fold": f, "rows": Counter(self.clusters)[c]}
                     for (lk, k), res in self.oof_results.items() if lk == MAIN_LEAK for c, f in sorted(res["folds"].items())]

        metric_cols = ["system", "leak_filter", "kind", "k_folds", *RR.METRIC_COLUMNS[2:]]
        paired_cols = ["system", "leak_filter", "slice_type", "slice", "metric", "n", "status", "system_value",
                       "abstain_value", "delta", "system_only", "abstain_only", "mcnemar_p", "delta_ci_low",
                       "delta_ci_high", "n_clusters", "ci_status"]
        tables = {
            "t2r2_metrics": (metrics, metric_cols),
            "t2r2_main": ([r for r in metrics if r["slice_type"] == "ALL"], metric_cols),
            "t2r2_paired_vs_abstain": (paired, paired_cols),
            "t2r2_verdicts": (verdicts, list(verdicts[0])),
            "t2r2_risk_coverage": (curves, list(curves[0])),
            "t2r2_aurc": (aurc, sorted({k for r in aurc for k in r}, key=lambda c: (c != "leak_filter", c != "score", c))),
            "t2r2_selection_log": (selection, list(selection[0])),
            "t2r2_folds": (fold_rows, list(fold_rows[0])),
            "t2r2_error_analysis": (errors, list(errors[0]) if errors else ["system"]),
            "t2r2_gate_tradeoff": (gate, list(gate[0])),
        }
        counts = {name: RR.write_csv(self.out / "tables" / f"{name}.csv", rows, cols) for name, (rows, cols) in tables.items()}
        n_pred = 0
        with (self.out / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for (leak, name), sysd in sorted(self.systems.items()):
                for i, (res, rec) in enumerate(zip(sysd["res"], sysd["rec"])):
                    stream.write(json.dumps({
                        "ID_Node": base.rows07[i]["ID_Node"], "system": name, "leak_filter": leak, "k_folds": sysd["k"],
                        "answer": res.answer.cid if res.answer else None, "abstain": res.status != "ANSWER",
                        "reason": res.reason, "correct": rec["correct"], "silent_error": rec["silent"],
                        "flags": res.flags}, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
                    n_pred += 1
        RR.dump_json(self.out / "metrics.json", {
            "label": "A7 T2 new->old out-of-fold selection on Data 07 (circular w.r.t. edges.csv; see report 41)",
            "metrics": metrics, "paired_vs_abstain": paired, "verdicts": verdicts, "aurc": aurc})
        manifest.update({
            "stage": "completed", "finished_at": RR.now_iso(), "elapsed_seconds": round(time.time() - started, 1),
            "rows_out": {"predictions": n_pred, **{f"table:{k}": v for k, v in counts.items()}},
            "output_sha256": {str(p.relative_to(self.out)).replace("\\", "/"): RR.sha256_file(p)
                              for p in sorted(self.out.rglob("*")) if p.is_file() and p.name != "run_manifest.json"},
        })
        RR.dump_json(self.out / "run_manifest.json", manifest)
        print(f"done: {n_pred} predictions, {len(tables)} tables -> {self.out}")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=10_000)
    args = parser.parse_args(argv)
    return V2Run(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
