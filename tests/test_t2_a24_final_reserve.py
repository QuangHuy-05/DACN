"""Unit tests for A24 final reserve evaluation (74 unsampled VietinBank + Sacombank pages, report 65)."""
from __future__ import annotations

import importlib
import unittest

S110 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
S104 = importlib.import_module("scripts.104_run_t2_a19_bank2_external")


class _FakeCandidate:
    def __init__(self, key: tuple[str, str, str], cid: str) -> None:
        self.key = key
        self.cid = cid


class _FakeDecision:
    def __init__(self, support: int = 0) -> None:
        self.support = support


class _FakeEv:
    def __init__(self, support: int = 0) -> None:
        self.decision = _FakeDecision(support)


class _FakeGe:
    def __init__(self, usable: bool, lengths: dict | None = None) -> None:
        self.usable = usable
        self.unusable_reason = "" if usable else "WARD_INCOMPLETE"
        self.n_lines_any = 1 if usable else 0
        self.lengths = {50: lengths or {}} if usable else {}
        self.totals = {50: sum((lengths or {}).values())} if usable else {}


class _FakeLayers:
    def __init__(self, usable: bool = True, lengths: dict | None = None, support: int = 0) -> None:
        self.ev = _FakeEv(support)
        self.ge = _FakeGe(usable, lengths)


class TestT2A24FinalReserve(unittest.TestCase):
    def test_declared_constants_match_report65(self) -> None:
        self.assertEqual(S110.PRIMARY_SYSTEM, "PRIMARY")
        self.assertEqual(S110.DECLARED_SYSTEMS, ("PRIMARY", "REF-A18", "REF-A21", "SAFE"))
        self.assertEqual(S110.CHECK_SEED, 20261110)
        self.assertEqual(S110.CHECK_RANDOM, 20)
        self.assertEqual(S110.POWER_MIN_ANSWERED, 150)
        self.assertEqual(len(S110.V_PAGES_DECLARED), 46)
        self.assertEqual(len(S110.S_PAGES_DECLARED), 28)

    def test_resolve_row_without_gold_b1_block_place_and_x3b(self) -> None:
        k1 = ("Tỉnh A", "Huyện B", "Xã C1")
        k2 = ("Tỉnh A", "Huyện B", "Xã C2")
        k3 = ("Tỉnh A", "Huyện B", "Xã C3")
        cands = (_FakeCandidate(k1, "C01"), _FakeCandidate(k2, "C02"), _FakeCandidate(k3, "C03"))
        L = _FakeLayers(usable=True, lengths={k1: 200.0, k2: 50.0, k3: 0.0}, support=0)

        # Monkeypatch C.apply_family to return no street answer for this synthetic test
        orig_apply = S110.C.apply_family
        S110.C.apply_family = lambda _L, _fam, _params: (None, "ABSTAIN")
        try:
            cfg = {
                "polygons": "v6",
                "vote_axis_params": {"m": 1},
                "b1_mode": "B1-BLOCK",
                "place": True,
                "guard": None,
                "tau": 0.70,
                "k_initial": 6,
            }
            # 1) B1-BLOCK takes priority on NO_STREET rows
            r_b1 = S110.resolve_row_without_gold(L, cands, True, k1, k2, ("SINGLE", (k3,)), cfg)
            self.assertEqual((r_b1["answered"], r_b1["key"], r_b1["source"]), (1, k2, "B1-BLOCK"))

            # 2) PLACE SINGLE when B1-BLOCK is None
            r_pl = S110.resolve_row_without_gold(L, cands, True, k1, None, ("SINGLE", (k3,)), cfg)
            self.assertEqual((r_pl["answered"], r_pl["key"], r_pl["source"]), (1, k3, "PLACE"))

            # 3) PLACE SET when B1-BLOCK is None and place returns SET
            r_ps = S110.resolve_row_without_gold(L, cands, True, None, None, ("SET", (k1, k2)), cfg)
            self.assertEqual((r_ps["answered"], r_ps["set_keys"], r_ps["source"]), (0, (k1, k2), "PLACE_SET"))

            # 4) X3b shrinks {k1: 200m (80%), k2: 50m (20%)} to (k1,) when tau=0.70
            r_x3 = S110.resolve_row_without_gold(L, cands, False, None, None, ("NOT_RUN", ()), cfg)
            self.assertEqual((r_x3["answered"], r_x3["set_keys"], r_x3["set_size"], r_x3["source"]),
                             (0, (k1,), 1, "X3B_SET"))
        finally:
            S110.C.apply_family = orig_apply


