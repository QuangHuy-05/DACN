"""Synthetic-only tests for C1 step (1)."""
import csv
import importlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.evaluation.t2_lookup import T2Table, make_edge

S = importlib.import_module("scripts.118_run_t2_c1_vcb")


class TestC1Vcb(unittest.TestCase):
    def test_prepare_row_ids_schema_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            path = base / "vcb_transcription.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=S.COLUMNS[1:-1])
                writer.writeheader()
                for page in (1, 2):
                    writer.writerow(dict(source="VCB", page=page, stt=page,
                                         unit_name="SYNTHETIC", old_text="SYNTHETIC_OLD",
                                         new_text="SYNTHETIC_NEW"))
            with patch.object(S, "TRANSCRIPTION_SHA_PREFIX", S.sha256(path)[:8]):
                result = S.prepare_candidates(base)
                frozen = (base / "candidates.csv").read_bytes()
                with self.assertRaises(FileExistsError):
                    S.prepare_candidates(base)
                self.assertEqual(frozen, (base / "candidates.csv").read_bytes())
            with (base / "candidates.csv").open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                self.assertEqual(reader.fieldnames, S.COLUMNS)
                rows = list(reader)
            self.assertEqual([r["row_id"] for r in rows], ["vcb_p01_r001", "vcb_p02_r002"])
            self.assertEqual(result["total_rows"], 2)
            self.assertTrue(all(r["extraction_method"] == "AI_VISUAL_TRANSCRIPTION" for r in rows))

    def test_reject_hash_before_creating_output(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base / "vcb_transcription.csv").write_text("synthetic", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                S.prepare_candidates(base)
            self.assertFalse((base / "candidates.csv").exists())

    def test_counts_project_only_new_text_and_never_parse_gold(self):
        table = T2Table([make_edge("old1", "new1", "Tỉnh Giả Lập", "Huyện Giả Lập",
                                  "Xã Cũ A", "Tỉnh Giả Lập", "Xã Mới A", "TEST01",
                                  "C/1-1", "synthetic", 1)])
        text = "thôn Tổng Hợp, xã Mới A, tỉnh Giả Lập"
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            path = base / "candidates.csv"
            # No old_text column at all: counting must work without it.
            with path.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["new_text"])
                writer.writerow([text])
            with patch.object(S.pd, "read_csv", wraps=S.pd.read_csv) as read, \
                    patch.object(S.T2Table, "load", return_value=table), \
                    patch.object(S.K, "parse_old_gold", side_effect=AssertionError("gold access")), \
                    patch.object(S.K, "parse_address", wraps=S.K.parse_address) as parse:
                result = S.label_free_counts(base)
                self.assertEqual(read.call_args.kwargs["usecols"], ["new_text"])
                self.assertTrue(all(call.kwargs == {"old": False} for call in parse.call_args_list))
            self.assertEqual(result["single_candidate"], 1)
            self.assertEqual(result["new_unit_types"]["xã"], 1)
            self.assertEqual(result["without_street"], 1)
            self.assertEqual(result["new_provinces_matched"], 1)
            frozen = (base / "label_free_counts.json").read_bytes()
            with self.assertRaises(FileExistsError):
                S.label_free_counts(base)
            self.assertEqual(frozen, (base / "label_free_counts.json").read_bytes())

    def test_counts_unmatched_and_multiple_candidates(self):
        edges = [make_edge(f"old{i}", "new1", "Tỉnh Giả Lập", "Huyện Giả Lập",
                           f"Xã Cũ {i}", "Tỉnh Giả Lập", "Phường Mới A", "TEST01",
                           "B/N-1", "synthetic", i) for i in (1, 2)]
        result = S.count_new_texts([
            "12 đường Tổng Hợp, phường Mới A, tỉnh Giả Lập",
            "xã Chưa Khớp, tỉnh Giả Lập", "SYNTHETIC_UNPARSED",
        ], T2Table(edges))
        self.assertEqual(result["parsed_new_ward"], 2)
        self.assertEqual(result["new_ward_not_in_table"], 1)
        self.assertEqual(result["estimated_main_upper_bound"], 1)
        self.assertEqual(result["estimated_main_with_street"], 1)
        self.assertEqual(result["clusters_all_rows"], 3)


