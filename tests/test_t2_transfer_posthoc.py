"""A14b post-hoc addendum: two-sample cluster bootstrap, Fisher exact, answer overlap, frozen run."""

import importlib
import json
from math import comb
from pathlib import Path
import unittest

import numpy as np

from src.evaluation import t2_transfer_posthoc as P

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "data/processed/evaluation/sprint04/t2_tb729_posthoc_20261104_v1"


def units(correct: int, wrong: int, abstain: int = 0) -> list[list[float]]:
    return [[1.0, 1.0]] * correct + [[0.0, 1.0]] * wrong + [[0.0, 0.0]] * abstain


class TwoSampleTest(unittest.TestCase):
    def test_estimate_is_difference_of_pooled_accuracies(self):
        a = units(9, 1, 5)
        b = units(3, 1)
        res = P.two_sample_cluster_delta(a, [f"a{i % 3}" for i in range(len(a))], b, [f"b{i}" for i in range(len(b))],
                                         200, seed=1)
        self.assertAlmostEqual(res["estimate"], 0.9 - 0.75)
        self.assertLessEqual(res["ci_low"], res["estimate"])
        self.assertGreaterEqual(res["ci_high"], res["estimate"])

    def test_reproducible_with_seed(self):
        a, b = units(8, 2), units(5, 3)
        ca, cb = [i % 4 for i in range(10)], [i % 3 for i in range(8)]
        r1 = P.two_sample_cluster_delta(a, ca, b, cb, 300, seed=7)
        r2 = P.two_sample_cluster_delta(a, ca, b, cb, 300, seed=7)
        self.assertEqual((r1["ci_low"], r1["ci_high"]), (r2["ci_low"], r2["ci_high"]))

    def test_identical_sets_are_not_distinguishable(self):
        a = units(30, 3)
        c = [i % 6 for i in range(len(a))]
        res = P.two_sample_cluster_delta(a, c, a, c, 500, seed=3)
        self.assertEqual(P.two_sided_verdict(res["ci_low"], res["ci_high"]), P.VERDICT_NOT_DIST)

    def test_clear_difference_is_detected(self):
        a, b = units(200, 2), units(40, 40)
        res = P.two_sample_cluster_delta(a, list(range(len(a))), b, list(range(len(b))), 500, seed=5)
        self.assertEqual(P.two_sided_verdict(res["ci_low"], res["ci_high"]), P.VERDICT_D07_HIGHER)

    def test_no_answer_side_is_not_evaluable(self):
        res = P.two_sample_cluster_delta(units(3, 1), [0, 1, 2, 3], units(0, 0, 4), [0, 1, 2, 3], 50, seed=1)
        self.assertEqual(res["status"], P.VERDICT_NOT_EVALUABLE)
        self.assertEqual(P.two_sided_verdict(res["ci_low"], res["ci_high"]), P.VERDICT_NOT_EVALUABLE)

    def test_resamples_without_answers_are_dropped_and_counted(self):
        b = units(1, 0, 3)  # one answered row in four clusters: many resamples answer nothing
        res = P.two_sample_cluster_delta(units(5, 0), [0, 1, 2, 3, 4], b, [0, 1, 2, 3], 400, seed=2)
        self.assertGreater(res["n_nonfinite_resamples"], 0)
        self.assertEqual(res["status"], "OK")

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            P.two_sample_cluster_delta(units(2, 1), [0, 1], units(1, 1), [0, 1], 10, seed=1)

    def test_verdict_signs(self):
        self.assertEqual(P.two_sided_verdict(0.01, 0.2), P.VERDICT_D07_HIGHER)
        self.assertEqual(P.two_sided_verdict(-0.2, -0.01), P.VERDICT_TB_HIGHER)
        self.assertEqual(P.two_sided_verdict(-0.1, 0.1), P.VERDICT_NOT_DIST)


class FisherTest(unittest.TestCase):
    def brute(self, ea, na, eb, nb):
        k, n = ea + eb, na + nb
        probs = {x: comb(k, x) * comb(n - k, na - x) / comb(n, na) for x in range(max(0, k - nb), min(k, na) + 1)}
        return sum(p for p in probs.values() if p <= probs[ea] * (1 + 1e-9))

    def test_matches_enumeration(self):
        for case in ((8, 275, 5, 30), (24, 378, 5, 34), (0, 10, 0, 10), (3, 3, 0, 5)):
            self.assertAlmostEqual(P.fisher_exact_two_sided(*case), self.brute(*case), places=12)

    def test_equal_rates_give_p_one(self):
        self.assertAlmostEqual(P.fisher_exact_two_sided(2, 20, 2, 20), 1.0)

    def test_invalid_counts(self):
        with self.assertRaises(ValueError):
            P.fisher_exact_two_sided(5, 3, 0, 1)


class OverlapTest(unittest.TestCase):
    def test_union_and_pairs(self):
        out = {"A": {"r1": "RIGHT", "r2": "WRONG", "r3": "ABSTAIN"},
               "B": {"r1": "RIGHT", "r2": "WRONG", "r3": "WRONG"}}
        ov = P.answer_overlap(out)
        self.assertEqual(ov["union_answered"], ["r1", "r2", "r3"])
        self.assertEqual(ov["union_wrong"], ["r2", "r3"])
        self.assertEqual(ov["wrong_rows_by_system"], {"r2": ["A", "B"], "r3": ["B"]})
        pair = ov["pairs"][0]
        self.assertEqual((pair["answered_both"], pair["wrong_both"]), (2, 1))
        self.assertAlmostEqual(pair["answered_jaccard"], 2 / 3)
        self.assertAlmostEqual(pair["wrong_jaccard"], 1 / 2)

    def test_no_wrong_rows(self):
        ov = P.answer_overlap({"A": {"r1": "ABSTAIN"}, "B": {"r1": "ABSTAIN"}})
        self.assertEqual(ov["union_answered"], [])
        self.assertIsNone(ov["pairs"][0]["wrong_jaccard"])


class ScriptTest(unittest.TestCase):
    def test_refuses_existing_out_dir(self):
        mod = importlib.import_module("scripts.97_run_t2_tb729_posthoc")
        self.assertEqual(len(mod.DATA07_SOURCE), 7)
        self.assertNotIn("T2-DEFAULT-MAIN", mod.DATA07_SOURCE)


@unittest.skipUnless((RUN / "run_manifest.json").exists(), "A14b run not present")
class FrozenRunTest(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((RUN / "run_manifest.json").read_text(encoding="utf-8"))

    def test_post_hoc_and_completed(self):
        self.assertEqual(self.manifest["status"], "POST_HOC")
        self.assertEqual(self.manifest["stage"], "completed")

    def test_output_hashes(self):
        import hashlib
        for name, digest in self.manifest["outputs"].items():
            self.assertEqual(hashlib.sha256((RUN / name).read_bytes()).hexdigest(), digest, name)

    def test_reproduction_checks_pass(self):
        import csv
        with (RUN / "tables" / "a14b_reproduction.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 14)
        self.assertTrue(all(r["ok"] == "True" for r in rows))

    def test_no_address_text_or_coordinates(self):
        banned = ("ChuoiDiaChi", "new_address_part", "old_address_part", "lat", "lon", "HinhHoc", "phố ", "đường ")
        for p in (RUN / "tables").glob("*.csv"):
            text = p.read_text(encoding="utf-8-sig")
            for b in banned:
                self.assertNotIn(b, text, f"{b} in {p.name}")


if __name__ == "__main__":
    unittest.main()
