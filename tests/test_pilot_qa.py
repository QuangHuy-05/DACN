"""Tests for scripts/84_qa_pilot_export.py (G2-3b) on synthetic data only ("Mẫu" names, fake numbers)."""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path

qa = importlib.import_module("scripts.84_qa_pilot_export")

ROOT = Path(__file__).resolve().parents[1]
REAL_EXPORT = ROOT / qa.DEFAULT_EXPORT_DIR


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def span(region: str, text: str, start: int, end: int, label: str, system: str = "khong_xac_dinh") -> list[dict]:
    return [
        {"id": region, "from_name": "span_label", "to_name": "address_text", "type": "labels",
         "value": {"start": start, "end": end, "text": text[start:end], "labels": [label]}},
        {"id": region, "from_name": "span_system", "to_name": "address_text", "type": "choices",
         "value": {"start": start, "end": end, "text": text[start:end], "choices": [system]}},
    ]


def whole(system: str) -> list[dict]:
    return [{"id": "w", "from_name": "address_system", "to_name": "address_text", "type": "choices",
             "value": {"choices": [system]}}]


TEXT_A = "Số 1 đường Mẫu A, phường Mẫu B"            # clean
TEXT_B = "12 Mẫu C, phường Mẫu D, Thành phố Mẫu."    # digit-only, edge whitespace, trailing period, empty system
TEXT_C = "số 3 đường Mẫu A, ấp Mẫu E, xã Mẫu F"      # same surface other label, rare label


def default_results() -> dict[str, list[dict]]:
    return {
        "P01": span("a1", TEXT_A, 0, 4, "SoNha") + span("a2", TEXT_A, 5, 16, "TenDuong")
        + span("a3", TEXT_A, 18, 30, "PhuongXa", "moi") + whole("moi"),
        "P02": span("b1", TEXT_B, 0, 2, "TenDuong") + span("b2", TEXT_B, 3, 8, "TenDuong")
        + span("b3", TEXT_B, 9, 22, "PhuongXa", "moi") + span("b4", TEXT_B, 24, 38, "TinhThanh"),
        "P03": span("c1", TEXT_C, 3, 4, "SoNha") + span("c2", TEXT_C, 5, 16, "PhuongXa")
        + span("c3", TEXT_C, 17, 26, "Khac") + span("c4", TEXT_C, 28, 36, "PhuongXa", "moi") + whole("moi"),
    }


