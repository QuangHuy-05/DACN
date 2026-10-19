"""Tests for the intra-annotator scorer (G2-5a). Synthetic, invented text only."""

from __future__ import annotations

import csv
import importlib
import json
import tempfile
import unicodedata
import unittest
from pathlib import Path

from src.evaluation.intra_annotator import (
    KAPPA_NOT_MEASURED_ALIGNMENT,
    KAPPA_NULL_EXPECTED_ONE,
    KAPPA_NULL_NO_TOKENS,
    KAPPA_NULL_NO_VALID_SAMPLES,
    cohen_kappa,
    score_intra_annotator,
)

script = importlib.import_module("scripts.81_score_intra_annotator")

# Invented text; offsets: So 0-2, 12 3-5, Le 6-8, Loi 9-12, "," 12, Phuong 14-20, Mot 21-24, "," 24, Tinh 26-30, Hai 31-34.
TEXT = "So 12 Le Loi, Phuong Mot, Tinh Hai"
ROUND1_SPANS = [(3, 5, "SoNha"), (6, 12, "TenDuong"), (14, 24, "PhuongXa"), (26, 34, "TinhThanh")]
ROUND2_SPANS = [(0, 5, "SoNha"), (6, 12, "TenDuong"), (14, 24, "PhuongXa"), (26, 34, "TinhThanh")]
T0 = "2026-11-03T10:00:00+00:00"
T_200H = "2026-11-11T18:00:00+00:00"
T_100H = "2026-11-07T14:00:00+00:00"


def record(spans, system="moi", text=TEXT):
    return {"text": text, "address_system": system,
            "spans": [{"start": s, "end": e, "label": lab, "text": text[s:e],
                       "system": "cu" if lab == "QuanHuyen" else "moi"} for s, e, lab in spans]}


def ls_task(display_id, spans, system="moi", created_at=T0, lead_time=None, text=TEXT, extra=None):
    result = []
    for index, (start, end, label) in enumerate(spans):
        region = {"start": start, "end": end, "text": text[start:end]}
        result.append({"id": f"r{index}", "from_name": "span_label", "to_name": "text", "type": "labels",
                       "value": {**region, "labels": [label]}})
        result.append({"id": f"r{index}", "from_name": "span_system", "to_name": "text", "type": "choices",
                       "value": {**region, "choices": ["moi"]}})
    if system:
        result.append({"id": "sys", "from_name": "address_system", "to_name": "text", "type": "choices",
                       "value": {"choices": [system]}})
    annotation = {"id": 1, "result": result, "created_at": created_at, "updated_at": created_at,
                  "lead_time": lead_time, "was_cancelled": False}
    task = {"id": 1, "data": {"sample_id": display_id, "text": text}, "annotations": [annotation]}
    task.update(extra or {})
    return task


class KappaHandComputed(unittest.TestCase):
    def test_two_category_example(self):
        # p_o = 3/4; round1 A2 B2, round2 A1 B3 -> p_e = (2*1 + 2*3)/16 = 0.5; kappa = 0.25/0.5 = 0.5
        result = cohen_kappa([("A", "A"), ("A", "B"), ("B", "B"), ("B", "B")])
        self.assertAlmostEqual(result["kappa"], 0.5)
        self.assertAlmostEqual(result["expected_agreement"], 0.5)

    def test_no_tokens_is_null(self):
        result = cohen_kappa([])
        self.assertIsNone(result["kappa"])
        self.assertEqual(result["reason"], KAPPA_NULL_NO_TOKENS)


