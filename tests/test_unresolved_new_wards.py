"""Tests for the G2-7a audit of OSM rows whose new ward name is not a known unit (pure logic plus real-data facts)."""

from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from src.data.administrative_alias import DISTRICT_ALIASES
from src.data.administrative_mapping import AdministrativeMapping

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/78_audit_unresolved_new_wards.py"
OFFICIAL = ROOT / "data/processed/evaluation/sprint04/unresolved_new_wards_20261016_v1"
G2_6_AUDIT = ROOT / "data/processed/evaluation/sprint04/data_feasibility_20261016_v3/osm_row_audit.csv"

spec = importlib.util.spec_from_file_location("audit78", SCRIPT)
U = importlib.util.module_from_spec(spec)
spec.loader.exec_module(U)

HAS_REAL_DATA = all((ROOT / p).exists() for p in (
    U.PAIRS, U.DATA07, U.GAZETTEER_DIR / "edges.csv", U.SNAPSHOT_FULL, U.MAPPING_CSV, U.THIRD_PARTY_NEW_WARDS))

COLUMNS = ("Phường/Xã cũ", "Quận/Huyện cũ", "Tỉnh/TP cũ (trước sáp nhập)", "Tỉnh/TP mới",
           "Phường/Xã mới (từ 1/7/2025)", "Loại đơn vị mới", "Mã phường/xã mới", "Hình thức sáp nhập", "Diện tích mới (km²)")


def edge(old_ward, old_district, old_province, new_province, new_ward, code):
    kind = new_ward.split(" ")[0]
    return (old_ward, old_district, old_province, new_province, new_ward, kind, code, "Nhập", "1")


def tiny_reference():
    """Hà Nội with two old districts; one ward split into two targets, one Xã and a Phường with the same core name."""
    rows = [
        edge("Phường Giáp Bát", "Quận Hoàng Mai", "Thành phố Hà Nội", "Thành phố Hà Nội", "Phường Định Công", "001"),
        edge("Phường Giáp Bát", "Quận Hoàng Mai", "Thành phố Hà Nội", "Thành phố Hà Nội", "Phường Tương Mai", "002"),
        edge("Phường Thụy Khuê", "Quận Tây Hồ", "Thành phố Hà Nội", "Thành phố Hà Nội", "Phường Tây Hồ", "003"),
        edge("Phường Hàng Bạc", "Quận Hoàn Kiếm", "Thành phố Hà Nội", "Thành phố Hà Nội", "Phường Hoàn Kiếm", "004"),
        edge("Xã Tiên Du", "Huyện Tiên Du", "Thành phố Hà Nội", "Thành phố Hà Nội", "Xã Tiên Du", "005"),
        edge("Phường Hòa Phú", "Quận Hoàng Mai", "Thành phố Hà Nội", "Thành phố Hà Nội", "Phường Hòa Bình", "006"),
        edge("Phường Hòa Bình", "Quận Hoàng Mai", "Thành phố Hà Nội", "Thành phố Hà Nội", "Phường Hòa Bình", "006"),
    ]
    mapping = AdministrativeMapping(pd.DataFrame(rows, columns=COLUMNS))
    third_party = pd.DataFrame([{"province": "Thành phố Hà Nội", "ward": "Phường Định Công"},
                                {"province": "Thành phố Hà Nội", "ward": "Phường Chỉ Có Ở Bảng Ngoài"}])
    return U.Reference(mapping, third_party)


def record(old=("Hà Nội", "Quận Hoàng Mai", "Phường Giáp Bát"), new=("Hà Nội", "", "")):
    return {"TinhThanh_Cu": old[0], "QuanHuyen_Cu": old[1], "PhuongXa_Cu": old[2],
            "TinhThanh_Moi": new[0], "QuanHuyen_Moi": new[1], "PhuongXa_Moi": new[2]}


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class NameMatchingTests(unittest.TestCase):
    keys = ["phường tây hồ", "xã tiên du", "phường hòa bình", "phường suối hoa"]

    def test_exact_and_prefix_added(self):
        self.assertEqual(U.match_names("phường tây hồ", self.keys), ("EXACT", ["phường tây hồ"]))
        self.assertEqual(U.match_names("Tây Hồ", self.keys), ("PREFIX_ADDED", ["phường tây hồ"]))

    def test_explicit_prefix_is_never_changed(self):
        # Phường label against the only same-named Xã: no match, no silent type change.
        self.assertEqual(U.match_names("Phường Tiên Du", self.keys), ("NONE", []))
        self.assertEqual(U.match_names("Tiên Du", self.keys), ("PREFIX_ADDED", ["xã tiên du"]))

    def test_tone_placement_and_accent_stripping(self):
        self.assertEqual(U.match_names("Phường Hoà Bình", self.keys), ("TONE_PLACEMENT", ["phường hòa bình"]))
        self.assertEqual(U.match_names("Suoi Hoa", self.keys), ("ACCENT_STRIPPED", ["phường suối hoa"]))

    def test_bare_number_never_matches(self):
        self.assertEqual(U.match_names("10", ["phường 10", "xã 10"]), ("NONE", []))
        self.assertEqual(U.match_names("Phường 10", ["phường 10"]), ("EXACT", ["phường 10"]))

    def test_ambiguous_name_has_no_unique_key(self):
        keys = ["phường lim", "xã lim"]
        self.assertEqual(U.match_names("Lim", keys), ("PREFIX_ADDED", ["phường lim", "xã lim"]))
        self.assertEqual(U.unique_match("Lim", keys)[1:], ("", 2))

    def test_blank_label(self):
        self.assertEqual(U.match_names("", self.keys), ("NONE", []))


class ClassifyRowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref = tiny_reference()

    def test_class_i_alias_verified_by_source_edge(self):
        result = U.classify_row(record(new=("Hà Nội", "", "Định Công")), self.ref)
        self.assertEqual(result["Class"], U.CLASS_I)
        self.assertEqual(result["Candidate"], "Phường Định Công")
        self.assertEqual(result["Level"], "PREFIX_ADDED")
        self.assertEqual(result["Verification"], "SOURCE_EDGE_EXACT_OLD_KEY")

    def test_candidate_found_in_district_field(self):
        result = U.classify_row(record(new=("Hà Nội", "Tương Mai", "")), self.ref)
        self.assertEqual((result["Class"], result["Field"]), (U.CLASS_I, "QuanHuyen_Moi"))

    def test_candidate_contradicted_by_source_stays_unclassified(self):
        result = U.classify_row(record(new=("Hà Nội", "", "Hòa Bình")), self.ref)  # exists, but not a Giáp Bát target
        self.assertEqual((result["Class"], result["SubClass"]), (U.CLASS_IV, "CANDIDATE_NOT_A_TARGET_OF_OLD_UNIT"))

    def test_candidate_with_unresolved_old_key_is_not_verified(self):
        result = U.classify_row(record(old=("Hà Nội", "Quận Hoàng Mai", ""), new=("Hà Nội", "", "Định Công")), self.ref)
        self.assertEqual((result["Class"], result["SubClass"]), (U.CLASS_IV, "CANDIDATE_BUT_OLD_KEY_UNRESOLVED"))
        self.assertEqual(result["OldKeyStatus"], "UNRESOLVED")  # a blank old ward is never filled in

    def test_variant_old_key_is_marked(self):
        result = U.classify_row(record(old=("Hà Nội", "Hoàng Mai", "Giáp Bát"), new=("Hà Nội", "", "Định Công")), self.ref)
        self.assertEqual((result["Class"], result["OldKeyStatus"]), (U.CLASS_I, "VARIANT"))

    def test_district_label_repeating_own_old_district_is_not_a_ward(self):
        # "Tây Hồ" also names the target Phường Tây Hồ; the rule keeps it as the old district tag and flags the overlap.
        result = U.classify_row(record(old=("Hà Nội", "Quận Tây Hồ", "Phường Thụy Khuê"), new=("Hà Nội", "Tây Hồ", "")), self.ref)
        self.assertEqual((result["Class"], result["SubClass"]), (U.CLASS_II, "OLD_SYSTEM_DISTRICT_LABEL"))
        self.assertTrue(result["LabelRepeatsOwnOldDistrict"])
        self.assertTrue(result["LabelAlsoNamesATargetUnit"])
        self.assertEqual(result["SensitivityWard"], "Phường Tây Hồ")

    def test_old_ward_name_that_is_not_a_new_unit(self):
        result = U.classify_row(record(old=("Hà Nội", "Quận Hoàn Kiếm", "Phường Hàng Bạc"), new=("Hà Nội", "", "Hàng Bạc")), self.ref)
        self.assertEqual((result["Class"], result["SubClass"]), (U.CLASS_II, "OLD_SYSTEM_WARD_LABEL"))

    def test_unit_type_mismatch_is_reported_not_fixed(self):
        result = U.classify_row(record(old=("Hà Nội", "Huyện Tiên Du", "Xã Tiên Du"), new=("Hà Nội", "", "Phường Tiên Du")), self.ref)
        self.assertEqual((result["Class"], result["SubClass"]), (U.CLASS_IV, "UNIT_TYPE_MISMATCH"))
        self.assertEqual(result["Candidate"], "Xã Tiên Du")

    def test_class_iii_needs_the_third_party_list_only(self):
        result = U.classify_row(record(new=("Hà Nội", "", "Chỉ Có Ở Bảng Ngoài")), self.ref)
        self.assertEqual(result["Class"], U.CLASS_III)

    def test_nothing_matches(self):
        result = U.classify_row(record(new=("Hà Nội", "", "Tên Không Tồn Tại")), self.ref)
        self.assertEqual((result["Class"], result["SubClass"]), (U.CLASS_IV, "NO_MATCH"))

    def test_gold_and_extra_columns_are_not_needed(self):
        # Only raw OSM address tags are read; extra metadata columns change nothing.
        base = record(new=("Hà Nội", "", "Định Công"))
        extra = {**base, "LoaiAnhXa": "A", "DiaChi_Moi": "tuỳ ý", "Nguon": "x"}
        self.assertEqual(U.classify_row(base, self.ref)["Class"], U.classify_row(extra, self.ref)["Class"])


