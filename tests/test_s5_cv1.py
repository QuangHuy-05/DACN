import unittest

from src.evaluation.s5_cv1 import (
    accuracy, coverage, criteria, h2_applies, h2_outcome, informative, narrowing_gain, score_rows, single_key,
)

NONE = {"answered": 0, "key": None, "set_keys": [], "set_size": 0, "source": ""}


def single(key):
    return {"answered": 1, "key": list(key), "set_keys": [], "set_size": 0, "source": "STREET"}


def sets(*keys):
    return {"answered": 0, "key": None, "set_keys": [list(k) for k in keys], "set_size": len(keys), "source": "X3B_SET"}


def row(ds, cluster, base, h1, final=None, h2=False, gold=("a",), k=6):
    return {"dataset": ds, "cluster": cluster, "base": base, "h1": h1, "final": final or h1, "h2": h2,
            "gold": list(gold), "k": k}


class Cv1HelpersTest(unittest.TestCase):
    def test_single_key_and_information(self):
        self.assertEqual(single_key(single(("a",))), ["a"])
        self.assertEqual(single_key(sets(("a",))), ["a"])
        self.assertIsNone(single_key(sets(("a",), ("b",))))
        self.assertFalse(informative(NONE))
        self.assertTrue(informative(sets(("a",), ("b",))))

    def test_h2_rule(self):
        ev = {("a",), ("b",), ("c",), ("d",)}
        self.assertTrue(h2_applies(ev, 6))
        self.assertFalse(h2_applies(ev, 4))  # equals all candidates
        self.assertFalse(h2_applies({("a",), ("b",), ("c",)}, 6))
        out = h2_outcome(ev)
        self.assertEqual((out["answered"], out["set_size"]), (0, 4))
        self.assertAlmostEqual(narrowing_gain(8, 4), 1.0)

    def test_score_rows_counts(self):
        rows = [
            row("x", "c1", NONE, single(("a",))),                    # new correct single
            row("x", "c2", NONE, single(("b",))),                    # new wrong single
            row("x", "c3", NONE, sets(("a",), ("b",))),              # new set hit
            row("x", "c4", NONE, NONE, final=h2_outcome({("a",), ("b",), ("c",), ("d",)}), h2=True),
            row("x", "c5", single(("a",)), single(("a",))),          # unchanged
        ]
        for r in rows:
            r["h1"] = r["h1"]
        m = score_rows(rows, with_ci=False)
        self.assertEqual(m["h1"]["gained"], 3)
        self.assertEqual((m["h1"]["new_single"], m["h1"]["new_single_correct"]), (2, 1))
        self.assertEqual((m["h1"]["new_set23"], m["h1"]["new_set23_hit"]), (1, 1))
        self.assertEqual((m["h2"]["gained"], m["h2"]["hit"]), (1, 1))
        self.assertAlmostEqual(m["h2"]["g_mean"], 0.5849625, places=5)
        self.assertEqual(m["coverage_before"]["informative"], 1)
        self.assertEqual(m["coverage_after_h1_h2"]["informative"], 5)
        self.assertEqual(m["lost_information"], 0)
        self.assertEqual(accuracy(rows, "final")["single"], 3)
        self.assertEqual(coverage(rows, "h1")["informative"], 4)

    def test_criteria_verdicts(self):
        good = {"accuracy_before": {"accuracy": 0.9}, "accuracy_after": {"accuracy": 0.895}}
        bad = {"accuracy_before": {"accuracy": 0.9}, "accuracy_after": {"accuracy": 0.8}}
        pooled = {"h1": {"new_single_rate": 0.95, "new_set23_rate": 0.96, "gained": 40, "gain_clusters": 12},
                  "h2": {"hit_rate": 0.9, "gained": 40, "gain_clusters": 12}}
        v = criteria({"s": good}, pooled)
        self.assertEqual((v["H1"], v["H2"]), ("SUPPORTED_ON_DEV", "NEGATIVE"))
        self.assertEqual(criteria({"s": bad}, pooled)["H1"], "NEGATIVE")
        pooled["h1"]["gained"] = 29
        self.assertEqual(criteria({"s": good}, pooled)["H1"], "NEGATIVE")


if __name__ == "__main__":
    unittest.main()
