import re
import unittest
from pathlib import Path

from src.evaluation import s5_g1_bld as G

REPO = Path(__file__).resolve().parents[1]


def feat(ds, rid, counts, lengths=None, cluster="c", keys=None):
    keys = keys or [[f"k{i}"] for i in range(len(counts))]
    return {"dataset": ds, "row_id": rid, "cluster": cluster, "set_keys": keys, "counts": counts,
            "lengths": lengths or [100.0] * len(counts)}


class LiftRuleTest(unittest.TestCase):
    def test_threshold_and_total(self):
        self.assertEqual(G.decide_row(feat("a", "1", [16, 4]), 0.80), 0)      # 0.80, total 20
        self.assertIsNone(G.decide_row(feat("a", "1", [15, 4]), 0.80))        # total 19
        self.assertIsNone(G.decide_row(feat("a", "1", [15, 5]), 0.80))        # 0.75 < 0.80
        self.assertEqual(G.decide_row(feat("a", "1", [15, 5]), 0.75), 0)

    def test_tie_not_lifted(self):
        self.assertIsNone(G.decide_row(feat("a", "1", [10, 10]), 0.50))

    def test_norm_uses_length(self):
        f = feat("a", "1", [30, 30], lengths=[100.0, 400.0])
        self.assertIsNone(G.decide_row(f, 0.80))
        self.assertEqual(G.decide_row(f, 0.80, "norm"), 0)  # density 30 vs 7.5 -> 0.8

    def test_theta_none_lifts_nothing(self):
        self.assertEqual(G.lifted_rows([feat("a", "1", [20, 0])], None), [])


class SelectThetaTest(unittest.TestCase):
    def make(self, n_good, n_bad, counts):
        feats, labels = [], {}
        for i in range(n_good + n_bad):
            f = feat("t", str(i), counts, keys=[["x"], ["y"]])
            feats.append(f)
            labels[("t", str(i))] = ["x"] if i < n_good else ["y"]
        return feats, labels

    def test_smallest_theta_meeting_both(self):
        feats, labels = self.make(20, 0, [30, 0])
        theta, trace = G.select_theta(feats, labels)
        self.assertEqual(theta, 0.70)
        self.assertEqual(len(trace), 5)

    def test_precision_floor(self):
        feats, labels = self.make(10, 5, [30, 0])  # 0.667 precision everywhere
        self.assertIsNone(G.select_theta(feats, labels)[0])

    def test_min_rows(self):
        feats, labels = self.make(9, 0, [30, 0])
        self.assertIsNone(G.select_theta(feats, labels)[0])

    def test_heldout_label_missing_raises(self):
        feats = [feat("held", "1", [30, 0], keys=[["x"], ["y"]])] * 12
        with self.assertRaises(KeyError):
            G.select_theta(feats, {})


class MetricTest(unittest.TestCase):
    def test_wilson(self):
        low = G.wilson_lower(90, 100)
        self.assertTrue(0.83 < low < 0.86)
        self.assertIsNone(G.wilson_lower(0, 0))

    def test_bootstrap_deterministic(self):
        rows = [{"dataset": "a", "cluster": str(i % 4)} for i in range(8)]
        ok = [True] * 7 + [False]
        self.assertEqual(G.cluster_bootstrap_accuracy(rows, ok, b=200), G.cluster_bootstrap_accuracy(rows, ok, b=200))

    def test_score_source_and_criteria(self):
        rows = [{"dataset": "a", "row_id": str(i)} for i in range(6)]
        base = {("a", "0"): {"answered": 1, "key": ["p"]}, ("a", "1"): {"answered": 1, "key": ["q"]}}
        for i in range(2, 6):
            base[("a", str(i))] = {"answered": 0, "key": None}
        labels = {("a", str(i)): ["p"] for i in range(6)}
        lifted = [{"dataset": "a", "row_id": "2", "cluster": "c", "top_key": ["p"]},
                  {"dataset": "a", "row_id": "3", "cluster": "c", "top_key": ["z"]}]
        s = G.score_source(rows, base, labels, lifted)
        self.assertEqual((s["base_single"], s["base_correct"], s["lifted"], s["lifted_correct"]), (2, 1, 2, 1))
        self.assertEqual(s["acc_base"], 0.5)
        self.assertEqual(s["acc_new"], 0.5)
        good = {"lifted": 40, "lifted_correct": 38}
        self.assertEqual(G.evaluate_criteria(good, {"a": {"drop": 0.0}})["status"], "SUPPORTED_ON_DEV")
        bad_c3 = {"lifted": 40, "lifted_correct": 36}  # 4 wrong > 3.6
        self.assertFalse(G.evaluate_criteria(bad_c3, {"a": {"drop": 0.0}})["BLD-C3"])
        self.assertEqual(G.evaluate_criteria(good, {"a": {"drop": 0.02}})["status"], "NEGATIVE")
        self.assertFalse(G.evaluate_criteria({"lifted": 20, "lifted_correct": 20}, {})["BLD-C2"])


class NoLabelLeakTest(unittest.TestCase):
    def test_feature_stage_does_not_touch_gold(self):
        text = (REPO / "scripts/131_g1_bld.py").read_text(encoding="utf-8")
        body = text.split("def build_features")[1].split("# ----", 1)[0]
        self.assertNotRegex(body, r"gold|load_labels|SCORED_ROWS")

    def test_decide_loads_only_training_labels(self):
        text = (REPO / "scripts/131_g1_bld.py").read_text(encoding="utf-8")
        body = text.split("def decide")[1].split("# ----", 1)[0]
        self.assertIn("load_labels(train_sources)", body)
        self.assertNotIn("load_labels(G.SOURCES)", body)
        self.assertTrue(re.search(r"train_sources = \[s for s in G.SOURCES if s != held\]", body))


if __name__ == "__main__":
    unittest.main()
