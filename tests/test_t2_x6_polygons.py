"""X6 polygon rules (src/evaluation/t2_x6_polygons.py).  Synthetic unit names only."""

import unittest

from src.evaluation import t2_x6_polygons as X


class CanonTest(unittest.TestCase):
    def test_ward(self):
        self.assertEqual(X.canonical_ward("Phường Phường 05"), ("phường", "5"))
        self.assertEqual(X.canonical_ward("Xã Thuỵ Hoà"), ("xã", "thụy hòa"))
        self.assertEqual(X.canonical_ward("phường thụy hòa"), ("phường", "thụy hòa"))

    def test_district_province(self):
        self.assertEqual(X.canonical_district("Thành phố Qui Sơn"), "quy sơn")
        self.assertEqual(X.canonical_district("Quận 03"), "3")
        self.assertEqual(X.canonical_province("Thành phố Bắc Hoà"), "bắc hòa")


class MatchTest(unittest.TestCase):
    def setUp(self):
        gk = [("tỉnh a", "quận 1", "phường phường 2"),
              ("tỉnh a", "huyện cũ", "xã đông hoà"),
              ("tỉnh a", "huyện b", "xã tây"), ("tỉnh a", "huyện c", "xã tây"),
              ("tỉnh a", "quận 1", "phường phường 3"), ("tỉnh a", "quận 1", "phường phường 4")]
        self.idx = X.GadmIndex(gk)

    def test_lookup(self):
        self.assertEqual(self.idx.lookup("tỉnh a", "quận 1", "phường 2"), ("SAME_DISTRICT", 0))
        self.assertEqual(self.idx.lookup("tỉnh a", "thành phố mới", "xã đông hòa"), ("PROVINCE_UNIQUE", 1))
        self.assertEqual(self.idx.lookup("tỉnh a", "thành phố mới", "xã tây"), ("AMBIGUOUS", None))
        self.assertEqual(self.idx.lookup("tỉnh a", "quận 1", "phường 9"), ("NOT_FOUND", None))
        self.assertEqual(self.idx.lookup("tỉnh a", "thành phố mới", "xã đông hòa", province_wide=False),
                         ("NOT_FOUND", None))

    def test_canonical_match_claims(self):
        keys = [("tỉnh a", "quận 1", "phường 2"), ("tỉnh a", "q x", "xã đông hòa"), ("tỉnh a", "q y", "xã đông hòa")]
        out = X.canonical_match(keys, self.idx, claimed={0})
        self.assertEqual(out[keys[0]][0], "CLAIMED_BY_OTHER_KEY")
        self.assertEqual(out[keys[1]][0], "SHARED")

    def test_merge(self):
        comps = X.parse_components("1|phường 3; 1|phường 4")
        self.assertEqual(X.merge_union("tỉnh a", comps, self.idx, set()), ("OK", [4, 5]))
        self.assertTrue(X.merge_union("tỉnh a", comps, self.idx, {5})[0].startswith("COMPONENT_CLAIMED"))
        self.assertTrue(X.merge_union("tỉnh a", [("1", "phường 9")], self.idx, set())[0].startswith("COMPONENT_NOT_FOUND"))
        with self.assertRaises(ValueError):
            X.parse_components("phường 3")


class V2RulesTest(unittest.TestCase):
    def setUp(self):
        gk = [("thừa thiên huế", "huế", "phường an bình"),
              ("tỉnh b", "cao sơn (thành phố)", "phường phường 1"), ("tỉnh b", "cao sơn", "xã đông"),
              ("tỉnh b", "hải nam", "phường hải nam i"), ("tỉnh b", "hải nam", "phường hải nam ii"),
              ("tỉnh b", "trung", "phường phương liên"), ("tỉnh b", "trung", "phường trung tự"),
              ("tỉnh b", "thủy", "xã an lư")]
        self.idx = X.GadmIndex(gk)

    def test_alias_and_suffix(self):
        self.assertEqual(self.idx.lookup("huế", "quận mới", "phường an bình"), ("PROVINCE_UNIQUE", 0))
        self.assertEqual(self.idx.lookup("tỉnh b", "thành phố cao sơn", "phường 1"), ("SAME_DISTRICT", 1))

    def test_type_free(self):
        self.assertEqual(self.idx.lookup_type_free("tỉnh b", "thành phố thủy", "phường an lư"),
                         ("SAME_DISTRICT_TYPE_FREE", 7))

    def test_compound_and_numeral(self):
        self.assertEqual(self.idx.compound_rows("tỉnh b", "quận hải nam", "phường hải nam"), ("NUMERAL_UNION", [3, 4]))
        self.assertEqual(self.idx.compound_rows("tỉnh b", "quận trung", "phường phương liên trung tự"),
                         ("COMPOUND_UNION", [5, 6]))
        self.assertEqual(self.idx.compound_rows("tỉnh b", "quận trung", "phường trung tự")[0], "NAME_EXISTS")


if __name__ == "__main__":
    unittest.main()
