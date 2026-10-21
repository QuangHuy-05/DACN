"""Regression tests for A2: T2 new -> old with old-side street evidence and abstention."""

from __future__ import annotations

import csv
import importlib.util
from pathlib import Path
import tempfile
import unittest

from src.evaluation import t2_lookup as L
from src.evaluation import t2_reverse as R

ROOT = Path(__file__).resolve().parents[1]
GAZETTEER = ROOT / "data/processed/gazetteer/s3_v4_nso_dual_snapshot_release2"
DATA07 = ROOT / "data/processed/benchmark/07_bidirectional_pairs_verified.csv"
SNAPSHOT = ROOT / "data/interim/osm/osm_old_snapshot_full.csv"
SCRIPT = ROOT / "scripts/86_run_t2_reverse.py"
HAS_REAL_DATA = GAZETTEER.exists() and DATA07.exists() and SNAPSHOT.exists()


def edge(old_id, old_ward, row, merge="Hợp nhất toàn bộ", new_id="n1", new_ward="Phường Mới"):
    return L.make_edge(old_id, new_id, "Tỉnh Cũ", "Quận X", old_ward, "Tỉnh Mới", new_ward, new_id, "?", merge, row)


def table() -> L.T2Table:
    """New ward n1 fed by three old wards (o1 main form first); n2 fed by o4 only."""
    return L.T2Table([
        edge("o1", "Phường 1", 1),
        edge("o2", "Phường 2", 2),
        edge("o3", "Phường 3", 3),
        edge("o4", "Phường 4", 4, new_id="n2", new_ward="Phường Khác"),
    ])


def snap(osm_id, house, street, ward, district="Quận X", province="Tỉnh Cũ", text=None):
    return {"OSM_Type": "node", "OSM_ID": str(osm_id), "SoNha": house, "TenDuong": street, "PhuongXa": ward,
            "QuanHuyen": district, "TinhThanh": province,
            "ChuoiDiaChi": text or ", ".join(p for p in (house, street, ward, district, province) if p)}


NEW_FIELDS = {"province": "Tỉnh Mới", "ward": "Phường Mới", "district": ""}


class HouseNumberTests(unittest.TestCase):
    def test_leading_integer(self):
        self.assertEqual(R.house_int("12C"), 12)
        self.assertEqual(R.house_int("29-30"), 29)
        self.assertEqual(R.house_int("Số 7"), 7)
        self.assertIsNone(R.house_int(""))
        self.assertIsNone(R.house_int("Ngõ 5"))


