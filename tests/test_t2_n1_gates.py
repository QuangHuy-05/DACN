"""Synthetic feasibility counts; no address text or development answers."""
import importlib
import unittest

G = importlib.import_module("scripts.117_gate_t2_n1")


def row(i=0, **updates):
    vectors, differs = G.count_features(("a", "b"), {"a": 3}, {"a": 80, "b": 20}, True, {"a"}, set(), ())
    result = {"id": ("synthetic", str(i)), "cluster": str(i), "keys": ("a", "b"),
              "stratum": "street_geometry", "vectors": vectors, "support": {"a": 3},
              "split_differs": differs, "set_keys": ("a", "b"), "answered": False,
              "answer_key": None, "risk": dict.fromkeys(("index_no_geometry", "b1_project", "place_ambiguous", "polygon_name"), False)}
    result.update(updates)
    return result


class N1GateTests(unittest.TestCase):
    def test_split_only_positive_index_without_candidate_geometry(self):
        args = (("a", "b"), {"a": 2}, {"a": 0, "b": 100})
        vectors, different = G.count_features(*args, True, set(), set(), ())
        self.assertTrue(different)
        self.assertEqual(vectors["index_no_geometry"]["a"], 2)
        self.assertFalse(G.count_features(*args, False, set(), set(), ())[1])
        self.assertFalse(G.count_features(("a", "b"), {"a": 2}, {"a": 1}, True, set(), set(), ())[1])

    def test_no_evidence_no_artificial_candidate_difference(self):
        vectors, _ = G.count_features(("a", "b"), {}, {}, False, set(), set(), ())
        r = row(vectors=vectors, support={}, set_keys=(), stratum="street_no_geometry")
        result = G.count_unlabeled([r])
        self.assertEqual(result["G1"]["different"], 0)
        self.assertEqual(result["G1"]["status"], "FAIL")

    def test_feature_choice_strict_five_percent_boundary(self):
        rows = [row(i, split_differs=i == 0) for i in range(20)]
        self.assertEqual(G.count_unlabeled(rows)["feature_split"]["choice"], "73d_candidate")
        rows.append(row(20))
        self.assertEqual(G.count_unlabeled(rows)["feature_split"]["choice"], "73a_row")

    def test_g1_fifty_percent_boundary_and_strata(self):
        empty = {k: {"a": 0, "b": 0} for k in row()["vectors"]}
        rows = [row(), row(1, vectors=empty, support={}, stratum="street_no_geometry"), row(2, vectors=empty, support={}, stratum="no_street")]
        result = G.count_unlabeled(rows)
        self.assertEqual(result["G1"]["rate"], .5)
        self.assertEqual(result["G1"]["status"], "PASS")

    def test_g2_threshold_and_singletons(self):
        rows = [row(i, cluster=str(i % 10), set_keys=("a",)) for i in range(60)]
        result = G.count_unlabeled(rows)["G2"]
        self.assertEqual((result["rows"], result["clusters"], result["set1_rows"]), (60, 10, 60))
        self.assertEqual(result["strict_within_set_rows"], 0)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(G.count_unlabeled(rows[:-1])["G2"]["status"], "FAIL")
        for r in rows:
            r["cluster"] = "one"
        self.assertEqual(G.count_unlabeled(rows)["G2"]["status"], "FAIL")

    def test_g3_exact_thirty_and_ninety_percent(self):
        rows = [row(i) for i in range(30)]
        gold = {r["id"]: "a" if i < 27 else "b" for i, r in enumerate(rows)}
        result = G.count_labeled(rows, gold)["G3"]
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(all(g["rows"] == 30 and g["top1"] == .9 for g in result["groups"]))
        self.assertEqual(G.count_labeled(rows[:-1], gold)["G3"]["status"], "FAIL")

    def test_g3_ties_multiple_support_and_missing(self):
        r = row(support={"a": 3, "b": 3})
        r["vectors"]["index_geometry"]["b"] = 3
        r["vectors"]["b1"]["b"] = 1
        self.assertEqual(G.declared_selections(r), (None, None, None))
        self.assertIsNone(G.unique_top({}, ("a", "b")))

    def test_g4_errors_only_and_cluster_threshold(self):
        risk = {**row()["risk"], "index_no_geometry": True}
        rows = [row(i, answered=True, answer_key="b", set_keys=(), risk=risk) for i in range(10)]
        gold = {r["id"]: "a" for r in rows}
        self.assertEqual(G.count_labeled(rows, gold)["G4"]["status"], "PASS")
        rows[0]["cluster"] = rows[1]["cluster"]
        self.assertEqual(G.count_labeled(rows, gold)["G4"]["status"], "FAIL")
        rows[0]["answer_key"] = "a"
        self.assertEqual(G.count_labeled(rows, gold)["G4"]["single_errors"], 9)

    def test_g5_pools_same_code_and_five_percent(self):
        rows = [row(i) for i in range(20)]
        self.assertEqual(G.count_unlabeled(rows)["G5"]["status"], "PASS")
        rows[0]["cluster"] = rows[1]["cluster"]
        self.assertEqual(G.count_unlabeled(rows)["G5"]["status"], "FAIL")

    def test_unlabeled_counter_never_reads_answer_fields(self):
        class Guard(dict):
            def __getitem__(self, key):
                if key in ("gold", "correct", "silent", "set_hit", "answer_key"):
                    raise AssertionError("Answer access")
                return super().__getitem__(key)
        G.count_unlabeled([Guard(row())])

    def test_empty_is_not_a_pass(self):
        result = G.count_unlabeled([])
        self.assertEqual(result["G1"]["status"], "FAIL")
        self.assertEqual(result["G5"]["status"], "FAIL")
        self.assertIsNone(result["feature_split"]["rate"])

    def test_provenance_missing_is_explicit(self):
        from pathlib import Path
        self.assertEqual(G.provenance(Path("missing_n1_synthetic_file.csv")), {})
        self.assertTrue(G.name_basis("X6_CANON_SAME_DISTRICT"))
        self.assertFalse(G.name_basis("GADM_EXACT_NAME"))

    def test_length_share_uses_touched_sum_not_new_ward_length(self):
        vectors, _ = G.count_features(("a", "b"), {}, {"a": 80, "b": 20}, True, set(), set(), ())
        self.assertEqual(vectors["share"]["a"], 1)
        self.assertEqual(vectors["touched"]["b"], 0)


if __name__ == "__main__":
    unittest.main()