def _outcome(answered: int = 0, set_size: int = 0) -> dict:
    return {"answered": answered, "set_size": set_size}


def _scored(answered: int, correct: int, cluster: str, set_size: int = 0) -> dict:
    return {"answered": answered, "correct": correct, "silent": int(answered and not correct),
            "set_size": set_size, "cluster": cluster}


def _main_row(system: str, answered: int, informative: float) -> dict:
    return {"system": system, "leak_filter": S110.MAIN_LEAK, "answered": answered, "accepted_accuracy": 0.95,
            "accepted_ci_low": 0.85, "accepted_ci_high": 0.99, "set_hit_rate": 0.97, "set_hit_ci_low": 0.92,
            "set_hit_ci_high": 1.0, "informative_coverage": informative,
            "informative_coverage_excl_set1": informative - 0.05, "set1_rows": 2, "set1_hits": 1}


class TestT2A24CheckListAndCriteria(unittest.TestCase):
    def _runner(self, n: int):
        run = S110.Bank3RunA24.__new__(S110.Bank3RunA24)
        run.tb = [{"row_id": f"row_{i:03d}"} for i in range(n)]
        return run

    def test_check_list_covers_any_single_or_set_plus_twenty_random(self) -> None:
        run = self._runner(60)
        main_out = {s: [_outcome() for _ in range(60)] for s in S110.DECLARED_SYSTEMS}
        main_out["PRIMARY"][3] = _outcome(answered=1)
        main_out["REF-A18"][7] = _outcome(set_size=2)
        main_out["SAFE"][11] = _outcome(set_size=1)  # a one-ward set also goes to the blind check
        check = run.build_check_list_a24(main_out)
        hit = {r["row_id"] for r in check if r["why"] == "SINGLE_OR_SET_ANSWER_BY_DECLARED_SYSTEM"}
        rand = [r["row_id"] for r in check if r["why"] == "RANDOM_OTHER"]
        self.assertEqual(hit, {"row_003", "row_007", "row_011"})
        self.assertEqual(len(rand), S110.CHECK_RANDOM)
        self.assertFalse(hit & set(rand))
        self.assertEqual([r["row_id"] for r in check], sorted(r["row_id"] for r in check))
        self.assertEqual(check, run.build_check_list_a24(main_out))  # fixed seed

    def _criteria(self, extra_errors: int):
        n = 40
        run = self._runner(n)
        run.scored = list(range(n))
        clusters = [f"c{i // 2:02d}" for i in range(n)]
        ref = [_scored(int(i < 10), int(i < 10), clusters[i]) for i in range(n)]
        wrong = set(range(30 - 1 - extra_errors, 30))
        prim = [_scored(int(i < 30), int(i < 30 and i not in wrong), clusters[i]) for i in range(n)]
        scored = {(S110.MAIN_LEAK, "PRIMARY"): prim}
        for s in ("REF-A18", "REF-A21", "SAFE"):
            scored[(S110.MAIN_LEAK, s)] = ref
        criteria, compare = run.evaluate_criteria([_main_row("PRIMARY", 30, 0.75)], scored)
        return {c["criterion"]: c for c in criteria}, {r["reference"]: r for r in compare}

    def test_c4_passes_with_few_added_errors_and_flags_underpowered(self) -> None:
        crit, comp = self._criteria(extra_errors=0)
        self.assertEqual((comp["REF-A18"]["delta_info_rows"], comp["REF-A18"]["delta_correct"],
                          comp["REF-A18"]["delta_errors"]), (20, 19, 1))
        self.assertLess(comp["REF-A18"]["p_info_rows"], 0.05)
        self.assertEqual(crit["C4"]["verdict"], "PASS (UNDERPOWERED)")
        self.assertEqual(crit["C1"]["verdict"], "PASS (UNDERPOWERED)")
        self.assertEqual(crit["C2"]["verdict"], "PASS")
        self.assertEqual(crit["C3"]["verdict"], "PASS")
        self.assertEqual(crit["C5"]["verdict"], "UNDERPOWERED")

    def test_c4_fails_when_added_errors_exceed_ten_percent_of_added_correct(self) -> None:
        crit, comp = self._criteria(extra_errors=2)  # +17 correct, +3 errors > 1.7
        self.assertEqual((comp["REF-A18"]["delta_correct"], comp["REF-A18"]["delta_errors"]), (17, 3))
        self.assertEqual(crit["C4"]["verdict"], "FAIL (UNDERPOWERED)")

    def test_one_ward_sets_reported_as_descriptive_row(self) -> None:
        crit, _ = self._criteria(extra_errors=0)
        self.assertEqual(crit["C3-S1"]["verdict"], "DESCRIPTIVE")
        self.assertEqual((crit["C3-S1"]["ci_low"], crit["C3-S1"]["ci_high"]), (2, 1))


