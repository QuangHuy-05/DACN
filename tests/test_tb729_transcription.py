"""Tests for the G2-2b checker of the TB729 visual transcription (synthetic data; one read-only real-data check)."""

from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/80_check_tb729_transcription.py"

spec = importlib.util.spec_from_file_location("check80", SCRIPT)
X = importlib.util.module_from_spec(spec)
sys.modules["check80"] = X  # dataclasses resolve annotations through sys.modules
spec.loader.exec_module(X)

REAL_DIR = Path("data/interim/annotation/sprint04/tb729_candidates_20261019_v2")
HAS_REAL_DATA = (ROOT / REAL_DIR / "transcription_manifest.json").exists() and (ROOT / X.DEFAULT_LAYOUT.pdf).exists()

# Synthetic layout: 3 pages (page 1 = notice), 3 reference units of a made-up province.
LAYOUT = X.Layout(province="Tỉnh Mẫu", expected_units=3, page_count=3)
REFERENCE = [("90001", "Phường Mẫu Một"), ("90002", "Xã Mẫu Hòa"), ("90003", "Phường Mẫu Ba")]

BLOCK_1 = "Số 1 đường Mẫu, phường Mẫu Một (địa chỉ cũ: số 1 đường Mẫu, phường Cũ A, quận Cũ B)"
TRANSCRIPT = [
    {"page": "2", "row_position": "1", "stt": "1", "unit_col": "Mẫu Một", "office_label": "Trụ sở Đảng ủy – UBND phường Mẫu Một",
     "address_block": BLOCK_1, "legibility": "CLEAR", "y0": "100", "y1": "150", "x0": "600", "x1": "1200", "note": ""},
    {"page": "2", "row_position": "2", "stt": "2", "unit_col": "Mẫu Hoà", "office_label": "Trụ sở Đảng ủy xã Mẫu Hoà",
     "address_block": "Thôn Mẫu, xã Mẫu Hoà (địa chỉ cũ: thôn Mẫu, xã Cũ C, huyện Cũ D", "legibility": "CLEAR",
     "y0": "150", "y1": "200", "x0": "600", "x1": "1200", "note": "thiếu ngoặc đóng"},
    {"page": "3", "row_position": "1", "stt": "", "unit_col": "", "office_label": "Trụ sở UBND xã Mẫu Hoà",
     "address_block": "Thôn [?]ẫu, xã Mẫu Hòa (thôn 2, xã Cũ C)", "legibility": "PARTIAL",
     "y0": "100", "y1": "150", "x0": "600", "x1": "1200", "note": ""},
    {"page": "3", "row_position": "2", "stt": "3", "unit_col": "Mẫu Ba", "office_label": "Trụ sở Đảng ủy – UBND phường Mẫu Ba",
     "address_block": "Số 9 phố Mẫu (địa chỉ cũ: số 9 phố Mẫu, phường Cũ E, quận Cũ B)", "legibility": "CLEAR",
     "y0": "150", "y1": "200", "x0": "600", "x1": "1200", "note": ""},
]


def fake_png(width: int, height: int, salt: bytes) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + width.to_bytes(4, "big") + height.to_bytes(4, "big") + salt


