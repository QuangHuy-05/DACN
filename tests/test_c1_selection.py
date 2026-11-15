"""Synthetic-only regression checks for the C1 metadata selector."""
from __future__ import annotations
import csv
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/115_select_c1_sources.py"
SPEC = importlib.util.spec_from_file_location("c1_selection", SCRIPT)
SELECTOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SELECTOR)


def source(doc_id, group="C1-GOV", province="Cao Bằng", issuer="SYNTHETIC"):
    row = dict.fromkeys(SELECTOR.FIELDS, "")
    row.update(doc_id=doc_id, group=group, province_new=province, issuer=issuer,
               url="https://example.invalid/" + doc_id, status="DOWNLOADED",
               pages="10", est_rows="100", has_new_address="YES",
               has_old_ward_basis="YES", sha256="a" * 64)
    return row


class C1SelectionTests(unittest.TestCase):
    def test_reproducible_and_input_order_invariant(self):
        rows = [source(str(i), province=p) for i, p in enumerate(SELECTOR.PROVINCES)]
        first = SELECTOR.select_sources(rows)
        self.assertEqual(first, SELECTOR.select_sources(rows))
        self.assertEqual(first, SELECTOR.select_sources(list(reversed(rows))))
        self.assertNotEqual(first, SELECTOR.select_sources(rows, seed=1))

    def test_province_cap_strata_and_keep_all_documents_per_province(self):
        rows = [source(str(i), province=p) for i, p in enumerate(SELECTOR.PROVINCES)]
        chosen = SELECTOR.select_sources(rows)
        self.assertEqual(len({row["province_new"] for row in chosen}), 8)
        self.assertEqual({SELECTOR.PROVINCES[row["province_new"]][1] for row in chosen},
                         set(SELECTOR.REGIONS))
        duplicate = source("extra", province=chosen[0]["province_new"])
        result = SELECTOR.select_sources(rows + [duplicate])
        self.assertIn("extra", {row["doc_id"] for row in result})
        self.assertEqual(len(result), 9)

    def test_sparse_strata_redistribute(self):
        provinces = ["Cao Bằng", "Lào Cai", "Lai Châu", "Điện Biên", "Sơn La",
                     "Thái Nguyên", "Lạng Sơn", "Bắc Ninh", "Phú Thọ", "Cà Mau"]
        result = SELECTOR.select_sources([source(str(i), province=p)
                                          for i, p in enumerate(provinces)])
        self.assertEqual(len(result), 8)
        self.assertIn("Cà Mau", {row["province_new"] for row in result})

    def test_bank_cap_is_on_issuer_not_documents(self):
        rows = [source(str(i), "C1-BANK", "MULTI", "SYNTHETIC BANK " + str(i))
                for i in range(5)]
        chosen = SELECTOR.select_sources(rows)
        self.assertEqual(len({row["issuer"] for row in chosen}), 2)
        more = source("extra", "C1-BANK", "MULTI", chosen[0]["issuer"])
        result = SELECTOR.select_sources(rows + [more])
        self.assertEqual(len(result), 3)

    def test_evidence_and_access_gates(self):
        rows = [source("good")]
        for field, value in (("has_old_ward_basis", "UNCLEAR"),
                             ("has_old_ward_basis", "NO"),
                             ("has_new_address", "NO"),
                             ("status", "NOT_ACCESSED"),
                             ("status", "LISTED_ONLY")):
            row = source(field + value)
            row[field] = value
            rows.append(row)
        rows.append(source("thon", "THON"))
        self.assertEqual([r["doc_id"] for r in SELECTOR.select_sources(rows)], ["good"])

    def test_excluded_government_provinces_and_banks(self):
        rows = [source("capital", province="Thành phố Hà Nội"),
                source("southcity", province="Hồ Chí Minh")]
        rows += [source(bank, "C1-BANK", "MULTI", bank.upper())
                 for bank in SELECTOR.EXCLUDED_BANKS]
        rows.append(source("bank_city", "C1-BANK", "Hồ Chí Minh", "SYNTHETIC BANK"))
        self.assertEqual([r["doc_id"] for r in SELECTOR.select_sources(rows)], ["bank_city"])

    def test_unknown_province_duplicate_id_url_and_missing_digest_fail(self):
        for mutation in ("province", "id", "url", "sha"):
            rows = [source("a"), source("b")]
            if mutation == "province":
                rows[0]["province_new"] = "UNKNOWN"
            elif mutation == "id":
                rows[1]["doc_id"] = "a"
            elif mutation == "url":
                rows[1]["url"] = rows[0]["url"]
            else:
                rows[0]["sha256"] = ""
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                SELECTOR.select_sources(rows)

    def test_csv_bom_roundtrip_and_required_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sources.csv"
            SELECTOR.write_csv(path, [source("a")], list(SELECTOR.FIELDS))
            self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertEqual(SELECTOR.load_sources(path), [source("a")])
            path.write_text("doc_id\na\n", encoding="utf-8-sig")
            with self.assertRaises(ValueError):
                SELECTOR.load_sources(path)

    def test_page_sampling_seed_and_cap(self):
        self.assertEqual(SELECTOR.select_pages(28), list(range(1, 29)))
        first = SELECTOR.select_pages(70)
        self.assertEqual(len(first), 25)
        self.assertEqual(first, SELECTOR.select_pages(70))
        self.assertNotEqual(first, SELECTOR.select_pages(70, seed=1))

    def test_empty_selection(self):
        self.assertEqual(SELECTOR.select_sources([]), [])


if __name__ == "__main__":
    unittest.main()

