"""Pure-function tests for the LLM1 package (no model calls, no data files)."""
import math
import unittest

from src.evaluation import s5_llm1 as L

KEYS = [["t", "q", "w1"], ["t", "q", "w2"], ["t", "q", "w3"]]
LABELS = ["A", "B", "C"]


def tok(text, logprob=0.0, top=None):
    return {"token": text, "logprob": logprob, "top_logprobs": top or [{"token": text, "logprob": logprob}]}


class RagDecisionTests(unittest.TestCase):
    ents = [{"id": "E1", "name": "x", "ward_key": ["t", "q", "w2"]}, {"id": "E2", "name": "y", "ward_key": None}]

    def test_valid_answer(self):
        d = L.decide_rag({"evidence_id": "E1", "ward": "B", "abstain": False}, self.ents, LABELS, KEYS)
        self.assertEqual(d["answer"], KEYS[1])

    def test_ward_mismatch_is_refusal(self):
        d = L.decide_rag({"evidence_id": "E1", "ward": "A", "abstain": False}, self.ents, LABELS, KEYS)
        self.assertIsNone(d["answer"])
        self.assertEqual(d["reason"], "WARD_MISMATCH")

    def test_unknown_evidence_id(self):
        d = L.decide_rag({"evidence_id": "E9", "ward": "B", "abstain": False}, self.ents, LABELS, KEYS)
        self.assertEqual(d["reason"], "INVALID_EVIDENCE_ID")

    def test_evidence_without_ward(self):
        d = L.decide_rag({"evidence_id": "E2", "ward": "B", "abstain": False}, self.ents, LABELS, KEYS)
        self.assertEqual(d["reason"], "EVIDENCE_WITHOUT_WARD")

    def test_abstain_and_bad_json(self):
        self.assertEqual(L.decide_rag({"evidence_id": "none", "ward": "0", "abstain": True}, self.ents, LABELS, KEYS)["reason"], "ABSTAIN")
        self.assertEqual(L.decide_rag(None, self.ents, LABELS, KEYS)["reason"], "BAD_JSON")


class LabelMappingTests(unittest.TestCase):
    def test_labels_and_none(self):
        self.assertEqual(L.candidate_labels(3), LABELS)
        self.assertNotIn(L.NONE_LABEL, L.candidate_labels(26))
        with self.assertRaises(ValueError):
            L.candidate_labels(27)

    def test_know_decision_maps_label_to_key(self):
        d = L.decide_know({"choice": "C"}, LABELS, KEYS, 0.8)
        self.assertEqual(d["choice_key"], KEYS[2])
        self.assertEqual(L.decide_know({"choice": "0"}, LABELS, KEYS, 0.9)["choice_key"], None)
        self.assertEqual(L.decide_know({"choice": "Z"}, LABELS, KEYS, 0.9)["reason"], "INVALID_LABEL")
        self.assertEqual(L.decide_know({"choice": "A"}, LABELS, KEYS, None)["reason"], "NO_LOGPROB")

    def test_requests_embed_enums(self):
        req = L.know_request("addr", ["n1", "n2"])
        self.assertEqual(req["schema"]["properties"]["choice"]["enum"], ["A", "B", "0"])
        ents = [{"id": "E1", "name": "x", "kind": "đường", "ward_key": ["t", "q", "w2"]}]
        rag = L.rag_request("addr", ["n1", "n2"], [["t", "q", "w1"], ["t", "q", "w2"]], ents)
        self.assertEqual(rag["schema"]["properties"]["evidence_id"]["enum"], ["E1", "none"])
        self.assertIn("nằm trong phường cũ B", rag["messages"][1]["content"])


class LogprobTests(unittest.TestCase):
    def test_reads_label_token(self):
        tokens = [tok('{"'), tok("choice"), tok('":'), tok(' "'),
                  tok("B", math.log(0.75), [{"token": "B", "logprob": math.log(0.75)}, {"token": "A", "logprob": math.log(0.2)}]),
                  tok('"}')]
        lp = L.parse_label_logprob(tokens, "choice")
        self.assertEqual(lp["token"], "B")
        self.assertAlmostEqual(lp["prob"], 0.75)
        self.assertEqual(len(lp["top"]), 2)

    def test_missing_returns_none(self):
        self.assertIsNone(L.parse_label_logprob([tok("x")], "choice"))


class RetrievalTests(unittest.TestCase):
    def test_overlap_rules(self):
        addr = L.content_tokens("Số 12, ấp Bắc Sơn, khu phố 5")
        self.assertIsNotNone(L.overlap_score("Bắc Sơn", addr))
        self.assertIsNotNone(L.overlap_score("Khu phố 5", addr))        # all content tokens matched
        self.assertIsNone(L.overlap_score("Chợ Lớn 5", addr))           # digit-only match, not all tokens
        self.assertIsNone(L.overlap_score("Đông Hòa Bắc", addr))        # 1/3 coverage

    def test_rank_orders_and_dedupes(self):
        addr = L.content_tokens("hẻm Bắc Sơn Tây")
        ents = [{"name": "Bắc Sơn", "kind": "k", "ward_key": None}, {"name": "Bắc Sơn", "kind": "k", "ward_key": None},
                {"name": "Bắc Sơn Tây", "kind": "k", "ward_key": ["t", "q", "w1"]}, {"name": "Xa", "kind": "k", "ward_key": None}]
        out = L.rank_entities(ents, addr)
        self.assertEqual([e["name"] for e in out], ["Bắc Sơn Tây", "Bắc Sơn"])
        self.assertEqual([e["id"] for e in out], ["E1", "E2"])


class ThetaTests(unittest.TestCase):
    @staticmethod
    def rec(source, conf, correct):
        return {"source": source, "conf": conf, "correct": correct}

    def test_theta_ignores_held_out_source(self):
        others = [self.rec("a", 0.96, True)] * 25
        bad_held_out = [self.rec("h", 0.96, False)] * 100
        self.assertEqual(L.choose_theta(others + bad_held_out, "h"), 0.5)
        # Changing only the held-out records must not change theta.
        good_held_out = [self.rec("h", 0.96, True)] * 100
        self.assertEqual(L.choose_theta(others + good_held_out, "h"), L.choose_theta(others + bad_held_out, "h"))

    def test_theta_requires_accuracy_and_count(self):
        recs = [self.rec("a", 0.55, False)] * 10 + [self.rec("a", 0.85, True)] * 25
        self.assertEqual(L.choose_theta(recs, "h"), 0.6)  # 0.6 and 0.7 still count the 0.85 rows only
        self.assertIsNone(L.choose_theta([self.rec("a", 0.99, True)] * 19, "h"))

    def test_none_when_unreliable(self):
        recs = [self.rec("a", 0.99, i % 2 == 0) for i in range(60)]
        self.assertIsNone(L.choose_theta(recs, "h"))

    def test_wilson(self):
        self.assertIsNone(L.wilson_lower(0, 0))
        self.assertLess(L.wilson_lower(9, 10), 0.9)


if __name__ == "__main__":
    unittest.main()
