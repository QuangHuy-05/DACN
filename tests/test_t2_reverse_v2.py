"""Regression tests for A7: house-number range, margin, continuous score and cluster-fold selection."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from src.evaluation import t2_lookup as L
from src.evaluation import t2_reverse as R
from src.evaluation import t2_reverse_v2 as V

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/91_run_t2_reverse_v2.py"
RUN_DIR = ROOT / "data/processed/evaluation/sprint04/t2_reverse_v2_20261103_v1"
GAZETTEER = ROOT / "data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2"
NEW_FIELDS = {"province": "Tỉnh Mới", "ward": "Phường Mới", "district": ""}


def edge(old_id, old_ward, row):
    return L.make_edge(old_id, "n1", "Tỉnh Cũ", "Quận X", old_ward, "Tỉnh Mới", "Phường Mới", "n1", "?",
                       "Hợp nhất toàn bộ", row)


def table() -> L.T2Table:
    return L.T2Table([edge("o1", "Phường 1", 1), edge("o2", "Phường 2", 2), edge("o3", "Phường 3", 3)])


def snap(osm_id, house, ward, street="Phố A"):
    return {"OSM_Type": "node", "OSM_ID": str(osm_id), "SoNha": house, "TenDuong": street, "PhuongXa": ward,
            "QuanHuyen": "Quận X", "TinhThanh": "Tỉnh Cũ", "ChuoiDiaChi": f"{house}, {street}, {ward}, Quận X, Tỉnh Cũ"}


def evidence(rows, house, street="Phố A"):
    tab = table()
    index = R.build_reverse_street_index(tab, rows, set(), set(), None)
    decision = R.decide_reverse(tab, index, "N2", NEW_FIELDS, house, street)
    return V.build_evidence(index, decision, house, street)


# Ward 1 owns numbers 2-10 (even) and 1-9 (odd); ward 2 owns 12-20 (even).
TWO_WARDS = [snap(1, "2", "Phường 1"), snap(2, "10", "Phường 1"), snap(3, "1", "Phường 1"), snap(4, "9", "Phường 1"),
             snap(5, "12", "Phường 2"), snap(6, "20", "Phường 2")]


class EvidenceTests(unittest.TestCase):
    def test_ranges_are_same_parity_only(self):
        ev = evidence(TWO_WARDS, "6")
        w1, w2 = ("cũ", "quận x", "phường 1"), ("cũ", "quận x", "phường 2")
        self.assertEqual(ev.ranges[w1], (2, 10))  # odd numbers 1 and 9 are ignored for an even query
        self.assertEqual(ev.ranges[w2], (12, 20))
        self.assertEqual(ev.distance(w1), 0)
        self.assertEqual(ev.distance(w2), 6)
        odd = evidence(TWO_WARDS, "5")
        self.assertEqual(odd.ranges, {w1: (1, 9)})  # ward 2 has no odd number: no interval
        self.assertIsNone(odd.distance(w2))

    def test_missing_house_number_gives_no_ranges(self):
        ev = evidence(TWO_WARDS, "")
        self.assertEqual(ev.ranges, {})
        self.assertEqual((ev.s1, ev.s2, ev.total), (4, 2, 6))

    def test_margin_values(self):
        ev = evidence(TWO_WARDS, "6")
        self.assertAlmostEqual(ev.margin_rel, (4 - 2) / 6)


class RuleTests(unittest.TestCase):
    def test_range_unique_interval_answers(self):
        ev = evidence(TWO_WARDS, "6")  # plurality street evidence, inside ward 1 only
        ans, reason = V.rule_range(ev, 0, False)
        self.assertEqual((ans.cid, reason), ("o1", "RANGE_UNIQUE_INTERVAL"))

    def test_range_outside_everything_abstains_and_delta_widens(self):
        ev = evidence(TWO_WARDS, "26")  # 6 beyond ward 2's end, 16 beyond ward 1's
        ans, reason = V.rule_range(ev, 0, False)
        self.assertEqual((ans, reason), (None, "RANGE_OUTSIDE"))
        ans, _ = V.rule_range(ev, 6, False)
        self.assertEqual(ans.cid, "o2")

    def test_range_two_intervals_are_ambiguous(self):
        rows = [snap(1, "2", "Phường 1"), snap(2, "20", "Phường 1"), snap(3, "10", "Phường 2"), snap(4, "30", "Phường 2")]
        ev = evidence(rows, "14")
        self.assertEqual(V.rule_range(ev, 0, False), (None, "RANGE_AMBIGUOUS"))

    def test_gate_applies_to_street_decisive_rows(self):
        rows = [snap(1, "2", "Phường 1"), snap(2, "10", "Phường 1")]
        ev = evidence(rows, "40")  # decisive street (one candidate) but far outside its interval
        self.assertEqual(ev.decision.evidence, R.EVIDENCE_STREET)
        self.assertEqual(V.rule_range(ev, 2, False)[0].cid, "o1")  # gate off keeps the ABSTAIN answer
        self.assertEqual(V.rule_range(ev, 2, True), (None, "RANGE_OUTSIDE"))
        self.assertEqual(V.rule_range(ev, 30, True)[0].cid, "o1")

    def test_margin_rule_and_tie(self):
        ev = evidence(TWO_WARDS, "6")  # margin_rel = 1/3
        self.assertIsNone(V.rule_margin(ev, 0.6, 1)[0])
        self.assertEqual(V.rule_margin(ev, 0.3, 1)[0].cid, "o1")
        tie = evidence([snap(1, "2", "Phường 1"), snap(2, "4", "Phường 2")], "3")
        self.assertEqual(V.rule_margin(tie, 0.4, 1), (None, "LOW_MARGIN"))

    def test_margin_one_equals_abstain(self):
        for rows, house in ((TWO_WARDS, "6"), ([snap(1, "2", "Phường 1")], "4"), ([], "4")):
            ev = evidence(rows, house)
            a, _ = V.rule_abstain(ev)
            m, _ = V.rule_margin(ev, 1.0, 1)
            self.assertEqual(a.cid if a else None, m.cid if m else None)

    def test_range_margin_rescues_low_margin(self):
        ev = evidence(TWO_WARDS, "6")
        ans, reason = V.rule_range_margin(ev, 0.9, 1, 0)
        self.assertEqual((ans.cid, reason), ("o1", "RANGE_RESCUE"))
        self.assertIsNone(V.rule_range_margin(evidence(TWO_WARDS, "26"), 0.9, 1, 0)[0])

    def test_abstention_has_warning_answer_has_none(self):
        ev = evidence(TWO_WARDS, "26")
        self.assertTrue(V.to_resolution("S", ev, None, "x").warning)
        res = V.to_resolution("S", ev, ev.decision.answer, "y")
        self.assertFalse(res.warning)
        self.assertEqual(res.status, "ANSWER")

    def test_grids_are_declared_sizes(self):
        self.assertEqual(len(V.param_grid(V.SYS_RANGE)), 12)
        self.assertEqual(len(V.param_grid(V.SYS_MARGIN)), 15)
        self.assertEqual(len(V.param_grid(V.SYS_RANGE_MARGIN)), 90)


class SelectionTests(unittest.TestCase):
    def test_folds_never_split_a_cluster_and_are_deterministic(self):
        sizes = {"a": 350, "b": 90, "c": 57, "d": 27, "e": 26, "f": 11, "g": 7, "h": 1}
        folds = V.assign_cluster_folds(sizes, 5, 7)
        self.assertEqual(folds, V.assign_cluster_folds(sizes, 5, 7))
        self.assertEqual(set(folds), set(sizes))
        self.assertEqual([c for c, f in folds.items() if f == folds["a"]], ["a"])  # the big cluster sits alone
        self.assertEqual(set(folds.values()), set(range(5)))

    def test_leave_one_cluster_out(self):
        sizes = {"a": 3, "b": 2, "c": 1}
        self.assertEqual(sorted(V.assign_cluster_folds(sizes, 3, 1).values()), [0, 1, 2])
        with self.assertRaises(ValueError):
            V.assign_cluster_folds(sizes, 4, 1)

    def test_operating_point_objective(self):
        answered = np.array([50, 40, 45, 45])
        silent = np.array([9, 3, 3, 5])
        # floor 0.4 on n=100: combos 0..3 pass 0.4? 50/100, 40/100, 45/100, 45/100 -> all; fewest silent 3, tie -> more answered
        self.assertEqual(V.choose_operating_point(answered, silent, 100, 0.4), 2)
        # nothing meets 0.6: take the most answered combo
        self.assertEqual(V.choose_operating_point(answered, silent, 100, 0.6), 0)

    def test_logistic_learns_a_separable_signal(self):
        rng = np.random.default_rng(0)
        x = rng.normal(size=(200, 3))
        y = (x[:, 0] > 0).astype(float)
        model = V.fit_logistic(x, y)
        p = V.predict_logistic(model, x)
        self.assertGreater(float(((p > 0.5) == (y > 0.5)).mean()), 0.95)

    def test_risk_coverage_and_aurc(self):
        scores = [0.9, 0.8, 0.7, 0.7, V.NEVER]
        wrong = [False, False, True, False, True]
        rows, aurc = V.risk_coverage(scores, wrong, 5)
        self.assertEqual([r["answered"] for r in rows], [1, 2, 4])  # tied 0.7 is one threshold
        self.assertEqual([r["silent_errors"] for r in rows], [0, 0, 1])
        self.assertAlmostEqual(aurc, (2 / 5 - 1 / 5) * 0 + (4 / 5 - 2 / 5) * (1 / 4))
        self.assertEqual(rows[-1]["coverage"], 0.8)  # the never-answered row caps coverage


@unittest.skipUnless(RUN_DIR.exists(), "official A7 run not present")
class OfficialRunTests(unittest.TestCase):
    def test_manifest_declares_before_scoring_and_verdicts_follow_the_criterion(self):
        manifest = json.loads((RUN_DIR / "run_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["stage"], "completed")
        self.assertEqual(manifest["improvement_criterion"]["status"], "DECLARED_BEFORE_SCORING")
        self.assertEqual(manifest["selection"]["folds"]["K_main"], 5)
        self.assertTrue(all(v["ok"] for v in manifest["reproduction_of_report_33"].values()))
        import csv

        with (RUN_DIR / "tables/t2r2_verdicts.csv").open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                if row["verdict"] == "IMPROVED":
                    a = row["condition_a_point"] == "True" and row["ci_excludes_zero_a"] == "True"
                    b = row["condition_b_point"] == "True" and row["ci_excludes_zero_b"] == "True"
                    self.assertTrue(a or b)

    def test_script_refuses_to_overwrite(self):
        spec = importlib.util.spec_from_file_location("run91", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.main(["--out-dir", str(RUN_DIR)]), 3)


if __name__ == "__main__":
    unittest.main()
