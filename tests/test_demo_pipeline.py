"""Tests for the minimal demo (src/demo/pipeline.py, scripts/77_demo_address.py).

Pure-function tests use a tiny hand-made edge table; the end-to-end tests run HEUR-JW
on two rows of Data 06/07 and are skipped if the locked resources are absent.
"""

from __future__ import annotations

import csv
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from contextlib import redirect_stderr, redirect_stdout

from src.demo import pipeline as D
from src.evaluation import t2_lookup as L

REPO = Path(__file__).resolve().parents[1]
DATA07 = REPO / "data/processed/benchmark/07_bidirectional_pairs_verified.csv"
DATA06 = REPO / "data/processed/benchmark/06_hybrid_addresses_600.csv"
RESOURCES_PRESENT = all((REPO / p).exists() for p in (
    D.T2_GAZETTEER_DIR / "manifest.json", D.LOCKED_CONFIG_DIR / "heur-jw" / "model_config.json", DATA07, DATA06))


def make_table() -> L.T2Table:
    """Old units: X (-> N1 and N2, a split), Y (-> N1 only); new N1 receives X and Y (a merge)."""
    def edge(old_id, new_id, ward, new_ward, relation, form, row):
        return L.make_edge(old_id, new_id, "Tỉnh Cũ", "Huyện A", ward, "Tỉnh Mới", new_ward, f"0000{row}",
                           relation, form, row)

    edges = [
        edge("o_x", "n_1", "Phường X", "Phường N1", "M/M-N", "Tách — nhập chủ yếu", 1),
        edge("o_x", "n_2", "Phường X", "Phường N2", "M/M-N", "Tách — một phần", 2),
        edge("o_y", "n_1", "Phường Y", "Phường N1", "B/N-1", "Hợp nhất toàn bộ", 3),
        edge("o_z", "n_3", "Phường Z", "Phường N3", "C/1-1", "Hợp nhất toàn bộ", 4),
    ]
    return L.T2Table(edges)


class InputAndWarningTests(unittest.TestCase):
    def test_validate_input_strips_and_refuses_bad_input(self) -> None:
        self.assertEqual(D.validate_input("  12 Phố A  "), "12 Phố A")
        for bad in ("", "   ", None, "x" * (D.MAX_INPUT_CHARS + 1)):
            with self.assertRaises(D.DemoError) as caught:
                D.validate_input(bad)
            self.assertEqual(caught.exception.code, D.EXIT_BAD_INPUT)

    def test_warnings_flag_ambiguity_and_do_not_pick(self) -> None:
        t2 = {"status": "OK", "readings": [{"assumption": "hệ mới", "direction": L.NEW_TO_OLD, "status": "AMBIGUOUS",
                                            "candidate_count": 3, "missing_fields": []}]}
        warnings = D.build_warnings("moi", {"province": "p", "district": "", "ward": "w"}, [], t2, default=False)
        self.assertIn("AMBIGUOUS", [w["code"] for w in warnings])
        self.assertTrue(any("không chọn im lặng" in w["message"] for w in warnings))

    def test_ambiguity_warning_quotes_the_measured_error_of_its_own_direction(self) -> None:
        def warn(direction: str) -> str:
            t2 = {"status": "OK", "readings": [{"assumption": "a", "direction": direction, "status": "AMBIGUOUS",
                                                "candidate_count": 2, "missing_fields": []}]}
            return D.build_warnings("cu", {}, [], t2, False)[0]["message"]

        self.assertIn("21/600", warn(L.OLD_TO_NEW))
        self.assertNotIn("554/600", warn(L.OLD_TO_NEW))
        self.assertIn("554/600", warn(L.NEW_TO_OLD))

    def test_missing_fields_are_warned(self) -> None:
        reading = {"assumption": "a", "direction": L.OLD_TO_NEW, "status": "NO_MATCH", "candidate_count": 0,
                   "missing_fields": ["province", "district", "ward"]}
        codes = {w["code"] for w in D.build_warnings("cu", {}, [], {"status": "OK", "readings": [reading]}, False)}
        self.assertTrue({"NO_MATCH", "MISSING_WARD", "MISSING_PROVINCE", "MISSING_DISTRICT"} <= codes)

    def test_warnings_for_mixed_undetermined_and_homonym(self) -> None:
        empty = {"status": "NO_DIRECTION", "readings": []}
        self.assertIn("T1_UNDETERMINED", [w["code"] for w in D.build_warnings("khong_ro", {}, [], empty, False)])
        lai = D.build_warnings("Lai", {}, ["C"], {"status": "OK", "readings": []}, default=True)
        self.assertEqual({"MIXED_SYSTEM", "DEFAULT_NOT_APPLIED"}, {w["code"] for w in lai})
        self.assertIn("HOMONYM", [w["code"] for w in D.build_warnings("cu", {}, ["A", "D"], empty, False)])


