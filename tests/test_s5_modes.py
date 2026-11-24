"""Pure-function tests for the three-mode comparison (no data files)."""
import unittest

from src.evaluation import s5_modes as M


def single(key):
    return {"answered": 1, "key": key, "set_keys": [], "set_size": 0, "source": "X"}


def setout(keys):
    return {"answered": 0, "key": None, "set_keys": keys, "set_size": len(keys), "source": "H2_SET45"}


EMPTY = {"answered": 0, "key": None, "set_keys": [], "set_size": 0, "source": "NONE"}
A, B, C, D = ["t", "q", "a"], ["t", "q", "b"], ["t", "q", "c"], ["t", "q", "d"]


def cv(base, h1, final, h2, attempted):
    return {"base": base, "h1": h1, "final": final, "h2": h2, "h1_attempted": attempted}


class MergeTests(unittest.TestCase):
    def test_fill_never_overwrites_information(self):
        self.assertEqual(M.fill(single(A), single(B)), single(A))
        self.assertEqual(M.fill(setout([A, B]), single(C)), setout([A, B]))
        self.assertEqual(M.fill(EMPTY, single(C)), single(C))
        self.assertEqual(M.fill(EMPTY, EMPTY), EMPTY)

    def test_existing_answer_survives_all_modes(self):
        row = cv(single(A), single(A), single(A), False, False)
        out = M.build_modes(row, B)
        self.assertTrue(all(out[m] == single(A) for m in M.MODES))

    def test_m1_excludes_h1_dependent_h2(self):
        h2 = setout([A, B, C, D])
        out = M.build_modes(cv(EMPTY, EMPTY, h2, True, True), None)
        self.assertEqual(out["M1"], EMPTY)
        self.assertEqual(out["M2"], h2)
        self.assertEqual(M.build_modes(cv(EMPTY, EMPTY, h2, True, False), None)["M1"], h2)

    def test_m1_ignores_h1_gain(self):
        out = M.build_modes(cv(EMPTY, single(A), single(A), False, True), None)
        self.assertEqual((out["M1"], out["M2"]), (EMPTY, single(A)))

    def test_vrag_only_fills_rows_still_empty_in_m2(self):
        filled = cv(EMPTY, single(A), single(A), False, True)
        self.assertEqual(M.build_modes(filled, B)["M3"], single(A))
        out = M.build_modes(cv(EMPTY, EMPTY, EMPTY, False, False), B)
        self.assertEqual(out["M3"]["source"], "V_RAG")
        self.assertEqual(out["M2"], EMPTY)


class SummaryTests(unittest.TestCase):
    rows = [
        {"dataset": "a15", "cluster": "1", "k": 8, "gold": A, "modes": {"M1": single(A)}},
        {"dataset": "a15", "cluster": "2", "k": 8, "gold": A, "modes": {"M1": single(B)}},
        {"dataset": "a15", "cluster": "3", "k": 8, "gold": A, "modes": {"M1": setout([A, B, C, D])}},
        {"dataset": "a15", "cluster": "4", "k": 8, "gold": A, "modes": {"M1": setout([B, C])}},
        {"dataset": "a15", "cluster": "5", "k": 8, "gold": A, "modes": {"M1": EMPTY}},
    ]

    def test_counts(self):
        s = M.summarize(self.rows, "M1", with_ci=False)
        self.assertEqual((s["informative"], s["single"], s["correct"], s["wrong"]), (4, 2, 1, 1))
        self.assertEqual((s["sets"], s["set_hits"]), (2, 1))
        self.assertEqual(s["U"], 1 - 9)
        self.assertAlmostEqual(s["g_mean"], 1.5)  # log2(8/4)=1, log2(8/2)=2

    def test_one_ward_set_counts_as_single(self):
        o = {"answered": 0, "key": None, "set_keys": [A], "set_size": 1, "source": "S"}
        row = {"dataset": "a15", "cluster": "1", "k": 3, "gold": A, "modes": {"M1": o}}
        s = M.summarize([row], "M1", with_ci=False)
        self.assertEqual((s["single"], s["correct"], s["sets"]), (1, 1, 0))


class SelectionTests(unittest.TestCase):
    def test_highest_coverage_among_eligible(self):
        s = {"M1": {"coverage": .60, "spread": .02, "eligible": True},
             "M2": {"coverage": .65, "spread": .05, "eligible": True},
             "M3": {"coverage": .70, "spread": .09, "eligible": False}}
        self.assertEqual(M.select_mode(s)["selected"], "M2")

    def test_tie_picks_smaller_spread(self):
        s = {"M1": {"coverage": .600, "spread": .02, "eligible": True},
             "M2": {"coverage": .605, "spread": .05, "eligible": True},
             "M3": {"coverage": .40, "spread": .01, "eligible": True}}
        r = M.select_mode(s)
        self.assertEqual((r["selected"], r["reason"]), ("M1", "COVERAGE_TIE_SMALLER_SPREAD"))

    def test_none_eligible_reports_m1(self):
        s = {m: {"coverage": .5, "spread": .1, "eligible": False} for m in M.MODES}
        self.assertEqual(M.select_mode(s), {"selected": "M1", "reason": "NONE_ELIGIBLE"})

    def test_conditions(self):
        by = {s: {"accuracy": .90} for s in M.SOURCES}
        res = {"by_source": by, "pooled": {"set_hit_rate": .96}, "meta": {"prediction": [.86, .95]}}
        self.assertTrue(M.conditions(res)["eligible"])
        by["a15"]["accuracy"] = .87
        self.assertFalse(M.conditions(res)["C1_every_source_accuracy"])
        by["a15"]["accuracy"] = .90
        res["pooled"]["set_hit_rate"] = .94
        self.assertFalse(M.conditions(res)["C2_set_hit_pooled"])
        res["pooled"]["set_hit_rate"] = .96
        res["meta"]["prediction"] = [.84, .95]
        self.assertFalse(M.conditions(res)["C3_prediction_lower"])


if __name__ == "__main__":
    unittest.main()
