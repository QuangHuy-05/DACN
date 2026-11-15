"""A20 B1 guard (src/evaluation/t2_b1_guard.py).  Synthetic place names only."""

import unittest

from src.evaluation import t2_b1_guard as B
from src.evaluation import t2_parity_side as PS

NAMES = {("p", "d", "phường an bình"): "an bình", ("p", "d", "phường đông lâm"): "đông lâm"}
A, D = ("p", "d", "phường an bình"), ("p", "d", "phường đông lâm")


class GuardTest(unittest.TestCase):
    def test_plain_matches_original_b1(self):
        for head in ("Thôn An Bình 2", "Khu đô thị An Bình", "An Bình, Đông Lâm", "Tổ 5", "KCN Đông Lâm Plaza"):
            self.assertEqual(B.guarded_name_in_text(head, NAMES, B.MODE_PLAIN), PS.name_in_text(head, NAMES), head)

    def test_block_drops_projects(self):
        self.assertEqual(B.guarded_name_in_text("Thôn An Bình 2", NAMES, B.MODE_BLOCK), A)
        self.assertIsNone(B.guarded_name_in_text("Lô 9, Khu đô thị mới An Bình", NAMES, B.MODE_BLOCK))
        self.assertIsNone(B.guarded_name_in_text("Lô 3 KCN Đông Lâm", NAMES, B.MODE_BLOCK))
        self.assertIsNone(B.guarded_name_in_text("Lô A, An Bình City", NAMES, B.MODE_BLOCK))
        self.assertIsNone(B.guarded_name_in_text("Trung tâm thương mại An Bình", NAMES, B.MODE_BLOCK))

    def test_block_is_per_segment(self):
        # the marker sits in another comma segment: the village occurrence still counts
        self.assertEqual(B.guarded_name_in_text("Tòa nhà Sao Mai, thôn Đông Lâm", NAMES, B.MODE_BLOCK), D)
        # a project occurrence of one name does not hide a village occurrence of the same name
        self.assertEqual(B.guarded_name_in_text("KĐT An Bình, ấp An Bình", NAMES, B.MODE_BLOCK), A)

    def test_settle_needs_settlement_word(self):
        self.assertEqual(B.guarded_name_in_text("Ấp An Bình", NAMES, B.MODE_SETTLE), A)
        self.assertEqual(B.guarded_name_in_text("khu phố Đông Lâm 3", NAMES, B.MODE_SETTLE), D)
        self.assertIsNone(B.guarded_name_in_text("Chợ An Bình", NAMES, B.MODE_SETTLE))
        self.assertIsNone(B.guarded_name_in_text("Khu đô thị An Bình", NAMES, B.MODE_SETTLE))

    def test_two_candidates_or_none(self):
        self.assertIsNone(B.guarded_name_in_text("Thôn An Bình, xóm Đông Lâm", NAMES, B.MODE_BLOCK))
        self.assertIsNone(B.guarded_name_in_text("", NAMES, B.MODE_BLOCK))
        with self.assertRaises(ValueError):
            B.occurrence_kept("x", 0, 1, "OTHER")


if __name__ == "__main__":
    unittest.main()
