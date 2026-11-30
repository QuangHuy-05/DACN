"""Tests for S4-BIDV helpers. Fake HTML and fake place names only (public repo)."""
import unittest

from src.evaluation import s5_s4_bidv as B

FAKE = """
<html><head><script>var x = "Địa chỉ cũ: không phải dữ liệu";</script></head><body>
<p>Căn cứ Nghị quyết giả định.</p>
<p dir="ltr">1. Thay đổi địa chỉ trụ sở chi nhánh</p>
<p dir="ltr"><span style="font-size:14px;">- Địa chỉ cũ: Số 1, Đường Aaa, Phường Bbb,&nbsp;Thành phố Ccc, Tỉnh Ddd;</span></p>
<p dir="ltr">- Địa chỉ mới: Số 1, Đường Aaa, Phường Eee, Tỉnh Fff.</p>
<p>2.1. Phòng giao dịch Ggg</p>
<p>- Địa chỉ cũ: Số 2 Hhh, Xã Iii, Huyện Jjj, Tỉnh Ddd</p>
<p>- Địa chỉ mới: Số 2 Hhh, Xã Kkk, Tỉnh Fff;</p>
<p>2.2. Phòng giao dịch Lll</p>
<p>- Địa chỉ cũ: Số 3 Mmm, Phường Nnn, Tỉnh Ddd;</p>
<p>3. Hết</p>
</body></html>
"""


class ExtractTests(unittest.TestCase):
    def setUp(self):
        self.pairs = B.extract_pairs(FAKE, "DOC-X")

    def test_counts_and_script_ignored(self):
        self.assertEqual(len(self.pairs), 3)

    def test_values_cleaned(self):
        p = self.pairs[0]
        self.assertEqual(p["dia_chi_cu"], "Số 1, Đường Aaa, Phường Bbb, Thành phố Ccc, Tỉnh Ddd")
        self.assertEqual(p["dia_chi_moi"], "Số 1, Đường Aaa, Phường Eee, Tỉnh Fff")
        self.assertEqual(p["doc_id"], "DOC-X")
        self.assertEqual(p["row_no"], 1)

    def test_heading_is_previous_block(self):
        self.assertEqual(self.pairs[1]["ten_diem"], "2.1. Phòng giao dịch Ggg")

    def test_missing_new_is_unclear(self):
        last = self.pairs[2]
        self.assertEqual(last["status"], "UNCLEAR")
        self.assertEqual(last["dia_chi_moi"], "")

    def test_old_text_in_verbatim(self):
        self.assertTrue(all(B.old_text_in_verbatim(p) for p in self.pairs[:2]))
        self.assertFalse(B.old_text_in_verbatim(self.pairs[2]))
        broken = dict(self.pairs[0], dia_chi_cu="Số 9 khác")
        self.assertFalse(B.old_text_in_verbatim(broken))


def outcome(single=None, keys=()):
    if single is not None:
        return {"answered": 1, "key": single, "set_keys": [], "set_size": 0, "source": "T"}
    return {"answered": 0, "key": None, "set_keys": [list(k) for k in keys], "set_size": len(keys), "source": "T"}


def row(cluster, gold, o, k=4):
    return {"cluster": cluster, "doc": "D", "gold": gold, "k": k, "outcomes": {"S": o}}


class SummaryTests(unittest.TestCase):
    def test_gate(self):
        self.assertEqual(B.gate_status(30), "GATE_PASS")
        self.assertEqual(B.gate_status(29), "GATE_FAIL")

    def test_counts(self):
        a, b, c = ["a"], ["b"], ["c"]
        rows = [row("1", a, outcome(a)), row("2", a, outcome(b)), row("3", a, outcome(None, [a, b])),
                row("4", a, outcome(None, [b, c])), row("5", a, outcome(None, [a])), row("6", a, outcome(None))]
        m = B.summarize(rows, "S", with_ci=False)
        self.assertEqual((m["single"], m["correct"], m["silent_wrong"]), (3, 2, 1))  # 1-set counts as single
        self.assertEqual((m["set_ge2"], m["set_ge2_hit"]), (2, 1))
        self.assertEqual((m["informative"], m["abstain"]), (5, 1))
        self.assertEqual(m["U"], 2 - 9)
        self.assertAlmostEqual(m["g_mean"], 1.0)  # log2(4/2) for both sets

    def test_criterion(self):
        self.assertEqual(B.criterion({"accuracy": 0.9})["verdict"], "PASS_DESCRIPTIVE")
        self.assertEqual(B.criterion({"accuracy": 0.89})["verdict"], "FAIL_DESCRIPTIVE")
        self.assertIsNone(B.criterion({"accuracy": None})["verdict"])


if __name__ == "__main__":
    unittest.main()
