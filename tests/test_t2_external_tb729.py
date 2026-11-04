"""Tests for package A14 (TB729 as an external new -> old set); invented addresses and a synthetic table only."""

import importlib
import json
from pathlib import Path
import unittest

from src.evaluation import t2_external_tb729 as X
from src.evaluation.t2_lookup import street_key

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "data/processed/evaluation/sprint04/t2_tb729_external_20261104_v1"


class FakeEdge:
    def __init__(self, uid, key):
        self.old_entity_id, self.old_key = uid, key


class FakeTable:
    """match_old over a tiny invented gazetteer; exact strings only (tone fallback is the module's job)."""

    def __init__(self, units):
        self.units = units  # (district, ward) -> key

    def match_old(self, level, province, district, ward):
        key = self.units.get((district, ward))
        return ([FakeEdge(key[2], key)] if key else []), "exact"


class ParseNewTest(unittest.TestCase):
    def test_house_and_street(self):
        q = X.parse_new("Số 12 phố Mẫu Một, phường Thử Nghiệm")
        self.assertEqual((q.kind, q.ward, q.house, q.street), (X.KIND_STREET, "Phường Thử Nghiệm", "12", "phố Mẫu Một"))
        self.assertEqual(street_key(q.street), street_key("Mẫu Một"))
        self.assertEqual(q.province, X.PROVINCE)

    def test_house_in_its_own_segment(self):
        q = X.parse_new("Số 7, đường Mẫu Hai, xã Thử Nghiệm")
        self.assertEqual((q.kind, q.ward, q.house, q.street), (X.KIND_STREET, "Xã Thử Nghiệm", "7", "đường Mẫu Hai"))
        q = X.parse_new("9/99 Mẫu Ba, phường Thử")
        self.assertEqual((q.house, q.street), ("9/99", "Mẫu Ba"))

    def test_lane_keeps_street_drops_house(self):
        q = X.parse_new("Số 8 ngõ 6 phố Mẫu Bốn, phường Thử")
        self.assertEqual((q.kind, q.house, q.street), (X.KIND_LANE, "", "Mẫu Bốn"))
        q = X.parse_new("Số 3A ngõ 25 Mẫu Năm, phường Thử")
        self.assertEqual((q.kind, q.house, q.street), (X.KIND_LANE, "", "Mẫu Năm"))

    def test_village_and_lot_have_no_street(self):
        for text in ("Thôn Mẫu, xã Thử", "Số 5, thôn Mẫu, xã Thử", "Tổ dân phố 4, phường Thử", "TDP Mẫu 2, phường Thử",
                     "Lô X1 khu đô thị Mẫu, phường Thử", "Tiểu khu Mẫu, xã Thử", "Đội 5, thôn Mẫu, xã Thử"):
            self.assertEqual(X.parse_new(text).kind, X.KIND_NO_STREET, text)

    def test_street_then_village(self):
        q = X.parse_new("Phố Mẫu Sáu, TDP số 2 phường Thử")
        self.assertEqual((q.kind, q.ward, q.street), (X.KIND_STREET, "Phường Thử", "Phố Mẫu Sáu"))

    def test_no_ward(self):
        self.assertEqual(X.parse_new("Số 1 phố Mẫu").kind, X.KIND_NO_WARD)

    def test_last_ward_wins_and_thi_xa_is_not_a_ward(self):
        q = X.parse_new("Số 2 đường Xã Đàn, phường Thử")
        self.assertEqual(q.ward, "Phường Thử")
        self.assertEqual(X.parse_new("Số 2 phố Mẫu, thị xã Thử").kind, X.KIND_NO_WARD)


class ToneTest(unittest.TestCase):
    def test_variants(self):
        self.assertIn("Xã Dân Hòa", X.tone_variants("Xã Dân Hoà"))
        self.assertIn("Phường Ngọc Thụy", X.tone_variants("Phường Ngọc Thuỵ"))
        self.assertIn("Huyện Ứng Hoà", X.tone_variants("Huyện Ứng Hòa"))
        self.assertEqual(X.tone_variants("Phường Hoàng Mai"), ["Phường Hoàng Mai"])  # closed syllable untouched
        self.assertEqual(X.tone_variants("Xã Quý Mẫu"), ["Xã Quý Mẫu"])  # 'qu' + y untouched
        self.assertEqual(X.tone_variants("Xã Mẫu")[0], "Xã Mẫu")


