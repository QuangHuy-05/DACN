import importlib.util
from pathlib import Path
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import importlib
import io

from src.evaluation.t2_extra_metrics import (
    ambiguity_removed,
    stratified,
    summarize_ambiguity,
    value_added_vs_default,
)


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "112_gate_t2_lane_anchors.py"
SPEC = importlib.util.spec_from_file_location("lane_gate", SCRIPT)
LANE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LANE)
DIAG = importlib.import_module("scripts.113_diagnose_t2_a24")
DEV_ANCHORS = importlib.import_module("scripts.114_gate_t2_dev_anchors")


class ExtraMetricTests(unittest.TestCase):
    def test_ambiguity_removed_single_set_refusal_and_wrong(self):
        self.assertEqual(ambiguity_removed({"a", "b", "c", "d"}, {"keys": {"a"}, "gold": {"a"}})["g"], 2.0)
        result = ambiguity_removed({"a", "b", "c", "d"}, {"keys": {"a", "b"}, "gold": {"a", "b"}})
        self.assertEqual(result["g"], 1.0)
        self.assertEqual(result["normalized_g"], 0.5)
        refused = ambiguity_removed({"a", "b"}, None, {"a"})
        self.assertEqual((refused["g"], refused["refused"]), (0.0, 1))
        wrong = ambiguity_removed({"a", "b"}, {"keys": {"b"}, "gold": {"a"}})
        self.assertEqual((wrong["g"], wrong["wrong"]), (0.0, 1))

    def test_ambiguity_aggregate_excludes_single_candidate_from_normalization(self):
        rows = [
            {"cands": {"a", "b"}, "answer": {"keys": {"a"}, "gold": {"a"}}},
            {"cands": {"a"}, "answer": {"keys": {"a"}, "gold": {"a"}}},
        ]
        result = summarize_ambiguity(rows)
        self.assertEqual(result["mean_g"], 0.5)
        self.assertEqual(result["mean_normalized_g"], 1.0)
        self.assertEqual(result["normalized_rows"], 1)

    def test_value_added_uses_single_answers_only(self):
        rows = [
            {"answered": True, "correct": True, "default_correct": False},
            {"answered": True, "correct": False, "default_correct": True},
            {"answered": False, "set_size": 2, "correct": False, "default_correct": False},
        ]
        result = value_added_vs_default(rows)
        self.assertEqual(result["system_correct_default_wrong"], 1)
        self.assertEqual(result["system_wrong_default_correct"], 1)
        self.assertEqual(result["single_answer_rows"], 2)

    def test_stratified_counts_information_coverage(self):
        rows = [
            {"kind": "STREET", "answered": True, "set_size": 0},
            {"kind": "STREET", "answered": False, "set_size": 2},
            {"kind": "NO_STREET", "answered": False, "set_size": 0},
        ]
        result = stratified(rows, "kind")
        self.assertEqual(result["STREET"]["rows"], 2)
        self.assertEqual(result["STREET"]["informative_coverage"], 1.0)
        self.assertEqual(result["NO_STREET"]["informative_coverage"], 0.0)


