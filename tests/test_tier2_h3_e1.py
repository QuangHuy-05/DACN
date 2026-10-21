"""A3 tests: Tier 2 of WP4 (H3/E1 on the six LOCAL_CPU_RETRAINED neural checkpoints) is complete and consistent.

Read-only checks of the versioned run cpu_hypotheses_tier2_20261021_v1; skipped when the run is absent.
"""

from __future__ import annotations

import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "data/processed/evaluation/sprint04/cpu_hypotheses_tier2_20261021_v1/tier2_local_neural"
INTERIM_INPUTS = ROOT / "data/interim/modeling/sprint04/cpu_hypotheses_tier2_20261021_v1/tier2/inputs"
OLD_INPUTS = ROOT / "data/interim/modeling/sprint04/cpu_hypotheses_20261016_v1/tier2/inputs"
WP3B_PER_SEED = ROOT / "data/processed/evaluation/sprint04/multiseed_20261015_v1/tables/per_seed.csv"
CHECKPOINTS = [f"{m}_seed{s}" for m in ("pcrf", "dyn") for s in (42, 1337, 2025)]
H3_CONDITIONS = {"recomposed_original_order", "reverse", "shuffle_seed42", "shuffle_seed1337", "shuffle_seed2025"}
E1_CONDITIONS = {"original_text", "commas_drop|case_keep", "commas_keep|case_lower", "commas_drop|case_lower"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict]:
    raw = path.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf"), f"{path.name} is not utf-8-sig"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


@unittest.skipUnless((RUN / "tier2_metrics.json").exists(), "Tier 2 run not present")
class Tier2RunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((RUN / "run_manifest.json").read_text(encoding="utf-8"))
        cls.metrics = json.loads((RUN / "tier2_metrics.json").read_text(encoding="utf-8"))
        cls.rows = read_csv(RUN / "tier2_per_checkpoint.csv")

    def test_complete_with_label_and_smoke(self):
        self.assertEqual(self.manifest["status"], "COMPLETE")
        self.assertEqual(self.manifest["label"], "LOCAL_CPU_RETRAINED")
        self.assertEqual(sorted(self.metrics["checkpoints_scored"]), sorted(CHECKPOINTS))
        for name in CHECKPOINTS:   # original_text predictions equal the WP3b test predictions
            self.assertEqual(self.metrics["smoke"][name], {"spans_equal": True, "t1_equal": True, "n": 100})

    def test_declared_before_scoring_and_hashes(self):
        self.assertLess(self.manifest["created_at_utc"], self.manifest["finished_at_utc"])
        for name, digest in self.manifest["outputs_sha256"].items():
            self.assertEqual(sha256(RUN / name), digest, name)
        self.assertEqual(len(self.manifest["prediction_sha256"]), 6 * 9)

    def test_inputs_identical_to_prepared_tier1_inputs(self):
        for name, digest in self.manifest["input_sha256"].items():
            if OLD_INPUTS.exists():
                self.assertEqual(sha256(OLD_INPUTS / f"{name}.jsonl"), digest, name)
            if INTERIM_INPUTS.exists():
                self.assertEqual(sha256(INTERIM_INPUTS / f"{name}.jsonl"), digest, name)

    def test_rows_cover_every_checkpoint_and_condition_once(self):
        self.assertEqual(len(self.rows), 6 * (len(H3_CONDITIONS) + len(E1_CONDITIONS)))
        keys = [(r["system"], r["seed"], r["experiment"], r["condition"]) for r in self.rows]
        self.assertEqual(len(keys), len(set(keys)))
        for row in self.rows:
            self.assertEqual(row["label"], "LOCAL_CPU_RETRAINED")
            expected = H3_CONDITIONS if row["experiment"] == "H3" else E1_CONDITIONS
            self.assertIn(row["condition"], expected)
            self.assertEqual(row["n_samples"], "100")

    def test_original_text_reproduces_wp3b_f1(self):
        wp3b = {(r["variant"], r["seed"]): float(r["t0_f1"]) for r in read_csv(WP3B_PER_SEED)}
        variant = {"PHOBERT-CRF": "pcrf", "PROPOSED-DYN": "dyn"}
        originals = [r for r in self.rows if r["condition"] == "original_text"]
        self.assertEqual(len(originals), 6)
        for row in originals:
            self.assertAlmostEqual(float(row["f1"]), wp3b[(variant[row["system"]], row["seed"])], places=4)

    def test_mean_std_table(self):
        summary = read_csv(RUN / "tier2_mean_std.csv")
        self.assertEqual(len(summary), 2 * 9)
        for row in summary:
            self.assertEqual(row["n_seeds"], "3")


if __name__ == "__main__":
    unittest.main()