class TestC1FrozenAnswers(unittest.TestCase):
    def test_inference_reader_does_not_require_old_text(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "candidates.csv"
            path.write_text("row_id,new_text\nr1,SYNTHETIC_NEW\n", encoding="utf-8-sig")
            with patch.object(S.pd, "read_csv", wraps=S.pd.read_csv) as read:
                self.assertEqual(S.read_inference_rows(path), [{"row_id": "r1", "new_text": "SYNTHETIC_NEW"}])
            self.assertEqual(read.call_args.kwargs["usecols"], ["row_id", "new_text"])

    def test_answer_input_preparation_never_parses_old_text(self):
        from types import SimpleNamespace
        from collections import Counter
        a24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
        runner = SimpleNamespace(ax=SimpleNamespace(base=SimpleNamespace(table=object(), snapshot=[])),
                                 uni={}, a17_log=Counter())
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base/"candidates.csv").write_text("row_id,new_text\nr1,SYNTHETIC_NEW\n", encoding="utf-8-sig")
            with patch.object(a24.S104, "match_new_a19", return_value=([], "NO_NEW_WARD", "", "", "")), \
                    patch.object(a24.S95.R, "build_reverse_street_index", return_value={}), \
                    patch.object(S.K, "parse_old_gold", side_effect=AssertionError("gold read")), \
                    patch.object(S.K, "parse_address", wraps=S.K.parse_address) as parse:
                S.load_c1_inputs(runner, a24, base)
                self.assertTrue(parse.call_args_list)
                self.assertTrue(all(c.kwargs == {"old": False} for c in parse.call_args_list))
            self.assertEqual(runner.tb, [{"row_id": "r1", "new_text": "SYNTHETIC_NEW"}])

    def test_answers_refuse_overwrite_before_loading_inputs(self):
        for filename in ("frozen_outcomes_without_gold.json", "label_free_counts_systems.json"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as folder:
                base = Path(folder)
                target = base / filename
                target.write_text("FROZEN", encoding="utf-8")
                with patch.object(S, "read_inference_rows", side_effect=AssertionError("input read")):
                    with self.assertRaises(FileExistsError):
                        S.answers_only(base)
                self.assertEqual(target.read_text(encoding="utf-8"), "FROZEN")

    def test_checklist_all_declared_answers_and_random_others(self):
        rows = [{"row_id": f"r{i:03d}", "systems": {
            "PRIMARY": {"answered": int(i == 0), "set_size": int(i == 1)},
            "DEFAULT-MAIN": {"answered": int(i == 2), "set_size": 0}}} for i in range(40)]
        result = S.select_check_rows(rows)
        self.assertEqual(result, S.select_check_rows(rows))
        self.assertEqual(len(result), 23)
        self.assertEqual({r["row_id"] for r in result if r["why"] != "RANDOM_OTHER"}, {"r000", "r001", "r002"})

    def test_blind_card_whitelists_fields_and_exports_four_columns(self):
        row = dict(row_id="synthetic_1", source="SYNTHETIC", page="1", stt="1",
                   unit_name="SYNTHETIC", old_text="SYNTHETIC_OLD", new_text="SYNTHETIC_NEW",
                   systems={"PRIMARY": "SECRET_SYSTEM_ANSWER"}, answer_cid="SECRET_CID")
        card = S.render_blind_card(row, "SYNTHETIC_GOLD", "img/synthetic.png", 1)
        html = S.blind_html([card], 1, "synthetic")
        self.assertNotIn("SECRET_SYSTEM_ANSWER", html)
        self.assertNotIn("SECRET_CID", html)
        self.assertNotIn("PRIMARY", html)
        self.assertIn('[["row_id","verdict","corrected_text","note"]]', html)
        self.assertIn('r.c||""', html)
        self.assertIn("c1_gold_check_result.csv", html)
        self.assertIn('id="c_synthetic_1"', html)
        self.assertIn("SYNTHETIC_GOLD", html)
        self.assertIn("SYNTHETIC_NEW", html)

    def test_gold_check_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base/"gold_check_v1").mkdir()
            with self.assertRaises(FileExistsError):
                S.prepare_gold_check(base)


