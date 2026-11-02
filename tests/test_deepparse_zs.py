"""Package A5: DP-ZS-FT lock, gate path, coverage and scoring checks; no model is loaded, all fixtures are synthetic."""

import importlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from src.evaluation import frozen_reliability as fr
from src.evaluation.adapters.deepparse_adapter import SUPPORTED_LABELS
from src.evaluation.schema import SPAN11_LABELS, CharacterSpan, SpanModelOutput
from src.modeling.resources import validate_resource_lock

m87 = importlib.import_module("scripts.87_run_deepparse_zs")
TEXT = "12 Duong Mau, Quan 9"
COMPONENTS = [["12", "StreetNumber"], ["duong", "StreetName"], ["mau", "StreetName"],
              ["quan", "Municipality"], ["9", "Municipality"]]
APPROVAL = "synthetic-decision#1"
LOCKED_ADAPTER = "src.evaluation.adapters.deepparse_locked_adapter.LockedDeepparseFastTextAdapter"


def row(text=TEXT, components=COMPONENTS, sample_id="s"):
    from src.evaluation.adapters.deepparse_adapter import map_native_output
    try:
        spans, log = map_native_output(text, components)
    except ValueError as error:
        return {"sample_id": sample_id, "raw_text": text, "spans": [], "abstain": True, "error": str(error),
                "trace": {"alignment": "REJECTED"}, "raw_output": {"native_tokens": components}}
    return {"sample_id": sample_id, "raw_text": text, "spans": [s.to_dict() for s in spans], "abstain": not spans,
            "error": None, "trace": {"alignment": "ORDERED_EXACT_ROUND_TRIP", "mapping_log": log},
            "raw_output": {"native_tokens": components}}


class MeasureTests(unittest.TestCase):
    def test_unsupported_gold_is_ignored_in_support5_and_fn_in_full11(self):
        gold = {"sample_id": "s", "text": TEXT, "address_system": None,
                "spans": [{"start": 0, "end": 2, "label": "SoNha"}, {"start": 3, "end": 12, "label": "Ngo/Hem"}]}
        output = SpanModelOutput("s", TEXT, [CharacterSpan(0, 2, "SoNha", "12")])
        units = fr.build_units([output], [gold], [])
        labels = list(SPAN11_LABELS)
        support, exact5 = m87.restrict_counts(units["by_label"], labels, list(SUPPORTED_LABELS))
        full, exact11 = m87.restrict_counts(units["by_label"], labels, labels)
        self.assertEqual(support.sum(axis=0).tolist(), [1, 0, 0])
        self.assertEqual(full.sum(axis=0).tolist(), [1, 0, 1])
        self.assertEqual((int(exact5[0]), int(exact11[0])), (1, 0))
        np.testing.assert_array_equal(full, units["totals"])


class AlignmentTests(unittest.TestCase):
    def test_rejected_sample_counts_as_uncovered(self):
        good = row()
        bad = row("9 A,B", [["9", "StreetNumber"], ["ab", "StreetName"]])
        summary = m87.alignment_summary([good, bad])
        self.assertEqual((summary["aligned_samples"], summary["rejected_samples"]), (1, 1))
        self.assertEqual((summary["raw_tokens"], summary["aligned_tokens"]), (8, 5))
        self.assertEqual(summary["token_alignment_coverage"], 5 / 8)
        self.assertEqual(summary["mapped_tokens"], 3)  # "Quan 9" has no diacritic prefix, so it stays unmapped
        self.assertEqual(summary["token_mapped_share"], 3 / 8)
        self.assertEqual(summary["native_tag_tokens"]["StreetName"], 3)
        self.assertEqual(sum(summary["rejection_errors"].values()), 1)

    def test_stored_spans_must_follow_raw_tags(self):
        good = row()
        self.assertEqual(m87.remap_mismatches([good]), [])
        changed = json.loads(json.dumps(good))
        changed["spans"][0]["label"] = "TenDuong"
        self.assertEqual(m87.remap_mismatches([changed]), ["s"])