class OverlayTests(unittest.TestCase):
    def test_overlay_applies_only_class_i_and_never_mutates_input(self):
        pairs = pd.DataFrame([record(new=("Hà Nội", "", "Định Công")), record(new=("Hà Nội", "", "Hàng Bạc"))])
        before = pairs.copy(deep=True)
        decisions = {
            0: {"Class": U.CLASS_I, "Candidate": "Phường Định Công", "OldKeyStatus": "EXACT", "OldKeyTuple": None,
                "SensitivityWard": ""},
            1: {"Class": U.CLASS_II, "Candidate": "", "OldKeyStatus": "EXACT", "OldKeyTuple": None, "SensitivityWard": ""},
        }
        out = U.overlay_pairs(pairs, decisions, include_variant_old_key=False)
        self.assertEqual(out.at[0, "PhuongXa_Moi"], "Phường Định Công")
        self.assertEqual(out.at[1, "PhuongXa_Moi"], "Hàng Bạc")
        pd.testing.assert_frame_equal(pairs, before)

    def test_variant_rows_need_the_flag_and_unresolved_never_applied(self):
        pairs = pd.DataFrame([record(new=("Hà Nội", "", "Định Công"))] * 2)
        decisions = {
            0: {"Class": U.CLASS_I, "Candidate": "Phường Định Công", "OldKeyStatus": "VARIANT",
                "OldKeyTuple": ("hà nội", "quận hoàng mai", "phường giáp bát"), "SensitivityWard": ""},
            1: {"Class": U.CLASS_I, "Candidate": "Phường Định Công", "OldKeyStatus": "UNRESOLVED",
                "OldKeyTuple": None, "SensitivityWard": ""},
        }
        self.assertEqual(U.overlay_pairs(pairs, decisions, False).at[0, "PhuongXa_Moi"], "Định Công")
        upper = U.overlay_pairs(pairs, decisions, True)
        self.assertEqual(upper.at[0, "PhuongXa_Moi"], "Phường Định Công")
        self.assertEqual(upper.at[0, "PhuongXa_Cu"], "phường giáp bát")
        self.assertEqual(upper.at[1, "PhuongXa_Moi"], "Định Công")

    def test_sensitivity_switch_is_off_by_default(self):
        pairs = pd.DataFrame([record(new=("Hà Nội", "Tây Hồ", ""))])
        decisions = {0: {"Class": U.CLASS_II, "Candidate": "", "OldKeyStatus": "EXACT", "OldKeyTuple": None,
                         "SensitivityWard": "Phường Tây Hồ"}}
        self.assertEqual(U.overlay_pairs(pairs, decisions, True).at[0, "PhuongXa_Moi"], "")
        self.assertEqual(U.overlay_pairs(pairs, decisions, True, True).at[0, "PhuongXa_Moi"], "Phường Tây Hồ")


class OutputGuardTests(unittest.TestCase):
    def test_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(U.main(["--out-dir", tmp]), 3)

    def test_missing_input_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(U.main(["--root", tmp, "--out-dir", str(Path(tmp) / "out")]), 2)
            self.assertFalse((Path(tmp) / "out").exists())