class LaneAnchorTests(unittest.TestCase):
    def test_extracts_lane_and_slash_house_numbers(self):
        self.assertEqual(LANE.extract_query_number("", "Ngõ 12 Phố Tổng Hợp", LANE.KIND_LANE), (12, "lane"))
        self.assertEqual(LANE.extract_query_number("34/5/6", "", "STREET"), (34, "slash_house"))
        self.assertEqual(LANE.extract_query_number("34", "", "STREET"), (34, "house"))
        self.assertEqual(LANE.extract_query_number("", "Số 8, Ngõ 12 Phố Tổng Hợp", LANE.KIND_LANE), (12, "lane"))

    def test_snapshot_anchors_reuse_existing_point_index(self):
        snapshot = "OSM_Type,OSM_ID,SoNha,TenDuong,HinhHoc\nnode,1,12,Đường Mẫu,\"node:0.0,0.0\"\nway,2,14,Đường Mẫu,way:synthetic\n"
        coords = "element_id,source,lon,lat\nnode:1,snapshot,0,0\nnode:3,other,0,0\n"
        with patch.object(Path, "open", side_effect=[io.StringIO(coords), io.StringIO(snapshot)]):
            anchors = LANE._snapshot_anchors({"mẫu"})["mẫu"]
        self.assertEqual(len(anchors), 1)
        self.assertEqual(anchors[0]["number"], 12)
        self.assertEqual((anchors[0]["point"].x, anchors[0]["point"].y), (0, 0))

    def test_later_way_rename_or_removal_invalidates_lane(self):
        import osmium
        from src.data import osm_boundaries
        def way(tags, visible=True):
            return SimpleNamespace(id=1, timestamp=LANE.CUTOFF, visible=visible,
                                   tags=tags, nodes=[SimpleNamespace(ref=1), SimpleNamespace(ref=2)])
        initial = way({"name": "Ngõ 12 Đường Mẫu", "highway": "service"})
        changes = [way({"name": "Đường Khác", "highway": "service"}),
                   way({"name": "Ngõ 12 Đường Mẫu"}), way({}, False)]
        for changed in changes:
            with self.subTest(tags=changed.tags):
                def read_empty_nodes(path, ids):
                    self.assertEqual(list(ids), [])
                with patch.object(Path, "is_file", return_value=True), \
                     patch.object(osmium, "FileProcessor", return_value=[initial, changed]), \
                     patch.object(osm_boundaries, "read_nodes", side_effect=read_empty_nodes):
                    self.assertEqual(dict(LANE._lane_anchors({"mẫu"}, {})), {})

    def test_matches_named_lane_way(self):
        result = LANE.parse_lane_way_name("Ngách 8 Đường Mẫu")
        self.assertEqual(result, (8, "mẫu"))
        self.assertIsNone(LANE.parse_lane_way_name("Đường Mẫu"))

    def test_brackets_query_between_same_parity_anchors(self):
        self.assertEqual(LANE.bracket_gap(23, [19, 25]), 6)
        self.assertIsNone(LANE.bracket_gap(23, [20, 26]))
        self.assertIsNone(LANE.bracket_gap(23, [19]))

    def test_label_free_resolver_does_not_access_gold_columns(self):
        class GuardedRow(dict):
            def __getitem__(self, key):
                if key in ("gold", "gold_status"):
                    raise AssertionError("Label accessed by label-free resolver")
                return super().__getitem__(key)
        row = GuardedRow(cands=(), kind="STREET", lookup_reason="", L=None, b1=None)
        builder = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
        resolver = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
        with patch.object(resolver, "resolve_row_without_gold", return_value={"answered": 0}):
            self.assertEqual(builder.resolve_dump_without_gold({"rows": [row]}, {}, {"features": []}), [{"answered": 0}])

    def test_gate_pooled_counts_do_not_duplicate_csv_rows(self):
        import shapely
        polygon = shapely.box(-1, -1, 1, 1)  # synthetic geometry outside the study region
        row = {"dataset": "a24", "row_id": "synthetic-row", "code": "TEST",
               "answered": False, "street_key": "mẫu", "number": 12,
               "number_source": "house", "new_poly": polygon, "cands": {"a": polygon}}
        anchors = {"mẫu": [{"number": n, "point": shapely.Point(0, 0)} for n in (10, 14)]}
        csv_text = []
        class Capture(io.StringIO):
            def close(self):
                csv_text.append(self.getvalue())
                super().close()
        with patch.object(LANE, "_primary_rows", return_value=[row]), \
             patch.object(LANE, "_load_pickle", return_value={"lines": {}}), \
             patch.object(LANE, "_lane_anchors", return_value=anchors), \
             patch.object(LANE, "_snapshot_anchors", return_value={}), \
             patch.object(Path, "mkdir"), patch.object(Path, "open", return_value=Capture()), \
             patch.object(Path, "write_text") as write_json, patch("builtins.print"):
            self.assertEqual(LANE.run(), 0)
        import json
        counts = json.loads(write_json.call_args.args[0])
        self.assertEqual(counts["a24"]["ab_bracket"], 1)
        self.assertEqual(counts["pooled"]["ab_bracket"], 1)
        self.assertEqual(counts["pooled"]["same_old_polygon"], 1)
        self.assertEqual(counts["status"], "GATE_FAIL")
        self.assertEqual(len(csv_text[0].strip().splitlines()), 2)

    def test_label_free_no_street_uses_runner_prefix_contract(self):
        builder = importlib.import_module("scripts.111_build_t2_dev_pooled_v2")
        resolver = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
        candidates = [SimpleNamespace(key=("Tỉnh Mẫu", "Huyện Mẫu", name)) for name in ("Xã Tổng Hợp", "Xã Minh Họa")]
        row = {"cands": candidates, "kind": resolver.K.KIND_NO_STREET, "lookup_reason": "", "L": None,
               "b1": None, "head": "Thôn Tổng Hợp", "code": "TEST"}
        with patch.object(resolver, "resolve_row_without_gold", return_value={"answered": 0}):
            self.assertEqual(builder.resolve_dump_without_gold({"rows": [row], "geo": {}}, {"place": True},
                                                               {"features": []}), [{"answered": 0}])


