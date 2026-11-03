"""Tests for T1-PIPE-ABS (package A6): abstention variants, statistics, selection and the frozen run."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest import mock

import numpy as np

from src.evaluation import t1_abstain as A
from src.evaluation import t1_pipeline as P

ROOT = Path(__file__).resolve().parents[1]
RUN_DIR = ROOT / "data/processed/evaluation/sprint04/t1_abstain_20261103_v1"


def _item(level, systems, system=None):
    """Fake resolved span: ``systems`` are the contender systems, ``system`` the T1-PIPE span system."""
    if system is None:
        system = next(iter(systems)) if len(set(systems)) == 1 else P.UNKNOWN_SPAN_SYSTEM
    return {"start": 0, "end": 1, "label": "X", "surface": "x", "resolved_level": level, "system": system,
            "decision": None, "candidates": [SimpleNamespace(system=s) for s in systems]}


def _predict(items, variant):
    with mock.patch.object(A.C, "resolve_items", return_value=items):
        return A.abstain_predict(None, "", [], variant)


class AbstainRulesTest(unittest.TestCase):
    ward_homonym = _item("ward", ["cu", "moi"])

    def test_variants_are_at_most_three_and_defined(self):
        self.assertLessEqual(len(A.VARIANTS), 3)
        self.assertEqual(set(A.VARIANTS), set(A.VARIANT_DEFINITIONS))
        self.assertEqual(set(A.VARIANTS), set(A.VARIANT_REASONS))

    def test_no_variant_is_plain_pipe(self):
        items = [self.ward_homonym, _item("district", ["cu"]), _item("province", ["cu"])]
        label, trace = _predict(items, None)
        self.assertEqual(label, "cu")
        self.assertEqual(trace["reason"], "")

    def test_ward_homonym_decides_the_verdict(self):
        # old district + old province + ambiguous ward: cu if the ward is old, Lai if new -> abstain
        items = [self.ward_homonym, _item("district", ["cu"]), _item("province", ["cu"])]
        label, trace = _predict(items, A.ABS_WARD)
        self.assertEqual((label, trace["reason"]), (P.ABSTAIN, A.HOMONYM_WARD))
        self.assertEqual(trace["base"], "cu")  # the T1-PIPE answer is kept in the trace

    def test_ward_homonym_that_does_not_decide_is_answered(self):
        # cu district + moi province already give Lai whatever the ward is
        items = [self.ward_homonym, _item("district", ["cu"]), _item("province", ["moi"])]
        self.assertEqual(_predict(items, A.ABS_WARD)[0], "Lai")
        # ABS-ANY does not look at dependence
        self.assertEqual(_predict(items, A.ABS_ANY)[1]["reason"], A.HOMONYM_ANY)

    def test_abs_any_covers_district_and_province_homonyms(self):
        items = [_item("ward", ["moi"]), _item("province", ["cu", "moi"])]
        label, trace = _predict(items, A.ABS_ANY)
        self.assertEqual((label, trace["reason"]), (P.ABSTAIN, A.HOMONYM_ANY))
        self.assertEqual(_predict(items, A.ABS_WARD)[0], "moi")  # not a ward homonym

    def test_ward_dist_needs_an_old_district(self):
        with_district = [self.ward_homonym, _item("district", ["cu"]), _item("province", ["cu"])]
        self.assertEqual(_predict(with_district, A.ABS_WARD_DIST)[1]["reason"], A.HOMONYM_WARD_DIST)
        two_level = [self.ward_homonym, _item("province", ["moi"])]
        self.assertEqual(_predict(two_level, A.ABS_WARD_DIST)[0], "moi")  # kept: no district in the string
        self.assertEqual(_predict(two_level, A.ABS_WARD)[0], P.ABSTAIN)   # ward would flip moi -> Lai

    def test_base_abstention_is_not_relabelled(self):
        label, trace = _predict([self.ward_homonym], A.ABS_WARD)
        self.assertEqual((label, trace["reason"]), (P.ABSTAIN, A.BASE_ABSTAIN))

    def test_unknown_variant_rejected(self):
        with self.assertRaises(ValueError):
            A.abstain_predict(None, "", [], "ABS-NOPE")

    def test_variants_only_add_abstentions(self):
        cases = [[self.ward_homonym, _item("district", ["cu"]), _item("province", ["cu"])],
                 [_item("ward", ["moi"]), _item("province", ["moi"])], [_item("province", ["cu", "moi"])], []]
        for items in cases:
            base = _predict(items, None)[0]
            for variant in A.VARIANTS:
                label = _predict(items, variant)[0]
                self.assertIn(label, (base, P.ABSTAIN))


class StatisticsTest(unittest.TestCase):
    def test_silent_rate_coverage_accepted_accuracy(self):
        gold = ["cu", "cu", "moi", "Lai"]
        predicted = ["cu", "moi", P.ABSTAIN, "Lai"]
        units = P.to_units(gold, predicted)
        self.assertAlmostEqual(A.silent_error_rate_stat(units), 0.25)
        self.assertAlmostEqual(A.coverage_stat(units), 0.75)
        self.assertAlmostEqual(A.accepted_accuracy_stat(units), 2 / 3)
        metrics = P.t1_metrics(gold, predicted)
        self.assertEqual(A.silent_errors(metrics), 1)
        self.assertEqual(A.silent_errors_by_class(gold, predicted), {"cu": 1, "moi": 0, "Lai": 0})

    def test_all_abstained_accepted_accuracy_is_nan(self):
        units = P.to_units(["cu"], [P.ABSTAIN])
        self.assertTrue(np.isnan(A.accepted_accuracy_stat(units)))
        self.assertEqual(A.silent_error_rate_stat(units), 0.0)


def _info(gold, predicted):
    return {"metrics": P.t1_metrics(gold, predicted), "silent_by_class": A.silent_errors_by_class(gold, predicted)}


class SelectionTest(unittest.TestCase):
    gold = ["cu", "cu", "Lai", "Lai"]
    base = _info(gold, ["cu", "moi", "cu", "Lai"])

    def test_highest_accepted_accuracy_then_coverage(self):
        low = _info(self.gold, ["cu", "moi", P.ABSTAIN, "Lai"])
        high = _info(self.gold, ["cu", P.ABSTAIN, P.ABSTAIN, "Lai"])
        chosen, trials = A.select_variant({"ABS-WARD": low, "ABS-ANY": high}, self.base)
        self.assertEqual(chosen, "ABS-ANY")
        self.assertTrue(all(t["admissible"] for t in trials))

    def test_variant_that_does_not_reduce_errors_is_not_admissible(self):
        chosen, trials = A.select_variant({"ABS-WARD": self.base}, self.base)
        self.assertEqual(chosen, "NONE")
        self.assertFalse(trials[0]["admissible"])

    def test_no_class_increase_guard(self):
        worse = _info(self.gold, ["moi", "moi", P.ABSTAIN, P.ABSTAIN])  # fewer total, but cu errors up
        chosen, trials = A.select_variant({"ABS-WARD": worse}, self.base)
        self.assertEqual(chosen, "NONE")
        self.assertFalse(trials[0]["no_class_increase"])


class FrozenRunTest(unittest.TestCase):
    def setUp(self):
        if not (RUN_DIR / "run_manifest.json").exists():
            self.skipTest("A6 run directory not present")
        self.manifest = json.loads((RUN_DIR / "run_manifest.json").read_text(encoding="utf-8"))

    def test_declared_before_scoring_fields(self):
        for key in ("candidate_variants", "selection_rule", "selection_trials", "selected_variant",
                    "improvement_criterion"):
            self.assertIn(key, self.manifest)
        self.assertEqual(self.manifest["status"], "COMPLETE")
        self.assertLessEqual(len(self.manifest["candidate_variants"]), 3)

    def test_reproduction_checks_all_agree(self):
        checks = {k: v for k, v in self.manifest["reproduction_checks"].items() if "agree" in v}
        self.assertTrue(checks)
        for name, value in checks.items():
            self.assertEqual(value["agree"], value["n"], name)

    def test_output_hashes_match(self):
        import hashlib
        for name, info in self.manifest["outputs"].items():
            digest = hashlib.sha256((RUN_DIR / name).read_bytes()).hexdigest()
            self.assertEqual(digest, info["sha256"], name)

    def test_predictions_carry_no_text_or_gold(self):
        rows = [json.loads(line) for line in (RUN_DIR / "predictions.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), self.manifest["outputs"]["predictions.jsonl"]["rows"])
        for row in rows:
            self.assertEqual(set(row) - {"reason", "pipe_prediction"},
                             {"dataset", "key", "span_source", "system", "predicted_system"})
        abstained = [r for r in rows if r["system"] == "T1-PIPE-ABS" and r["predicted_system"] == P.ABSTAIN]
        self.assertTrue(all(r["reason"] for r in abstained))

    def test_abstention_never_adds_an_answer(self):
        rows = [json.loads(line) for line in (RUN_DIR / "predictions.jsonl").read_text(encoding="utf-8").splitlines()]
        for row in rows:
            if row["system"] == "T1-PIPE-ABS":
                self.assertIn(row["predicted_system"], (row["pipe_prediction"], P.ABSTAIN))


if __name__ == "__main__":
    unittest.main()
