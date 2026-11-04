"""A15 bank-branch parser (src/evaluation/t2_external_bank.py).  All names are invented ("phố Mẫu", "phường Thử")."""

import importlib
import unittest

from src.evaluation import t2_external_bank as K


class FakeEdge:
    def __init__(self, oid, key):
        self.old_entity_id, self.old_key = oid, key


class FakeTable:
    """match_old over a few invented old units (province, district, ward)."""

    UNITS = {("tỉnh mẫu", "thành phố thử", "phường an"): 1, ("thành phố mẫu", "quận 3", "phường 5"): 2,
             ("thành phố mẫu", "quận một", "phường hai"): 3, ("tỉnh hòa - bình", "huyện x", "xã y"): 4}

    def match_old(self, level, province, district, ward):
        from src.data.administrative_mapping import province_key, unit_key
        key = (f"tỉnh {province_key(province)}" if not province.lower().startswith("thành phố") else
               f"thành phố {province_key(province)}", unit_key(district), unit_key(ward))
        for k, oid in self.UNITS.items():
            if (province_key(k[0]), k[1], k[2]) == (province_key(province), unit_key(district), unit_key(ward)):
                return [FakeEdge(oid, k)], "raw"
        return [], "none"


class NormaliseTest(unittest.TestCase):
    def test_abbreviations(self):
        self.assertEqual(K.normalise("phường An, Tp. Thử, TP.Mẫu"), "phường An, thành phố Thử, thành phố Mẫu")
        self.assertEqual(K.normalise("phường An, Q. Một, TX. Thử"), "phường An, quận Một, thị xã Thử")
        self.assertEqual(K.normalise("TT Mẫu, huyện X"), "thị trấn Mẫu, huyện X")

    def test_q_dot_glued_to_a_name_is_kept(self):
        self.assertIn("Q.Mobile", K.normalise("Tòa nhà Q.Mobile số 3 phố Mẫu"))

    def test_parentheses(self):
        self.assertNotIn("cũ", K.normalise("Số 3 (số cũ : A1-2), phố Mẫu"))
        self.assertIn("Số 124", K.normalise("Lô C1- 08 (Số 124) đường Mẫu"))

    def test_glued_words(self):
        self.assertEqual(K.normalise("Số125 phố Mẫu, phườngAn, quậnMột"), "Số 125 phố Mẫu, phường An, quận Một")
        self.assertEqual(K.normalise("phường 5, thành phố. Thử, Mẫu"), "phường 5, thành phố Thử, Mẫu")

    def test_dash_before_province(self):
        self.assertEqual(K.normalise("phường An, thành phố Thử - tỉnh Mẫu"), "phường An, thành phố Thử, tỉnh Mẫu")


class ParseTest(unittest.TestCase):
    def test_old_full(self):
        p = K.parse_address("Số 12 phố Mẫu, phường An, Tp. Thử, tỉnh Mẫu", old=True)
        self.assertEqual((p.status, p.ward, p.district, p.province, p.house, p.street),
                         ("OK", "Phường An", "Thành phố Thử", "Tỉnh Mẫu", "12", "phố Mẫu"))

    def test_zero_padded_numbers(self):
        p = K.parse_address("Số 1, đường Thử, phường 05, quận 03, TP. Mẫu", old=True)
        self.assertEqual((p.ward, p.district), ("Phường 5", "Quận 3"))

    def test_old_needs_one_district(self):
        self.assertEqual(K.parse_address("Số 1 phố Mẫu, phường An, Thành phố Thử", old=True).status, "NOT_PARSED")
        self.assertEqual(K.parse_address("Số 1 phố Mẫu, phường An, Thành phố Thử", old=False).status, "OK")

    def test_bare_province(self):
        p = K.parse_address("Số 1 phố Mẫu, phường An, thị xã Thử, Mẫu", old=True)
        self.assertEqual((p.status, p.province, p.district), ("OK", "Mẫu", "Thị xã Thử"))

    def test_province_hyphen(self):
        p = K.parse_address("Số 1 phố Mẫu, xã Y, huyện X, tỉnh Hòa-Bình", old=True)
        self.assertEqual(p.province, "Tỉnh Hòa - Bình")

    def test_two_wards_are_ambiguous(self):
        self.assertEqual(K.parse_address("Khu Mẫu, xã An và xã Thử, huyện X, tỉnh Mẫu", old=True).status, "AMBIGUOUS")
        self.assertEqual(K.parse_address("Khu Mẫu, phường An và Thử, quận X, tỉnh Mẫu", old=True).status, "AMBIGUOUS")

    def test_no_ward(self):
        self.assertEqual(K.parse_address("Số 1 phố Mẫu, quận X, thành phố Thử", old=True).status, "NO_WARD")

    def test_new_ward_types(self):
        q, p = K.new_query("Số 2, Mẫu Một, Đặc khu Thử, tỉnh Mẫu")
        self.assertEqual((q.ward, q.province, q.house, q.street), ("Đặc khu Thử", "Tỉnh Mẫu", "2", "Mẫu Một"))
        q, _ = K.new_query("Số 2 phố Mẫu, phường An, quận 12, thành phố Thử")
        self.assertEqual(q.ward, "Phường An")  # the district left in a new address is ignored


