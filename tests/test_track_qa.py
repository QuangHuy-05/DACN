"""Tests for scripts/89_qa_track_export.py (A3) on synthetic data only ("Mẫu" names, fake numbers)."""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

qa = importlib.import_module("scripts.89_qa_track_export")

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sp(region: str, text: str, part: str, label: str, system: str = "khong_xac_dinh") -> list[dict]:
    start = text.index(part)
    end = start + len(part)
    return [
        {"id": region, "from_name": "span_label", "to_name": "address_text", "type": "labels",
         "value": {"start": start, "end": end, "text": part, "labels": [label]}},
        {"id": region, "from_name": "span_system", "to_name": "address_text", "type": "choices",
         "value": {"start": start, "end": end, "text": part, "choices": [system]}},
    ]


def kt(region: str, text: str, part: str, choices: list[str]) -> dict:
    start = text.index(part)
    return {"id": region, "from_name": "khac_type", "to_name": "address_text", "type": "choices",
            "value": {"start": start, "end": start + len(part), "text": part, "choices": choices}}


def whole(system: str) -> list[dict]:
    return [{"id": "w", "from_name": "address_system", "to_name": "address_text", "type": "choices",
             "value": {"choices": [system]}}]


def flag(*names: str) -> list[dict]:
    return [{"id": "f", "from_name": "review_flag", "to_name": "address_text", "type": "choices",
             "value": {"choices": list(names)}}]


def note(text: str) -> list[dict]:
    return [{"id": "n", "from_name": "review_note", "to_name": "address_text", "type": "textarea",
             "value": {"text": [text]}}]


TEXTS = {
    "t001": "Số 1 đường Mẫu A, ấp Mẫu E, phường Mẫu B",
    "t002": "Số 2 Mẫu C, phường Mẫu D, Thành phố Mẫu",
    "t003": "Số 3 Mẫu F, phường Mẫu G",
    "t004": "Số 4 Mẫu H, xã Mẫu I",
    "t005": "Số 5 Mẫu K, xã Mẫu L",
}
MAPPING = {"t001": "s4c_mau_001", "t002": "s4c_mau_002", "t003": "s4c_mau_003", "t004": "s4c_mau_004",
           "t005": "s4c_mau_005"}


def clean_results() -> dict[str, list[dict]]:
    t1, t2, t3 = TEXTS["t001"], TEXTS["t002"], TEXTS["t003"]
    return {
        "t001": sp("a1", t1, "Số 1", "SoNha") + sp("a2", t1, "đường Mẫu A", "TenDuong")
        + sp("a3", t1, "ấp Mẫu E", "Khac") + [kt("a3", t1, "ấp Mẫu E", ["duoi_cap_xa"])]
        + sp("a4", t1, "phường Mẫu B", "PhuongXa", "moi") + whole("moi"),
        "t002": sp("b1", t2, "Số 2", "SoNha") + sp("b2", t2, "phường Mẫu D", "PhuongXa", "moi")
        + sp("b3", t2, "Thành phố Mẫu", "TinhThanh") + whole("moi"),
        "t003": sp("c1", t3, "Số 3", "SoNha") + sp("c2", t3, "phường Mẫu G", "PhuongXa", "moi") + whole("moi"),
    }