class IndexTests(unittest.TestCase):
    def test_filters_are_applied_and_counted(self):
        rows = [
            snap(1, "1", "Phố A", "Phường 1"),
            snap(2, "3", "Phố A", "Phường 1"),  # dropped: Data 07 element id
            snap(3, "5", "Phố A", "Phường 2", text="5, Phố A, Phường 2"),  # dropped: text overlap
            snap(4, "7", "Đường A", "Phường 2"),  # dropped: (house, street_key) pair overlap ('Đường A' ~ 'A')
            snap(5, "9", "Phố A", "Phường 9"),  # not an old unit of the table
            snap(6, "11", "Phố A", ""),  # no ward
        ]
        index = R.build_reverse_street_index(
            table(), rows, exclude_ids={"node:2"}, exclude_texts={L.normalize_for_overlap("5, Phố A, Phường 2")},
            exclude_pairs={("7", "a")})
        rep = index.report
        self.assertEqual((rep["kept"], rep["dropped_id_overlap"], rep["dropped_text_overlap"],
                          rep["dropped_pair_overlap"], rep["no_unique_old_unit"], rep["no_ward"]), (1, 1, 1, 1, 1, 1))
        self.assertEqual(index.by_street["a"], [(("cũ", "quận x", "phường 1"), 1)])

    def test_wildcard_district_must_resolve_to_one_unit(self):
        tab = L.T2Table([edge("o1", "Phường 1", 1),
                         L.make_edge("o9", "n9", "Tỉnh Cũ", "Quận Y", "Phường 1", "Tỉnh Mới", "Phường Chín", "n9",
                                     "?", "Hợp nhất toàn bộ", 9)])
        index = R.build_reverse_street_index(tab, [snap(1, "1", "Phố A", "Phường 1", district="")], set(), set(), None)
        self.assertEqual(index.report["kept"], 0)
        self.assertEqual(index.report["no_unique_old_unit"], 1)


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.table = table()

    def index(self, rows):
        return R.build_reverse_street_index(self.table, rows, set(), set(), None)

    def test_unique_candidate_answers(self):
        d = R.decide_reverse(self.table, self.index([]), "N2", {"province": "Tỉnh Mới", "ward": "Phường Khác"},
                             "1", "Phố A")
        self.assertEqual(d.evidence, R.EVIDENCE_UNIQUE)
        for system in (R.STREET_REV_ABSTAIN, R.STREET_REV_STRONG, R.STREET_REV_HN, R.STREET_REV_MAIN):
            self.assertEqual(R.apply_reverse_system(system, d).answer.cid, "o4")

    def test_decisive_street(self):
        idx = self.index([snap(1, "2", "Phố A", "Phường 2"), snap(2, "4", "Phố A", "Phường 2")])
        d = R.decide_reverse(self.table, idx, "N2", NEW_FIELDS, "6", "Phố A")
        self.assertEqual((d.evidence, d.answer.cid, d.support, d.purity), (R.EVIDENCE_STREET, "o2", 2, 1.0))
        self.assertEqual(R.apply_reverse_system(R.STREET_REV_ABSTAIN, d).answer.cid, "o2")
        strong = R.apply_reverse_system(R.STREET_REV_STRONG, d)  # support 2 < 3
        self.assertTrue(strong.abstained and strong.warning)
        self.assertEqual(strong.reason, R.REASON_LOW_EVIDENCE)

    def test_no_evidence_abstains_or_falls_back(self):
        d = R.decide_reverse(self.table, self.index([]), "N2", NEW_FIELDS, "1", "Phố Z")
        self.assertEqual(d.evidence, R.EVIDENCE_NONE)
        self.assertEqual(d.confidence(), (0, 0.0, 0))
        res = R.apply_reverse_system(R.STREET_REV_ABSTAIN, d)
        self.assertTrue(res.abstained and res.warning)
        self.assertEqual(res.reason, L.REASON_AMBIGUOUS)
        main = R.apply_reverse_system(R.STREET_REV_MAIN, d)
        self.assertEqual(main.answer.cid, "o1")  # DEFAULT-MAIN order over all candidates
        self.assertFalse(main.warning)

    def test_plurality_and_main_pool(self):
        idx = self.index([snap(1, "2", "Phố A", "Phường 3"), snap(2, "4", "Phố A", "Phường 3"),
                          snap(3, "1", "Phố A", "Phường 2")])
        d = R.decide_reverse(self.table, idx, "N2", NEW_FIELDS, "", "Phố A")
        self.assertEqual((d.evidence, d.answer.cid, d.narrowed), (R.EVIDENCE_PLURALITY, "o3", 2))
        self.assertAlmostEqual(d.purity, 2 / 3)
        self.assertTrue(R.apply_reverse_system(R.STREET_REV_ABSTAIN, d).abstained)
        # MAIN falls back to DEFAULT-MAIN inside the narrowed pool {o2, o3}: o2 has the smaller source row.
        self.assertEqual(R.apply_reverse_system(R.STREET_REV_MAIN, d).answer.cid, "o2")
        self.assertTrue(R.apply_reverse_system(R.STREET_REV_SCORE, d, (1, 0.7, 0)).abstained)
        self.assertEqual(R.apply_reverse_system(R.STREET_REV_SCORE, d, (1, 0.6, 0)).answer.cid, "o3")

    def test_house_number_same_parity_nearest(self):
        idx = self.index([snap(1, "10", "Phố A", "Phường 2"), snap(2, "13", "Phố A", "Phường 3"),
                          snap(3, "40", "Phố A", "Phường 3")])
        # Query 12 (even): nearest odd 13 is ignored, nearest even is 10 (Phường 2).
        d = R.decide_reverse(self.table, idx, "N2", NEW_FIELDS, "12", "Phố A")
        res = R.apply_reverse_system(R.STREET_REV_HN, d)
        self.assertEqual((res.answer.cid, res.reason, res.flags["evidence"]), ("o2", "HOUSE_EVIDENCE", R.EVIDENCE_HOUSE))
        # Equidistant same-parity houses in two wards: no decision, abstain.
        idx_tie = self.index([snap(1, "10", "Phố A", "Phường 2"), snap(2, "14", "Phố A", "Phường 3")])
        tie = R.decide_reverse(self.table, idx_tie, "N2", NEW_FIELDS, "12", "Phố A")
        self.assertIsNone(tie.house_answer)
        self.assertTrue(R.apply_reverse_system(R.STREET_REV_HN, tie).abstained)
        # No house number in the query: no house step.
        self.assertIsNone(R.decide_reverse(self.table, idx, "N2", NEW_FIELDS, "", "Phố A").house_answer)

    def test_no_match_is_warned(self):
        d = R.decide_reverse(self.table, self.index([]), "N2", {"province": "Tỉnh Mới", "ward": "Phường Lạ"}, "1", "A")
        for system in (R.STREET_REV_MAIN, R.STREET_REV_ABSTAIN):
            res = R.apply_reverse_system(system, d)
            self.assertTrue(res.abstained and res.warning)
            self.assertEqual(res.reason, L.REASON_NO_MATCH)

    def test_confidence_order(self):
        unique = R.ReverseDecision((), "", None, R.EVIDENCE_UNIQUE, 1.0, 0, 0, 1, None)
        strong = R.ReverseDecision((), "", None, R.EVIDENCE_STREET, 1.0, 5, 5, 1, None)
        weak = R.ReverseDecision((), "", None, R.EVIDENCE_PLURALITY, 0.6, 9, 15, 2, None)
        none = R.ReverseDecision((), "", None, R.EVIDENCE_NONE, 0.0, 0, 0, 0, None)
        self.assertEqual(sorted([weak, none, unique, strong], key=lambda d: d.confidence(), reverse=True),
                         [unique, strong, weak, none])