class HouseStreetTest(unittest.TestCase):
    def hs(self, head):
        return K._house_street(K.normalise(head))

    def test_number_then_street(self):
        self.assertEqual(self.hs("Số 177, đường Mẫu Thử"), ("177", "đường Mẫu Thử"))
        self.assertEqual(self.hs("Số 205A đường Mẫu"), ("205A", "đường Mẫu"))
        self.assertEqual(self.hs("Số 184 A đường Mẫu"), ("184 A", "đường Mẫu"))

    def test_building_prefix(self):
        self.assertEqual(self.hs("Một phần tầng 1, tầng 2 tòa nhà số 23 đường Mẫu"), ("23", "đường Mẫu"))
        self.assertEqual(self.hs("Lô G.02A, tầng trệt, Tòa tháp B, số 285, đường Mẫu"), ("285", "đường Mẫu"))

    def test_lot_and_street_numbers_are_not_houses(self):
        self.assertEqual(self.hs("84E đường số 2, khu phố 8"), ("84E", "đường số 2"))
        self.assertEqual(self.hs("Số 69, Khu dân cư Mẫu, Phân khu số 8, đường Thử, Ấp 5"), ("69", "đường Thử"))
        self.assertEqual(self.hs("Thửa đất số 5, tờ bản đồ số 08, đường Thử"), ("", ""))

    def test_ranges_and_leftovers(self):
        self.assertEqual(self.hs("Số 3 - 7 đường Mẫu"), ("3 - 7", "đường Mẫu"))
        self.assertEqual(self.hs("Số 2, 2A, 2B, 2D Mẫu Thử"), ("2", "Mẫu Thử"))
        self.assertEqual(self.hs("Số 99A 1 - 2 - 3 Mẫu"), ("99A", "Mẫu"))
        self.assertEqual(self.hs("Số 99 và số 101 đường Mẫu"), ("99", "đường Mẫu"))

    def test_locality_markers_skipped(self):
        self.assertEqual(self.hs("Số 125, KP3, Mẫu Thử"), ("125", "Mẫu Thử"))
        self.assertEqual(self.hs("Số 5, khu phố Thử, đường Mẫu"), ("5", "đường Mẫu"))

    def test_no_number(self):
        self.assertEqual(self.hs("Căn số C2-SH.05, tầng trệt, Nhà Mẫu"), ("", ""))

    def test_lane(self):
        q, _ = K.new_query("Số 8 ngõ 6 phố Mẫu, phường An, thành phố Thử")
        self.assertEqual((q.kind, q.house, q.street), (K.KIND_LANE, "", "Mẫu"))