class GoldTest(unittest.TestCase):
    def setUp(self):
        self.table = FakeTable({("Quận Mẫu", "Phường Một"): ("tp", "quận mẫu", "phường một"),
                                ("Huyện Ứng Hòa", "Xã Hòa Mẫu"): ("tp", "huyện ứng hòa", "xã hòa mẫu")})

    def test_resolved_last_ward_and_district(self):
        g = X.parse_old_gold(self.table, "Số 8 ngõ 6 phố Mẫu, phường Một, quận Mẫu")
        self.assertEqual(g.status, "RESOLVED")
        self.assertEqual(g.key[2], "phường một")

    def test_tone_fallback_both_fields(self):
        g = X.parse_old_gold(self.table, "Thôn Mẫu, xã Hoà Mẫu, huyện Ứng Hoà")
        self.assertEqual(g.status, "RESOLVED")

    def test_unresolved(self):
        self.assertEqual(X.parse_old_gold(self.table, "").status, "NO_OLD_PART")
        self.assertEqual(X.parse_old_gold(self.table, "Số 1 phố Mẫu, phường Một").status, "NOT_PARSED")
        self.assertEqual(X.parse_old_gold(self.table, "phường Hai, quận Mẫu").status, "NOT_IN_TABLE")
        self.assertEqual(X.parse_old_gold(self.table, "phường Một, thị xã Mẫu").status, "NOT_IN_TABLE")


class LeakAndVerdictTest(unittest.TestCase):
    def test_leak_sets(self):
        new = ["Số 12 phố Mẫu Một, phường Thử", "Thôn Mẫu, xã Thử"]
        old = ["Số 10 phố Mẫu Cũ, phường Một, quận Mẫu", ""]
        texts, pairs = X.leak_sets(new, old, [X.parse_new(t) for t in new])
        self.assertIn(("12", street_key("Mẫu Một")), pairs)
        self.assertIn(("10", street_key("Mẫu Cũ")), pairs)
        self.assertEqual(len(pairs), 2)
        self.assertEqual(len(texts), 3)

    def test_transfer_verdict(self):
        self.assertEqual(X.transfer_verdict(0.93, 0.8, 0.97), "CONSISTENT")
        self.assertEqual(X.transfer_verdict(0.93, 0.5, 0.9), "LOWER_ON_TB729")
        self.assertEqual(X.transfer_verdict(0.5, 0.6, 0.9), "HIGHER_ON_TB729")
        self.assertEqual(X.transfer_verdict(0.93, None, None), "NOT_EVALUABLE")


class ScriptTest(unittest.TestCase):
    def test_refuses_existing_out_dir(self):
        import argparse
        import tempfile

        S = importlib.import_module("scripts.95_run_t2_tb729_external")
        with tempfile.TemporaryDirectory() as tmp:
            run = S.ExternalRun.__new__(S.ExternalRun)
            run.out = Path(tmp)
            run.ax = argparse.Namespace(geo=argparse.Namespace())
            self.assertEqual(S.ExternalRun.execute(run), 3)

    def test_transfer_list(self):
        S = importlib.import_module("scripts.95_run_t2_tb729_external")
        names = [t[0] for t in S.TRANSFER]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), set(S.SYSTEMS_DECLARED))


@unittest.skipUnless((RUN / "run_manifest.json").exists(), "A14 run not present")
class FrozenRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((RUN / "run_manifest.json").read_text(encoding="utf-8"))

    def test_completed_and_frozen_before_scoring(self):
        m = self.manifest
        self.assertEqual(m["stage"], "completed")
        self.assertEqual(m["transfer_criterion"]["status"], "DECLARED_BEFORE_SCORING")
        self.assertTrue(all(v["ok"] for v in m["reproduction_data07"]["a13"].values()))
        steps = [s["step"] for s in m["build_log"]]
        self.assertLess(steps.index("declared"), steps.index("scored"))

    def test_outputs_hold_no_address_text_or_coordinates(self):
        import hashlib

        banned = {"new_address_part", "old_address_part", "address_block", "lon", "lat", "wkb_hex", "street", "house"}
        for path in (RUN / "tables").glob("*.csv"):
            header = set(path.read_text(encoding="utf-8-sig").splitlines()[0].split(","))
            self.assertFalse(header & banned, path.name)
        for p, digest in self.manifest["output_sha256"].items():
            if (RUN / p).exists():
                self.assertEqual(hashlib.sha256((RUN / p).read_bytes()).hexdigest(), digest, p)


if __name__ == "__main__":
    unittest.main()