@unittest.skipUnless(HAS_REAL_DATA, "real data not available")
class RealDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "run"
        code = U.main(["--out-dir", str(cls.out)])
        assert code == 0
        cls.metrics = json.loads((cls.out / "metrics.json").read_text(encoding="utf-8"))
        cls.rows = read_rows(cls.out / "row_classification.csv")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_g2_6_numbers_reproduced(self):
        checks = read_rows(self.out / "reproduction_check.csv")
        self.assertEqual({r["Item"]: r["Observed"] for r in checks},
                         {"pairs_rows": "1631", "unresolved_rows": "298", "excluded_rows": "667",
                          "new_target_unresolved": "414", "old_key_not_in_source": "253", "eligible": "773"})
        self.assertTrue(all(r["Status"] == "MATCH" for r in checks))

    def test_classes_partition_the_298_rows(self):
        counts = self.metrics["class_counts"]
        self.assertEqual(sum(counts.values()), 298)
        self.assertEqual(len(self.rows), 298)
        self.assertEqual(len({r["ID_Node"] for r in self.rows}), 298)
        self.assertTrue(set(counts) <= set(U.CLASSES))
        self.assertEqual(sum(row["Class"] == U.CLASS_I for row in self.rows), counts[U.CLASS_I])

    @unittest.skipUnless(G2_6_AUDIT.exists(), "G2-6 audit output not available")
    def test_same_rows_as_g2_6_audit(self):
        audit = read_rows(G2_6_AUDIT)
        expected = {r["ID_Node"] for r in audit if r["SubReason"] == "NEW_WARD_NOT_A_KNOWN_UNIT"}
        self.assertEqual({r["ID_Node"] for r in self.rows}, expected)

    def test_vo_thi_sau_rows_are_verified_aliases(self):
        verified = [r for r in self.rows if r["Class"] == U.CLASS_I and r["QuanHuyen_Moi"] == "Xuân Hòa"
                    and r["OldKeyStatus"] == "EXACT"]
        self.assertEqual(len(verified), 101)
        self.assertEqual({r["ProposedWard"] for r in verified}, {"Phường Xuân Hòa"})

    def test_e2_stays_negative_and_estimates_are_labelled(self):
        scenarios = self.metrics["scenarios"]
        self.assertEqual(scenarios["S0_BASELINE"]["units_with_ge2_valid_targets"], 0)
        self.assertEqual(scenarios["S0_BASELINE"]["eligible_rows"], 773)
        self.assertEqual(self.metrics["e2_verdict"], "NEEDS_NEW_SOURCE")
        self.assertIn("ESTIMATES", self.metrics["estimate_note"])
        for name in ("S1_ALIAS_EXACT_OLD_KEY", "S2_ALIAS_PLUS_VARIANT_OLD_KEY", "S3_SENSITIVITY_DISTRICT_LABEL_AS_WARD"):
            self.assertLess(scenarios[name]["units_with_ge2_valid_targets"], self.metrics["thresholds"]["min_units"])

    def test_aliases_are_proposed_not_applied(self):
        proposals = read_rows(self.out / "proposed_aliases.csv")
        self.assertTrue(proposals)
        self.assertTrue(all(p["Applied"] == "False" for p in proposals))
        # The district-field proposals are not in the district alias table today, so nothing was applied behind our back.
        for proposal in proposals:
            if proposal["Field"] == "QuanHuyen_Moi":
                self.assertNotIn(proposal["NormalizedLabel"], DISTRICT_ALIASES)

    def test_no_pair_or_address_columns_are_written(self):
        for path in self.out.glob("*.csv"):
            rows = read_rows(path)
            header = list(rows[0].keys()) if rows else []
            self.assertFalse([name for name in header if name.startswith(("DiaChi_", "GT_", "LoaiAnhXa"))], path.name)

    def test_manifest_hashes_inputs_and_sources(self):
        manifest = json.loads((self.out / "run_manifest.json").read_text(encoding="utf-8"))
        for key in ("pairs", "mapping", "third_party_new_wards", "gazetteer_edges.csv"):
            self.assertEqual(len(manifest["inputs"][key]["sha256"]), 64)
        self.assertEqual(manifest["rows_in"]["classified"], 298)
        self.assertEqual(manifest["seed"], "NOT_USED_NO_SAMPLING")
        self.assertIn("src/data/administrative_alias.py", manifest["source_sha256"])

    def test_csv_encoding_and_no_duplicate_rows(self):
        for path in self.out.glob("*.csv"):
            self.assertEqual(path.read_bytes()[:3], b"\xef\xbb\xbf", path.name)
        keys = [r["ID_Node"] for r in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    @unittest.skipUnless(OFFICIAL.exists(), "official output not available")
    def test_reproduces_official_run_byte_for_byte(self):
        official = json.loads((OFFICIAL / "run_manifest.json").read_text(encoding="utf-8"))["outputs_sha256"]
        mine = json.loads((self.out / "run_manifest.json").read_text(encoding="utf-8"))["outputs_sha256"]
        self.assertEqual(mine, official)


if __name__ == "__main__":
    unittest.main()