def write_csv(path: Path, rows: list[dict], columns: tuple[str, ...] | list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def make_root(tmp: Path, pilot_old_text: str = "số 1 đường Mẫu, phường Cũ A, quận Cũ B") -> None:
    """Rebuild the input layout of the real repository with synthetic content."""
    for page in range(1, LAYOUT.page_count + 1):
        path = tmp / LAYOUT.image(page)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(fake_png(1300, 900, f"page{page}".encode()))
    pdf = tmp / LAYOUT.pdf
    pdf.parent.mkdir(parents=True, exist_ok=True)
    pdf.write_bytes(b"%PDF-synthetic")
    pdf_hash = hashlib.sha256(pdf.read_bytes()).hexdigest()
    (tmp / LAYOUT.fetch_manifest).write_text(json.dumps([{"source_key": "hanoi_tb729", "sha256": pdf_hash}]), encoding="utf-8")
    write_csv(tmp / LAYOUT.decision_log,
              [{"source_key": "hanoi_tb729", "local_research": "APPROVED", "annotation": "APPROVED", "evidence_sha256": pdf_hash}],
              ("source_key", "local_research", "annotation", "evidence_sha256"))
    # Old side: (Quận Cũ B, Phường Cũ A) exists; Xã Cũ C exists only under Huyện Cũ X; Phường Cũ E is unknown.
    olds = {"90001": ("Quận Cũ B", "Phường Cũ A"), "90002": ("Huyện Cũ X", "Xã Cũ C"), "90003": ("Quận Cũ B", "Phường Cũ F")}
    edges = [{"new_province": LAYOUT.province, "new_ward": name, "new_ward_code": code, "old_province": LAYOUT.province,
              "old_district": olds[code][0], "old_ward": olds[code][1]} for code, name in REFERENCE]
    edges.append({"new_province": "Tỉnh Khác", "new_ward": "Xã Khác", "new_ward_code": "99999", "old_province": "Tỉnh Khác",
                  "old_district": "Huyện Cũ D", "old_ward": "Xã Cũ C"})
    write_csv(tmp / LAYOUT.edges, edges, ("new_province", "new_ward", "new_ward_code", "old_province", "old_district", "old_ward"))
    page2_hash = hashlib.sha256((tmp / LAYOUT.image(2)).read_bytes()).hexdigest()
    locator = {"page": 2, "row_position": 1, "image_sha256": page2_hash}
    marker = " (địa chỉ cũ: "
    new_part = BLOCK_1.split(marker)[0]
    pilot_block = new_part + marker + pilot_old_text + ")"
    queue = [
        {"sample_id": "s4_pilot_x01a", "source_key": "hanoi_tb729", "text": new_part, "source_block": pilot_block,
         "start": 0, "end": len(new_part), "locator": locator},
        {"sample_id": "s4_pilot_x01b", "source_key": "hanoi_tb729", "text": pilot_old_text, "source_block": pilot_block,
         "start": len(new_part + marker), "end": len(new_part + marker + pilot_old_text), "locator": locator},
        {"sample_id": "s4_pilot_other", "source_key": "other_source", "text": "x", "source_block": "x", "start": 0, "end": 1,
         "locator": {}},
    ]
    path = tmp / LAYOUT.pilot_queue
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(queue, ensure_ascii=False), encoding="utf-8")


def run_build(tmp: Path, transcript_rows: list[dict], out_name: str) -> tuple[int, str]:
    transcript = tmp / f"transcript_{out_name}.csv"
    write_csv(transcript, transcript_rows, X.TRANSCRIPT_COLUMNS)
    args = argparse.Namespace(root=tmp, transcript=transcript, out_dir=Path(out_name), transcribed_on="2026-10-18")
    err = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
        code = X.build(args, LAYOUT)
    return code, err.getvalue()


def run_check(tmp: Path, folder: str) -> tuple[int, str]:
    err = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
        code = X.check(argparse.Namespace(root=tmp, dir=Path(folder)), LAYOUT)
    return code, err.getvalue()


