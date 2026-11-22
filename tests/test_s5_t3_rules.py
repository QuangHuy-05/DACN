import random
import unittest
from types import SimpleNamespace

from src.evaluation.s5_t3_rules import (DIFFERENT, MATCH, UNKNOWN, allocate, counts, decide,
                                         eligible_pairs, negative_type, rates, select)


class FakeTable:
    def __init__(self, candidates=("W1",), reason="", new_keys=("W1",)):
        self.candidates, self.reason, self.new_keys = candidates, reason, new_keys

    def old_to_new_candidates(self, level, province, district, ward):
        return [SimpleNamespace(key=k) for k in self.candidates], self.reason, {}

    def match_new(self, level, province, ward):
        return [SimpleNamespace(new_key=k) for k in self.new_keys], "exact"


OLD = dict(province="p", district="d", ward="w", house="Số 5", street="đường Lê Lợi")
NEW = dict(province="p", ward="w2", house="số 5", street="Lê Lợi")


class DecideTests(unittest.TestCase):
    def test_match_and_field_difference(self):
        self.assertEqual(decide(FakeTable(), OLD, NEW), (MATCH, "ALL_EQUAL"))
        self.assertEqual(decide(FakeTable(), OLD, dict(NEW, house="số 7")), (DIFFERENT, "FIELD_DIFFERENCE"))
        self.assertEqual(decide(FakeTable(new_keys=("W9",)), OLD, NEW), (DIFFERENT, "FIELD_DIFFERENCE"))

    def test_unknown_reasons(self):
        self.assertEqual(decide(FakeTable(), dict(OLD, district=""), NEW), (UNKNOWN, "MISSING_COMPONENT"))
        self.assertEqual(decide(FakeTable(), OLD, dict(NEW, street="")), (UNKNOWN, "MISSING_COMPONENT"))
        self.assertEqual(decide(FakeTable(candidates=("W1", "W2")), OLD, NEW), (UNKNOWN, "AMBIGUOUS_OLD_TO_NEW"))
        self.assertEqual(decide(FakeTable(candidates=(), reason="no_match"), OLD, NEW), (UNKNOWN, "no_match"))
        self.assertEqual(decide(FakeTable(new_keys=("A", "B")), OLD, NEW), (UNKNOWN, "NEW_UNIT_UNRESOLVED"))


class CountTests(unittest.TestCase):
    def test_counts_and_rates(self):
        rows = [dict(gold=MATCH, prediction=p) for p in (MATCH, MATCH, DIFFERENT, UNKNOWN)]
        rows += [dict(gold=DIFFERENT, prediction=p) for p in (MATCH, DIFFERENT, UNKNOWN)]
        c = counts(rows)
        self.assertEqual((c["tp"], c["fp"], c["fn"], c["unknown"]), (2, 1, 2, 2))
        r = rates(c)
        self.assertAlmostEqual(r["precision"], 2 / 3)
        self.assertAlmostEqual(r["recall"], 0.5)
        self.assertAlmostEqual(r["f1"], 4 / 7)
        self.assertIsNone(rates(counts([]))["precision"])


def meta(code="c1", street="s1", house="1", old_key="o1", source="x", old="o", new="n"):
    return dict(code=code, street=street, house=house, old_key=old_key, source=source, old_norm=old, new_norm=new)


class PairTests(unittest.TestCase):
    def test_negative_types_are_exclusive(self):
        base = meta()
        self.assertEqual(negative_type(base, meta(code="c2", street="s2")), "a")
        self.assertEqual(negative_type(base, meta(street="s2")), "b")
        self.assertEqual(negative_type(base, meta(house="2")), "c")
        self.assertEqual(negative_type(base, meta(street="s2", old_key="o2")), "d")
        self.assertIsNone(negative_type(base, meta(code="c2")))  # same point elements, different ward is not proof
        self.assertIsNone(negative_type(base, meta(street="")))

    def test_allocate_and_select(self):
        quota, short = allocate(10, dict(a=100, b=1, c=0, d=100))
        self.assertEqual((quota["b"], quota["c"], short), (1, 0, 0))
        self.assertEqual(sum(quota.values()), 10)
        _, short = allocate(10, dict(a=1, b=1, c=1, d=1))
        self.assertEqual(short, 6)
        eligible = dict(a={0: [1, 2], 1: [0]}, b={}, c={}, d={})
        chosen = select(eligible, dict(a=3, b=0, c=0, d=0), random.Random(1))
        self.assertEqual(len(set(chosen["a"])), 3)
        self.assertEqual(len({i for i, _ in chosen["a"][:2]}), 2)  # one partner per anchor in the first round

    def test_eligible_drops_positive_string_pairs_and_other_sources(self):
        items = [meta(code="c1", street="s1", old="o1", new="n1"), meta(code="c2", street="s2", old="o2", new="n2"),
                 meta(code="c3", street="s3", old="o3", new="n3", source="y")]
        result = eligible_pairs(items)
        self.assertEqual(result["a"], {0: [1], 1: [0]})
        items[1]["new_norm"] = "n1"
        self.assertEqual(eligible_pairs(items)["a"], {})


if __name__ == "__main__":
    unittest.main()
