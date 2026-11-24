import unittest

from src.evaluation.s5_cv0_gates import (
    coverage_upper_bound, evidence_set, gate_status, has_information, has_no_information,
    narrows, street_key_from_spans,
)


class Cv0HelpersTest(unittest.TestCase):
    def test_information_flags(self):
        none = {"answered": 0, "set_size": 0}
        single = {"answered": 0, "set_size": 1}
        pair = {"answered": 0, "set_size": 2}
        done = {"answered": 1, "set_size": 0}
        self.assertTrue(has_no_information(none))
        self.assertFalse(has_no_information(single))
        self.assertFalse(has_no_information(done))
        self.assertEqual([has_information(x) for x in (none, single, pair, done)], [False, True, True, True])

    def test_street_from_spans_first_tenduong_normalized(self):
        text = "8, Ngõ 28 Đường Ông Ích Khiêm, Phường Ba Đình"
        spans = [{"start": 3, "end": 9, "label": "Ngo/Hem"},
                 {"start": 10, "end": 29, "label": "TenDuong"},
                 {"start": 31, "end": 45, "label": "PhuongXa"}]
        self.assertEqual(street_key_from_spans(text, spans), "ông ích khiêm")
        self.assertEqual(street_key_from_spans(text, [spans[0], spans[2]]), "")
        # numbers stay exact: Đường 1 and Đường 10 are different keys
        self.assertNotEqual(street_key_from_spans("Đường 1", [{"start": 0, "end": 7, "label": "TenDuong"}]),
                            street_key_from_spans("Đường 10", [{"start": 0, "end": 8, "label": "TenDuong"}]))

    def test_evidence_set_needs_evidence_and_keeps_missing_polygons(self):
        self.assertEqual(evidence_set(set(), set(), {"m"}), set())
        self.assertEqual(evidence_set({"a"}, set(), {"m"}), {"a", "m"})
        self.assertEqual(evidence_set({"a"}, {"b"}, set()), {"a", "b"})
        self.assertEqual(evidence_set(set(), {"b"}, set()), {"b"})

    def test_narrows_requires_strict_subset_size(self):
        five = {"a", "b", "c", "d", "e"}
        self.assertTrue(narrows(five, 6, 4, 5))
        self.assertFalse(narrows(five, 5, 4, 5))  # equals the full candidate list: no information
        self.assertFalse(narrows({"a", "b", "c"}, 6, 4, 5))
        self.assertFalse(narrows(five | {"f"}, 8, 4, 5))
        self.assertTrue(narrows(five | {"f"}, 8, 4, 6))

    def test_bound_and_gate(self):
        self.assertEqual(coverage_upper_bound(498, 30, 875), round(528 / 875, 4))
        self.assertIsNone(coverage_upper_bound(0, 0, 0))
        self.assertEqual(gate_status(30, 30), "PASS")
        self.assertEqual(gate_status(29, 30), "FAIL")


if __name__ == "__main__":
    unittest.main()