def build_fixture(base: Path, results: dict | None = None, export_text_override: dict | None = None,
                  predictions: bool = False) -> dict[str, Path]:
    results = results or default_results()
    mapping = {"P01": "s4_pilot_hn01a", "P02": "s4_pilot_qh01", "P03": "s4_pilot_hn01b"}
    texts = {"P01": TEXT_A, "P02": TEXT_B, "P03": TEXT_C}
    sources = {"P01": "hanoi_tb729", "P02": "qhkt_current", "P03": "hanoi_tb729"}
    dirs = {name: base / name for name in ("export", "package", "review", "pool")}
    for path in dirs.values():
        path.mkdir(parents=True)

    write_csv(dirs["package"] / "id_mapping.csv", ["display_id", "sample_id"],
              [{"display_id": d, "sample_id": s} for d, s in mapping.items()])
    pilot_import = [{"data": {"sample_id": d, "text": texts[d]}} for d in mapping]
    (dirs["package"] / "pilot_import.json").write_text(json.dumps(pilot_import, ensure_ascii=False), encoding="utf-8")
    (dirs["package"] / "pilot_manifest.json").write_text(json.dumps({"outputs": {
        name: sha(dirs["package"] / name) for name in ("id_mapping.csv", "pilot_import.json")}}), encoding="utf-8")

    queue = [{"sample_id": s, "text": texts[d], "source_key": sources[d], "site_group": f"site_{s}",
              "document_group": "doc_mau"} for d, s in mapping.items()]
    (dirs["review"] / "source_review_queue.json").write_text(json.dumps(queue, ensure_ascii=False), encoding="utf-8")
    (dirs["review"] / "manifest.json").write_text(json.dumps({"output_sha256": {
        "source_review_queue.json": sha(dirs["review"] / "source_review_queue.json")}}), encoding="utf-8")

    pool = []
    for rank in range(1, 41):
        doc = qa.TB729_DOCUMENT if rank % 3 else qa.TB243_DOCUMENT
        pool.append({"sample_id": f"s4c_mau_{rank:03d}", "document_group": doc, "site_group": f"site_{rank // 2}",
                     "role": "TRACK", "priority_rank": str(rank), "text": "Mẫu " * (rank % 5 + 1)})
    for index in range(4):
        pool.append({"sample_id": f"s4c_rep_{index}", "document_group": qa.TB729_DOCUMENT if index % 2 else
                     qa.TB243_DOCUMENT, "site_group": f"rep_{index}", "role": "REPEAT_TRAIN_DEV", "priority_rank": "",
                     "text": "Mẫu"})
    write_csv(dirs["pool"] / "samples.csv",
              ["sample_id", "document_group", "site_group", "role", "priority_rank", "text"], pool)
    (dirs["pool"] / "pool_manifest.json").write_text(json.dumps({"outputs_sha256": {
        "samples.csv": sha(dirs["pool"] / "samples.csv")}}), encoding="utf-8")

    export = []
    for index, display in enumerate(mapping, start=1):
        text = (export_text_override or {}).get(display, texts[display])
        export.append({"id": 100 + index, "data": {"sample_id": display, "text": text},
                       "predictions": [{"result": []}] if predictions else [], "total_predictions": int(predictions),
                       "annotations": [{"id": 200 + index, "was_cancelled": False, "lead_time": 10.0 * index,
                                        "draft_created_at": f"2026-10-20T01:0{index}:00Z",
                                        "created_at": f"2026-10-20T01:0{index}:30Z",
                                        "result": results[display]}]})
    export_name = "project-1-at-mau.json"
    (dirs["export"] / export_name).write_text(json.dumps(export, ensure_ascii=False), encoding="utf-8")
    write_csv(dirs["export"] / "timing_log.csv", list(qa.TIMING_COLUMNS), [
        {"sample_id": "P01", "source_review_seconds": "60s", "valid_sample": "yes", "difficulty_note": "no"},
        {"sample_id": "P02", "source_review_seconds": "45s", "valid_sample": "yes", "difficulty_note": "no"},
        {"sample_id": "P03", "source_review_seconds": "30", "valid_sample": "yes", "difficulty_note": ""},
    ])
    (dirs["export"] / "export_freeze_manifest.json").write_text(json.dumps({"files": {
        export_name: sha(dirs["export"] / export_name),
        "timing_log.csv": sha(dirs["export"] / "timing_log.csv")}}), encoding="utf-8")
    return dirs


def args_for(dirs: dict[str, Path], out: Path) -> list[str]:
    return ["--export-dir", str(dirs["export"]), "--package-dir", str(dirs["package"]),
            "--review-dir", str(dirs["review"]), "--pool-dir", str(dirs["pool"]), "--out-dir", str(out)]