class TestC1Scoring(unittest.TestCase):
    def test_score_hash_gate_and_existing_output_stop_before_recompute(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            for name in S.SCORE_HASHES:
                (base / name).write_text("SYNTHETIC", encoding="utf-8")
            out = base / "out"
            with patch.object(S, "recompute_answers", side_effect=AssertionError("inference read")):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    S.score(base, out)
                self.assertFalse(out.exists())
                out.mkdir()
                with self.assertRaises(FileExistsError):
                    S.score(base, out)
            hashes = {name: S.sha256(base / name) for name in S.SCORE_HASHES}
            with patch.object(S, "SCORE_HASHES", hashes):
                self.assertEqual(S.verify_score_inputs(base, base / "new"), hashes)
                (base / "check_rows.csv").write_text("CHANGED", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "check_rows.csv"):
                    S.verify_score_inputs(base, base / "new")

    def test_recompute_gate_compares_all_fields_and_row_order(self):
        import json
        rows = [{"row_id": "r1", "systems": {"PRIMARY": {
            "key": ("SYNTHETIC", "A", "B"), "set_keys": (), "source": "STREET"}}}]
        stored = json.loads(json.dumps({"rows": rows}))
        S.verify_recomputed(stored, rows)
        rows[0]["systems"]["PRIMARY"]["source"] = "PLACE"
        with self.assertRaisesRegex(ValueError, "DIFFER"):
            S.verify_recomputed(stored, rows)

    def test_mismatched_answers_stop_before_check_result_or_gold_read(self):
        import json
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            manifest = base / "a24.json"
            manifest.write_text(json.dumps({"dev_frozen": {"synthetic": True}}), encoding="utf-8")
            (base / "frozen_outcomes_without_gold.json").write_text(json.dumps(dict(
                rows=[], dev_frozen={"synthetic": True}, a24_manifest_sha256=S.sha256(manifest))), encoding="utf-8")
            with patch.object(S, "verify_score_inputs", return_value={}), \
                    patch.object(S, "A24_MANIFEST", manifest), \
                    patch.object(S, "C1_STREETS", base), \
                    patch.object(S, "recompute_answers", return_value=(None, [{"row_id": "different"}], {}, {})), \
                    patch.object(S, "validate_score_check", side_effect=AssertionError("check result read")):
                for name in ("streets.csv", "build_report.json"):
                    (base / name).touch()
                with self.assertRaisesRegex(ValueError, "DIFFER"):
                    S.score(base, base / "out")
                self.assertFalse((base / "out").exists())

    def test_check_result_coverage_duplicates_and_verdicts(self):
        rows = [{"row_id": "r1", "systems": {"PRIMARY": {"answered": 1, "set_size": 0}}}]
        check = S.select_check_rows(rows)
        result = [dict(row_id="r1", verdict="DUNG", corrected_text="", note="SYNTHETIC")]
        def read(path):
            return check if path.name == "check_rows.csv" else result
        self.assertEqual(S.validate_score_check(Path("synthetic"), rows, read), set())
        result.append(dict(result[0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            S.validate_score_check(Path("synthetic"), rows, read)
        result.pop()
        for verdict in ("", "SAI"):
            result[0]["verdict"] = verdict
            with self.assertRaisesRegex(ValueError, "pending/SAI"):
                S.validate_score_check(Path("synthetic"), rows, read)
        result[0]["verdict"] = "KHONG_RO"
        self.assertEqual(S.validate_score_check(Path("synthetic"), rows, read), {"r1"})
        result[0]["row_id"] = "r2"
        with self.assertRaisesRegex(ValueError, "cover"):
            S.validate_score_check(Path("synthetic"), rows, read)

    def test_plus_s1_preserves_information_and_counts_wrong_singleton(self):
        rows = [dict(answered=0, correct=0, silent=0, set_size=1, set_hit=hit,
                     set_cids=["TEST"], cluster=f"c{hit}") for hit in (0, 1)]
        promoted = S.primary_plus_s1(rows)
        self.assertEqual(sum(r["answered"] for r in promoted), 2)
        self.assertEqual(sum(r["correct"] for r in promoted), 1)
        self.assertEqual(sum(r["silent"] for r in promoted), 1)
        self.assertTrue(all(r["set_size"] == 0 and r["set_hit"] == 0 for r in promoted))
        self.assertTrue(all(r["set_size"] == 1 for r in rows))

    def test_summarize_uses_multi_set_only_ci_and_includes_s1_in_coverage(self):
        from types import SimpleNamespace
        a24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
        units_seen = []
        def ci(records):
            units_seen.append(records)
            n = sum(r["answered"] for r in records)
            rate = sum(r["correct"] for r in records) / n if n else None
            return dict(accepted_accuracy_ci_low=rate, accepted_accuracy_ci_high=rate)
        runner = SimpleNamespace(ax=SimpleNamespace(base=SimpleNamespace(accepted_ci=ci)))
        records = [dict(answered=1, correct=1, silent=0, set_size=0, set_hit=0, cluster="c1"),
                   dict(answered=0, correct=0, silent=0, set_size=2, set_hit=0, cluster="c1"),
                   dict(answered=0, correct=0, silent=0, set_size=1, set_hit=1, cluster="c2"),
                   dict(answered=0, correct=0, silent=0, set_size=0, set_hit=0, cluster="c2")]
        summary = S.summarize_score(a24, runner, records, "PRIMARY", "main")
        self.assertEqual(summary["informative_coverage"], .75)
        self.assertEqual(summary["informative_coverage_excl_set1"], .5)
        self.assertEqual((summary["set_hit_rate"], summary["set_hit_ci_high"]), (0, 0))
        self.assertEqual(sum(r["correct"] for r in units_seen[1]), 0)

    def test_criteria_boundaries_and_c4_error_budget(self):
        primary = dict(answered=150, accepted_accuracy=.9, accepted_ci_low=.8, accepted_ci_high=1,
                       set_hit_rate=.95, set_hit_ci_low=.9, set_hit_ci_high=1, informative_coverage=.45,
                       informative_coverage_excl_set1=.4, set1_rows=10, set1_hits=9)
        comparison = dict(delta_info_rows=20, p_info_rows=.049, delta_correct=10, delta_errors=1)
        criteria = {r["criterion"]: r for r in S.score_criteria(primary, comparison)}
        self.assertTrue(all(criteria[c]["verdict"] == "PASS" for c in ("C1", "C2", "C3", "C4", "C5")))
        comparison["delta_errors"] = 2
        primary["answered"] = 149
        criteria = {r["criterion"]: r for r in S.score_criteria(primary, comparison)}
        self.assertEqual(criteria["C1"]["verdict"], "PASS (UNDERPOWERED)")
        self.assertEqual(criteria["C4"]["verdict"], "FAIL (UNDERPOWERED)")
        self.assertEqual(criteria["C5"]["verdict"], "UNDERPOWERED")
        self.assertEqual(criteria["C3-S1"]["verdict"], "DESCRIPTIVE")

    def test_overlap_includes_a24_and_requires_all_sources(self):
        from types import SimpleNamespace
        a24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            for name in ("a15", "tb", "a19", "a24"):
                (base / name).touch()
            fake = SimpleNamespace(A15_CANDIDATES=base/"a15", TB729_CANDIDATES=base/"tb",
                A19_CANDIDATES=base/"a19", CANDIDATES=base/"a24",
                used_external_sites_a24=lambda table: {("TEST_OLD", "1", "synthetic")}, S104=a24.S104)
            parsed = SimpleNamespace(house="12", street="SYNTHETIC")
            with patch.object(S, "read_inference_rows", return_value=[{"new_text": "SYNTHETIC"}]), \
                    patch.object(S.K, "new_query", return_value=(object(), parsed)), \
                    patch.object(a24.S104, "match_new_a19", return_value=([], "", "", "", "TEST_A24")):
                sites = S.used_sites_c1(fake, object())
            self.assertIn(("TEST_A24", S.K.house_key("12"), S.K.street_cmp_key("SYNTHETIC")), sites)
            (base/"a24").unlink()
            with self.assertRaises(FileNotFoundError):
                S.used_sites_c1(fake, object())


if __name__ == "__main__":
    unittest.main()
