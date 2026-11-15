"""A17 pipeline fixes (src/evaluation/t2_a17_fixes.py).  Invented names only."""

import unittest

from src.evaluation import t2_a17_fixes as F
from src.evaluation import t2_external_tb729 as X


class StreetResolveTest(unittest.TestCase):
    def test_as_is_and_empty(self):
        self.assertEqual(F.resolve_street("Phố Mẫu Thử", {"mẫu thử"}), ("Phố Mẫu Thử", "AS_IS"))
        self.assertEqual(F.resolve_street("", {"x"})[1], "EMPTY")

    def test_tone_placement(self):
        self.assertEqual(F.resolve_street("đường Ngọc Thuỵ", {"ngọc thụy"}), ("ngọc thụy", "REWRITE"))
        self.assertEqual(F.resolve_street("Hoà Mẫu", {"hòa mẫu"})[1], "REWRITE")

    def test_abbreviation_p(self):
        self.assertEqual(F.resolve_street("P Mẫu Thử", {"mẫu thử"}), ("mẫu thử", "REWRITE"))

    def test_road_numbers(self):
        self.assertEqual(F.resolve_street("Tỉnh lộ 422", {"đt 422"}), ("đt 422", "REWRITE"))
        self.assertEqual(F.resolve_street("ĐT.422", {"tỉnh lộ 422"})[1], "REWRITE")
        self.assertEqual(F.resolve_street("Quốc lộ 1A", {"ql1a"})[1], "REWRITE")

    def test_never_guess(self):
        self.assertEqual(F.resolve_street("Tỉnh lộ 422", {"đt 422", "tl 422"})[1], "AMBIGUOUS_VARIANT")
        self.assertEqual(F.resolve_street("Mẫu Thử", {"mẫu khác"})[1], "NOT_IN_OSM")


class GadmTypeFreeTest(unittest.TestCase):
    @staticmethod
    def gkey(row):
        return row["k"]

    @staticmethod
    def ekey(key):
        return key

    def test_type_free_unique(self):
        rows = [{"k": ("t", "h", "xã an")}, {"k": ("t", "h", "xã bình")}, {"k": ("t", "h2", "phường 3")}]
        edges = {("t", "h", "phường an"), ("t", "h", "xã bình"), ("t", "h2", "phường 03")}
        added, counts = F.gadm_type_free_rows(edges, rows, self.gkey, self.ekey)
        self.assertEqual(added, {("t", "h", "phường an"): 0})
        self.assertEqual(counts["added"], 1)
        self.assertEqual(counts["no_unique_gadm_row"], 1)

    def test_used_row_and_duplicate_names(self):
        rows = [{"k": ("t", "h", "xã an")}]
        edges = {("t", "h", "xã an"), ("t", "h", "phường an")}
        added, counts = F.gadm_type_free_rows(edges, rows, self.gkey, self.ekey)
        self.assertEqual(added, {})
        self.assertEqual(counts["gadm_row_already_used"], 1)
        rows = [{"k": ("t", "h", "xã bình")}]
        edges = {("t", "h", "phường an"), ("t", "h", "thị trấn an")}
        rows2 = [{"k": ("t", "h", "xã an")}]
        added, counts = F.gadm_type_free_rows(edges, rows2, self.gkey, self.ekey)
        self.assertEqual(added, {})
        self.assertEqual(counts["bare_name_not_unique_in_official_table"], 2)


class LaneTest(unittest.TestCase):
    def test_lane_block(self):
        self.assertTrue(F.lane_block(X.KIND_LANE, True))
        self.assertFalse(F.lane_block(X.KIND_LANE, False))
        self.assertFalse(F.lane_block(X.KIND_STREET, True))


if __name__ == "__main__":
    unittest.main()