class LockCase(unittest.TestCase):
    def cache(self, root: Path) -> Path:
        cache = root / "cache"
        (cache / "m").mkdir(parents=True)
        embedding = cache / m87.EMBEDDING_FILE
        embedding.write_bytes(b"embedding")
        weights = cache / "m/model.safetensors"
        weights.write_bytes(b"weights")
        ref = cache / m87.HF_MODEL_DIR / "refs" / "main"
        ref.parent.mkdir(parents=True)
        ref.write_text(m87.HF_REVISION, encoding="utf-8")
        for name, value in (("WEIGHTS_SHA256", m87.sha256_file(weights)), ("EMBEDDING_SHA256", m87.sha256_file(embedding))):
            patcher = patch.object(m87, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        return cache

    def set_status(self, lock_path: Path, component: str, status: str) -> None:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        lock["components"][component]["license_status"] = status
        lock_path.write_text(json.dumps(lock), encoding="utf-8")


class LockTests(LockCase):
    def test_new_lock_passes_the_unchanged_gate_and_pending_still_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            lock_path = m87.write_lock(self.cache(root), root / "out", APPROVAL)
            lock = validate_resource_lock(lock_path, "DP-FT-FT")
            self.assertEqual(lock["approval_ref"], APPROVAL)
            for component in ("base_checkpoint", "embedding"):
                self.set_status(lock_path, component, "PENDING")
                with self.assertRaisesRegex(ValueError, f"RESOURCE_EVIDENCE_PENDING:{component}"):
                    validate_resource_lock(lock_path, "DP-FT-FT")
                self.set_status(lock_path, component, "CLEARED")

    def test_lock_is_not_overwritten_and_partial_download_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cache = self.cache(root)
            m87.write_lock(cache, root / "out", APPROVAL)
            with self.assertRaises(FileExistsError):
                m87.write_lock(cache, root / "out", APPROVAL)
            (cache / "cc.fr.300.bin.gz").write_bytes(b"x")
            with self.assertRaisesRegex(ValueError, "unfinished"):
                m87.write_lock(cache, root / "out2", APPROVAL)

    def test_unaudited_embedding_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cache = self.cache(root)
            (cache / m87.EMBEDDING_FILE).write_bytes(b"another embedding")
            with self.assertRaisesRegex(ValueError, "Embedding hash"):
                m87.write_lock(cache, root / "out", APPROVAL)
            self.assertFalse((root / "out").exists())

    def test_other_hub_commit_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cache = self.cache(root)
            (cache / m87.HF_MODEL_DIR / "refs" / "main").write_text("0" * 40, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "license-reviewed commit"):
                m87.write_lock(cache, root / "out", APPROVAL)

    def test_lock_stage_requires_an_approval_reference(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cache = self.cache(root)
            with patch("sys.stderr"), self.assertRaises(SystemExit) as caught:
                m87.main(["lock", "--output", str(root / "out"), "--cache-dir", str(cache)])
            self.assertEqual(caught.exception.code, 2)
            with self.assertRaisesRegex(ValueError, "owner decision"):
                m87.write_lock(cache, root / "out", "  ")
            self.assertFalse((root / "out").exists())


class FakeGatedAdapter:
    """Stands for the locked adapter without deepparse: only the lock check of the real gate runs."""

    calls: list[Path] = []

    def __init__(self, lock_path):
        FakeGatedAdapter.calls.append(Path(lock_path))
        validate_resource_lock(Path(lock_path), "DP-FT-FT")
        self.parser = SimpleNamespace(version="synthetic")

    def parse_spans(self, text, sample_id):
        return SpanModelOutput(sample_id, text, raw_output={"parser_raw_address": text, "native_tokens": COMPONENTS})


class InferGateTests(LockCase):
    def run_infer(self, out: Path, work: Path) -> None:
        samples = [{"sample_id": "s", "text": TEXT}]
        freeze = SimpleNamespace(stdout="synthetic==1\n")
        with patch(LOCKED_ADAPTER, FakeGatedAdapter), patch.object(m87, "load_test_samples", return_value=(samples, "0" * 64)), \
                patch.object(m87.subprocess, "run", return_value=freeze):
            m87.infer(out, work)

    def test_pending_lock_stops_infer_before_any_work_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            out, work = root / "out", root / "work"
            lock_path = m87.write_lock(self.cache(root), out, APPROVAL)
            self.set_status(lock_path, "base_checkpoint", "PENDING")
            FakeGatedAdapter.calls.clear()
            with self.assertRaisesRegex(ValueError, "RESOURCE_EVIDENCE_PENDING"):
                self.run_infer(out, work)
            self.assertEqual(FakeGatedAdapter.calls, [lock_path])
            self.assertFalse(work.exists())
            self.assertFalse((out / "run_manifest.json").exists())

    def test_cleared_lock_declares_the_run_through_the_locked_adapter(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            out, work = root / "out", root / "work"
            lock_path = m87.write_lock(self.cache(root), out, APPROVAL)
            FakeGatedAdapter.calls.clear()
            self.run_infer(out, work)
            self.assertEqual(FakeGatedAdapter.calls, [lock_path])
            manifest = json.loads((out / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "DECLARED_BEFORE_SCORING")
            self.assertEqual(manifest["inputs_sha256"][m87.LOCK_NAME], m87.sha256_file(lock_path))
            self.assertTrue((work / "raw_native.jsonl").is_file())


class ScoreFixtureTests(unittest.TestCase):
    """Small synthetic run: gold, frozen baseline files and published scores are all stand-ins."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out, self.work = self.root / "out", self.root / "work"
        self.out.mkdir()
        self.work.mkdir()
        rows = [{**row(sample_id=f"s{i}"), "status": "ok"} for i in range(4)]
        self.golds = [{"sample_id": r["sample_id"], "text": TEXT, "address_system": None,
                       "spans": [{"start": 0, "end": 2, "label": "SoNha"}, {"start": 3, "end": 12, "label": "TenDuong"},
                                 {"start": 14, "end": 20, "label": "QuanHuyen"}]} for r in rows]
        self.write_predictions(rows)
        self.paths = {}
        for name in m87.BASELINES:
            path = self.root / f"{name}.jsonl"
            lines = [{"sample_id": g["sample_id"], "raw_text": TEXT, "spans": [
                {"start": s["start"], "end": s["end"], "label": s["label"], "text": TEXT[s["start"]:s["end"]],
                 "system": "khong_xac_dinh"} for s in g["spans"]]} for g in self.golds]
            path.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
            self.paths[name] = path
        (self.root / "test_benchmark_t0.jsonl").write_text("{}\n", encoding="utf-8")

    def write_predictions(self, rows) -> None:
        path = self.work / "predictions.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        (self.work / "raw_native.jsonl").write_text("{}\n", encoding="utf-8")
        manifest = {"status": "DECLARED_BEFORE_SCORING", "code_sha256": {}, "work_files": {
            name: {"sha256": m87.sha256_file(self.work / name)} for name in ("raw_native.jsonl", "predictions.jsonl")}}
        (self.out / "run_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    def score(self, published=(1.0, 1.0, 1.0)):
        with patch.object(fr, "test_prediction_paths", return_value=dict(self.paths)), \
                patch.object(fr, "verify_frozen_hashes", return_value={}), \
                patch.object(fr, "load_gold", return_value=(self.golds, [])), \
                patch.object(fr, "PUBLISHED_T0", {name: published for name in m87.BASELINES}), \
                patch.object(fr, "CORPUS_DIR", self.root), patch.object(fr, "N_RESAMPLES", 20):
            return m87.score(self.out, self.work)

    def test_score_completes_on_a_consistent_run(self):
        scores = self.score()
        self.assertEqual(scores["full11|HEUR-JW"], 1.0)
        self.assertEqual(scores["full11|DP-ZS-FT"], 0.8)  # tp 8, fp 0, fn 4: unprefixed "Quan 9" stays unmapped
        manifest = json.loads((self.out / "run_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "COMPLETE")
        self.assertTrue((self.out / "tables/system_metrics.csv").is_file())

    def test_score_stops_when_a_prediction_differs_from_raw_tags(self):
        rows = [{**row(sample_id=f"s{i}"), "status": "ok"} for i in range(4)]
        rows[0]["spans"][0]["label"] = "TenDuong"
        self.write_predictions(rows)
        with self.assertRaisesRegex(ValueError, "raw native tags"):
            self.score()
        self.assertFalse((self.out / "metrics.json").exists())

    def test_score_stops_when_a_published_baseline_is_not_reproduced(self):
        with self.assertRaisesRegex(ValueError, "published T0 score"):
            self.score(published=(0.9, 0.9, 0.9))
        self.assertFalse((self.out / "metrics.json").exists())


class InputTests(unittest.TestCase):
    def test_inference_input_is_text_only_and_matches_release(self):
        samples, digest = m87.load_test_samples()
        self.assertEqual(len(samples), 100)
        self.assertEqual(len(digest), 64)
        self.assertTrue(all(set(sample) == {"sample_id", "text"} for sample in samples))


if __name__ == "__main__":
    unittest.main()
