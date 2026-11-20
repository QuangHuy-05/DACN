"""Pure S1 fixtures are invented; no local resolutions or development labels."""
import unittest
import unicodedata

from src.evaluation.s5_resolution_layer import (
    classify_clause, extract_clauses, gate_flags, normalize_name, parse_operation, summarize_gate,
    answer_signature, development_summary,
)


class ResolutionLayerTests(unittest.TestCase):
    @staticmethod
    def outcome(key=None, keys=()):
        return dict(answered=int(key is not None), key=key, set_keys=list(keys), set_size=len(keys), source="fixture")

    def test_set_to_single_is_a_new_single(self):
        a, b = ["p", "d", "mẫu a"], ["p", "d", "mẫu b"]
        rows = [dict(cluster="c", gold=a, v6=self.outcome(keys=[a, b]), v7=self.outcome(a))]
        result = development_summary(rows, with_ci=False)
        self.assertEqual((result["new_single"], result["new_correct"], result["delta_info"]), (1, 1, 0))
        self.assertTrue(result["criteria"]["C1"])
        self.assertFalse(result["criteria"]["C2"])

    def test_existing_errors_repaired_and_introduced_balance(self):
        a, b = ["p", "d", "mẫu a"], ["p", "d", "mẫu b"]
        rows = [dict(cluster="c", gold=a, v6=self.outcome(a), v7=self.outcome(b)),
                dict(cluster="c", gold=b, v6=self.outcome(a), v7=self.outcome(b))]
        result = development_summary(rows, with_ci=False)
        self.assertEqual((result["introduced_errors"], result["repaired_errors"]), (1, 1))
        self.assertTrue(result["criteria"]["C4"])
        self.assertFalse(development_summary(rows[:1], with_ci=False)["criteria"]["C4"])

    def test_information_losses_are_subtracted_and_clusters_are_shared(self):
        a, b = ["p", "d", "mẫu a"], ["p", "d", "mẫu b"]
        rows = [dict(cluster=str(i % 5), gold=a, v6=self.outcome(), v7=self.outcome(keys=[a, b])) for i in range(15)]
        result = development_summary(rows, with_ci=False)
        self.assertEqual(result["gain_clusters"], 5)
        self.assertTrue(result["criteria"]["C3"])
        rows.append(dict(cluster="0", gold=a, v6=self.outcome(keys=[a, b]), v7=self.outcome()))
        result = development_summary(rows, with_ci=False)
        self.assertEqual(result["delta_info"], 14)
        self.assertFalse(result["criteria"]["C3"])

    def test_set_order_and_source_do_not_change_answer(self):
        a, b = ["p", "d", "mẫu a"], ["p", "d", "mẫu b"]
        old = self.outcome(keys=[a, b])
        new = dict(self.outcome(keys=[b, a]), source="other")
        self.assertEqual(answer_signature(old), answer_signature(new))
        result = development_summary([dict(cluster="c", gold=a, v6=old, v7=new)], with_ci=False)
        self.assertEqual((result["changed_existing"], result["new_sets"]), (0, 0))

    def test_name_keeps_accents_and_type(self):
        self.assertEqual(normalize_name("  Xã   Giả Định  "), "xã giả định")
        self.assertNotEqual(normalize_name("Xã Giả Định"), normalize_name("Phường Giả Định"))
        self.assertEqual(normalize_name(unicodedata.normalize("NFD", "Xã Giả Định")), "xã giả định")

    def test_whole_and_partial_precedence(self):
        self.assertEqual(classify_clause("Nhập toàn bộ diện tích của xã Mẫu A vào xã Mẫu B."), "WHOLE_MERGE")
        self.assertEqual(classify_clause("Nhập toàn bộ phần còn lại sau khi điều chỉnh vào xã Mẫu B."), "PARTIAL_ADJUSTMENT")
        self.assertEqual(classify_clause("Nhập toàn bộ xã Mẫu A và một phần xã Mẫu B."), "PARTIAL_ADJUSTMENT")
        self.assertEqual(classify_clause("Điều chỉnh một phần diện tích tự nhiên."), "PARTIAL_ADJUSTMENT")

    def test_absorption_includes_receiver(self):
        row = parse_operation("Nhập toàn bộ diện tích tự nhiên là 1,20 km2, quy mô dân số 1.200 người của xã Mẫu A vào xã Mẫu B. Sau khi nhập, xã Mẫu B giáp xã Mẫu C.")
        self.assertEqual(row["component_names"], ["xã mẫu a", "xã mẫu b"])
        self.assertEqual(row["ward"], "xã mẫu b")

    def test_foundation_components(self):
        row = parse_operation("Thành lập xã Mẫu C trên cơ sở nhập toàn bộ diện tích của xã Mẫu A và toàn bộ diện tích của xã Mẫu B. Sau khi thành lập, xã Mẫu C giáp xã Mẫu D.")
        self.assertEqual(row["component_names"], ["xã mẫu a", "xã mẫu b"])
        self.assertEqual(row["form"], "WHOLE_MERGE")

    def test_unparsed_abstains(self):
        self.assertEqual(parse_operation("Nhập toàn bộ diện tích nhưng không ghi đơn vị.")["form"], "UNPARSED_WHOLE")

    def test_embedded_adjustment_is_not_a_summary(self):
        row = parse_operation("Thành lập xã Mẫu C trên cơ sở nhập toàn bộ diện tích của xã Mẫu A sau khi điều chỉnh và toàn bộ diện tích của xã Mẫu B. Sau khi thành lập, xã Mẫu C có diện tích mới.")
        self.assertEqual(row["form"], "PARTIAL_ADJUSTMENT")
        self.assertEqual(row["component_names"], ["xã mẫu a", "xã mẫu b"])

    def test_page_break_and_clause(self):
        rows = extract_clauses([
            "Điều 1. Sắp xếp các đơn vị\n1. Sắp xếp các đơn vị thuộc huyện Mẫu như sau:\na) Thành lập xã Mẫu C trên cơ sở nhập toàn bộ diện tích của xã Mẫu A và toàn bộ",
            "12 CÔNG BÁO/Số 1\ndiện tích của xã Mẫu B. Sau khi thành lập, xã Mẫu C giáp xã Mẫu D.\nb) Sau khi sắp xếp, huyện có các đơn vị.\nĐiều 2. Hiệu lực",
        ])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["clause"], "Điều 1, khoản 1, điểm a")
        self.assertEqual((rows[0]["page"], rows[0]["page_end"]), (1, 2))
        self.assertEqual(rows[0]["district_2025"], "huyện mẫu")

    def test_unlettered_clause_and_nfd_heading(self):
        page = "Điều 1. Sắp xếp\n2. Sắp xếp các đơn vị thuộc huyện Mẫu như sau:\nNhập toàn bộ diện tích của xã Mẫu A vào xã Mẫu B. Sau khi nhập, xã có diện tích mới."
        rows = extract_clauses([unicodedata.normalize("NFD", page)])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["clause"], "Điều 1, khoản 2")
        self.assertEqual(rows[0]["form"], "WHOLE_MERGE")

    def test_explicit_partial_target_district(self):
        rows = extract_clauses(["Điều 1. Sắp xếp\n1. Điều chỉnh một phần diện tích của xã Mẫu A, huyện Mẫu X để nhập vào xã Mẫu B, huyện Mẫu Y. Sau khi điều chỉnh, xã có diện tích mới."])
        self.assertEqual(rows[0]["district_2025"], "huyện mẫu y")
        self.assertEqual(rows[0]["form"], "PARTIAL_ADJUSTMENT")

    def test_gate_candidate_intersection(self):
        a, b, other = ("p", "d", "a"), ("p", "d", "b"), ("p", "e", "a")
        self.assertEqual(gate_flags([a, b, other], {a, b}, {b}, {b}), (True, True))
        self.assertEqual(gate_flags([other], {a}, set(), {other}), (False, False))

    def test_unique_gate_counts_overlap_once(self):
        counts = summarize_gate([dict(a_missing=True, b_at_risk=True, primary_s1_unanswered=True),
                                 dict(a_missing=False, b_at_risk=True, primary_s1_unanswered=False)])
        self.assertEqual(counts["affected_unique"], 2)
        self.assertEqual(counts["both"], 1)
        self.assertEqual(counts["affected_primary_s1_unanswered"], 1)


if __name__ == "__main__":
    unittest.main()
