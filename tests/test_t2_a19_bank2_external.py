"""Unit tests for A19 third external bank dataset (VietinBank + Sacombank, report 57)."""
from __future__ import annotations

import importlib
import unittest

from src.evaluation import t2_external_bank as K

S104 = importlib.import_module("scripts.104_run_t2_a19_bank2_external")


class _FakeNewEdge:
    def __init__(self, code: str) -> None:
        self.new_ward_code = code


class _FakeNewTable:
    def new_to_old_candidates(self, level: str, province: str, ward: str):
        if province == "Tỉnh Thanh Hóa" and ward == "Phường Hạc Thành":
            return [("Tỉnh Thanh Hóa", "Thành phố Thanh Hóa", "Phường Điện Biên"),
                    ("Tỉnh Thanh Hóa", "Thành phố Thanh Hóa", "Phường Lam Sơn")], "", "raw"
        return [], "NO_MATCH", ""

    def match_new(self, level: str, province: str, ward: str):
        if province == "Tỉnh Thanh Hóa" and ward == "Phường Hạc Thành":
            return [_FakeNewEdge("14770")], "raw"
        return [], "NO_MATCH"


class TestT2A19Bank2External(unittest.TestCase):
    def test_parse_vietinbank_and_sacombank_addresses(self) -> None:
        q_v, p_v = K.new_query(
            "Số 907 Trần Hưng Đạo, Phường Cửa Nam, Thành phố Hà Nội"
        )
        self.assertEqual(p_v.status, "OK")
        self.assertEqual(q_v.house, "907")
        self.assertEqual(q_v.street, "Trần Hưng Đạo")
        self.assertEqual(q_v.ward, "Phường Cửa Nam")
        self.assertEqual(q_v.province, "Thành phố Hà Nội")

        q_s, p_s = K.new_query(
            "901 - 903 Nam Kỳ Khởi Nghĩa, Phường Xuân Hòa, TP. Hồ Chí Minh"
        )
        self.assertEqual(p_s.status, "OK")
        self.assertEqual(q_s.ward, "Phường Xuân Hòa")
        self.assertEqual(q_s.province, "Thành phố Hồ Chí Minh")

    def test_match_new_a19_amendment1_province_tone_variants(self) -> None:
        q, p = K.new_query(
            "Số 905 Phan Chu Trinh, Phường Hạc Thành, Tỉnh Thanh Hoá"
        )
        self.assertEqual(p.status, "OK")
        cands, reason, ward, prov, code = S104.match_new_a19(_FakeNewTable(), q)
        self.assertEqual(reason, "")
        self.assertEqual(ward, "Phường Hạc Thành")
        self.assertEqual(prov, "Tỉnh Thanh Hóa")
        self.assertEqual(code, "14770")
        self.assertEqual(len(cands), 2)

    def test_declared_constants_match_report57(self) -> None:
        self.assertEqual(S104.PRIMARY_SYSTEM, "T2-COMBO-VOTE-AXIS+B1")
        self.assertEqual(
            S104.DECLARED_SYSTEMS,
            (
                "T2-COMBO-VOTE-AXIS+B1",
                "T2-COMBO-CONSENSUS",
                "T2-GEO-GEOM",
                "T2-GEO-INDEX+GEOM+B1",
            ),
        )
        self.assertEqual(S104.CHECK_SEED, 20261109)
        self.assertEqual(S104.CHECK_RANDOM, 20)
        self.assertEqual(S104.POWER_MIN_ANSWERED, 150)

    def test_with_rates_adds_accuracy_and_set_hit_rate(self) -> None:
        m = S104.with_rates({"single": 4, "single_correct": 3, "set_rows": 2, "set_hits": 2})
        self.assertEqual((m["single_accuracy"], m["set_hit_rate"]), (0.75, 1.0))
        m0 = S104.with_rates({"single": 0, "single_correct": 0, "set_rows": 0, "set_hits": 0})
        self.assertEqual((m0["single_accuracy"], m0["set_hit_rate"]), (None, None))


if __name__ == "__main__":
    unittest.main()