def load_script():
    spec = importlib.util.spec_from_file_location("run_t2_reverse", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ScriptTests(unittest.TestCase):
    def test_refuses_existing_output(self):
        module = load_script()
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(module.main(["--out-dir", tmp]), 3)

    def test_declared_expectations_cover_prompt_facts(self):
        expected = load_script().EXPECTED
        self.assertEqual(expected["default_main_moi_to_cu_silent"], 554)
        self.assertEqual(expected["default_main_moi_to_cu_ci"], [0.040, 0.224])
        self.assertEqual(expected["wp1_street_l2_rows_without_street_in_index"], 162)


@unittest.skipUnless(HAS_REAL_DATA, "real gazetteer / Data 07 / OSM snapshot not available")
class RealDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src.evaluation import t2_scorer as S

        cls.table = L.T2Table.load(GAZETTEER)
        cls.rows07 = L.read_csv_rows(DATA07, ("ID_Node", "DiaChi_Cu", "DiaChi_Moi"))
        cls.snapshot = L.read_csv_rows(SNAPSHOT, R.REQUIRED_SNAPSHOT_COLUMNS)
        cls.ids = {r["ID_Node"] for r in cls.rows07}
        cls.texts = {L.normalize_for_overlap(r[c]) for r in cls.rows07 for c in ("DiaChi_Cu", "DiaChi_Moi")}
        cls.pairs = set()
        for r in cls.rows07:
            for text, kind in ((r["DiaChi_Cu"], "old"), (r["DiaChi_Moi"], "new")):
                house, street = S.house_and_street(S.split_address(text, kind)["head"])
                cls.pairs.add((L.normalize_for_overlap(house), L.street_key(street)))
        cls.index = R.build_reverse_street_index(cls.table, cls.snapshot, cls.ids, cls.texts, cls.pairs)

    def test_every_data07_element_is_in_the_snapshot_and_excluded(self):
        snapshot_ids = {R.element_id(r) for r in self.snapshot}
        self.assertEqual(len(self.ids & snapshot_ids), 600)
        self.assertEqual(self.index.report["dropped_id_overlap"], 600)

    def test_no_kept_row_leaks_a_data07_address(self):
        kept = 0
        for row in self.snapshot:
            street = L.street_key(row["TenDuong"])
            edges, _ = self.table.match_old("N2", row["TinhThanh"], row["QuanHuyen"], row["PhuongXa"])
            if not street or not row["PhuongXa"].strip() or len({e.old_entity_id for e in edges}) != 1:
                continue
            if R.element_id(row) in self.ids or L.normalize_for_overlap(row["ChuoiDiaChi"]) in self.texts:
                continue
            if (L.normalize_for_overlap(row["SoNha"]), street) in self.pairs:
                continue
            kept += 1
        self.assertEqual(kept, self.index.report["kept"])
        self.assertEqual(self.index.report["kept"], 8706)

    def test_kept_index_content_has_no_data07_element_text_or_pair(self):
        # Checks what the index holds, independent of the drop counters (review A2, N3).
        self.assertEqual(self.index.kept_ids & self.ids, set())
        self.assertEqual(self.index.kept_texts & self.texts, set())
        self.assertEqual(self.index.kept_pairs & self.pairs, set())
        self.assertEqual(sum(len(v) for v in self.index.by_street.values()), self.index.report["kept"])
        self.assertTrue(set(self.index.by_street) >= {street for _, street in self.index.kept_pairs})


if __name__ == "__main__":
    unittest.main()
