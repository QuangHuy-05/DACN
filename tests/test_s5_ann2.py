import importlib
import unittest

mod = importlib.import_module("scripts.138_ann2_agreement")


def span(s, e, label):
    return {"start": s, "end": e, "label": label}


class Ann2Tests(unittest.TestCase):
    def test_classify_types(self):
        owner = [span(0, 4, "SoNha"), span(5, 10, "TenDuong"), span(12, 20, "PhuongXa"), span(22, 30, "Khac")]
        codex = [span(0, 4, "SoNha"), span(5, 10, "SoNha"), span(12, 21, "PhuongXa"), span(40, 45, "GhiChu")]
        types = sorted(e["type"] for e in mod.classify(owner, codex))
        self.assertEqual(types, ["boundary", "codex_extra_span", "codex_missing_span", "label_swap_same_range"])

    def test_identical_has_no_events(self):
        s = [span(0, 4, "SoNha")]
        self.assertEqual(mod.classify(s, list(s)), [])

    def test_micro_f1_and_ci_deterministic(self):
        rows = [{"tp": 3, "fp": 1, "fn": 0}, {"tp": 2, "fp": 0, "fn": 1}]
        self.assertAlmostEqual(mod.micro_f1(rows), 5 / 6)
        self.assertEqual(mod.bootstrap_ci(rows), mod.bootstrap_ci(rows))


if __name__ == "__main__":
    unittest.main()