class GoldAndSiteTest(unittest.TestCase):
    def test_resolved_and_not_in_table(self):
        g, _ = K.parse_old_gold(FakeTable(), "Số 1 phố Mẫu, phường An, Tp. Thử, tỉnh Mẫu")
        self.assertEqual((g.status, g.key[2]), ("RESOLVED", "phường an"))
        g, _ = K.parse_old_gold(FakeTable(), "Số 1 phố Mẫu, phường 05, quận 3, TP. Mẫu")
        self.assertEqual(g.status, "RESOLVED")
        g, _ = K.parse_old_gold(FakeTable(), "Số 1 phố Mẫu, phường Khác, quận 3, TP. Mẫu")
        self.assertEqual(g.status, "NOT_IN_TABLE")

    def test_unparsed_status_passes_through(self):
        g, _ = K.parse_old_gold(FakeTable(), "Số 1 phố Mẫu, phường An, Thành phố Thử")
        self.assertEqual(g.status, "NOT_PARSED")

    def test_same_site(self):
        old = K.parse_address("Số 184 A Lũy Mẫu, phường An, Tp. Thử, tỉnh Mẫu", old=True)
        new = K.parse_address("Số 184A, đường Luỹ Mẫu, phường Bình, tỉnh Mẫu", old=False)
        self.assertTrue(K.same_site(old, new))
        moved = K.parse_address("Số 18, đường Luỹ Mẫu, phường Bình, tỉnh Mẫu", old=False)
        self.assertFalse(K.same_site(old, moved))

    def test_leak_sets(self):
        p = K.parse_address("Số 7 phố Mẫu, phường An, tỉnh Mẫu", old=False)
        texts, pairs = K.leak_sets(["Số 7 phố Mẫu, phường An, tỉnh Mẫu"], [""], [p])
        self.assertEqual(len(texts), 1)
        self.assertEqual(len(pairs), 1)


class RunScriptTest(unittest.TestCase):
    def setUp(self):
        self.mod = importlib.import_module("scripts.99_run_t2_bank_external")

    def fake_run(self, n):
        run = self.mod.BankRun.__new__(self.mod.BankRun)
        run.tb = [{"row_id": f"r{i:03d}"} for i in range(n)]
        return run

    def test_check_list_is_blind_seeded_and_complete(self):
        run = self.fake_run(60)
        names = [n for n, _, _, _ in self.mod.S95.TRANSFER]
        answered = {n: [False] * 60 for n in names}
        answered[names[2]][3] = answered[names[4]][7] = True
        answered[names[0]][9] = True  # DEFAULT-MAIN alone does not put a row on the list
        rows = run.check_list(answered)
        again = run.check_list(answered)
        self.assertEqual(rows, again)
        why = {r["row_id"]: r["why"] for r in rows}
        self.assertEqual(why["r003"], "ANSWERED_BY_A_SYSTEM")
        self.assertEqual(why["r007"], "ANSWERED_BY_A_SYSTEM")
        self.assertNotEqual(why.get("r009"), "ANSWERED_BY_A_SYSTEM")
        self.assertEqual(sum(w == "RANDOM_OTHER" for w in why.values()), self.mod.CHECK_RANDOM)
        self.assertEqual(set(rows[0]), {"row_id", "why"})  # no outcome or answer column

    def test_declared_constants(self):
        self.assertEqual(self.mod.CHECK_SEED, 20261104)
        self.assertEqual(self.mod.POWER_MIN_ANSWERED, 150)
        self.assertTrue(str(self.mod.CHECK_RESULT).startswith("data/interim") or "data\\interim" in str(self.mod.CHECK_RESULT))

    def test_refuses_existing_out_dir(self):
        import argparse
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            args = argparse.Namespace(out_dir=__import__("pathlib").Path(d), resamples=10, answers_only=False,
                                      layers_only=False)
            run = self.mod.BankRun.__new__(self.mod.BankRun)
            run.args, run.out = args, args.out_dir
            self.assertEqual(run.execute(), 3)


class ExtractionScriptTest(unittest.TestCase):
    def test_columns_and_refusal_constant(self):
        mod = importlib.import_module("scripts.98_extract_bank_appendices")
        self.assertIn("old_text", mod.COLUMNS)
        self.assertIn("new_text", mod.COLUMNS)
        self.assertTrue(mod.SECTION_RE.match("XVI"))
        self.assertFalse(mod.SECTION_RE.match("12"))


if __name__ == "__main__":
    unittest.main()