class HelperTests(unittest.TestCase):
    def test_split_at_explicit_marker_only(self):
        closed = X.split_old_address("Số 1 đường Mẫu, phường A (địa chỉ cũ: số 1 đường Mẫu, phường B, quận C)")
        self.assertEqual((closed["status"], closed["new"], closed["old"]),
                         ("SPLIT", "Số 1 đường Mẫu, phường A", "số 1 đường Mẫu, phường B, quận C"))
        unclosed = X.split_old_address("Thôn Mẫu, xã A (địa chỉ cũ: thôn Mẫu, xã B, huyện C.")
        self.assertEqual((unclosed["status"], unclosed["old"]), ("SPLIT_UNCLOSED", "thôn Mẫu, xã B, huyện C."))
        upper = X.split_old_address("Thôn Mẫu, xã A (Địa chỉ cũ: thôn Mẫu, xã B)")
        self.assertEqual(upper["status"], "SPLIT")
        paren = X.split_old_address("Thôn 4 – Mẫu, xã A (thôn 4, xã A, huyện C)")
        self.assertEqual((paren["status"], paren["has_old"], paren["old"]), ("NO_MARKER_PAREN", False, ""))
        self.assertEqual(paren["new"], "Thôn 4 – Mẫu, xã A (thôn 4, xã A, huyện C)")
        self.assertEqual(X.split_old_address("Thôn Mẫu, xã A")["status"], "NONE")

    def test_split_keeps_positions(self):
        block = "Số 9/9 đường Mẫu, phường A (địa chỉ cũ: Số 9/9 đường Mẫu, phường B, quận C)"
        split = X.split_old_address(block)
        self.assertTrue(block.startswith(split["new"]))
        self.assertIn(split["old"], block)

    def test_tone_key_folds_old_tone_placement_only_for_matching(self):
        self.assertEqual(X.tone_key("Xã Mẫu Hoà"), X.tone_key("xã  Mẫu Hòa"))
        self.assertEqual(X.tone_key("Thôn Mẫu Thuỵ"), X.tone_key("Thôn Mẫu Thụy"))
        self.assertNotEqual(X.tone_key("Mẫu Hòa"), X.tone_key("Mẫu Hà"))

    def test_phone_like_numbers_detected_and_house_numbers_kept(self):
        self.assertTrue(X.find_phone_like("ĐT: 028.0000.0001"))
        self.assertTrue(X.find_phone_like("gọi 0240000001"))
        for text in ("Số 1-3 phố Mẫu", "Số 9/999 đường Mẫu", "đường 1/1", "Số 9a ngõ 9", "Lô MX01- khu A", "999 tỉnh lộ 999"):
            self.assertEqual(X.find_phone_like(text), [], text)

    def test_check_old_statuses(self):
        reference = X.Reference({"1": "Phường Mới"}, {(X.tone_key("Quận Cũ"), X.tone_key("Phường Cũ Hoà"))})
        self.assertEqual(reference.check_old("số 1 phố Mẫu, phường Cũ Hòa, quận Cũ"), "MATCH")
        self.assertEqual(reference.check_old("số 1 phố Mẫu, phường Cũ Hòa, quận Khác)"), "DISTRICT_MISMATCH")
        self.assertEqual(reference.check_old("số 1 phố Mẫu, phường Cũ - Hòa, quận Cũ"), "WARD_NOT_FOUND")
        self.assertEqual(reference.check_old("thôn Mẫu, TT Cũ, huyện Cũ"), "NOT_PARSED")
        self.assertEqual(reference.check_old("thôn Mẫu, xã Cũ, Cũ"), "NOT_PARSED")
        self.assertEqual(reference.check_old(""), "NO_OLD_ADDRESS")
        # "thị xã" is a district, never read as the commune "xã".
        town = X.Reference({}, {(X.tone_key("Thị xã Cũ"), X.tone_key("Phường Cũ"))})
        self.assertEqual(town.check_old("số 1 phố Mẫu, phường Cũ, thị xã Cũ"), "MATCH")

    def test_office_pairs(self):
        def rows(*labels_by_stt):
            return [{"stt": stt, "office_label": label} for stt, labels in labels_by_stt for label in labels]
        self.assertEqual(X.office_pair_errors(rows(("1", ["Trụ sở Đảng ủy – UBND xã A"]),
                                                    ("2", ["Trụ sở Đảng ủy xã B", "Trụ sở UBND xã B"]))), [])
        errors = X.office_pair_errors(rows(("1", ["Trụ sở Đảng ủy xã A"]), ("2", ["Trụ sở UBND xã B", "Trụ sở UBND xã B"]),
                                           ("3", ["Trụ sở Đảng ủy – UBND xã C", "Trụ sở UBND xã C"])))
        self.assertEqual([e.split(":")[0] for e in errors], ["unit STT 1", "unit STT 2", "unit STT 3"])

    def test_unit_type_from_office_label(self):
        self.assertEqual(X.unit_type_from_office("Trụ sở Đảng ủy – UBND phường Mẫu"), "Phường")
        self.assertEqual(X.unit_type_from_office("Trụ sở UBND xã Mẫu"), "Xã")
        self.assertEqual(X.unit_type_from_office("Trụ sở Mẫu"), "")

    def test_char_diff(self):
        self.assertEqual(X.char_diff("abc", "abc"), "")
        self.assertIn("replace@1", X.char_diff("abc", "axc"))


class SyntheticBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp_dir = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls.tmp_dir.name)
        make_root(cls.tmp)
        cls.code, cls.err = run_build(cls.tmp, TRANSCRIPT, "out_v1")
        cls.out = cls.tmp / "out_v1"
        cls.rows = read_rows(cls.out / "candidates.csv") if cls.code == 0 else []
        cls.by_id = {row["row_id"]: row for row in cls.rows}

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def test_build_succeeds_and_writes_expected_files(self):
        self.assertEqual(self.code, 0, self.err)
        for name in ("candidates.csv", "unit_reconciliation.csv", "pilot_crosscheck.csv", "transcription_raw.csv",
                     "transcription_manifest.json"):
            self.assertTrue((self.out / name).exists(), name)
        self.assertEqual((self.out / "candidates.csv").read_bytes()[:3], b"\xef\xbb\xbf")
        self.assertEqual(list(self.rows[0].keys()), list(X.CANDIDATE_COLUMNS))

    def test_counts_and_manifest(self):
        manifest = json.loads((self.out / "transcription_manifest.json").read_text(encoding="utf-8"))
        counts = manifest["counts"]
        self.assertEqual((counts["rows"], counts["units_with_rows"]), (4, 3))
        self.assertEqual(counts["legibility"], {"CLEAR": 3, "PARTIAL": 1, "ILLEGIBLE": 0})
        self.assertEqual(counts["old_address_split"], {"NO_MARKER_PAREN": 1, "SPLIT": 2, "SPLIT_UNCLOSED": 1})
        self.assertEqual(counts["has_old_address"], 3)
        self.assertEqual(counts["reconciliation"]["units_found"], 3)
        self.assertTrue(counts["reconciliation"]["stt_contiguous_from_1"])
        self.assertEqual(set(manifest["page_images"]), {"1", "2", "3"})
        self.assertEqual(manifest["page_images"]["2"]["width"], 1300)
        self.assertIn("transcript", manifest["inputs_sha256"])
        self.assertEqual(set(manifest["outputs_sha256"]),
                         {"candidates.csv", "unit_reconciliation.csv", "pilot_crosscheck.csv", "transcription_raw.csv"})

    def test_continuation_row_carries_unit_forward(self):
        row = self.by_id["tb729_p03_r01"]
        self.assertEqual((row["stt"], row["stt_cell_empty"], row["unit_col"], row["unit_resolved"]), ("2", "True", "", "Mẫu Hoà"))
        self.assertEqual((row["multi_location"], row["location_index"]), ("True", "2"))
        self.assertEqual(self.by_id["tb729_p02_r01"]["multi_location"], "False")

    def test_reference_match_and_tone_variant(self):
        self.assertEqual(self.by_id["tb729_p02_r01"]["reference_match"], "EXACT")
        row = self.by_id["tb729_p02_r02"]
        self.assertEqual((row["reference_match"], row["reference_ward_name"], row["reference_ward_code"]),
                         ("TONE_VARIANT", "Xã Mẫu Hòa", "90002"))
        self.assertEqual(row["unit_col"], "Mẫu Hoà")  # the source spelling is kept

    def test_flags(self):
        partial = self.by_id["tb729_p03_r01"]
        self.assertEqual((partial["legibility"], partial["has_unknown_mark"], partial["old_address_split"]),
                         ("PARTIAL", "True", "NO_MARKER_PAREN"))
        self.assertEqual(self.by_id["tb729_p02_r02"]["old_address_split"], "SPLIT_UNCLOSED")
        self.assertEqual(self.by_id["tb729_p03_r02"]["new_part_names_unit"], "False")
        self.assertEqual(self.by_id["tb729_p02_r01"]["new_part_names_unit"], "True")
        for row in self.rows:
            self.assertEqual((row["extraction_method"], row["source_text_review"]),
                             ("AI_VISUAL_TRANSCRIPTION", "HUMAN_REVIEW_REQUIRED"))
            self.assertEqual(row["document_group"], "doc_hanoi_tb729")

    def test_old_part_checked_against_gazetteer_without_rewriting(self):
        checks = {row_id: row["old_gazetteer_check"] for row_id, row in self.by_id.items()}
        self.assertEqual(checks, {"tb729_p02_r01": "MATCH", "tb729_p02_r02": "DISTRICT_MISMATCH",
                                  "tb729_p03_r01": "NO_OLD_ADDRESS", "tb729_p03_r02": "WARD_NOT_FOUND"})
        self.assertEqual(self.by_id["tb729_p02_r02"]["old_address_part"], "thôn Mẫu, xã Cũ C, huyện Cũ D")

    def test_bbox_and_image_hash(self):
        row = self.by_id["tb729_p02_r01"]
        self.assertEqual(json.loads(row["bbox_normalized"]), [round(600 / 1300, 3), round(100 / 900, 3),
                                                              round(1200 / 1300, 3), round(150 / 900, 3)])
        self.assertEqual(row["image_sha256"], hashlib.sha256((self.tmp / LAYOUT.image(2)).read_bytes()).hexdigest())

    def test_pilot_crosscheck(self):
        pilot = {row["sample_id"]: row for row in read_rows(self.out / "pilot_crosscheck.csv")}
        self.assertEqual(set(pilot), {"s4_pilot_x01a", "s4_pilot_x01b"})
        self.assertEqual((pilot["s4_pilot_x01a"]["part_identical"], pilot["s4_pilot_x01b"]["part_identical"]), ("True", "True"))
        self.assertEqual(pilot["s4_pilot_x01b"]["pilot_part"], "old")
        self.assertEqual(self.by_id["tb729_p02_r01"]["matches_pilot_sample_id"], "s4_pilot_x01a;s4_pilot_x01b")

    def test_pilot_difference_is_reported_not_fixed(self):
        with tempfile.TemporaryDirectory() as name:
            tmp = Path(name)
            make_root(tmp, pilot_old_text="số 1 đường Mẫu, phường Cũ X, quận Cũ B")
            code, err = run_build(tmp, TRANSCRIPT, "out")
            self.assertEqual(code, 0, err)
            pilot = {row["sample_id"]: row for row in read_rows(tmp / "out" / "pilot_crosscheck.csv")}
            self.assertEqual((pilot["s4_pilot_x01b"]["part_identical"], pilot["s4_pilot_x01b"]["block_identical"]),
                             ("False", "False"))
            self.assertIn("replace", pilot["s4_pilot_x01b"]["part_diff"])
            self.assertEqual(pilot["s4_pilot_x01a"]["part_identical"], "True")
            rows = {r["row_id"]: r for r in read_rows(tmp / "out" / "candidates.csv")}
            self.assertEqual(rows["tb729_p02_r01"]["address_block"], BLOCK_1)

    def test_refuse_to_overwrite(self):
        code, err = run_build(self.tmp, TRANSCRIPT, "out_v1")
        self.assertEqual(code, 3)
        self.assertIn("refuse", err)

    def test_build_is_deterministic(self):
        code, err = run_build(self.tmp, TRANSCRIPT, "out_v2")
        self.assertEqual(code, 0, err)
        for name in ("candidates.csv", "unit_reconciliation.csv", "pilot_crosscheck.csv"):
            self.assertEqual((self.out / name).read_bytes(), (self.tmp / "out_v2" / name).read_bytes(), name)

    def test_check_mode_passes_then_detects_tampering(self):
        code, err = run_check(self.tmp, "out_v1")
        self.assertEqual(code, 0, err)
        code, err = run_build(self.tmp, TRANSCRIPT, "out_tamper")
        self.assertEqual(code, 0, err)
        path = self.tmp / "out_tamper" / "candidates.csv"
        path.write_text(path.read_text(encoding="utf-8-sig").replace("Mẫu Ba", "Mẫu Bốn"), encoding="utf-8-sig")
        code, err = run_check(self.tmp, "out_tamper")
        self.assertEqual(code, 1)
        self.assertIn("candidates.csv", err)

    def test_check_detects_changed_page_image(self):
        with tempfile.TemporaryDirectory() as name:
            tmp = Path(name)
            make_root(tmp)
            self.assertEqual(run_build(tmp, TRANSCRIPT, "out")[0], 0)
            (tmp / LAYOUT.image(3)).write_bytes(fake_png(1300, 900, b"changed"))
            code, err = run_check(tmp, "out")
            self.assertEqual(code, 1)
            self.assertIn("page 3", err)


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmp_dir.name)
        make_root(self.tmp)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def assert_rejected(self, rows: list[dict], fragment: str) -> None:
        code, err = run_build(self.tmp, rows, "out")
        self.assertEqual(code, 1, err)
        self.assertIn(fragment, err)
        self.assertFalse((self.tmp / "out").exists())

    def edited(self, index: int, **changes) -> list[dict]:
        rows = [dict(row) for row in TRANSCRIPT]
        rows[index].update(changes)
        return rows

    def test_partial_requires_unknown_mark_and_clear_forbids_it(self):
        self.assert_rejected(self.edited(0, legibility="PARTIAL"), "PARTIAL row without")
        self.assert_rejected(self.edited(0, address_block="Số [?] đường Mẫu, phường Mẫu Một"), "CLEAR row contains")

    def test_page_and_row_positions(self):
        self.assert_rejected(self.edited(0, page="1"), "outside")
        self.assert_rejected(self.edited(1, row_position="1"), "duplicate page/row")
        self.assert_rejected(self.edited(1, row_position="3"), "row positions are not")

    def test_dropped_office_row_is_rejected_even_if_renumbered(self):
        rows = [dict(TRANSCRIPT[0]), dict(TRANSCRIPT[1]), dict(TRANSCRIPT[3], row_position="1")]  # UBND row of unit 2 dropped
        self.assert_rejected(rows, "unit STT 2")

    def test_phone_numbers_rejected(self):
        self.assert_rejected(self.edited(0, address_block="Số 1 đường Mẫu, ĐT 028.0000.0001"), "phone-like")

    def test_text_hygiene(self):
        self.assert_rejected(self.edited(0, address_block="Số 1  đường Mẫu"), "single space")
        self.assert_rejected(self.edited(0, legibility="BLURRY"), "legibility")
        self.assert_rejected(self.edited(0, x1="10"), "empty bbox")

    def test_missing_and_unknown_units_are_reported(self):
        rows = [dict(row) for row in TRANSCRIPT[:3]]  # unit 3 absent
        rows.append(dict(TRANSCRIPT[3], unit_col="Mẫu Lạ", office_label="Trụ sở Đảng ủy – UBND phường Mẫu Lạ"))
        code, err = run_build(self.tmp, rows, "out")
        self.assertEqual(code, 0, err)
        units = {(r["reference_ward_name"], r["status"]) for r in read_rows(self.tmp / "out" / "unit_reconciliation.csv")}
        self.assertIn(("Phường Mẫu Ba", "MISSING"), units)
        self.assertIn(("", "NOT_IN_REFERENCE"), units)

    def test_pdf_hash_mismatch_is_input_error(self):
        (self.tmp / LAYOUT.pdf).write_bytes(b"%PDF-other")
        code, err = run_build(self.tmp, TRANSCRIPT, "out")
        self.assertEqual(code, 2)
        self.assertIn("PDF hash", err)

    def test_missing_column_is_input_error(self):
        transcript = self.tmp / "bad.csv"
        write_csv(transcript, [{k: v for k, v in TRANSCRIPT[0].items() if k != "legibility"}],
                  [c for c in X.TRANSCRIPT_COLUMNS if c != "legibility"])
        args = argparse.Namespace(root=self.tmp, transcript=transcript, out_dir=Path("out"), transcribed_on="2026-10-18")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(X.build(args, LAYOUT), 2)
        self.assertIn("missing columns", err.getvalue())