class DiagnosisTests(unittest.TestCase):
    def test_settlement_keys_keep_type_and_canonical_abbreviations(self):
        self.assertNotEqual(DIAG.settlement_keys("Khu phố 1"), DIAG.settlement_keys("Ấp 1"))
        self.assertEqual(DIAG.settlement_keys("KP Tổng Hợp"), DIAG.settlement_keys("Khu phố Tổng Hợp"))
        self.assertEqual(DIAG.settlement_keys("TDP Mẫu"), DIAG.settlement_keys("Tổ dân phố Mẫu"))
        self.assertEqual(DIAG.settlement_keys("Tổ 12"), set())

    def test_settlement_gate_sensitivity_excludes_self_unresolved_and_numeric(self):
        def row(identity, head, code="TEST", status="RESOLVED"):
            return dict(dataset="a24", row_id=identity, head=head, code=code, province="Tỉnh Mẫu",
                        scored=True, gold_status=status, gold=("a", "b", "c"))
        rows = [row("q", "Khu phố 1"), row("other", "Ấp 1"),
                row("typed", "KP 1", "OTHER"), row("bad", "Khu phố 1", status="AMBIGUOUS")]
        result = DIAG.settlement_gate(rows, {("a24", "q")})
        self.assertEqual(result["legacy_province"], 1)
        self.assertEqual(result["typed_province"], 1)
        self.assertEqual(result["typed_province_no_numeric"], 0)
        self.assertEqual(result["typed_code"], 0)
        self.assertEqual(result["status"], "GATE_FAIL")
        self.assertEqual(DIAG.settlement_gate(rows[:1], {("a24", "q")})["typed_province"], 0)

    def make_row(self, **changes):
        evidence = SimpleNamespace(usable=True, unusable_reason="", n_lines_any=1, n_lines_near=1, lengths={50: {}})
        return {"gold": ("Tỉnh Mẫu", "Huyện Mẫu", "Xã Mẫu"), "street": "Đường Tổng Hợp",
                "head": "Thôn Tổng Hợp", "L": SimpleNamespace(ge=evidence), **changes}

    def test_answer_and_sets_precede_geometry_and_head(self):
        row = self.make_row(street="")
        for source in ("STREET", "B1-BLOCK", "PLACE"):
            outcome = {"answered": 1, "key": row["gold"], "source": source}
            self.assertEqual(DIAG.classify_row(row, outcome, {})[:2], ("ANSWER_OK", source))
            outcome["key"] = ("Tỉnh Mẫu", "Huyện Mẫu", "Xã Khác")
            self.assertEqual(DIAG.classify_row(row, outcome, {})[0], "ANSWER_WRONG")
        for keys, expected in (((row["gold"], "b"), "SET_HIT"), (("b", "c"), "SET_MISS"), ((row["gold"],), "SET_SINGLE")):
            outcome = {"answered": 0, "set_size": len(keys), "set_keys": keys, "source": "X3B_SET"}
            self.assertEqual(DIAG.classify_row(row, outcome, {})[0], expected)

    def test_no_information_categories_are_exclusive(self):
        outcome = {"answered": 0, "set_size": 0, "source": ""}
        row = self.make_row(street="")
        self.assertEqual(DIAG.classify_row(row, outcome, {})[:3], ("NO_STREET", "", "SETTLEMENT"))
        row["street"] = "Đường Tổng Hợp"
        self.assertEqual(DIAG.classify_row(row, outcome, {"cands": {"a": None}})[0], "GEOM_UNUSABLE:WARD_INCOMPLETE")
        row["L"].ge.n_lines_any = 0
        self.assertEqual(DIAG.classify_row(row, outcome, {"new": object()})[0], "NO_STREET_GEOMETRY")
        row["L"].ge.n_lines_any = 1
        row["L"].ge.n_lines_near = 0
        self.assertEqual(DIAG.classify_row(row, outcome, {"new": object()})[0], "STREET_NOT_IN_NEW_WARD")
        row["L"].ge.n_lines_near = 1
        row["L"].ge.lengths = {50: dict.fromkeys("abcd", 31)}
        self.assertEqual(DIAG.classify_row(row, outcome, {"new": object()})[0], "MULTI_TOUCHED_4+")
        row["L"].ge.lengths = {50: {}}
        self.assertEqual(DIAG.classify_row(row, outcome, {})[0], "GEOM_UNUSABLE:NO_NEW_POLYGON")
        self.assertEqual(DIAG.classify_row(row, outcome, {"new": object()})[0], "OTHER")
        row["L"].ge.n_lines_any = row["L"].ge.n_lines_near = 0
        row["L"].ge.unusable_reason = "NO_NEW_POLYGON"
        self.assertEqual(DIAG.classify_row(row, outcome, {"line_count": 1})[0], "GEOM_UNUSABLE:NO_NEW_POLYGON")

    def test_settlement_requires_readable_explicit_name(self):
        self.assertEqual(len(DIAG.settlement_names("Thôn Tổng Hợp, Tòa nhà Mẫu")), 1)
        self.assertEqual(DIAG.settlement_names("Tổ 12"), set())
        self.assertEqual(DIAG.settlement_names("Ấp 12"), {"12"})

    def test_unusable_ward_zero_counters_do_not_claim_street_is_outside(self):
        row = self.make_row()
        outcome = {"answered": 0, "set_size": 0, "source": ""}
        evidence = row["L"].ge
        evidence.usable = False
        evidence.n_lines_any = evidence.n_lines_near = 0
        geometry = {"new": object(), "line_count": 1}
        for reason in ("WARD_NEW_NOT_COVERED", "WARD_PURE_MERGE_AREA_MISMATCH"):
            evidence.unusable_reason = reason
            self.assertEqual(DIAG.classify_row(row, outcome, geometry)[0], "OTHER")
        evidence.unusable_reason = "WARD_NO_NEW_POLYGON"
        self.assertEqual(DIAG.classify_row(row, outcome, geometry)[0], "GEOM_UNUSABLE:NO_NEW_POLYGON")


