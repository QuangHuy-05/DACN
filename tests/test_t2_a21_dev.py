"""A21 pure helpers (src/evaluation/t2_a21_dev.py).  Synthetic place names and geometry only."""

import unittest

import shapely

from src.evaluation import t2_a21_dev as D


class FoldTest(unittest.TestCase):
    def test_deterministic_and_balanced(self):
        f1 = D.cluster_folds([f"c{i}" for i in range(23)] * 2, k=5, seed=1)
        f2 = D.cluster_folds([f"c{i}" for i in reversed(range(23))], k=5, seed=1)
        self.assertEqual(f1, f2)
        counts = [list(f1.values()).count(k) for k in range(5)]
        self.assertTrue(max(counts) - min(counts) <= 1)


class GuardAndSetTest(unittest.TestCase):
    L = {"a": 200.0, "b": 50.0, "c": 10.0}

    def test_geometry_confirms(self):
        self.assertTrue(D.geometry_confirms("a", self.L, 30))
        self.assertFalse(D.geometry_confirms("c", self.L, 30))
        self.assertFalse(D.geometry_confirms("a", None, 30))

    def test_shrink(self):
        self.assertEqual(D.shrink_set(self.L, 30, 0.0, 3), ("a", "b"))
        self.assertEqual(D.shrink_set(self.L, 30, 0.5, 3), ("a",))
        self.assertIsNone(D.shrink_set({"a": 100.0}, 30, 0.0, 3))
        many = {k: 100.0 for k in "abcde"}
        self.assertIsNone(D.shrink_set(many, 30, 0.0, 3))
        self.assertIsNone(D.shrink_set(many, 30, 0.0, 6))  # 5 kept > k_max
        many["a"] = 1000.0
        self.assertEqual(D.shrink_set(many, 30, 0.5, 6), ("a",))

    def test_choose_tau(self):
        rows = [{"lengths": {"a": 90.0, "b": 40.0}, "gold": "a"}, {"lengths": {"a": 90.0, "b": 40.0}, "gold": "b"}]
        self.assertEqual(D.choose_tau(rows, target=0.95), 0.30)  # 40/130 = 0.307 keeps both
        self.assertEqual(D.choose_tau(rows, target=0.5), 0.40)

    def test_rank(self):
        self.assertEqual(D.rank_set(["b", "a"], self.L), ["a", "b"])
        self.assertEqual(D.rank_set(["b", "a"], self.L, "b", "main"), ["b", "a"])


class PlaceTest(unittest.TestCase):
    def test_bare_and_match(self):
        self.assertEqual(D.bare_place_name("Thôn Đông Lâm"), "đông lâm")
        self.assertEqual(D.bare_place_name("KCN An Bình"), "an bình")
        self.assertEqual(D.bare_place_name("Khu đô thị mới An Bình"), "an bình")
        feats = [{"bare": "an bình"}, {"bare": "bình"}, {"bare": "12"}, {"bare": "sao mai"}]
        hits = D.match_places("Lô 3, Khu đô thị An Bình", feats)
        self.assertEqual([f["bare"] for f in hits], ["an bình"])

    def test_locate(self):
        polys = {"a": shapely.box(0, 0, 1, 1), "b": shapely.box(1, 0, 2, 1), "c": None}
        self.assertEqual(D.locate_feature(shapely.Point(0.5, 0.5), polys), ("SINGLE", ("a",)))
        self.assertEqual(D.locate_feature(shapely.box(0.1, 0.1, 0.9, 0.9), polys), ("SINGLE", ("a",)))
        self.assertEqual(D.locate_feature(shapely.box(0.5, 0.1, 1.5, 0.9), polys), ("SET", ("a", "b")))
        self.assertEqual(D.locate_feature(shapely.Point(5, 5), polys), ("NONE", ()))
        self.assertEqual(D.combine_locations([("SINGLE", ("a",)), ("SINGLE", ("a",))]), ("SINGLE", ("a",)))
        self.assertEqual(D.combine_locations([("SINGLE", ("a",)), ("SET", ("a", "b"))]), ("SET", ("a", "b")))


if __name__ == "__main__":
    unittest.main()