class ScoreIntraAnnotator(unittest.TestCase):
    def test_exact_span_and_token_kappa_by_hand(self):
        report, _ = score_intra_annotator(
            {"s1": record(ROUND1_SPANS)}, {"s1": record(ROUND2_SPANS)}, {"s1": (T0, T_200H)})
        micro = report["t0_exact_span"]["micro"]
        # tp 3, fp 1 (SoNha [0,5)), fn 1 (SoNha [3,5)) -> P = R = F1 = 0.75
        self.assertEqual((micro["total_tp"], micro["total_fp"], micro["total_fn"]), (3, 1, 1))
        self.assertEqual((micro["precision"], micro["recall"], micro["f1"]), (0.75, 0.75, 0.75))
        self.assertEqual(report["t0_exact_span"]["per_label"]["SoNha"]["support"], 1)
        # 10 tokens, 9 agree -> p_o 0.9; r1 O3 S1 TD2 PX2 TT2, r2 O2 S2 ... -> p_e 0.20; kappa 0.7/0.8
        kappa = report["t0_token_kappa"]
        self.assertEqual(kappa["n_items"], 10)
        self.assertAlmostEqual(kappa["observed_agreement"], 0.9)
        self.assertAlmostEqual(kappa["expected_agreement"], 0.2)
        self.assertAlmostEqual(kappa["kappa"], 0.875)
        self.assertTrue(report["sample_coverage"]["small_sample"])
        self.assertIsNone(report["pass_fail_threshold"])

    def test_token_crossing_span_boundary(self):
        crossing = [(3, 5, "SoNha"), (7, 12, "TenDuong")]  # "e Loi" cuts token "Le"
        report, rows = score_intra_annotator(
            {"s1": record(ROUND1_SPANS)}, {"s1": record(crossing)}, {"s1": (T0, T_200H)})
        kappa = report["t0_token_kappa"]
        self.assertIsNone(kappa["kappa"])
        self.assertEqual(kappa["reason"], KAPPA_NOT_MEASURED_ALIGNMENT)
        self.assertEqual(kappa["alignment_errors"][0]["token_range"], [6, 8])
        self.assertEqual(kappa["alignment_errors"][0]["round"], 2)
        # Exact span still measured: SoNha matches; others are FN/FP.
        self.assertEqual(report["t0_exact_span"]["micro"]["total_tp"], 1)
        self.assertEqual(rows[0]["token_alignment_errors"], 1)

    def test_expected_agreement_one(self):
        report, _ = score_intra_annotator(
            {"s1": record([])}, {"s1": record([])}, {"s1": (T0, T_200H)})
        self.assertIsNone(report["t0_token_kappa"]["kappa"])
        self.assertEqual(report["t0_token_kappa"]["reason"], KAPPA_NULL_EXPECTED_ONE)

    def test_gap_below_168_hours_is_excluded(self):
        report, rows = score_intra_annotator(
            {"ok": record(ROUND1_SPANS), "short": record(ROUND1_SPANS)},
            {"ok": record(ROUND2_SPANS), "short": record(ROUND1_SPANS)},
            {"ok": (T0, T_200H), "short": (T0, T_100H)})
        coverage = report["sample_coverage"]
        self.assertEqual(coverage["valid"], 1)
        self.assertEqual(coverage["status_counts"], {"gap_below_min_hours": 1, "valid": 1})
        self.assertEqual(coverage["excluded"][0]["sample_id"], "short")
        self.assertEqual(coverage["excluded"][0]["gap_hours"], 100.0)
        self.assertEqual(report["t0_exact_span"]["micro"]["total_tp"], 3)

    def test_naive_timestamp_and_missing_round(self):
        report, _ = score_intra_annotator(
            {"a": record(ROUND1_SPANS), "b": record(ROUND1_SPANS)}, {"a": record(ROUND1_SPANS)},
            {"a": ("2026-11-03T10:00:00", T_200H)})
        self.assertEqual(report["sample_coverage"]["status_counts"],
                         {"missing_or_invalid_timestamp": 1, "missing_round2": 1})
        self.assertEqual(report["t0_exact_span"], {"status": "NOT_EVALUABLE_NO_SUPPORT"})
        self.assertEqual(report["t0_token_kappa"]["reason"], KAPPA_NULL_NO_VALID_SAMPLES)
        self.assertEqual(report["t1_agreement"]["kappa"]["reason"], "NO_ELIGIBLE_SAMPLES")
        self.assertEqual(report["t1_agreement"]["agreement_status"], "NOT_EVALUABLE_NO_SUPPORT")

    def test_round2_before_round1(self):
        report, _ = score_intra_annotator(
            {"s1": record(ROUND1_SPANS)}, {"s1": record(ROUND1_SPANS)}, {"s1": (T_200H, T0)})
        self.assertEqual(report["sample_coverage"]["status_counts"], {"round2_before_round1": 1})
        self.assertEqual(report["sample_coverage"]["excluded"][0]["gap_hours"], -200.0)

    def test_non_nfc_text_is_excluded_not_normalised(self):
        # "Phường" with a combining hook-above: NFD form, offsets would shift under NFC.
        nfd = unicodedata.normalize("NFD", "Phường Mot")
        self.assertNotEqual(nfd, unicodedata.normalize("NFC", nfd))
        spans = [(0, len(nfd), "PhuongXa")]
        report, rows = score_intra_annotator(
            {"bad": record(spans, text=nfd), "ok": record(ROUND1_SPANS)},
            {"bad": record(spans, text=nfd), "ok": record(ROUND1_SPANS)},
            {"bad": (T0, T_200H), "ok": (T0, T_200H)})
        self.assertEqual(report["sample_coverage"]["status_counts"], {"text_not_nfc": 1, "valid": 1})
        self.assertEqual(report["t0_exact_span"]["micro"]["total_tp"], 4)

    def test_t1_null_mask_and_confusion(self):
        pairs = {"s1": ("cu", "cu"), "s2": ("cu", "Lai"), "s3": (None, "moi"),
                 "s4": ("moi", None), "s5": ("moi", "moi"), "s6": (None, None)}
        r1 = {sid: record(ROUND1_SPANS, a) for sid, (a, _) in pairs.items()}
        r2 = {sid: record(ROUND1_SPANS, b) for sid, (_, b) in pairs.items()}
        report, _ = score_intra_annotator(r1, r2, {sid: (T0, T_200H) for sid in pairs}, t1_masked_ids=["s5"])
        t1 = report["t1_agreement"]
        self.assertEqual((t1["eligible"], t1["agree"], t1["disagree"]), (2, 1, 1))
        self.assertEqual(t1["agreement"], 0.5)
        self.assertEqual((t1["null_round1_only"], t1["null_round2_only"], t1["null_both"], t1["masked"]), (1, 1, 1, 1))
        self.assertEqual(t1["confusion_round1_rows_round2_cols"]["cu"], {"cu": 1, "moi": 0, "Lai": 1})
        self.assertEqual(t1["disagreement_sample_ids"], ["s2"])
        # Masking T1 never removes T0: all six samples contribute 4 spans each.
        self.assertEqual(report["t0_exact_span"]["micro"]["total_tp"], 24)


class ScriptEndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write_inputs(self, round1_tasks, round2_tasks, mapping_rows):
        (self.dir / "r1.json").write_text(json.dumps(round1_tasks, ensure_ascii=False), encoding="utf-8")
        (self.dir / "r2.json").write_text(json.dumps(round2_tasks, ensure_ascii=False), encoding="utf-8")
        with (self.dir / "mapping.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["round", "display_id", "sample_id"])
            writer.writerows(mapping_rows)

    def args(self, out="out_v1", extra=()):
        return ["--round1-export", str(self.dir / "r1.json"), "--round2-export", str(self.dir / "r2.json"),
                "--mapping", str(self.dir / "mapping.csv"), "--out-dir", str(self.dir / out), *extra]

    def test_shuffled_mapping_export_times_and_outputs(self):
        # Each round has its own shuffled display IDs and order; only the mapping links them.
        self.write_inputs(
            [ls_task("D-01", ROUND1_SPANS), ls_task("D-02", ROUND1_SPANS)],
            [ls_task("E-03", ROUND1_SPANS, created_at="2026-11-10T10:30:00+00:00", lead_time=3600),
             # E-03: 168.5 h after round 1 on created_at, but 167.5 h once 1 h lead_time is subtracted.
             ls_task("E-07", ROUND2_SPANS, created_at=T_200H)],
            [["1", "D-01", "orig_b"], ["1", "D-02", "orig_a"], ["2", "E-03", "orig_b"], ["2", "E-07", "orig_a"]])
        self.assertEqual(script.main(self.args()), 0)
        out = self.dir / "out_v1"
        report = json.loads((out / "intra_annotator_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["sample_coverage"]["valid"], 1)
        self.assertEqual(report["sample_coverage"]["excluded"][0]["sample_id"], "orig_b")
        self.assertEqual(report["sample_coverage"]["excluded"][0]["gap_hours"], 167.5)
        self.assertEqual(report["t0_exact_span"]["micro"]["f1"], 0.75)
        self.assertAlmostEqual(report["t0_token_kappa"]["kappa"], 0.875)
        raw = (out / "per_sample.csv").read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        with (out / "per_sample.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([(r["sample_id"], r["display_id_round1"], r["display_id_round2"]) for r in rows],
                         [("orig_a", "D-02", "E-07"), ("orig_b", "D-01", "E-03")])
        self.assertNotIn(TEXT, raw.decode("utf-8-sig"))
        manifest = json.loads((out / "run_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["rows"]["per_sample_rows"], 2)
        self.assertEqual(len(manifest["inputs"]["mapping"]["sha256"]), 64)
        with self.assertRaises(SystemExit):
            script.main(self.args())  # refuse to overwrite

    def test_timestamps_csv_overrides_export(self):
        self.write_inputs([ls_task("D-01", ROUND1_SPANS)], [ls_task("D-09", ROUND2_SPANS, created_at=T0)],
                          [["1", "D-01", "orig_a"], ["2", "D-09", "orig_a"]])
        with (self.dir / "ts.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            stream.write(f"sample_id,round1_at,round2_at\norig_a,{T0},{T_200H}\n")
        script.main(self.args(extra=["--timestamps", str(self.dir / "ts.csv")]))
        report = json.loads((self.dir / "out_v1" / "intra_annotator_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["sample_coverage"]["valid"], 1)
        self.assertEqual(report["timestamp_source"], "timestamps_csv")

    def test_missing_mapping_stops(self):
        self.write_inputs([ls_task("D-01", ROUND1_SPANS)], [ls_task("D-77", ROUND2_SPANS)],
                          [["1", "D-01", "orig_a"], ["2", "D-02", "orig_a"]])
        with self.assertRaises(SystemExit):
            script.main(self.args())
        self.assertFalse((self.dir / "out_v1").exists())

    def test_rejects_second_annotation_and_predictions(self):
        second = ls_task("D-01", ROUND1_SPANS)
        second["annotations"].append(dict(second["annotations"][0], id=2))
        mapping = [["1", "D-01", "orig_a"], ["2", "D-01", "orig_a"]]
        self.write_inputs([second], [ls_task("D-01", ROUND2_SPANS)], mapping)
        with self.assertRaises(ValueError):
            script.main(self.args())
        self.write_inputs([ls_task("D-01", ROUND1_SPANS)],
                          [ls_task("D-01", ROUND2_SPANS, extra={"predictions": [{"result": []}]})], mapping)
        with self.assertRaises(ValueError):
            script.main(self.args(out="out_v2"))


if __name__ == "__main__":
    unittest.main()
