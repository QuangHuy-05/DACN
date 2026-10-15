"""Tests for the G2-2 extraction of Appendix II of Notice 243/TB-UBND (pure logic plus real-data facts)."""

from __future__ import annotations

import contextlib
import csv
import importlib.util
import io
import json
from pathlib import Path
import re
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/76_extract_tb243_candidates.py"

spec = importlib.util.spec_from_file_location("extract76", SCRIPT)
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)

HAS_REAL_DATA = all((ROOT / p).exists() for p in (
    X.TEXT_FILE, X.SOURCE_MANIFEST, X.GAZETTEER_DIR / "edges.csv", X.GAZETTEER_DIR / "non_atomic_transitions.csv", X.DECISION_LOG))

# Digits glued by single separators: any run of 9+ digits is a phone-like number (house numbers are shorter).
LOOSE_PHONE_RE = re.compile(r"(?:\d[ .,]?){9,}")

SMALL_UNITS = [
    "Phường Tân Định", "Phường Chánh Hưng", "Phường Chánh Hiệp", "Phường Cầu Ông Lãnh", "Phường Bình Đông",
    "Phường Thới Hòa", "Xã Châu Pha", "Phường Xuân Hòa", "Đặc khu Côn Đảo",
]


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class TextHelperTests(unittest.TestCase):
    def test_phone_formats_of_the_document_are_masked_and_house_numbers_survive(self):
        phones = ["028.00000001", "0900.000.002", "090 0000003", "0254.0000004", "02743.000.005", "028,00000006",
                  "028 00000007", "1900.000.008", "0900 000009", "02543.000010", "0900.000011"]
        for phone in phones:
            masked, found = X.mask_phones(f"Số 9 Đường Mẫu, phường Tân Định   {phone}")
            self.assertTrue(found, phone)
            self.assertNotRegex(masked, r"\d{6}")
            self.assertIn(X.MASK, masked)
        masked, found = X.mask_phones("Phường Tân Định Số 036, phường Tân Định")
        self.assertFalse(found)
        for text in ("Số 01, Đường Mẫu", "611/20 Đường Mẫu", "45 - 47 Đường Mẫu", "233 - 235 Đường Mẫu", "25/4-6 Đường Mẫu"):
            self.assertEqual(X.mask_phones(text), (text, False))

    def test_phone_with_glued_semicolon_is_masked_together(self):
        masked, found = X.mask_phones("Xã Mẫu   Tổ 19, xã Mẫu   0254.0000012;")
        self.assertTrue(found)
        self.assertNotIn(";", masked)

    def test_tone_placement_only_changes_open_syllables(self):
        self.assertEqual(X.key("Hoà"), X.key("Hòa"))
        self.assertEqual(X.key("Thuỷ"), X.key("Thủy"))
        self.assertEqual(X.canon("Đoàn Mẫu"), "Đoàn Mẫu")   # closed syllable keeps its tone
        self.assertEqual(X.canon("Huỳnh Mẫu"), "Huỳnh Mẫu")
        self.assertNotEqual(X.key("Thới Hòa"), X.key("Thời Hòa"))   # a real typo must stay visible

    def test_garbled_letters_detected_but_vietnamese_letters_are_not(self):
        self.assertEqual(X.garbled_characters(X.nfc("phươǹ g Xuân Hòa")), ["ǹ"])
        self.assertEqual(X.garbled_characters("Ưu Đãi Ơn Trường Phường Đặc khu"), [])

    def test_page_number_is_removed_only_when_it_is_the_expected_page(self):
        line = "Phường Khánh Hội                                    2      " + X.MASK
        cleaned, removed = X.strip_page_number(line, 2)
        self.assertTrue(removed)
        self.assertNotRegex(cleaned.replace(X.MASK, ""), r"\d")
        self.assertEqual(X.strip_page_number(line, 3), (line, False))
        text = "Phường Chợ Quán   18 Đường Mẫu, phường Xóm Chiếu"
        self.assertEqual(X.strip_page_number(text, 18), (text, False))  # a house number is not a page number