@unittest.skipUnless(HAS_REAL_DATA, "TB729 transcription directory is local only (data/interim is not committed)")
class RealTranscriptionTests(unittest.TestCase):
    """Facts of the committed-locally transcription; no address text is written in this file."""

    def test_check_mode_passes_on_the_real_directory(self):
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = X.check(argparse.Namespace(root=ROOT, dir=REAL_DIR))
        self.assertEqual(code, 0, err.getvalue())

    def test_real_counts(self):
        manifest = json.loads((ROOT / REAL_DIR / "transcription_manifest.json").read_text(encoding="utf-8"))
        counts = manifest["counts"]
        self.assertEqual(counts["reconciliation"]["reference_units"], 126)
        self.assertEqual(counts["reconciliation"]["units_found"] + counts["reconciliation"]["units_missing"], 126)
        self.assertEqual(counts["rows"], sum(counts["legibility"].values()))
        self.assertEqual(counts["pilot_samples"], 14)
        rows = read_rows(ROOT / REAL_DIR / "candidates.csv")
        self.assertEqual(len(rows), counts["rows"])
        self.assertEqual(len({r["row_id"] for r in rows}), len(rows))
        self.assertTrue(all(r["source_text_review"] == "HUMAN_REVIEW_REQUIRED" for r in rows))


if __name__ == "__main__":
    unittest.main()