def build_fixture(base: Path, results: dict | None = None, raw_annotations: dict | None = None,
                  data_override: dict | None = None, predictions: bool = False,
                  session_rows: list[dict] | None = None) -> dict[str, Path]:
    """Synthetic track package (5 tasks) + pool + export.  ``results`` maps display id -> result list (one live
    annotation); ``raw_annotations`` maps display id -> full annotations list (wins over results)."""
    results = clean_results() if results is None else results
    raw_annotations = raw_annotations or {}
    dirs = {name: base / name for name in ("package", "pool", "export")}
    for path in dirs.values():
        path.mkdir(parents=True)
    write_csv(dirs["package"] / "id_mapping.csv", ["display_id", "sample_id", "document_group", "site_group",
                                                   "priority_rank"],
              [{"display_id": d, "sample_id": s, "document_group": "doc_mau", "site_group": f"site_{i}",
                "priority_rank": str(i)} for i, (d, s) in enumerate(MAPPING.items(), start=1)])
    (dirs["package"] / "track_import.json").write_text(json.dumps(
        [{"data": {"sample_id": d, "text": TEXTS[d]}} for d in MAPPING], ensure_ascii=False), encoding="utf-8")
    (dirs["package"] / "label_config.xml").write_text("<View/>", encoding="utf-8")
    write_csv(dirs["package"] / "tb729_image_check.csv", ["display_id"], [{"display_id": "t001"}])
    (dirs["package"] / "track_manifest.json").write_text(json.dumps({"outputs": {
        name: sha(dirs["package"] / name) for name in qa.PACKAGE_FILES}}), encoding="utf-8")

    write_csv(dirs["pool"] / "samples.csv", ["sample_id", "document_group", "role", "priority_rank", "text"],
              [{"sample_id": s, "document_group": "doc_mau", "role": "TRACK", "priority_rank": str(i),
                "text": TEXTS[d]} for i, (d, s) in enumerate(MAPPING.items(), start=1)])
    (dirs["pool"] / "pool_manifest.json").write_text(json.dumps({"outputs_sha256": {
        "samples.csv": sha(dirs["pool"] / "samples.csv")}}), encoding="utf-8")

    export = []
    for index, display in enumerate(MAPPING, start=1):
        data = {"sample_id": display, "text": TEXTS[display]}
        data.update((data_override or {}).get(display, {}))
        if display in raw_annotations:
            annotations = raw_annotations[display]
        elif display in results:
            annotations = [{"id": 900 + index, "was_cancelled": False, "lead_time": 30.0 * index,
                            "result": results[display]}]
        else:
            annotations = []
        export.append({"id": index, "data": data, "annotations": annotations,
                       "predictions": [{"result": []}] if predictions else [], "total_predictions": int(predictions)})
    (dirs["export"] / "export.json").write_text(json.dumps(export, ensure_ascii=False), encoding="utf-8")
    if session_rows is not None:
        write_csv(dirs["export"] / "session_log.csv", list(qa.SESSION_COLUMNS), session_rows)
    return dirs