class RestorationTests(unittest.TestCase):
    DAMAGED = "9 Đường Mẫu (số cũ 1), phươǹ g Xuân Hòa"

    def test_only_allow_listed_rows_are_repaired_and_only_the_damaged_word(self):
        text, done = X.restore_from_pdf("tb243_r006", self.DAMAGED)
        self.assertTrue(done)
        self.assertEqual(text, "9 Đường Mẫu (số cũ 1), phường Xuân Hòa")
        self.assertEqual(X.restore_from_pdf("tb243_r007", self.DAMAGED), (self.DAMAGED, False))
        self.assertEqual(X.restore_from_pdf("tb243_r006", "9 Đường Mẫu, phường Xuân Hòa"), ("9 Đường Mẫu, phường Xuân Hòa", False))

    def test_other_damage_is_not_repaired_even_on_an_allow_listed_row(self):
        other = "9 Đường Mẫǔ, phươǹ g Xuân Hòa"
        self.assertEqual(X.restore_from_pdf("tb243_r006", other)[1], False)
        self.assertEqual(X.restore_from_pdf("tb243_r099", self.DAMAGED, {"tb243_r099": {}})[1], True)


class ReferenceParsingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = X.Reference(SMALL_UNITS)

    def test_col1_uses_longest_name_when_columns_are_one_space_apart(self):
        unit, rest, resolved = X.split_col1("Phường Cầu Ông Lãnh 105 Đường Mẫu, phường Cầu Ông Lãnh", self.reference)
        self.assertEqual(unit, "Phường Cầu Ông Lãnh")
        self.assertTrue(resolved)
        self.assertEqual(rest.strip(), "105 Đường Mẫu, phường Cầu Ông Lãnh")

    def test_address_only_line_has_no_col1(self):
        unit, rest, _ = X.split_col1("                  45 Đường Mẫu, phường Tân Định", self.reference)
        self.assertIsNone(unit)

    def test_tail_ward_states(self):
        state, unit, detail = X.tail_ward("58B Đường Mẫu, phường Tân Định <SDT>", self.reference)
        self.assertEqual((state, unit, detail), ("resolved", "Phường Tân Định", None))
        self.assertEqual(X.tail_ward("- Điểm tiếp nhận: 210 Đường Mẫu, phường Chánh", self.reference)[0], "wait")
        self.assertEqual(X.tail_ward("210 Đường Mẫu, phường Chánh Hưng;", self.reference)[:2], ("resolved", "Phường Chánh Hưng"))
        self.assertEqual(X.tail_ward("Đường Mẫu, phường Thời Hòa", self.reference)[0], "unresolved")
        self.assertEqual(X.tail_ward("Khu phố 1, ấp Hòa", self.reference)[0], "open")
        self.assertEqual(X.tail_ward("Thôn Mẫu, xã Châu pha", self.reference)[:2], ("resolved", "Xã Châu Pha"))
        self.assertEqual(X.tail_ward("Số 3, Đường Mẫu, Đặc Khu Côn Đảo", self.reference)[:2], ("resolved", "Đặc khu Côn Đảo"))
        self.assertEqual(X.tail_ward("1 Đường A, xã Tân Định", self.reference)[2], "type_mismatch")

    def test_garbled_phuong_word_still_closes_the_record(self):
        self.assertEqual(X.tail_ward("9 Đường Mẫu (số cũ 1), phươǹ g Xuân Hòa <SDT>", self.reference)[:2],
                         ("resolved", "Phường Xuân Hòa"))


SYNTHETIC = "\n".join([
    "                              PHỤ LỤC II",
    "TT    Trung tâm     Địa chỉ                                  Số điện thoại",
    "",
    "    Phường Tân Định         58B Đường Mẫu, phường Tân Định              028.00000001",
    "",
    "Phường Chánh Hưng  - Trụ sở chính: 39 Đường Mẫu, phường Chánh Hưng;          028.00000002",
    "                   - Điểm tiếp nhận thứ nhất: 210-212 Đường Mẫu, phường Chánh  0900.000.003",
    " Phường Bình Đông  Hưng;                                                          028.00000004",
    "                   1094 Đường Mẫu, phường Bình Đông",
    "\x0cPhường Chánh Hiệp                                    2      028.00000005",
    "Phường Thới Hòa  Số 7 Đường Mẫu, phường Chánh Hiệp         0900.000.006",
    "Phường Xuân Hòa  Đường Mẫu, phường Thời Hòa      0900.000.007",
    "Xã Châu Pha   18 Đường Mẫu, phường Tân Định",
    "",
])


class SyntheticParseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = X.Reference(SMALL_UNITS)
        cls.parsed = X.parse_text(SYNTHETIC, cls.reference)
        cls.out = X.build_outputs(cls.parsed, cls.reference)

    def test_header_is_skipped_and_wrapped_ward_name_is_joined(self):
        addresses = [r["address_raw"] for r in self.parsed["records"]]
        self.assertTrue(all("PHỤ LỤC" not in a for a in addresses))
        self.assertTrue(any(a.endswith("phường Chánh <SDT> Hưng; <SDT>") for a in addresses), addresses)

    def test_unit_is_taken_from_the_address_not_from_column_one(self):
        by_line = {r["lines"][0]: r["unit"] for r in self.parsed["records"]}
        self.assertEqual(by_line[11], "Phường Chánh Hiệp")  # col 1 says Thới Hòa on that line
        shifted = next(r for r in self.out["candidates"] if r["unit_by_address"] == "Phường Chánh Hiệp")
        self.assertTrue(shifted["ward_mismatch"])
        self.assertFalse(shifted["text_layer_suspect"])

    def test_multi_point_and_page_number_handling(self):
        multi = [r for r in self.out["candidates"] if r["multi_point"]]
        self.assertEqual({r["unit_by_address"] for r in multi}, {"Phường Chánh Hưng"})
        self.assertEqual(len(multi), 2)
        self.assertEqual(self.parsed["page_numbers_removed"], [2])

    def test_misspelt_ward_is_rejected_not_repaired(self):
        codes = {(r["reason_code"]) for r in self.out["rejected"]}
        self.assertIn("WARD_NOT_IN_REFERENCE", codes)
        rejected = [r for r in self.out["rejected"] if r["reason_code"] == "WARD_NOT_IN_REFERENCE"][0]
        self.assertIn("Thời Hòa", rejected["address_raw"])
        self.assertEqual(rejected["unit_by_address"], "")

    def test_unit_without_address_is_reported_missing(self):
        missing = [r for r in self.out["rejected"] if r["reason_code"] == "MISSING_ADDRESS"]
        self.assertEqual({r["unit_by_address"] for r in missing}, {"Phường Thới Hòa", "Phường Xuân Hòa", "Xã Châu Pha"})
        self.assertTrue(all(r["address_raw"] == "" and r["missing_address"] is True for r in missing))

    def test_phone_digits_never_reach_the_rows(self):
        for row in self.out["candidates"] + self.out["rejected"]:
            for column in ("address_raw", "address_no_phone"):
                self.assertNotRegex(row[column], r"\d{6}")
                self.assertIsNone(LOOSE_PHONE_RE.search(row[column]), row[column])
            self.assertNotIn(X.MASK, row["address_no_phone"])

    def test_old_number_note_flag(self):
        reference = X.Reference(SMALL_UNITS)
        parsed = X.parse_text("Phường Tân Định   6/2 Đường Mẫu (số cũ 6C), phường Tân Định   028.00000001\n", reference)
        out = X.build_outputs(parsed, reference)
        self.assertTrue(out["candidates"][0]["has_old_number_note"])
        self.assertEqual(out["candidates"][0]["address_no_phone"], "6/2 Đường Mẫu (số cũ 6C), phường Tân Định")


