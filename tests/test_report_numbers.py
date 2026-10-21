"""G3-1 / B1: number traceability checker of the results chapter (scripts/79_check_report_numbers.py) and part-2 rules."""

import csv
import importlib
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = "scripts.79_check_report_numbers"
FIELDS = ["key", "printed", "source", "locator", "scale", "note"]


def load_module():
    return importlib.import_module(MODULE)


def write_sources(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in FIELDS})


class ParsingTests(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def test_vietnamese_number_format(self):
        parse = self.mod.parse_vn_number
        self.assertEqual(parse("0,965"), Decimal("0.965"))
        self.assertEqual(parse("10.597"), Decimal("10597"))
        self.assertEqual(parse("−0,203"), Decimal("-0.203"))
        self.assertEqual(parse("+0,028"), Decimal("0.028"))
        self.assertEqual(parse("92,3%"), Decimal("92.3"))
        self.assertEqual(self.mod.printed_decimals("0,0044"), 4)
        self.assertEqual(self.mod.printed_decimals("2.195"), 0)

    def test_extract_numbers_skips_identifiers_and_macros(self):
        tex = (r"T2 và H5 ở \data{07}, \bc{09} \src{\bc{09} §6}, \ngay{01/07/2025}, \rel{B/N-1}, G2-6, "
               r"\lbl{NOT_EVALUABLE}, \idm{way:1216036378}, \addr{11, Phố Khúc Hạo}, \sprint{3}, \hang{0}, "
               r"\cmidrule(lr){2-3} % 999 trong chú thích" "\n"
               r"accuracy 0,965 [0,831; 1,000], hiệu −0,203, +0,028, 10.597 cạnh, 92,3\%, 554/600, (\(k = 49\)).")
        self.assertEqual(self.mod.extract_numbers(tex),
                         ["0,965", "0,831", "1,000", "−0,203", "+0,028", "10.597", "92,3", "554", "600", "49"])

    def test_nested_braces_in_skipped_macro(self):
        self.assertEqual(self.mod.extract_numbers(r"\src{\bc{09} §6 và {mục 3}} còn 5"), ["5"])


class CheckRowTests(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "t.csv").write_text("system,direction,accuracy,delta\nA,x->y,0.388889,-0.057687\nB,x,1,2\n",
                                         encoding="utf-8-sig")
        (self.root / "m.json").write_text(json.dumps({"a": {"b": [0.9530642, 7]}, "c->d": 10}), encoding="utf-8")
        (self.root / "p.jsonl").write_text('{"id": "w:1", "sys": "S", "n": 10}\n{"id": "w:2", "sys": "S", "n": 2}\n',
                                           encoding="utf-8")
        (self.root / "r.md").write_text("# R\n## 3. Bảng\ncó 2.187 mã\n## 4. Khác\n99\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, printed, source, locator, scale=""):
        row = {"key": "k", "printed": printed, "source": source, "locator": locator, "scale": scale}
        return self.mod.check_row(row, self.root)

    def test_csv_filter_with_arrow_in_value_and_rounding(self):
        self.assertIsNone(self.check("0,389", "t.csv", "system=A&direction=x->y -> accuracy"))
        self.assertIsNone(self.check("0,3889", "t.csv", "system=A&direction=x->y -> accuracy"))
        self.assertIsNone(self.check("−0,058", "t.csv", "system=A -> delta"))
        self.assertIn("VALUE_MISMATCH", self.check("0,388", "t.csv", "system=A -> accuracy"))
        self.assertIn("VALUE_MISMATCH", self.check("−0,057", "t.csv", "system=A -> delta"))

    def test_escaped_ampersand_in_filter_value(self):
        (self.root / "g.csv").write_text("group,n\ngold=cu&D,11\ngold=cu,47\n", encoding="utf-8-sig")
        self.assertIsNone(self.check("11", "g.csv", "group=gold=cu%26D -> n"))
        self.assertIn("LOCATOR_ERROR", self.check("11", "g.csv", "group=gold=cu&D -> n"))

    def test_scale_and_sign(self):
        self.assertIsNone(self.check("95,3", "m.json", "a.b.0", "100"))
        self.assertIsNone(self.check("0,058", "t.csv", "system=A -> delta", "-1"))
        self.assertIn("VALUE_MISMATCH", self.check("0,058", "t.csv", "system=A -> delta"))

    def test_json_and_jsonl(self):
        self.assertIsNone(self.check("7", "m.json", "a.b.1"))
        self.assertIsNone(self.check("10", "m.json", "c->d"))
        self.assertIsNone(self.check("2", "p.jsonl", "id=w:2&sys=S -> n"))
        self.assertIn("LOCATOR_ERROR", self.check("2", "p.jsonl", "sys=S -> n"))

    def test_markdown_section(self):
        self.assertIsNone(self.check("2.187", "r.md", "section=3. Bảng"))
        self.assertIn("NOT_IN_SECTION", self.check("99", "r.md", "section=3. Bảng"))
        self.assertIn("LOCATOR_ERROR", self.check("99", "r.md", "section=9. Không có"))

    def test_markdown_match_is_token_bounded(self):
        # "10" must not be found inside "105", "0,10", "10,5" or "2.10"; "105" at a sentence end still matches.
        (self.root / "b.md").write_text("## 3. Tập\ncòn 105 dòng, 0,10 và 10,5; mã 2.10\n## 4\n10\n",
                                        encoding="utf-8")
        self.assertIn("NOT_IN_SECTION", self.check("10", "b.md", "section=3. Tập"))
        self.assertIsNone(self.check("105", "b.md", "section=3. Tập"))
        self.assertIsNone(self.check("0,10", "b.md", "section=3. Tập"))
        self.assertTrue(self.mod.number_in_text("10.000", "B = 10.000, seed"))
        self.assertFalse(self.mod.number_in_text("10.000", "B = 110.000"))

    def test_missing_source_and_ambiguous_filter(self):
        self.assertIn("MISSING_SOURCE", self.check("1", "none.csv", "a=b -> c"))
        self.assertIn("LOCATOR_ERROR", self.check("1", "t.csv", "system=Z -> accuracy"))
        self.assertIn("LOCATOR_ERROR", self.check("1", "t.csv", "system=A -> nope"))


class RunChecksTests(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "t.csv").write_text("system,accuracy,n\nA,0.965,600\n", encoding="utf-8-sig")
        self.tex = self.root / "c.tex"
        self.sources = self.root / "s.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self, *items):
        return [{"key": key, "printed": printed, "source": "t.csv", "locator": locator}
                for key, printed, locator in items]

    def test_each_occurrence_needs_its_own_row(self):
        self.tex.write_text("0,965 trên 600 cặp; lại 0,965.", encoding="utf-8")
        write_sources(self.sources, self.rows(("a", "0,965", "system=A -> accuracy"), ("n", "600", "system=A -> n")))
        result = self.mod.run_checks(self.tex, self.sources, self.root)
        self.assertEqual(result["problems"], ["UNCOVERED '0,965': 2 in tex, 1 rows"])
        write_sources(self.sources, self.rows(("a", "0,965", "system=A -> accuracy"),
                                              ("a2", "0,965", "system=A -> accuracy"),
                                              ("n", "600", "system=A -> n")))
        self.assertEqual(self.mod.run_checks(self.tex, self.sources, self.root)["problems"], [])
        self.assertEqual(self.mod.main(["--tex", str(self.tex), "--sources", str(self.sources),
                                        "--root", str(self.root)]), 0)

    def test_unused_row_duplicate_key_and_wrong_value_fail(self):
        self.tex.write_text("0,965", encoding="utf-8")
        write_sources(self.sources, self.rows(("a", "0,965", "system=A -> accuracy"),
                                              ("a", "0,964", "system=A -> accuracy")))
        problems = self.mod.run_checks(self.tex, self.sources, self.root)["problems"]
        self.assertIn("DUPLICATE_KEY a", problems)
        self.assertTrue(any("VALUE_MISMATCH" in p for p in problems))
        self.assertIn("UNUSED_ROWS '0,964': 1 rows, 0 in tex", problems)
        self.assertEqual(self.mod.main(["--tex", str(self.tex), "--sources", str(self.sources),
                                        "--root", str(self.root)]), 1)

    def test_missing_columns_rejected(self):
        self.sources.write_text("key,printed\na,1\n", encoding="utf-8-sig")
        self.tex.write_text("1", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.mod.run_checks(self.tex, self.sources, self.root)


class RepositoryChapterTests(unittest.TestCase):
    """The committed chapter and its number_sources.csv must pass the checker."""

    def test_chapter_numbers_trace_to_sources(self):
        mod = load_module()
        if not mod.DEFAULT_TEX.exists() or not mod.DEFAULT_CSV.exists():
            self.skipTest("chapter files not present")
        result = mod.run_checks(mod.DEFAULT_TEX, mod.DEFAULT_CSV, ROOT)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["rows"], result["numbers_in_tex"])
        self.assertGreater(result["rows"], 200)

    def test_hypothesis_statuses_match_report_14(self):
        # The chapter may not upgrade or soften H5, E2, E3 (statuses of report 14 / hypotheses.csv).
        path = ROOT / "data/processed/evaluation/sprint04/group1_summary_20261015_v2/tables/hypotheses.csv"
        tex = (ROOT / "docs/report/chapter_results.tex").read_text(encoding="utf-8")
        with path.open(encoding="utf-8-sig", newline="") as handle:
            statuses = {row["Ma"]: row["TrangThai"] for row in csv.DictReader(handle)}
        self.assertEqual(statuses["H5"], "NOT_SUPPORTED")
        self.assertIn(r"\textbf{H5: \lbl{NOT_SUPPORTED}}", tex)
        self.assertEqual(statuses["E2"], "INCONCLUSIVE")
        self.assertIn(r"\textbf{Trạng thái E2: \lbl{INCONCLUSIVE}.}", tex)
        self.assertEqual(statuses["E3"], "SUPPORTED")
        self.assertIn(r"(E3, \lbl{SUPPORTED})", tex)

    def test_part2_hypothesis_table_matches_report_14(self):
        # B1: the summary table of part 2 lists every hypothesis with the status of report 14, never an upgraded one.
        path = ROOT / "data/processed/evaluation/sprint04/group1_summary_20261015_v2/tables/hypotheses.csv"
        tex = (ROOT / "docs/report/chapter_results.tex").read_text(encoding="utf-8")
        with path.open(encoding="utf-8-sig", newline="") as handle:
            statuses = {row["Ma"]: row["TrangThai"] for row in csv.DictReader(handle)}
        table = tex[tex.index(r"\label{tab:hyp}"):]
        table = table[:table.index(r"\end{tabularx}")]
        for code, status in statuses.items():
            self.assertIn(f"{code} & \\lbl{{{status}}} &", table, code)
        self.assertIn(r"\textbf{H1: \lbl{NOT_TESTABLE}}", tex)

    def test_part2_sections_written_with_required_labels(self):
        tex = (ROOT / "docs/report/chapter_results.tex").read_text(encoding="utf-8")
        self.assertNotIn("chưa viết", tex)

        def section(start, end):
            # whitespace-normalised so that a phrase broken across source lines still matches
            return " ".join(tex[tex.index(start):tex.index(end)].split())

        # Tier-2 neural evidence is labelled LOCAL_CPU_RETRAINED and kept as a proposal of report 32.
        h3 = section(r"\label{sec:h3}", r"\label{sec:e1}")
        e1 = section(r"\label{sec:e1}", r"\label{sec:h2}")
        for part in (h3, e1):
            self.assertIn(r"\lbl{LOCAL_CPU_RETRAINED}", part)
            self.assertIn(r"chưa phải quyết định của \bc{14}", part)
        # A1 is reported as a negative result.
        ctx = section(r"\label{sec:t1ctx}", r"\subsection{Trạng thái H5}")
        self.assertIn(r"\lbl{NEGATIVE_RESULT}", ctx)
        # E2 after G2-7a keeps the status of report 14.
        e2 = section(r"\label{sec:e2}", r"\subsection{Phần T2 của H5")
        self.assertIn(r"\lbl{NEEDS_NEW_SOURCE}", e2)
        self.assertNotIn("đang kiểm 298", e2)
        # A2: the new-to-old subsection is present, keeps E3 at report 14 and states its limits.
        rev = section(r"\label{sec:t2rev}", r"\subsection{Chuẩn hóa tên và điều kiện pipeline}")
        self.assertIn(r"trạng thái E3 vẫn là \lbl{SUPPORTED} theo \bc{14}", rev)
        self.assertIn("không được ngoại suy", rev)
        self.assertNotIn("sẽ được bổ sung", tex)
        # The defined constant \hang may only wrap a zero ("CI chứa/loại 0").
        import re
        self.assertEqual(set(re.findall(r"\\hang\{([^}]*)\}", tex)), {"0"})


if __name__ == "__main__":
    unittest.main()
