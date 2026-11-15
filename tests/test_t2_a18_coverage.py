"""A18 coverage-priority helpers (src/evaluation/t2_a18_coverage.py).  Synthetic data only."""

import unittest

import numpy as np
import shapely

from src.evaluation import t2_a18_coverage as A


class OperatingPointTest(unittest.TestCase):
    def test_most_answers_within_risk(self):
        answered = np.array([100, 300, 400, 500])
        silent = np.array([2, 20, 39, 80])  # risks 0.02, 0.067, 0.0975, 0.16
        self.assertEqual(A.coverage_operating_point(answered, silent, 600, 0.4, 0.10), 2)
        self.assertEqual(A.coverage_operating_point(answered, silent, 600, 0.4, 0.05), 0)

    def test_fallback_lowest_risk(self):
        answered = np.array([10, 20, 0])
        silent = np.array([5, 6, 0])
        self.assertEqual(A.coverage_operating_point(answered, silent, 50, 0.4, 0.10), 1)

    def test_selector_signature(self):
        sel = A.make_selector(0.10)
        self.assertEqual(sel(np.array([10, 20]), np.array([0, 1]), 30, 0.4), 1)
        self.assertEqual(sel.risk_max, 0.10)


class SetAnswerTest(unittest.TestCase):
    def test_sizes(self):
        self.assertIsNone(A.set_answer(None))
        self.assertIsNone(A.set_answer({"a"}))
        self.assertEqual(A.set_answer({"b", "a"}), ("a", "b"))
        self.assertIsNone(A.set_answer({"a", "b", "c", "d"}))

    def test_metrics(self):
        rows = [{"answered": 1, "correct": 1, "set_size": 0, "set_hit": 0},
                {"answered": 0, "correct": 0, "set_size": 2, "set_hit": 1},
                {"answered": 0, "correct": 0, "set_size": 3, "set_hit": 0},
                {"answered": 0, "correct": 0, "set_size": 0, "set_hit": 0}]
        m = A.set_metrics(rows)
        self.assertEqual((m["single"], m["set_rows"], m["set_hits"]), (1, 2, 1))
        self.assertEqual(m["informative_coverage"], 0.75)
        self.assertAlmostEqual(m["informative_correct_rate"], 2 / 3, places=4)
        self.assertEqual(m["mean_set_size"], 2.5)


class Edge:
    def __init__(self, old, new, form):
        self.old_key, self.new_ward_code, self.merge_form = old, new, form


class UnionTest(unittest.TestCase):
    def setUp(self):
        self.polys = {"a": shapely.box(0, 0, 1, 1), "b": shapely.box(1, 0, 2, 1)}

    def test_pure_merge(self):
        edges = [Edge("a", "N", A.PURE_MERGE_FORM), Edge("b", "N", A.PURE_MERGE_FORM)]
        poly, reason = A.union_new_polygon("N", ["a", "b"], self.polys, edges)
        self.assertEqual(reason, "UNION_OK")
        self.assertAlmostEqual(poly.area, 2.0)

    def test_refusals(self):
        split = [Edge("a", "N", "Tách — một phần"), Edge("b", "N", A.PURE_MERGE_FORM)]
        self.assertEqual(A.union_new_polygon("N", ["a", "b"], self.polys, split)[1], "NOT_PURE_MERGE")
        across = [Edge("a", "N", A.PURE_MERGE_FORM), Edge("b", "N", A.PURE_MERGE_FORM), Edge("b", "M", A.PURE_MERGE_FORM)]
        self.assertEqual(A.union_new_polygon("N", ["a", "b"], self.polys, across)[1], "OLD_WARD_SPLIT_ACROSS_NEW_WARDS")
        edges = [Edge("a", "N", A.PURE_MERGE_FORM), Edge("b", "N", A.PURE_MERGE_FORM)]
        self.assertEqual(A.union_new_polygon("N", ["a", "b"], {"a": self.polys["a"], "b": None}, edges)[1],
                         "OLD_POLYGON_MISSING")
        self.assertEqual(A.union_new_polygon("Z", ["a"], self.polys, edges)[1], "NO_EDGES")


if __name__ == "__main__":
    unittest.main()