class T2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.table = make_table()
        cls.fields_old_x = {"province": "Tỉnh Cũ", "district": "Huyện A", "ward": "Phường X"}
        cls.fields_new_1 = {"province": "Tỉnh Mới", "district": "", "ward": "Phường N1"}

    def test_old_to_new_unique(self) -> None:
        out = D.run_t2(self.table, "cu", {"province": "Tỉnh Cũ", "district": "Huyện A", "ward": "Phường Z"})
        reading = out["readings"][0]
        self.assertEqual((reading["status"], reading["candidate_count"], reading["ambiguous"]), ("UNIQUE", 1, False))
        self.assertEqual(reading["candidates"][0]["new_ward_code"], "00004")

    def test_ambiguous_old_unit_returns_all_candidates_and_no_default(self) -> None:
        reading = D.run_t2(self.table, "cu", self.fields_old_x)["readings"][0]
        self.assertTrue(reading["ambiguous"])
        self.assertEqual(reading["candidate_count"], 2)
        self.assertEqual(reading["reason_code"], "AMBIGUOUS")
        self.assertIsNone(reading["default_suggestion"])  # no silent pick

    def test_default_suggestion_only_when_requested_and_labelled(self) -> None:
        reading = D.run_t2(self.table, "cu", self.fields_old_x, default=True)["readings"][0]
        suggestion = reading["default_suggestion"]
        self.assertIsNotNone(suggestion)
        self.assertIn("CHƯA XÁC MINH", suggestion["note"])
        self.assertEqual(reading["candidate_count"], 2)  # the list is still complete

    def test_new_to_old_ambiguous_keeps_every_source(self) -> None:
        out = D.run_t2(self.table, "moi", self.fields_new_1)
        reading = out["readings"][0]
        self.assertEqual(reading["direction"], L.NEW_TO_OLD)
        self.assertTrue(reading["ambiguous"])
        self.assertEqual({c["ward"] for c in reading["candidates"]}, {"Phường X", "Phường Y"})
        self.assertIsNone(reading["default_suggestion"])
        # Old codes are unverified and never exported.
        self.assertTrue(all(c["new_ward_code"] == "" for c in reading["candidates"]))

    def test_no_match_is_reported_not_guessed(self) -> None:
        reading = D.run_t2(self.table, "cu", {"province": "Tỉnh Cũ", "district": "Huyện A", "ward": "Phường Lạ"})["readings"][0]
        self.assertEqual((reading["status"], reading["candidate_count"]), ("NO_MATCH", 0))
        self.assertIsNone(reading["default_suggestion"])

    def test_hybrid_returns_both_readings_and_never_a_default(self) -> None:
        out = D.run_t2(self.table, "Lai", self.fields_new_1, default=True)
        self.assertEqual(len(out["readings"]), 2)
        self.assertTrue(all(r["default_suggestion"] is None for r in out["readings"]))
        self.assertEqual({r["direction"] for r in out["readings"]}, {L.OLD_TO_NEW, "kiem_tra_hop_le_he_moi"})

    def test_undetermined_system_has_no_t2(self) -> None:
        self.assertEqual(D.run_t2(self.table, "khong_ro", self.fields_new_1)["status"], "NO_DIRECTION")

    def test_format_text_marks_ambiguity_and_limits(self) -> None:
        t2 = D.run_t2(self.table, "moi", self.fields_new_1)
        report = {
            "input": "Phường N1, Tỉnh Mới", "t0": {"model": "HEUR-JW", "spans": []},
            "t1": {"method": "T1-PIPE", "system": "moi", "per_span": []},
            "situation": {"tags": ["B"], "basis": "x"}, "t2_fields": self.fields_new_1, "t2": t2,
            "warnings": D.build_warnings("moi", self.fields_new_1, ["B"], t2, False), "limits": list(D.LIMITS),
        }
        text = D.format_text(report)
        self.assertIn("[AMBIGUOUS]", text)
        self.assertIn("CẢNH BÁO [AMBIGUOUS]", text)
        self.assertIn("GIỚI HẠN", text)
        self.assertNotIn("gợi ý:", text)  # no default unless requested
        self.assertEqual(json.loads(D.format_json(report))["t2"]["readings"][0]["candidate_count"], 2)