@unittest.skipUnless(HAS_REAL_DATA, "real TB243 text layer and gazetteer are not available")
class RealRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out_a = Path(cls.tmp.name) / "run_a"
        cls.out_b = Path(cls.tmp.name) / "run_b"
        for target in (cls.out_a, cls.out_b):
            with contextlib.redirect_stdout(io.StringIO()):
                code = X.main(["--out-dir", str(target)])
            assert code == 0, code
        cls.candidates = read_rows(cls.out_a / "candidates.csv")
        cls.rejected = read_rows(cls.out_a / "rejected.csv")
        cls.units = read_rows(cls.out_a / "unit_reconciliation.csv")
        cls.manifest = json.loads((cls.out_a / "run_manifest.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_source_text_layer_is_the_measured_one(self):
        self.assertEqual((ROOT / X.TEXT_FILE).stat().st_size, X.EXPECTED_TEXT_BYTES)
        self.assertEqual(self.manifest["text_layer_bytes"], 23009)
        self.assertEqual(self.manifest["counts"]["reference_units"], 168)

    def test_counts_reconcile_with_the_reference_list(self):
        statuses = {}
        for row in self.units:
            statuses.setdefault(row["status"], []).append(row["unit"])
        self.assertEqual(len(self.units), 168)
        self.assertEqual(len(statuses["COVERED"]), 161)
        self.assertIn("Phường Xuân Hòa", statuses["COVERED"])  # restored from the PDF reading
        self.assertNotIn("ONLY_REJECTED", statuses)
        self.assertEqual(statuses["MISSING_ADDRESS"], ["Phường Thới Hòa"])
        self.assertEqual(sorted(statuses["ABSENT_FROM_TEXT"]),
                         sorted(["Xã Bàu Lâm", "Xã Bình Châu", "Xã Hòa Hiệp", "Xã Hòa Hội", "Xã Hồ Tràm", "Xã Xuyên Mộc"]))
        self.assertEqual(len(self.candidates), 165)
        self.assertEqual({r["unit_by_address"] for r in self.candidates}, set(statuses["COVERED"]))

    def test_multi_point_entries_are_two_units_with_three_points(self):
        multi = [r for r in self.candidates if r["multi_point"] == "True"]
        self.assertEqual(len(multi), 6)
        self.assertEqual({r["unit_by_address"] for r in multi}, {"Phường Chánh Hưng", "Phường Phú Định"})
        for unit in ("Phường Chánh Hưng", "Phường Phú Định"):
            self.assertEqual(sum(r["unit_by_address"] == unit for r in self.candidates), 3)

    def test_rejected_rows_carry_a_reason_and_known_cases_are_there(self):
        self.assertTrue(all(r["reason_code"] and r["reason_detail"] for r in self.rejected))
        reasons = {(r["unit_by_address"], r["reason_code"]) for r in self.rejected}
        self.assertFalse({unit for unit, code in reasons if code == "TEXT_LAYER_GARBLED"})  # superseded by the restoration
        self.assertIn(("Phường Thới Hòa", "MISSING_ADDRESS"), reasons)
        self.assertIn(("", "WARD_NOT_IN_REFERENCE"), reasons)
        thoi_hoa = [r for r in self.rejected if r["reason_code"] == "WARD_NOT_IN_REFERENCE"][0]
        self.assertIn("phường Thời Hòa", thoi_hoa["address_raw"])  # kept as written, not corrected

    def test_no_phone_number_in_any_output_file(self):
        source = (ROOT / X.TEXT_FILE).read_text(encoding="utf-8")
        phones = [m.group(0).strip().rstrip(";").strip() for m in X.PHONE_RE.finditer(source)]
        self.assertGreater(len(phones), 150)
        for path in sorted(self.out_a.iterdir()):
            text = path.read_text(encoding="utf-8-sig")
            if path.name != "run_manifest.json":  # hashes in the manifest are hex, not phone numbers
                self.assertIsNone(LOOSE_PHONE_RE.search(text), path.name)
            for phone in phones:
                self.assertNotIn(phone, text, f"{phone} found in {path.name}")

    def test_address_texts_are_unedited_and_free_of_masks_in_clean_column(self):
        by_id = {r["row_id"]: r for r in self.candidates}
        # Spelling and case are kept as written in the source: check short fragments, not whole addresses.
        self.assertTrue(by_id["tb243_r010"]["address_no_phone"].endswith("phường Xóm Chiếu"))
        self.assertIn("Hoà", by_id["tb243_r145"]["address_no_phone"])        # old tone placement is not modernised
        self.assertTrue(by_id["tb243_r156"]["address_no_phone"].endswith("xã Châu pha"))  # lower-case name is not fixed
        self.assertTrue(by_id["tb243_r154"]["address_no_phone"].endswith("."))            # trailing full stop is kept
        self.assertTrue(all(X.MASK not in r["address_no_phone"] for r in self.candidates))
        self.assertTrue(all(X.MASK in r["address_raw"] for r in self.candidates if r["phone_removed"] == "True" and
                            r["row_id"] in {"tb243_r002", "tb243_r003"}))
        self.assertEqual(sum(r["has_old_number_note"] == "True" for r in self.candidates), 7)

    def test_xuan_hoa_is_restored_from_the_pdf_reading_and_raw_text_is_kept(self):
        restored = [r for r in self.candidates if r["restored_from_pdf"] == "True"]
        self.assertEqual([r["row_id"] for r in restored], ["tb243_r006"])
        row = restored[0]
        self.assertEqual(row["unit_by_address"], "Phường Xuân Hòa")
        self.assertIn("ǹ", row["address_raw"])                     # damaged text layer kept verbatim
        self.assertNotIn("ǹ", row["address_no_phone"])
        self.assertTrue(row["address_no_phone"].endswith("phường Xuân Hòa"))
        self.assertEqual(row["text_layer_suspect"], "True")        # the raw text is still suspect
        self.assertEqual(self.manifest["pdf_verified_restorations"]["tb243_r006"]["applied"], True)
        self.assertEqual(self.manifest["counts"]["candidate_units"], 161)

    def test_spliced_phone_token_is_flagged_and_missing_row_explains_itself(self):
        flagged = [r["row_id"] for r in self.candidates if r["phone_token_inside_address"] == "True"]
        self.assertEqual(flagged, ["tb243_r023", "tb243_r024"])
        for row in self.candidates:
            if row["phone_token_inside_address"] == "True":
                self.assertIn(X.MASK, row["address_raw"])
                self.assertNotIn(X.MASK, row["address_no_phone"])
        missing = [r for r in self.rejected if r["reason_code"] == "MISSING_ADDRESS"]
        self.assertEqual(len(missing), 1)
        self.assertIn("synthetic row", missing[0]["reason_detail"])
        self.assertIn("tb243_r128", missing[0]["reason_detail"])

    def test_every_candidate_ends_with_its_ward(self):
        for row in self.candidates:
            unit_name = X.split_unit_type(row["unit_by_address"])[1]
            self.assertTrue(X.key(row["address_no_phone"]).rstrip(X.TAIL_PUNCT).endswith(X.key(unit_name)), row["row_id"])

    def test_csv_contract_encoding_and_no_duplicates(self):
        for name in ("candidates.csv", "rejected.csv", "unit_reconciliation.csv"):
            raw = (self.out_a / name).read_bytes()
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"), name)  # utf-8-sig
        self.assertEqual(list(self.candidates[0].keys()), list(X.CANDIDATE_COLUMNS))
        self.assertEqual(len({r["row_id"] for r in self.candidates}), len(self.candidates))
        forbidden = {"label", "labels", "spans", "gold", "split", "site", "group"}
        self.assertFalse(forbidden & set(X.CANDIDATE_COLUMNS) | forbidden & set(X.REJECTED_COLUMNS))
        self.assertTrue(all(r["missing_address"] == "False" for r in self.candidates))

    def test_second_run_is_byte_identical_and_overwrite_is_refused(self):
        for name in ("candidates.csv", "rejected.csv", "unit_reconciliation.csv"):
            self.assertEqual((self.out_a / name).read_bytes(), (self.out_b / name).read_bytes(), name)
        manifest_b = json.loads((self.out_b / "run_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(self.manifest["outputs_sha256"], manifest_b["outputs_sha256"])
        self.assertEqual(self.manifest["pdf_crosscheck_sample_seed42"], manifest_b["pdf_crosscheck_sample_seed42"])
        self.assertEqual(len(self.manifest["pdf_crosscheck_sample_seed42"]), 20)
        self.assertEqual(X.main(["--out-dir", str(self.out_a)]), 3)

    def test_manifest_records_inputs_hashes_and_rights(self):
        self.assertEqual(self.manifest["source_use_decisions_from_source_manifest"]["annotation"], "APPROVED")
        self.assertTrue(self.manifest["source_use_decisions_from_source_manifest"]["cloud_upload"].startswith("PENDING"))
        for path in ("pl2_utf8.txt", "TB-243-2025-phu-luc-II.pdf", "edges.csv", "non_atomic_transitions.csv"):
            self.assertTrue(any(key.endswith(path) and len(value["sha256"]) == 64 for key, value in self.manifest["inputs"].items()), path)
        self.assertEqual(len(self.manifest["source_sha256"]["scripts/76_extract_tb243_candidates.py"]), 64)
        self.assertEqual(self.manifest["counts"]["address_records"], 166)


if __name__ == "__main__":
    unittest.main()