class DevelopmentAnchorTests(unittest.TestCase):
    def anchor(self, identity, number, old="old", **changes):
        return dict(dataset="a15", row_id=identity, code="TEST", house=str(number),
                    street="Đường Tổng Hợp", scored=True, gold_status="RESOLVED", gold=old, **changes)

    def query(self, number="12"):
        class Query(dict):
            def __getitem__(self, key):
                if key in ("gold", "gold_status"):
                    raise AssertionError("Query label accessed")
                return super().__getitem__(key)
        return Query(dataset="a24", row_id="q", code="TEST", house=number, street="Đường Tổng Hợp")

    def test_query_labels_are_inaccessible_and_nearest_bracket_is_used(self):
        index = DEV_ANCHORS.build_anchor_index([self.anchor("l", 10), self.anchor("u", 14),
                                               self.anchor("far", 18, old="other")])
        result = DEV_ANCHORS.count_query(self.query(), index)
        self.assertEqual((result["bracket"], result["same_old_unit"]), (1, 1))

    def test_excludes_same_row_same_site_wrong_parity_and_other_ward(self):
        anchors = [self.anchor("same", 12), self.anchor("odd", 11), self.anchor("low", 10)]
        other = self.anchor("other", 14)
        other["code"] = "OTHER"
        anchors.append(other)
        index = DEV_ANCHORS.build_anchor_index(anchors)
        self.assertEqual(DEV_ANCHORS.count_query(self.query(), index)["bracket"], 0)
        query = self.query("10")
        query.update(dataset="a15", row_id="low")
        self.assertEqual(DEV_ANCHORS.count_query(query, index)["lower_anchors"], 0)

    def test_same_site_rule_is_called_and_unresolved_anchor_is_excluded(self):
        unresolved = self.anchor("bad", 14)
        unresolved["gold_status"] = "AMBIGUOUS"
        index = DEV_ANCHORS.build_anchor_index([self.anchor("low", 10), unresolved, self.anchor("up", 16)])
        with patch("src.evaluation.t2_external_bank.same_site", return_value=True) as same_site:
            self.assertEqual(DEV_ANCHORS.count_query(self.query(), index)["bracket"], 0)
            self.assertEqual(same_site.call_count, 2)
        self.assertEqual(DEV_ANCHORS.count_query(self.query(), index)["upper_anchors"], 1)

    def test_tied_nearest_anchors_with_conflicting_labels_are_not_same_old(self):
        index = DEV_ANCHORS.build_anchor_index([self.anchor("l", 10), self.anchor("u", 14),
                                               self.anchor("tie", 14, old="other")])
        result = DEV_ANCHORS.count_query(self.query("12/5"), index)
        self.assertEqual((result["bracket"], result["same_old_unit"]), (1, 0))


if __name__ == "__main__":
    unittest.main()