class TestT2A24Corrections(unittest.TestCase):
    RESULT = {"r1": {"ket_qua": "SAI"}, "r2": {"ket_qua": "SAI"}, "r3": {"ket_qua": "DUNG"}}

    def test_old_text_overrides_and_new_text_exclusion(self) -> None:
        old, new = S110.apply_corrections(self.RESULT, [
            {"row_id": "r1", "field": "old_text", "corrected_text": "Xã A, Huyện B, Tỉnh C"},
            {"row_id": "r2", "field": "new_text", "corrected_text": "Xã D, Tỉnh C"},
        ])
        self.assertEqual(old, {"r1": "Xã A, Huyện B, Tỉnh C"})
        self.assertEqual(new, {"r2"})

    def test_rejects_missing_or_foreign_corrections(self) -> None:
        with self.assertRaises(ValueError):  # r2 marked SAI without a correction
            S110.apply_corrections(self.RESULT, [{"row_id": "r1", "field": "old_text", "corrected_text": "x"}])
        with self.assertRaises(ValueError):  # r3 is not marked SAI
            S110.apply_corrections(self.RESULT, [
                {"row_id": "r1", "field": "old_text", "corrected_text": "x"},
                {"row_id": "r2", "field": "new_text", "corrected_text": "y"},
                {"row_id": "r3", "field": "old_text", "corrected_text": "z"},
            ])
        with self.assertRaises(ValueError):  # unknown field
            S110.apply_corrections({"r1": {"ket_qua": "SAI"}}, [{"row_id": "r1", "field": "unit", "corrected_text": "x"}])
        self.assertEqual(S110.apply_corrections({"r3": {"ket_qua": "DUNG"}}, []), ({}, set()))


class TestT2A24SetHitCiUnits(unittest.TestCase):
    def test_one_ward_set_hits_do_not_enter_numerator(self) -> None:
        recs = [
            {"set_size": 2, "set_hit": 1, "cluster": "c1"},
            {"set_size": 3, "set_hit": 0, "cluster": "c1"},
            {"set_size": 1, "set_hit": 1, "cluster": "c2"},  # one-ward set: neither numerator nor denominator
            {"set_size": 0, "set_hit": 0, "cluster": "c2"},
        ]
        units = S110.multi_set_ci_units(recs)
        self.assertEqual([u["answered"] for u in units], [True, True, False, False])
        self.assertEqual([u["correct"] for u in units], [True, False, False, False])
        hits = sum(u["correct"] for u in units)
        denom = sum(u["answered"] for u in units)
        self.assertLessEqual(hits, denom)


if __name__ == "__main__":
    unittest.main()
