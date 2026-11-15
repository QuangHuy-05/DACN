"""Unit tests for scripts/107_build_t2_tracker.py and docs/sprints/sprint_04/tracker/t2_tracker.json."""
from __future__ import annotations

import importlib
import json
from pathlib import Path
import tempfile
import unittest

S107 = importlib.import_module("scripts.107_build_t2_tracker")
REPO_ROOT = Path(__file__).resolve().parents[1]
TRACKER_JSON = REPO_ROOT / "docs/sprints/sprint_04/tracker/t2_tracker.json"


class TestT2Tracker(unittest.TestCase):
    def test_tracker_json_is_valid(self) -> None:
        self.assertTrue(TRACKER_JSON.exists(), f"Missing {TRACKER_JSON}")
        raw = TRACKER_JSON.read_text(encoding="utf-8")
        data = json.loads(raw)
        self.assertIsInstance(data, dict)
        S107.validate_tracker_data(data)

    def test_all_packages_have_id_report_verdict(self) -> None:
        data = S107.load_tracker_data(TRACKER_JSON)
        packages = data.get("packages", [])
        self.assertGreater(len(packages), 0)
        for pkg in packages:
            for field in ("id", "report", "verdict"):
                self.assertIn(field, pkg)
                self.assertTrue(str(pkg[field]).strip(), f"Empty {field} in {pkg}")

    def test_generated_html_contains_all_package_ids_and_no_interim_path(self) -> None:
        data = S107.load_tracker_data(TRACKER_JSON)
        with tempfile.TemporaryDirectory() as tmpdir:
            out_file = Path(tmpdir) / "index.html"
            rc = S107.main(["--out", str(out_file)])
            self.assertEqual(rc, 0)
            self.assertTrue(out_file.exists())
            html_text = out_file.read_text(encoding="utf-8")

        for pkg in data["packages"]:
            pkg_id = str(pkg["id"])
            self.assertIn(pkg_id, html_text, f"Missing package id {pkg_id!r} in generated HTML")

        self.assertNotIn("data/interim", html_text)
        self.assertIn("A15, TB729, A19 nay là tập phát triển; chỉ tập dự trữ là kiểm tra ngoài", html_text)
        self.assertIn(str(data["updated"]), html_text)


if __name__ == "__main__":
    unittest.main()