def retext(dirs: dict[str, Path], display: str, text: str) -> None:
    """Replace one task's text consistently in the export, the package, the pool and their hashes."""
    index = list(MAPPING).index(display)
    export_path, package_path = dirs["export"] / "export.json", dirs["package"] / "track_import.json"
    for path in (export_path, package_path):
        data = json.loads(path.read_text(encoding="utf-8"))
        data[index]["data"]["text"] = text
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    manifest_path = dirs["package"] / "track_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["outputs"]["track_import.json"] = sha(package_path)
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with (dirs["pool"] / "samples.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    rows[index]["text"] = text
    write_csv(dirs["pool"] / "samples.csv", list(rows[0]), rows)
    (dirs["pool"] / "pool_manifest.json").write_text(json.dumps({"outputs_sha256": {
        "samples.csv": sha(dirs["pool"] / "samples.csv")}}), encoding="utf-8")


def args_for(dirs: dict[str, Path], out: Path, session: bool = False) -> list[str]:
    argv = ["--export", str(dirs["export"] / "export.json"), "--package-dir", str(dirs["package"]),
            "--pool-dir", str(dirs["pool"]), "--out-dir", str(out)]
    if session:
        argv += ["--session-log", str(dirs["export"] / "session_log.csv")]
    return argv


def read_issues(out: Path) -> list[dict]:
    with (out / "qa_issues.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class TrackQATest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.n = 0

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_qa(self, session: bool = False, **fixture) -> tuple[int, Path]:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}", **fixture)
        out = self.base / f"out{self.n}"
        return qa.main(args_for(dirs, out, session)), out

    def checks(self, out: Path) -> dict[str, list[dict]]:
        found: dict[str, list[dict]] = {}
        for row in read_issues(out):
            found.setdefault(row["check"], []).append(row)
        return found

    def with_results(self, **changes: list[dict]) -> dict:
        results = clean_results()
        results.update(changes)
        return results

    # ------------------------------------------------------------ clean run and khac_type routing

    def test_clean_partial_export_and_khac_type_reaches_spans(self) -> None:
        code, out = self.run_qa()
        self.assertEqual(code, 0)
        summary = json.loads((out / "qa_summary.json").read_text(encoding="utf-8"))
        self.assertEqual((summary["tasks_assigned"], summary["prefix_k"], summary["tasks_in_export"]), (3, 3, 5))
        self.assertEqual(summary["khac_type_distribution"], {"duoi_cap_xa": 1})
        records = [json.loads(line) for line in (out / "track_spans.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([r["display_id"] for r in records], ["t001", "t002", "t003"])
        self.assertTrue(all(r["status"] == "TRACK_CANDIDATE_NOT_GOLD" for r in records))
        by_label = {s["label"]: s for s in records[0]["spans"]}
        self.assertEqual(by_label["Khac"]["khac_type"], "duoi_cap_xa")
        self.assertIsNone(by_label["SoNha"]["khac_type"])
        self.assertEqual(records[0]["priority_rank"], 1)

    def test_missing_khac_type(self) -> None:
        t = TEXTS["t001"]
        results = self.with_results(t001=sp("a1", t, "ấp Mẫu E", "Khac", "khong_xac_dinh") + whole("moi"))
        code, out = self.run_qa(results=results)
        found = self.checks(out)
        self.assertEqual(code, 1)
        self.assertEqual(len(found["KHAC_MISSING_TYPE"]), 1)
        self.assertEqual(found["KHAC_MISSING_TYPE"][0]["severity"], "ERROR")

    def test_no_false_missing_when_type_present(self) -> None:
        code, out = self.run_qa()
        self.assertNotIn("KHAC_MISSING_TYPE", self.checks(out))
        self.assertNotIn("KHAC_TYPE_INVALID", self.checks(out))

    def test_khac_type_on_non_khac(self) -> None:
        t = TEXTS["t003"]
        results = self.with_results(t003=sp("c1", t, "Số 3", "SoNha") + [kt("c1", t, "Số 3", ["khac"])]
                                    + sp("c2", t, "phường Mẫu G", "PhuongXa", "moi") + whole("moi"))
        code, out = self.run_qa(results=results)
        self.assertEqual(code, 1)
        self.assertEqual(len(self.checks(out)["KHAC_TYPE_ON_NON_KHAC"]), 1)

    def test_khac_type_without_span(self) -> None:
        t = TEXTS["t003"]
        results = self.with_results(t003=sp("c1", t, "Số 3", "SoNha") + [kt("zz", t, "Mẫu F", ["khac"])]
                                    + sp("c2", t, "phường Mẫu G", "PhuongXa", "moi") + whole("moi"))
        code, out = self.run_qa(results=results)
        self.assertEqual(code, 1)
        self.assertEqual(len(self.checks(out)["KHAC_TYPE_WITHOUT_SPAN"]), 1)

    def test_khac_type_offset_mismatch(self) -> None:
        t = TEXTS["t001"]
        bad = kt("a3", t, "ấp Mẫu", ["duoi_cap_xa"])  # shorter than the span "ấp Mẫu E"
        results = self.with_results(t001=sp("a3", t, "ấp Mẫu E", "Khac") + [bad]
                                    + sp("a4", t, "phường Mẫu B", "PhuongXa", "moi") + whole("moi"))
        code, out = self.run_qa(results=results)
        self.assertEqual(code, 1)
        self.assertEqual(len(self.checks(out)["KHAC_TYPE_OFFSET_MISMATCH"]), 1)

    def test_khac_type_invalid_values(self) -> None:
        t = TEXTS["t001"]
        for choices in (["thon"], ["khac", "duoi_cap_xa"], []):
            results = self.with_results(t001=sp("a3", t, "ấp Mẫu E", "Khac") + [kt("a3", t, "ấp Mẫu E", choices)]
                                        + sp("a4", t, "phường Mẫu B", "PhuongXa", "moi") + whole("moi"))
            code, out = self.run_qa(results=results)
            found = self.checks(out)
            self.assertEqual(code, 1, choices)
            self.assertEqual(len(found["KHAC_TYPE_INVALID"]), 1, choices)
            self.assertNotIn("KHAC_MISSING_TYPE", found, choices)

    def test_unexpected_khac_type_shape_is_reported_not_skipped(self) -> None:
        t = TEXTS["t001"]
        base = sp("a3", t, "ấp Mẫu E", "Khac") + sp("a4", t, "phường Mẫu B", "PhuongXa", "moi") + whole("moi")
        good = kt("a3", t, "ấp Mẫu E", ["khac"])
        shapes = {
            "value_not_object": {**good, "value": ["khac"]},
            "no_offsets": {**good, "value": {"choices": ["khac"]}},
            "no_region_id": {k: v for k, v in good.items() if k != "id"},
            "wrong_type": {**good, "type": "labels"},
            "choices_string": {**good, "value": {**good["value"], "choices": "khac"}},
            "text_mismatch": {**good, "value": {**good["value"], "text": "ấp Mẫu X"}},
        }
        for name, result in shapes.items():
            code, out = self.run_qa(results=self.with_results(t001=base + [result]))
            found = self.checks(out)
            self.assertEqual(code, 1, name)
            self.assertIn("KHAC_TYPE_FORMAT", found, name)
            self.assertTrue(found["KHAC_TYPE_FORMAT"][0]["detail"], name)
        code, out = self.run_qa(results=self.with_results(t001=base + [good, good]))
        self.assertIn("duplicate", self.checks(out)["KHAC_TYPE_FORMAT"][0]["detail"])

    # ------------------------------------------------------------ guideline v3 checks

    def test_address_system_empty_needs_flag_and_reason(self) -> None:
        t = TEXTS["t003"]
        base = sp("c1", t, "Số 3", "SoNha") + sp("c2", t, "phường Mẫu G", "PhuongXa", "moi")
        cases = {
            "nothing": (base, True),
            "flag_only": (base + flag("temporal_ambiguity"), True),
            "note_only": (base + note("quá mơ hồ"), True),
            "other_flag_and_note": (base + flag("ambiguous_label") + note("quá mơ hồ"), True),
            "both": (base + flag("temporal_ambiguity") + note("quá mơ hồ"), False),
            "system_set": (base + whole("moi"), False),
        }
        for name, (result, expected) in cases.items():
            code, out = self.run_qa(results=self.with_results(t003=result))
            hit = "ADDRESS_SYSTEM_EMPTY_WITHOUT_FLAG_AND_REASON" in self.checks(out)
            self.assertEqual(hit, expected, name)
            self.assertEqual(code, 1 if expected else 0, name)

    def test_street_prefix_as_phuongxa(self) -> None:
        for prefix, label, expected in (("Phố", "PhuongXa", True), ("đường", "PhuongXa", True),
                                        ("Đại lộ", "PhuongXa", True), ("Phố", "TenDuong", False),
                                        ("Phường", "PhuongXa", False), ("Phốc", "PhuongXa", False)):
            text = f"Số 3 {prefix} Mẫu G, xã Mẫu"
            part = f"{prefix} Mẫu G"
            results = self.with_results(t003=sp("c1", text, "Số 3", "SoNha") + sp("c2", text, part, label, "moi")
                                        + whole("moi"))
            self.n += 1
            dirs = build_fixture(self.base / f"in{self.n}", results=results)
            retext(dirs, "t003", text)
            out = self.base / f"out{self.n}"
            qa.main(args_for(dirs, out))
            self.assertEqual("STREET_PREFIX_AS_PHUONGXA" in self.checks(out), expected, (prefix, label))

    def test_dac_khu_labels(self) -> None:
        t = "Số 3 Mẫu F, Đặc khu Mẫu G, huyện Côn Đảo"
        for case, spans, expected in (
                ("dac_khu_phuongxa_moi", sp("c2", t, "Đặc khu Mẫu G", "PhuongXa", "moi"), 0),
                ("dac_khu_tenduong", sp("c2", t, "Đặc khu Mẫu G", "TenDuong", "moi"), 1),
                ("dac_khu_phuongxa_cu", sp("c2", t, "Đặc khu Mẫu G", "PhuongXa", "cu"), 1),
                ("con_dao_quanhuyen_cu", sp("c3", t, "huyện Côn Đảo", "QuanHuyen", "cu"), 0),
                ("con_dao_phuongxa", sp("c3", t, "huyện Côn Đảo", "PhuongXa", "cu"), 1),
                ("con_dao_quanhuyen_moi_variant", sp("c3", t, "huyện Côn Đảo", "TinhThanh", "cu"), 1)):
            self.n += 1
            dirs = build_fixture(self.base / f"in{self.n}", results=self.with_results(t003=sp("c1", t, "Số 3", "SoNha")
                                                                                       + spans + whole("cu")))
            retext(dirs, "t003", t)
            out = self.base / f"out{self.n}"
            qa.main(args_for(dirs, out))
            self.assertEqual(len(self.checks(out).get("DAC_KHU_LABEL", [])), expected, case)

    def test_chep_sai_is_info(self) -> None:
        t = TEXTS["t003"]
        base = sp("c1", t, "Số 3", "SoNha") + sp("c2", t, "phường Mẫu G", "PhuongXa", "moi") + whole("moi")
        code, out = self.run_qa(results=self.with_results(t003=base + note("CHEP_SAI: thiếu dấu")))
        rows = self.checks(out)["CHEP_SAI"]
        self.assertEqual((code, len(rows), rows[0]["severity"]), (0, 1, "INFO"))
        _, out = self.run_qa(results=self.with_results(t003=base + note("ghi chú khác CHEP_SAI:")))
        self.assertNotIn("CHEP_SAI", self.checks(out))

    # ------------------------------------------------------------ partial export and identity

    def test_partial_export_order_and_skip(self) -> None:
        t1, t4 = TEXTS["t001"], TEXTS["t004"]
        raw = {
            "t003": [],
            "t005": [{"id": 1, "was_cancelled": True, "lead_time": 5.0, "result": []}],
        }
        results = {"t001": clean_results()["t001"], "t002": clean_results()["t002"],
                   "t004": sp("d1", t4, "Số 4", "SoNha") + sp("d2", t4, "xã Mẫu I", "PhuongXa", "moi") + whole("moi")}
        code, out = self.run_qa(results=results, raw_annotations=raw)
        found = self.checks(out)
        summary = json.loads((out / "qa_summary.json").read_text(encoding="utf-8"))
        self.assertEqual((summary["tasks_assigned"], summary["prefix_k"]), (3, 2))
        self.assertEqual(summary["gaps_in_prefix"], 1)
        self.assertEqual(summary["assigned_outside_prefix"], 1)
        self.assertEqual(summary["tasks_skipped"], 1)
        self.assertEqual([r["display_id"] for r in found["ORDER_GAP_IN_PREFIX"]], ["t003"])
        self.assertEqual([r["display_id"] for r in found["ORDER_ASSIGNED_OUTSIDE_PREFIX"]], ["t004"])
        self.assertEqual([r["display_id"] for r in found["TASK_SKIPPED"]], ["t005"])
        self.assertEqual(code, 0)  # WARN rows only; content checks ran on assigned tasks

    def test_draft_only_task_is_reported_without_reading_it(self) -> None:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}", results={"t001": clean_results()["t001"]})
        path = dirs["export"] / "export.json"
        export = json.loads(path.read_text(encoding="utf-8"))
        export[1]["drafts"] = [{"id": 1, "result": "not-even-a-list"}]  # content must not matter
        path.write_text(json.dumps(export, ensure_ascii=False), encoding="utf-8")
        out = self.base / f"out{self.n}"
        self.assertEqual(qa.main(args_for(dirs, out)), 0)
        found = self.checks(out)
        self.assertEqual([r["display_id"] for r in found["DRAFT_NOT_SUBMITTED"]], ["t002"])
        self.assertEqual(found["DRAFT_NOT_SUBMITTED"][0]["severity"], "WARN")
        # no draft key, empty drafts, or a submitted annotation: no report
        export[1]["drafts"] = []
        export[0]["drafts"] = [{"id": 2}]  # t001 is submitted
        path.write_text(json.dumps(export, ensure_ascii=False), encoding="utf-8")
        out2 = self.base / f"out{self.n}b"
        self.assertEqual(qa.main(args_for(dirs, out2)), 0)
        self.assertNotIn("DRAFT_NOT_SUBMITTED", self.checks(out2))

    def test_track_spans_rows_carry_qa_status(self) -> None:
        t = TEXTS["t001"]
        results = self.with_results(t001=sp("a3", t, "ấp Mẫu E", "Khac") + whole("moi"))  # khac_type missing
        code, out = self.run_qa(results=results)
        self.assertEqual(code, 1)
        rows = {r["display_id"]: r for r in (json.loads(l) for l in
                (out / "track_spans.jsonl").read_text(encoding="utf-8").splitlines())}
        self.assertEqual((rows["t001"]["qa_status"], rows["t001"]["qa_error_checks"]),
                         ("HAS_ERROR", ["KHAC_MISSING_TYPE"]))
        self.assertEqual((rows["t002"]["qa_status"], rows["t002"]["qa_error_checks"]), ("CLEAN", []))
        t3 = TEXTS["t003"]
        results = self.with_results(t003=sp("c1", t3, "Số 3", "SoNha") + sp("c2", t3, "phường Mẫu G", "PhuongXa", "moi"))
        self.assertEqual(self.run_qa(results=results)[0], 1)
        out = self.base / f"out{self.n}"
        rows = {r["display_id"]: r for r in (json.loads(l) for l in
                (out / "track_spans.jsonl").read_text(encoding="utf-8").splitlines())}
        self.assertEqual(rows["t003"]["qa_error_checks"], ["ADDRESS_SYSTEM_EMPTY_WITHOUT_FLAG_AND_REASON"])
        self.assertEqual(rows["t001"]["qa_status"], "CLEAN")

    def test_nothing_assigned(self) -> None:
        code, out = self.run_qa(results={})
        summary = json.loads((out / "qa_summary.json").read_text(encoding="utf-8"))
        self.assertEqual((code, summary["tasks_assigned"], summary["prefix_k"]), (0, 0, 0))
        self.assertEqual((out / "track_spans.jsonl").read_bytes(), b"")
        timing = json.loads((out / "timing_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(timing["status"], "NOT_EVALUABLE_NO_SUPPORT")

    def test_multiple_live_annotations_is_error(self) -> None:
        one = {"id": 1, "was_cancelled": False, "lead_time": 5.0, "result": clean_results()["t002"]}
        code, out = self.run_qa(raw_annotations={"t002": [one, {**one, "id": 2}]})
        self.assertEqual(code, 1)
        self.assertEqual(len(self.checks(out)["ANNOTATION_MULTIPLE"]), 1)
        records = (out / "track_spans.jsonl").read_text(encoding="utf-8")
        self.assertNotIn('"t002"', records)

    def test_identity_failures_exit_1_and_write_nothing(self) -> None:
        cases = {
            "text_differs": {"data_override": {"t002": {"text": "Số 2 khác"}}},
            "unknown_id": {"data_override": {"t002": {"sample_id": "t999"}}},
            "predictions": {"predictions": True},
            "extra_data_key": {"data_override": {"t002": {"extra": "x"}}},
        }
        for name, fixture in cases.items():
            code, out = self.run_qa(**fixture)
            self.assertEqual(code, 1, name)
            self.assertFalse(out.exists(), name)

    def test_duplicate_task_is_identity_failure(self) -> None:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}")
        path = dirs["export"] / "export.json"
        export = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps(export + [export[0]], ensure_ascii=False), encoding="utf-8")
        out = self.base / f"out{self.n}"
        self.assertEqual(qa.main(args_for(dirs, out)), 1)
        self.assertFalse(out.exists())

    # ------------------------------------------------------------ inputs, overwrite, determinism

    def test_hash_mismatch_exit_2(self) -> None:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}")
        (dirs["package"] / "label_config.xml").write_text("<View>changed</View>", encoding="utf-8")
        out = self.base / f"out{self.n}"
        self.assertEqual(qa.main(args_for(dirs, out)), 2)
        self.assertFalse(out.exists())

    def test_missing_export_exit_2(self) -> None:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}")
        (dirs["export"] / "export.json").unlink()
        self.assertEqual(qa.main(args_for(dirs, self.base / f"out{self.n}")), 2)

    def test_pool_disagreement_exit_2(self) -> None:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}")
        with (dirs["pool"] / "samples.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        rows[0]["priority_rank"] = "99"
        write_csv(dirs["pool"] / "samples.csv", list(rows[0]), rows)
        (dirs["pool"] / "pool_manifest.json").write_text(json.dumps({"outputs_sha256": {
            "samples.csv": sha(dirs["pool"] / "samples.csv")}}), encoding="utf-8")
        self.assertEqual(qa.main(args_for(dirs, self.base / f"out{self.n}")), 2)

    def test_refuse_overwrite_exit_3(self) -> None:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}")
        out = self.base / f"out{self.n}"
        out.mkdir()
        (out / "keep.txt").write_text("x", encoding="utf-8")
        self.assertEqual(qa.main(args_for(dirs, out)), 3)
        self.assertEqual([p.name for p in out.iterdir()], ["keep.txt"])

    def test_two_runs_are_byte_identical(self) -> None:
        self.n += 1
        dirs = build_fixture(self.base / f"in{self.n}", session_rows=[
            {"date": "2026-11-03", "start": "20:00", "end": "22:30", "break_minutes": "10", "first_id": "t001",
             "last_id": "t003"}])
        outs = [self.base / "run_a", self.base / "run_b"]
        for out in outs:
            self.assertEqual(qa.main(args_for(dirs, out, session=True)), 0)
        names = sorted(p.name for p in outs[0].iterdir())
        self.assertEqual(names, ["qa_issues.csv", "qa_manifest.json", "qa_summary.json", "timing_summary.json",
                                 "track_spans.jsonl"])
        for name in names:
            self.assertEqual((outs[0] / name).read_bytes(), (outs[1] / name).read_bytes(), name)
        manifest = json.loads((outs[0] / "qa_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["outputs_sha256"]["qa_issues.csv"], sha(outs[0] / "qa_issues.csv"))
        self.assertNotIn("run_a", (outs[0] / "qa_manifest.json").read_text(encoding="utf-8"))

    def test_issue_csv_columns_and_encoding(self) -> None:
        _, out = self.run_qa()
        raw = (out / "qa_issues.csv").read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        header = raw.decode("utf-8-sig").splitlines()[0].split(",")
        self.assertEqual(tuple(header), qa.ISSUE_COLUMNS)

    # ------------------------------------------------------------ timing and session log

    def test_timing_and_forecast(self) -> None:
        rows = [{"date": "2026-11-03", "start": "20:00", "end": "22:30", "break_minutes": "30", "first_id": "t001",
                 "last_id": "t002"}]  # 120 min for 2 samples = 60 min/sample
        results = clean_results()
        # lead times are 30, 60, 90 s; add an outlier annotation on t003
        code, out = self.run_qa(session=True, session_rows=rows, results=results)
        timing = json.loads((out / "timing_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(code, 0)
        self.assertEqual((timing["n"], timing["median_s"], timing["outliers_dropped"]), (3, 60.0, 0))
        sessions = timing["sessions"]
        self.assertEqual(sessions["per_session"][0]["min_per_sample"], 60.0)
        forecast = sessions["forecast"]
        self.assertEqual(forecast["kind"], "FORECAST_NOT_MEASUREMENT")
        self.assertEqual(forecast["days_left"], 13)
        self.assertEqual(forecast["expected_done_by_deadline"], 3 + int(13 * 180 / 60.0))

    def test_lead_time_outlier_dropped(self) -> None:
        raw = {"t001": [{"id": 1, "was_cancelled": False, "lead_time": 5000.0, "result": clean_results()["t001"]}]}
        _, out = self.run_qa(raw_annotations=raw)
        timing = json.loads((out / "timing_summary.json").read_text(encoding="utf-8"))
        self.assertEqual((timing["tasks_with_lead_time"], timing["outliers_dropped"], timing["n"]), (3, 1, 2))

    def test_bad_session_log_exit_2(self) -> None:
        for row in ({"date": "2026-11-03", "start": "22:00", "end": "20:00", "break_minutes": "0", "first_id": "t001",
                     "last_id": "t002"},
                    {"date": "not-a-date", "start": "20:00", "end": "21:00", "break_minutes": "0", "first_id": "t001",
                     "last_id": "t002"},
                    {"date": "2026-11-03", "start": "20:00", "end": "21:00", "break_minutes": "0", "first_id": "x1",
                     "last_id": "t002"}):
            code, out = self.run_qa(session=True, session_rows=[row])
            self.assertEqual(code, 2)
            self.assertFalse(out.exists())


class FrozenCodeTest(unittest.TestCase):
    """Scripts 17 and 84 must stay byte-identical (modulo line endings) to the committed HEAD."""

    def test_scripts_17_and_84_unchanged_against_head(self) -> None:
        if shutil.which("git") is None or not (ROOT / ".git").exists():
            self.skipTest("git not available")
        for name in ("scripts/17_convert_span_annotation_batch.py", "scripts/84_qa_pilot_export.py"):
            head = subprocess.run(["git", "show", f"HEAD:{name}"], cwd=ROOT, capture_output=True)
            if head.returncode != 0:
                self.skipTest(f"cannot read HEAD:{name}")
            work = (ROOT / name).read_bytes()
            self.assertEqual(work.replace(b"\r\n", b"\n"), head.stdout.replace(b"\r\n", b"\n"), name)


if __name__ == "__main__":
    unittest.main()