def read_issues(out: Path) -> list[dict]:
    with (out / "qa_issues.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class PilotQATest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_qa(self, **fixture) -> tuple[int, Path]:
        dirs = build_fixture(self.base / "in", **fixture)
        out = self.base / "out"
        return qa.main(args_for(dirs, out)), out

    def test_run_remaps_ids_and_writes_all_outputs(self) -> None:
        code, out = self.run_qa()
        self.assertEqual(code, 0)
        names = {"pilot_queue.csv", "pilot_spans.jsonl", "qa_issues.csv", "timing_summary.json",
                 "track_scenarios.csv", "hard_cases.csv", "qa_manifest.json"}
        self.assertEqual({p.name for p in out.iterdir()}, names)
        records = [json.loads(line) for line in (out / "pilot_spans.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([r["sample_id"] for r in records], ["s4_pilot_hn01a", "s4_pilot_hn01b", "s4_pilot_qh01"])
        self.assertEqual(records[0]["display_id"], "P01")
        self.assertEqual(records[2]["address_system"], None)
        self.assertTrue(all(r["status"] == "PILOT_UNADJUDICATED" for r in records))
        with (out / "pilot_queue.csv").open(encoding="utf-8-sig", newline="") as stream:
            queue = list(csv.DictReader(stream))
        self.assertEqual(list(queue[0]), ["sample_id", "text", "group_id"])
        self.assertEqual(queue[0]["group_id"], "site_s4_pilot_hn01a")

    def test_labels_are_never_modified(self) -> None:
        code, out = self.run_qa()
        self.assertEqual(code, 0)
        records = {json.loads(line)["display_id"]: json.loads(line)
                   for line in (out / "pilot_spans.jsonl").read_text(encoding="utf-8").splitlines()}
        exported = default_results()["P02"]
        labels = [(r["value"]["start"], r["value"]["end"], r["value"]["labels"][0])
                  for r in exported if r["from_name"] == "span_label"]
        self.assertEqual([(s["start"], s["end"], s["label"]) for s in records["P02"]["spans"]], labels)
        # The edge-whitespace span is reported, not trimmed.
        self.assertEqual(records["P02"]["spans"][2]["text"], " phường Mẫu D")

    def test_byte_reproducible_and_refuses_overwrite(self) -> None:
        dirs = build_fixture(self.base / "in")
        first, second = self.base / "o1", self.base / "o2"
        self.assertEqual(qa.main(args_for(dirs, first)), 0)
        self.assertEqual(qa.main(args_for(dirs, second)), 0)
        for path in first.iterdir():
            self.assertEqual(path.read_bytes(), (second / path.name).read_bytes(), path.name)
        self.assertEqual(qa.main(args_for(dirs, first)), 3)

    def test_hash_mismatch_is_input_error(self) -> None:
        dirs = build_fixture(self.base / "in")
        with (dirs["export"] / "timing_log.csv").open("a", encoding="utf-8") as stream:
            stream.write("\n")
        self.assertEqual(qa.main(args_for(dirs, self.base / "out")), 2)
        self.assertFalse((self.base / "out").exists())

    def test_text_differs_from_package_fails(self) -> None:
        code, out = self.run_qa(export_text_override={"P01": TEXT_A + " "})
        self.assertEqual(code, 1)
        self.assertFalse(out.exists())

    def test_predictions_in_export_fail(self) -> None:
        code, _ = self.run_qa(predictions=True)
        self.assertEqual(code, 1)

    def test_contract_checks_are_reported(self) -> None:
        code, out = self.run_qa()
        self.assertEqual(code, 0)
        found = {(row["display_id"], row["check"]) for row in read_issues(out)}
        expected = {
            ("P02", "ADDRESS_SYSTEM_EMPTY"), ("P02", "ADDRESS_SYSTEM_EMPTY_NO_NOTE"), ("P02", "EDGE_WHITESPACE"),
            ("P02", "EDGE_PUNCTUATION"), ("P02", "DIGIT_ONLY_LABEL_VARIES"), ("P03", "DIGIT_ONLY_LABEL_VARIES"),
            ("P03", "RARE_LABEL"), ("P03", "UNCOVERED_WORD_TOKEN"),
            ("P01", "SAME_SURFACE_DIFFERENT_LABEL"), ("P03", "SAME_SURFACE_DIFFERENT_LABEL"),
            ("P02", "SOURCE_REVIEW_ON_NON_IMAGE_SOURCE"),
        }
        self.assertTrue(expected <= found, expected - found)
        self.assertNotIn("ERROR", {row["severity"] for row in read_issues(out)})
        # P01 is clean apart from the cross-sample surface check.
        self.assertEqual({c for d, c in found if d == "P01"}, {"SAME_SURFACE_DIFFERENT_LABEL"})

    def test_integrity_defects_reported_without_crash(self) -> None:
        results = default_results()
        results["P01"] = ([r for r in results["P01"] if not (r["from_name"] == "span_system" and r["id"] == "a1")]
                          + span("a9", TEXT_A, 2, 8, "TenDuong"))
        code, out = self.run_qa(results=results)
        self.assertEqual(code, 1)  # ERROR rows fail the run, outputs still written for diagnosis
        checks = {row["check"] for row in read_issues(out) if row["display_id"] == "P01"}
        self.assertTrue({"SPAN_MISSING_SYSTEM", "OVERLAP", "CONVERT_ERROR"} <= checks)
        records = [json.loads(line) for line in (out / "pilot_spans.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(records[0]["status"], "CONVERT_ERROR")
        self.assertNotIn("spans", records[0])

    def test_hard_cases_have_questions_and_no_label_proposal(self) -> None:
        code, out = self.run_qa()
        self.assertEqual(code, 0)
        with (out / "hard_cases.csv").open(encoding="utf-8-sig", newline="") as stream:
            cases = list(csv.DictReader(stream))
        self.assertTrue(cases)
        self.assertEqual(len({c["case_type"] for c in cases}), len(cases))
        for case in cases:
            self.assertTrue(case["question_for_owner"].endswith("?"))
            self.assertEqual(int(case["n_samples"]), len(case["sample_ids"].split(";")))
            self.assertNotIn("Mẫu", case["description"] + case["question_for_owner"])

    def test_timing_parses_suffix_and_sums(self) -> None:
        self.assertEqual(qa.parse_seconds("45s", "x"), 45.0)
        self.assertEqual(qa.parse_seconds(" 60 S ", "x"), 60.0)
        self.assertIsNone(qa.parse_seconds("", "x"))
        with self.assertRaises(qa.InputError):
            qa.parse_seconds("một phút", "x")
        code, out = self.run_qa()
        self.assertEqual(code, 0)
        summary = json.loads((out / "timing_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["lead_time_only"]["sum_s"], 60.0)
        self.assertEqual(summary["total"]["sum_s"], 60.0 + 135.0)
        self.assertEqual(summary["by_source"]["hanoi_tb729"]["total"]["n"], 2)

    def test_quantile_inclusive_p90(self) -> None:
        values = [float(v) for v in range(1, 11)]
        self.assertAlmostEqual(qa.quantile(values, "p90"), 9.1)
        self.assertEqual(qa.quantile(values, "median"), 5.5)
        self.assertEqual(qa.quantile([7.0], "p90"), 7.0)

    def test_scenarios_respect_budget_and_formula(self) -> None:
        code, out = self.run_qa()
        self.assertEqual(code, 0)
        with (out / "track_scenarios.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        # 2 MAIN + 3 SENSITIVITY assumptions (wall-clock scale 150 s / 195 s < 1 in the fixture).
        self.assertEqual(len(rows), 5 * len(qa.DAILY_BUDGETS_MIN))
        self.assertEqual([r["assumption"] for r in rows if r["assumption_role"] == "MAIN"][::3], list(qa.ASSUMPTIONS))
        for kind in {r["assumption"] for r in rows}:
            subset = [r for r in rows if r["assumption"] == kind]
            self.assertEqual([int(r["max_track_n"]) for r in subset],
                             sorted(int(r["max_track_n"]) for r in subset))
            for row in subset:
                self.assertLessEqual(float(row["max_track_total_min"]), float(row["budget_total_min"]) + 1e-9)
                self.assertEqual(int(row["max_track_tb729"]) + int(row["max_track_tb243"]), int(row["max_track_n"]))
                self.assertEqual(row["full_track_fits"] == "True",
                                 float(row["full_track_total_min"]) <= float(row["budget_total_min"]))
        # median lead_time = 20 s; TB729 total median of (10+60, 30+30) = 65 s; repeat 2 TB729 + 2 TB243.
        median = rows[0]
        self.assertAlmostEqual(float(median["min_per_sample_tb729"]), round(65 / 60, 3))
        self.assertAlmostEqual(float(median["min_per_sample_tb243"]), round(20 / 60, 3))
        self.assertAlmostEqual(float(median["repeat_min"]), round((2 * 65 + 2 * 20 + 4 * 20) / 60, 3))
        scaled = next(r for r in rows if r["assumption"] == "median_wallclock_scaled")
        self.assertAlmostEqual(float(scaled["min_per_sample_tb729"]), round(65 * 150 / 195 / 60, 3), places=3)
        lead_only = next(r for r in rows if r["assumption"] == "median_lead_only")
        self.assertAlmostEqual(float(lead_only["min_per_sample_tb729"]), round(20 / 60, 3))  # TB729 leads 10, 30

    def test_scenario_track_is_maximal(self) -> None:
        dirs = build_fixture(self.base / "in")
        inputs = qa.load_inputs(dirs["export"], dirs["package"], dirs["review"], dirs["pool"])
        records = qa.timing_records(qa.resolve_tasks(inputs), inputs["timing"])
        pool = inputs["pool"]
        checked = 0
        for share in (0.0, 0.5):
            with mock.patch.object(qa, "DAILY_BUDGETS_MIN", (1, 2)):  # 14 and 28 min: the 40-sample pool cannot fit
                rows = qa.track_scenarios(records, pool, share, None)
            track = sorted((r for r in pool if r["role"] == "TRACK"), key=lambda r: int(r["priority_rank"]))
            for row in rows:
                n = row["max_track_n"]
                if n == len(track):
                    continue
                # Adding the next sample in priority order must exceed the budget (tolerance: 3-decimal rounding).
                bigger = dict(row)
                cost = {qa.TB729_DOCUMENT: row["min_per_sample_tb729"], qa.TB243_DOCUMENT: row["min_per_sample_tb243"]}
                lead = row["min_per_sample_lead_only"]
                track_sum = sum(cost[r["document_group"]] for r in track[:n + 1])
                total = 1.2 * (track_sum + row["repeat_min"] + share * (n + 1 + 4) * lead)
                self.assertGreater(total, row["budget_total_min"] - 0.05, bigger["assumption"])
                self.assertLessEqual(row["max_track_total_min"], row["budget_total_min"])
                checked += 1
        self.assertGreater(checked, 0)


@unittest.skipUnless(REAL_EXPORT.is_dir(), "local pilot export not present")
class RealPilotCountsTest(unittest.TestCase):
    """Reproduces the orchestrator's 20/10 counts on the frozen export (counts and hashes only, no text)."""

    def test_frozen_counts(self) -> None:
        inputs = qa.load_inputs(ROOT / qa.DEFAULT_EXPORT_DIR, ROOT / qa.DEFAULT_PACKAGE_DIR,
                                ROOT / qa.DEFAULT_REVIEW_DIR, ROOT / qa.DEFAULT_POOL_DIR)
        tasks = qa.resolve_tasks(inputs)
        self.assertEqual(len(tasks), 19)
        leads = [t["annotation"]["lead_time"] for t in tasks]
        self.assertAlmostEqual(sum(leads), 818.42, places=2)
        self.assertAlmostEqual(min(leads), 16.766, places=3)
        self.assertAlmostEqual(max(leads), 79.491, places=3)
        labels = {}
        for task in tasks:
            for result in task["annotation"]["result"]:
                if result["from_name"] == "span_label":
                    label = result["value"]["labels"][0]
                    labels[label] = labels.get(label, 0) + 1
        self.assertEqual(labels, {"PhuongXa": 21, "TenDuong": 18, "SoNha": 18, "QuanHuyen": 8, "TinhThanh": 5,
                                  "Ngo/Hem": 4, "Khac": 1})


if __name__ == "__main__":
    unittest.main()
