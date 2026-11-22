import unittest
from types import SimpleNamespace

from src.evaluation.s5_lai_strata import (DISTINGUISHABLE, INDISTINGUISHABLE,
                                            UNRESOLVED, StrataTagger, metrics)


def entity(entity_id, level, system, parent_id=""):
    return SimpleNamespace(entity_id=entity_id, level=level, system=system,
                           parent_id=parent_id, canonical_name=entity_id)


class FakeExtractor:
    def __init__(self, values):
        self.values = values

    def _entities(self, segment, level):
        return [e for e in self.values.get(segment, []) if e.level == level]


class StrataTests(unittest.TestCase):
    def setUp(self):
        self.tagger = StrataTagger(None)
        self.tagger.extractor = FakeExtractor({
            "province": [entity("pc", "province", "cu"), entity("pm", "province", "moi")],
            "district": [entity("dc", "district", "cu", "pc")],
            "oldward": [entity("wc", "ward", "cu", "dc")],
            "newward": [entity("wm", "ward", "moi", "pm")],
            "bothward": [entity("wc", "ward", "cu", "dc"), entity("wm", "ward", "moi", "pm")],
            "badward": [entity("bad", "ward", "cu", "other")],
        })

    def test_mixed_exclusive_components(self):
        self.assertEqual(self.tagger.tag("newward, district, province"), DISTINGUISHABLE)

    def test_verified_old_and_new_chains(self):
        self.assertEqual(self.tagger.tag("oldward, district, province"), INDISTINGUISHABLE)
        self.assertEqual(self.tagger.tag("newward, province"), INDISTINGUISHABLE)
        self.assertEqual(self.tagger.tag("bothward, district, province"), INDISTINGUISHABLE)

    def test_no_chain_or_incomplete_is_unresolved(self):
        self.assertEqual(self.tagger.tag("badward, district, province"), UNRESOLVED)
        self.assertEqual(self.tagger.tag("province"), UNRESOLVED)
        self.assertEqual(self.tagger.tag(""), UNRESOLVED)

    def test_metrics_exclude_abstention_from_silent_errors(self):
        result = metrics(["Lai", "Lai", "cu"], ["cu", "khong_ro", "cu"])
        self.assertEqual(result["silent_errors"], 1)
        self.assertEqual(result["abstain_count"], 1)
        self.assertEqual(result["per_class"]["Lai"]["f1"], 0)

    def test_single_class_metrics_follow_wp2(self):
        result = metrics(["Lai"], ["Lai"])
        self.assertEqual(result["macro_f1"], "NOT_EVALUABLE_SINGLE_CLASS")
        self.assertEqual(result["per_class"]["Lai"]["f1"], 1)


if __name__ == "__main__":
    unittest.main()
