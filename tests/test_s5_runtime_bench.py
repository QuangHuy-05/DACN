import csv
import tempfile
import unittest
from pathlib import Path

from src.evaluation import s5_runtime as R


class RuntimeStatsTest(unittest.TestCase):
    def test_percentiles(self):
        self.assertEqual(R.percentile([1, 2, 3, 4, 5], 50), 3)
        self.assertAlmostEqual(R.percentile([1, 2, 3, 4], 50), 2.5)
        self.assertEqual(R.percentile([5], 95), 5)
        self.assertAlmostEqual(R.percentile(range(1, 101), 95), 95.05)
        with self.assertRaises(ValueError):
            R.percentile([], 50)

    def test_latency_summary_ms(self):
        s = R.latency_summary([0.01, 0.02, 0.03])
        self.assertEqual(s["n"], 3)
        self.assertAlmostEqual(s["p50_ms"], 20.0)
        self.assertAlmostEqual(R.throughput(30, 2.0), 15.0)

    def test_sample_is_fixed_and_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "c.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(["row_id", "old_text", "new_text"])
                for i in range(30):
                    w.writerow([i, f"old {i}", f"new {i}"])
            a = R.build_sample(path, str.strip, size=10, seed=1)
            self.assertEqual(a, R.build_sample(path, str.strip, size=10, seed=1))
            self.assertEqual(len(set(a)), 10)
            with self.assertRaises(ValueError):
                R.build_sample(path, str.strip, size=100)


if __name__ == "__main__":
    unittest.main()
