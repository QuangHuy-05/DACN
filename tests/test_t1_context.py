"""Tests for T1-PIPE-CTX (package A1): rules, selection, oracle spans and the frozen run."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
import tempfile
import unittest

from src.evaluation import t1_context as C
from src.evaluation import t1_pipeline as P

ROOT = Path(__file__).resolve().parents[1]
HEUR_CONFIG = ROOT / P.LOCKED_HEUR_CONFIG
RUN_DIR = ROOT / "data/processed/evaluation/sprint04/t1_context_20261021_v1"


def _metrics(cu, moi, lai, macro=0.5):
    return {"accuracy": 0.5, "macro_f1": macro,
            "per_class": {"cu": {"recall": cu, "support": 1}, "moi": {"recall": moi, "support": 1},
                          "Lai": {"recall": lai, "support": 1}}}


class SelectionTest(unittest.TestCase):
    def test_variants_are_few_and_known(self):
        self.assertLessEqual(len(C.VARIANTS), 4)
        for rules in C.VARIANTS.values():
            self.assertTrue(rules and set(rules) <= set(C.RULES))

    def test_guard_on_cu_and_moi_then_lai_recall(self):
        base = _metrics(0.8, 0.5, 0.3)
        chosen, trials = C.select_variant({
            "CTX-V1": _metrics(0.8, 0.5, 0.4),
            "CTX-V2": _metrics(0.7, 0.9, 0.9),   # loses cu recall -> not admissible
            "CTX-V3": _metrics(0.8, 0.6, 0.4, macro=0.6),
        }, base)
        self.assertEqual(chosen, "CTX-V3")  # Lai recall tie, higher macro-F1
        self.assertFalse(next(t for t in trials if t["variant"] == "CTX-V2")["admissible"])

    def test_fewest_rules_breaks_full_tie(self):
        base = _metrics(0.8, 0.5, 0.3)
        chosen, _ = C.select_variant({"CTX-V3": _metrics(0.8, 0.5, 0.4), "CTX-V1": _metrics(0.8, 0.5, 0.4)}, base)
        self.assertEqual(chosen, "CTX-V1")

    def test_no_admissible_variant_keeps_pipe(self):
        chosen, _ = C.select_variant({"CTX-V1": _metrics(0.1, 0.5, 1.0)}, _metrics(0.8, 0.5, 0.3))
        self.assertEqual(chosen, "NONE")


class OracleSpanTest(unittest.TestCase):
    def test_right_to_left_and_missing_fields(self):
        text = "5, Phố A, Phường X, Quận X, Hà Nội"
        spans = C.oracle_spans(text, "Hà Nội", "Quận X", "Phường X")
        self.assertEqual([text[s["start"]:s["end"]] for s in spans], ["Phường X", "Quận X", "Hà Nội"])
        self.assertEqual([s["label"] for s in spans], ["PhuongXa", "QuanHuyen", "TinhThanh"])
        spans = C.oracle_spans(text, "Hà Nội", "", "Phường Y")
        self.assertEqual([s["label"] for s in spans], ["TinhThanh"])


@unittest.skipUnless(HEUR_CONFIG.exists(), "locked HEUR-JW config missing")
class ContextRuleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.heur = P.load_locked_heur(ROOT)
        cls.index = C.ContextIndex(cls.heur)

    def predict(self, text, rules):
        spans = [s.to_dict() for s in self.heur.parse_spans(text).spans]
        pipe = P.pipe_predict(self.heur, text, spans)[0]
        label, trace = C.ctx_predict(self.heur, self.index, text, spans, rules)
        self.assertTrue(C.pipe_items_check(self.heur, text, spans))
        self.assertEqual(trace["base"], pipe)
        return pipe, label, trace

    def test_no_rule_equals_t1_pipe(self):
        for text in ("72, Phố Đồng Kỵ 3, Phường Đồng Kỵ, Thành phố Từ Sơn, Bắc Ninh",
                     "Phố Đồng Kỵ 3, Phường Đồng Nguyên, Thành phố Từ Sơn, Bắc Ninh"):
            pipe, label, trace = self.predict(text, ())
            self.assertEqual(label, pipe)
            self.assertEqual(trace["fired"], [])

    def test_unknown_rule_rejected(self):
        with self.assertRaises(ValueError):
            C.ctx_predict(self.heur, self.index, "Phường A, Hà Nội", [], ("R_GUESS",))

    def test_r_prov_old_district_under_new_province(self):
        # Huyện Tiểu Cần was in Trà Vinh; its territory is now in Vĩnh Long.
        pipe, label, trace = self.predict("Trần Hưng Đạo, Xã Tiểu Cần, Huyện Tiểu Cần, Tỉnh Vĩnh Long", (C.R_PROV,))
        self.assertEqual(pipe, "moi")
        self.assertEqual((label, trace["fired"]), ("Lai", [C.R_PROV]))

    def test_r_prov_keeps_consistent_old_address(self):
        _, label, trace = self.predict("72, Phố Đồng Kỵ 3, Phường Đồng Kỵ, Thành phố Từ Sơn, Bắc Ninh",
                                       C.VARIANTS["CTX-V3"])
        self.assertEqual(label, "cu")
        self.assertEqual(trace["fired"], [])

    def test_r_shape_two_level_homonym(self):
        pipe, label, trace = self.predict("1224, Đường Quang Trung, Phường Bồng Lai, Tỉnh Bắc Ninh", (C.R_SHAPE,))
        self.assertEqual(pipe, P.ABSTAIN)
        self.assertEqual((label, trace["fired"]), ("moi", [C.R_SHAPE]))

    def test_r_homonym_prefers_mixed_reading(self):
        text = "Phố Đồng Kỵ 3, Phường Đồng Nguyên, Thành phố Từ Sơn, Bắc Ninh"
        pipe, label, trace = self.predict(text, (C.R_HOMONYM,))
        self.assertEqual(pipe, "cu")
        self.assertEqual((label, trace["fired"]), ("Lai", [C.R_HOMONYM]))
        # R_SHAPE alone never fires when a district is written.
        self.assertEqual(self.predict(text, (C.R_SHAPE,))[1], "cu")


class ScriptGuardTest(unittest.TestCase):
    def test_refuses_existing_and_protected_dirs(self):
        m85 = importlib.import_module("scripts.85_run_t1_context")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                m85.guard_output_dir(Path(tmp))
        with self.assertRaises(ValueError):
            m85.guard_output_dir(ROOT / m85.WP2_RUN / "ctx")
        with self.assertRaises(ValueError):
            m85.guard_output_dir(ROOT / m85.SETS_DIR)


@unittest.skipUnless((RUN_DIR / "run_manifest.json").exists(), "A1 run directory missing")
class FrozenRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((RUN_DIR / "run_manifest.json").read_text(encoding="utf-8"))

    def test_selection_declared_on_dev_only(self):
        m = self.manifest
        self.assertEqual(m["status"], "COMPLETE")
        self.assertIn(m["selected_variant"], [*m["candidate_variants"], "NONE"])
        self.assertTrue(m["selection_set"].startswith("t1_synth_dev"))
        self.assertLessEqual(m["declared_at"], m["finished_at"])
        self.assertEqual({t["variant"] for t in m["selection_trials"]}, set(m["candidate_variants"]))

    def test_reproduction_checks_all_agree(self):
        for name, value in self.manifest["reproduction_checks"].items():
            if "agree" in value:
                self.assertEqual(value["agree"], value["n"], name)

    def test_output_hashes(self):
        for name, info in self.manifest["outputs"].items():
            self.assertEqual(P.sha256_file(RUN_DIR / name), info["sha256"], name)


if __name__ == "__main__":
    unittest.main()