class CrfRefusalTests(unittest.TestCase):
    def _fake_repo(self, root: Path, runtime: bool = True, checkpoint_ok: bool = True) -> None:
        config_path = root / D.CRF_CONFIG
        config_path.parent.mkdir(parents=True)
        files = {"checkpoint": root / "m" / "model.crfsuite", "metadata": root / "m" / "meta.json"}
        files["checkpoint"].parent.mkdir(parents=True)
        files["checkpoint"].write_bytes(b"checkpoint")
        files["metadata"].write_bytes(b"{}")
        resources = {name: {"path": str(path.relative_to(root).as_posix()), "sha256": D.sha256_file(path)}
                     for name, path in files.items()}
        if not checkpoint_ok:
            resources["checkpoint"]["sha256"] = "0" * 64
        config_path.write_text(json.dumps({"resources": resources, "adapter_kwargs": {}}), encoding="utf-8")
        if runtime:
            (root / D.CRF_RUNTIME).parent.mkdir(parents=True)
            (root / D.CRF_RUNTIME).write_text("", encoding="utf-8")

    def test_missing_runtime_is_refused_without_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self._fake_repo(Path(tmp), runtime=False)
            calls = []
            with self.assertRaises(D.DemoError) as caught:
                D.crf_spans(Path(tmp), "x", runner=lambda *a, **k: calls.append(a))
            self.assertEqual(caught.exception.code, D.EXIT_CRF_RUNTIME_MISSING)
            self.assertIn("không tự đổi sang heur", caught.exception.message)
            self.assertEqual(calls, [])

    def test_missing_config_checkpoint_or_hash_mismatch_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / D.CRF_RUNTIME).parent.mkdir(parents=True)
            (root / D.CRF_RUNTIME).write_text("", encoding="utf-8")
            with self.assertRaises(D.DemoError) as no_config:
                D.check_crf_resources(root)
            self.assertEqual(no_config.exception.code, D.EXIT_CRF_CHECKPOINT_MISSING)
        with tempfile.TemporaryDirectory() as tmp:
            self._fake_repo(Path(tmp), checkpoint_ok=False)
            with self.assertRaises(D.DemoError) as mismatch:
                D.check_crf_resources(Path(tmp))
            self.assertEqual(mismatch.exception.code, D.EXIT_CRF_CHECKPOINT_MISSING)
            self.assertIn("SHA-256", mismatch.exception.message)
        with tempfile.TemporaryDirectory() as tmp:
            self._fake_repo(Path(tmp))
            (Path(tmp) / "m" / "model.crfsuite").unlink()
            with self.assertRaises(D.DemoError) as missing:
                D.check_crf_resources(Path(tmp))
            self.assertEqual(missing.exception.code, D.EXIT_CRF_CHECKPOINT_MISSING)

    def test_worker_output_and_failure_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self._fake_repo(Path(tmp))
            seen = {}

            def ok_runner(command, **kwargs):
                seen["input"] = kwargs["input"]
                return SimpleNamespace(returncode=0, stdout=json.dumps({"spans": [{"start": 0, "end": 2, "label": "SoNha",
                                                                                   "text": "12"}]}), stderr="")

            spans = D.crf_spans(Path(tmp), "12 Phố A", runner=ok_runner)
            self.assertEqual(spans[0]["label"], "SoNha")
            self.assertEqual(json.loads(seen["input"]), {"text": "12 Phố A"})  # only the string is sent

            def bad_runner(command, **kwargs):
                return SimpleNamespace(returncode=1, stdout="", stderr="Traceback\nboom")

            with self.assertRaises(D.DemoError) as caught:
                D.crf_spans(Path(tmp), "12", runner=bad_runner)
            self.assertEqual(caught.exception.code, D.EXIT_CRF_WORKER_FAILED)

            def garbage_runner(command, **kwargs):
                return SimpleNamespace(returncode=0, stdout="not json", stderr="")

            with self.assertRaises(D.DemoError):
                D.crf_spans(Path(tmp), "12", runner=garbage_runner)

    def test_run_refuses_crf_before_loading_resources(self) -> None:
        # The temp repo has no gazetteer: reaching load_resources would raise EXIT_RESOURCE_MISSING instead.
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(D.DemoError) as caught:
                D.run(Path(tmp), "12 Phố A, Hà Nội", D.T0_CRF)
            self.assertEqual(caught.exception.code, D.EXIT_CRF_RUNTIME_MISSING)

    def test_cli_exit_code_when_crf_is_missing(self) -> None:
        spec = importlib.util.spec_from_file_location("demo_cli", REPO / "scripts" / "77_demo_address.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = module.main(["12 Phố A, Hà Nội", "--t0", "crf", "--repo", tmp])
        self.assertEqual(code, D.EXIT_CRF_RUNTIME_MISSING)
        self.assertEqual(out.getvalue(), "")  # nothing printed as if a result existed
        self.assertIn("LỖI", err.getvalue())

    def test_module_has_no_heavy_module_level_imports(self) -> None:
        source = (REPO / "src" / "demo" / "pipeline.py").read_text(encoding="utf-8")
        header = source.split("class DemoError")[0]
        for name in ("import torch", "import pycrfsuite", "import numpy", "import pandas", "from src.evaluation"):
            self.assertNotIn(name, header)


def _csv_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


@unittest.skipUnless(RESOURCES_PRESENT, "locked gazetteer / HEUR-JW config / Data 06-07 not present")
class EndToEndHeurTests(unittest.TestCase):
    """HEUR-JW end to end on two real rows (text only; Data 06/07 metadata is read only to pin provenance)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.resources = D.load_resources(REPO)

    def run_text(self, text: str, default: bool = False) -> dict:
        spans = D.heur_spans(self.resources.heur, text)
        return D.analyze(self.resources, text, D.T0_HEUR, spans, default)

    def test_data07_new_address_is_ambiguous_and_not_silently_resolved(self) -> None:
        row = next(r for r in _csv_rows(DATA07) if r["ID_Node"] == "node:11675985421")
        report = self.run_text(row["DiaChi_Moi"])
        reading = report["t2"]["readings"][0]
        self.assertEqual(report["t1"]["system"], "moi")
        self.assertEqual(reading["direction"], L.NEW_TO_OLD)
        self.assertTrue(reading["ambiguous"])
        self.assertGreater(reading["candidate_count"], 1)
        self.assertIsNone(reading["default_suggestion"])
        # The true old unit stays visible among the candidates.
        self.assertIn("Phường Hàng Mã", {c["ward"] for c in reading["candidates"]})
        self.assertIn("AMBIGUOUS", [w["code"] for w in report["warnings"]])

    def test_data06_hybrid_string_reports_both_readings(self) -> None:
        row = _csv_rows(DATA06)[1]  # file line 3: Phường Quế Võ, Thị xã Quế Võ, Bắc Ninh
        self.assertIn("Phường Quế Võ", row["ChuoiDiaChi"])
        report = self.run_text(row["ChuoiDiaChi"], default=True)
        self.assertEqual(report["t1"]["system"], "Lai")
        self.assertIn("C", report["situation"]["tags"])
        statuses = {r["assumption"]: r["status"] for r in report["t2"]["readings"]}
        self.assertEqual(len(statuses), 2)
        self.assertTrue(all(r["default_suggestion"] is None for r in report["t2"]["readings"]))
        self.assertIn("MIXED_SYSTEM", [w["code"] for w in report["warnings"]])

    def test_old_address_lists_candidates_in_old_to_new_direction(self) -> None:
        row = next(r for r in _csv_rows(DATA07) if r["ID_Node"] == "way:1216036378")
        report = self.run_text(row["DiaChi_Cu"])
        reading = report["t2"]["readings"][0]
        self.assertEqual((report["t1"]["system"], reading["direction"]), ("cu", L.OLD_TO_NEW))
        self.assertTrue(reading["ambiguous"])
        self.assertIn("Phường Ba Đình", {c["ward"] for c in reading["candidates"]})

    def test_t1_pipe_on_heur_spans_equals_locked_heur_t1(self) -> None:
        """The demo's T1-PIPE must not change HEUR-JW's own T1 (checked on 120 real strings; all 1.800 agreed when measured)."""
        from src.evaluation import t1_pipeline as P

        texts = [r["DiaChi_Cu"] for r in _csv_rows(DATA07)[:30]] + [r["DiaChi_Moi"] for r in _csv_rows(DATA07)[300:330]]
        texts += [r["ChuoiDiaChi"] for r in _csv_rows(DATA06)[:60]]
        for text in texts:
            spans = D.heur_spans(self.resources.heur, text)
            self.assertEqual(D.predict_t1(self.resources.heur, text, spans)[0], P.heur_predict(self.resources.heur, text), text)

    def test_report_contains_only_text_derived_fields(self) -> None:
        report = self.run_text("12C, Phố Hàng Cót, Phường Hàng Mã, Quận Hoàn Kiếm, Hà Nội")
        for forbidden in ("GT_", "LoaiAnhXa", "KieuLai", "HeQuyChieu", "gold"):
            self.assertNotIn(forbidden, json.dumps(report, ensure_ascii=False))


CRF_RUNTIME_USABLE = (REPO / D.CRF_RUNTIME).exists()


@unittest.skipUnless(RESOURCES_PRESENT and CRF_RUNTIME_USABLE, "CRF runtime not present")
class EndToEndCrfTests(unittest.TestCase):
    def test_cli_crf_in_child_process(self) -> None:
        text = "12C, Phố Hàng Cót, Phường Hoàn Kiếm, Thành phố Hà Nội"
        completed = subprocess.run(
            [sys.executable, str(REPO / "scripts" / "77_demo_address.py"), text, "--t0", "crf", "--json"],
            capture_output=True, text=True, encoding="utf-8", cwd=str(REPO), timeout=300)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual(report["t0"]["model"], "CRF-INDEP")
        self.assertEqual(report["t1"]["system"], "moi")


if __name__ == "__main__":
    unittest.main()
