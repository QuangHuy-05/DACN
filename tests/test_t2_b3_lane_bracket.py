"""Synthetic tests for B3; no real addresses or study-region coordinates."""
import importlib
import csv
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from shapely.geometry import LineString, Point, box

from src.evaluation import t2_lane_bracket as B


class PureBracketTests(unittest.TestCase):
    def anchor(self, number, x):
        return {"number": number, "point": Point(x, 0)}

    def primary(self, **changes):
        return {"answered": 0, "key": None, "set_keys": (), "set_size": 0, "source": "", **changes}

    def test_query_number_first_slash_and_lane_head(self):
        for value, expected in (("12/3/4", 12), (" 18A", 18), ("22-24", 22), ("", None), ("Mẫu", None)):
            self.assertEqual(B.extract_query_number(value), expected)
        self.assertEqual(B.extract_query_number("", "Ngõ 12 Đường Tổng Hợp", "STREET_LANE"), 12)
        self.assertIsNone(B.extract_query_number("", "Ngách 12 Đường Tổng Hợp", "STREET_LANE"))

    def test_lane_name_excludes_sub_lane_and_requires_street(self):
        for prefix in ("Ngõ", "Ngo", "Hẻm", "Hem", "Kiệt", "Kiet"):
            self.assertEqual(B.parse_lane_way_name(prefix + " 12 Đường Tổng Hợp"), (12, "tổng hợp"))
        for name in ("Ngách 12 Đường Tổng Hợp", "Ngach 12 Đường Tổng Hợp", "Ngõ 12", "Đường Tổng Hợp"):
            self.assertIsNone(B.parse_lane_way_name(name))

    def test_mouth_distance_inclusive(self):
        self.assertTrue(B.mouth_is_near(30))
        self.assertTrue(B.mouth_is_near(0))
        self.assertFalse(B.mouth_is_near(30.001))
        self.assertFalse(B.mouth_is_near(-1))

    def test_nearest_strict_same_parity_and_tie_order(self):
        values = [self.anchor(n, i) for i, n in enumerate((2, 10, 10, 12, 13, 14, 22))]
        lo, hi = B.bracket_anchors(12, values)
        self.assertIs(lo, values[1])
        self.assertIs(hi, values[5])
        self.assertEqual(B.bracket_anchors(12, [values[3]]), (None, None))
        self.assertEqual(B.bracket_anchors(11, [values[1]]), (None, None))

    def test_number_gap_inclusive(self):
        self.assertTrue(B.gap_is_valid({"number": 2}, {"number": 102}))
        self.assertFalse(B.gap_is_valid({"number": 2}, {"number": 104}))

    def test_segment_uses_projection_and_only_between_points(self):
        lo, hi = self.anchor(10, 1), self.anchor(14, 9)
        lo["point"], hi["point"] = Point(1, 1), Point(9, 1)
        roads = [LineString([(0, 0), (5, 0)]), LineString([(5, 0), (10, 0)])]
        segment, reason = B.road_segment(lo["point"], hi["point"], roads)
        self.assertEqual(reason, "")
        self.assertAlmostEqual(segment.length, 8)
        self.assertEqual(B.same_polygon_segment(lo, hi, roads, {"A": box(1, -1, 9, 2)}), ("A", ""))

    def test_endpoint_check_cannot_replace_segment_check(self):
        lo, hi = self.anchor(10, 1), self.anchor(14, 9)
        poly = box(0, -1, 10, 1).difference(box(4, -0.5, 6, 0.5))
        self.assertTrue(poly.covers(lo["point"]) and poly.covers(hi["point"]))
        self.assertEqual(B.same_polygon_segment(lo, hi, [LineString([(0, 0), (10, 0)])], {"A": poly}),
                         (None, "STEP3_SEGMENT_SHARE"))

    def test_segment_share_inclusive_90_percent(self):
        lo, hi = self.anchor(10, 0), self.anchor(14, 10)
        road = [LineString([(0, 0), (10, 0)])]
        poly = box(-1, -1, 11, 1).difference(box(4, -0.5, 5, 0.5))
        self.assertEqual(B.same_polygon_segment(lo, hi, road, {"A": poly}), ("A", ""))

    def test_disconnected_and_nonunique_segments_stop(self):
        roads = [LineString([(0, 0), (2, 0)]), LineString([(4, 0), (6, 0)])]
        self.assertEqual(B.road_segment(Point(1, 0), Point(5, 0), roads)[1], "DISCONNECTED_ROAD")
        cycle = [LineString([(0, 0), (10, 0)]), LineString([(0, 0), (5, 5), (10, 0)])]
        self.assertEqual(B.road_segment(Point(0, 0), Point(10, 0), cycle)[1], "AMBIGUOUS_ROAD_PATH")
        parallel = [LineString([(0, -1), (10, -1)]), LineString([(0, 1), (10, 1)])]
        self.assertEqual(B.road_segment(Point(2, 0), Point(8, 0), parallel)[1], "AMBIGUOUS_PROJECTION")
        self.assertEqual(B.road_segment(Point(1, 0), Point(1, 0), roads)[1], "ZERO_SEGMENT")

    def test_branch_outside_segment_is_irrelevant(self):
        roads = [LineString([(0, 0), (10, 0)]), LineString([(5, 0), (5, 5)])]
        self.assertAlmostEqual(B.road_segment(Point(1, 0), Point(9, 0), roads)[0].length, 8)

    def run_rule(self, primary=None, query=12, anchors=None, polygons=None, cands=None, street=True):
        return B.decide(primary or self.primary(), query, street,
                        anchors if anchors is not None else [self.anchor(10, 1), self.anchor(14, 9)],
                        [LineString([(0, 0), (10, 0)])],
                        polygons if polygons is not None else {"A": box(0, -1, 10, 1)},
                        cands if cands is not None else {"A", "B"})

    def test_decision_preserves_old_single_and_input(self):
        primary = self.primary(answered=1, key="B")
        result = self.run_rule(primary)
        self.assertEqual((result["key"], result["step_failed"]), ("B", "PRIMARY_SINGLE"))
        self.assertNotIn("lane_answer", primary)

    def test_decision_new_single_from_set_or_refusal(self):
        for primary in (self.primary(), self.primary(set_keys=("A", "B"), set_size=2),
                        self.primary(set_keys=("A",), set_size=1)):
            result = self.run_rule(primary)
            self.assertEqual((result["key"], result["source"], result["set_size"]), ("A", "LANE", 0))

    def test_conflict_and_candidate_check_preserve_primary(self):
        primary = self.primary(set_keys=("B", "C"), set_size=2)
        result = self.run_rule(primary)
        self.assertEqual((result["step_failed"], result["set_keys"]), ("CONFLICT", ("B", "C")))
        self.assertEqual(self.run_rule(cands={"B"})["step_failed"], "STEP4_NOT_CANDIDATE")

    def test_first_failing_stage(self):
        self.assertEqual(self.run_rule(street=False)["step_failed"], "NO_STREET")
        self.assertEqual(self.run_rule(query=None)["step_failed"], "NO_NUMBER")
        self.assertEqual(self.run_rule(anchors=[])["step_failed"], "STEP1_NO_BRACKET")
        self.assertEqual(self.run_rule(anchors=[self.anchor(2, 1), self.anchor(104, 9)])["step_failed"], "STEP2_NUMBER_GAP")
        self.assertEqual(self.run_rule(polygons={})["step_failed"], "STEP3_POINTS")
        polygon = box(0, -1, 10, 1)
        self.assertEqual(self.run_rule(polygons={"A": polygon, "B": polygon})["step_failed"], "STEP3_AMBIGUOUS_POLYGON")


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.runner = importlib.import_module("scripts.116_run_t2_b3_lane_bracket")

    def guarded_dump(self):
        class NoLabels(dict):
            def __getitem__(self, key):
                if key in ("gold", "gold_status", "outcomes"):
                    raise AssertionError("Label accessed before answer freeze")
                return super().__getitem__(key)

            def get(self, key, *default):
                if key in ("gold", "gold_status", "outcomes"):
                    raise AssertionError("Label accessed via get")
                return super().get(key, *default)

            def items(self):
                raise AssertionError("Unrestricted item iteration")

        row = NoLabels(dataset="a24", row_id="SYNTHETIC", cluster="TEST", code="TEST",
                       kind="STREET", house="12/3", street="Đường Tổng Hợp", province="Tỉnh Mẫu",
                       cands=(SimpleNamespace(key="A"),), lookup_reason="", scored=True, L=None, b1=None,
                       head="", gold=object(), gold_status=object())
        return NoLabels(rows=[row], geo={"TEST": {"new": box(-1, -1, 11, 1), "cands": {"A": box(-1, -1, 11, 1)}}},
                        lines={"tổng hợp": [LineString([(0, 0), (10, 0)])]}, frozen={"systems": {"PRIMARY": {}}})

    def test_complete_answers_only_path_never_accesses_labels(self):
        r = self.runner
        raw = self.guarded_dump()
        primary = {"answered": 0, "key": None, "set_keys": (), "set_size": 0, "source": ""}
        root = r.REPO / "data/interim/agent_logs"
        with tempfile.TemporaryDirectory(dir=root, prefix="b3_test_") as directory:
            out = Path(directory) / "answers"
            with patch.object(r, "OUT", out), patch.object(r, "DATASETS", ("a24",)), \
                 patch.object(r.GATE, "_load_pickle", return_value=raw), \
                 patch.object(r.BUILDER, "resolve_dump_without_gold", return_value=[primary]), \
                 patch.object(r.BUILDER, "sha256", return_value="synthetic-digest"), \
                 patch.object(r, "lane_anchors", return_value=({}, {})), \
                 patch.object(r.GATE, "_snapshot_anchors", return_value={}), patch("builtins.print"):
                self.assertEqual(r.answers_only(), 0)
            manifest = json.loads((out / "answers_manifest.json").read_text())
            self.assertEqual(manifest["stage"], "answers_frozen_without_labels")
            self.assertEqual(manifest["rows"], 1)
            with (out / "lane_answers.csv").open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(rows[0]["step_failed"], "STEP1_NO_BRACKET")

    def test_run_row_does_not_access_query_labels(self):
        r = self.runner
        row = self.guarded_dump()["rows"][0]
        primary = {"answered": 1, "key": "A", "set_keys": (), "set_size": 0}
        self.assertEqual(r.run_row(row, primary, {}, [], [])["step_failed"], "PRIMARY_SINGLE")

    def test_later_rename_deletion_or_sub_lane_invalidates_way(self):
        import osmium
        from src.data import osm_boundaries
        r = self.runner

        def way(tags, visible=True):
            return SimpleNamespace(id=1, timestamp=r.GATE.CUTOFF, visible=visible,
                                   tags=tags, nodes=[SimpleNamespace(ref=1), SimpleNamespace(ref=2)])

        first = way({"name": "Ngõ 12 Đường Tổng Hợp", "highway": "service"})
        changes = [way({"name": "Ngách 12 Đường Tổng Hợp", "highway": "service"}),
                   way({"name": "Ngõ 12 Đường Tổng Hợp"}), way({}, False)]
        for change in changes:
            with patch.object(Path, "is_file", return_value=True), \
                 patch.object(osmium, "FileProcessor", return_value=[first, change]), \
                 patch.object(osm_boundaries, "read_nodes", return_value=None) as read:
                anchors, counts = r.lane_anchors({"tổng hợp"}, {})
                self.assertEqual(dict(anchors), {})
                self.assertEqual(list(read.call_args.args[1]), [])
                self.assertEqual(counts["cutoff_matching_ways"], 0)

    def test_score_rejects_hash_mismatch_before_loading_gold(self):
        r = self.runner
        with patch.object(Path, "exists", return_value=False), \
             patch.object(r, "verify_frozen", side_effect=RuntimeError("Frozen answer digest mismatch")), \
             patch.object(r.GATE, "_load_pickle") as load:
            with self.assertRaisesRegex(RuntimeError, "digest mismatch"):
                r.score()
            load.assert_not_called()

    def test_verify_checks_real_answer_digest(self):
        r = self.runner
        with tempfile.TemporaryDirectory(dir=r.REPO / "data/interim/agent_logs", prefix="b3_test_") as directory:
            out = Path(directory)
            (out / "answers_manifest.json").write_text(json.dumps({"stage": "answers_frozen_without_labels",
                "answer_sha256": "wrong", "primary_sha256": "wrong", "input_sha256": {}, "code_sha256": {}}))
            (out / "lane_answers.csv").write_text("tampered")
            with patch.object(r, "OUT", out):
                with self.assertRaisesRegex(RuntimeError, "digest mismatch"):
                    r.verify_frozen()

    def test_d6_credits_existing_singleton_sets_to_comparator(self):
        rows = [dict(dataset="a24", row_id="S1", cluster="TEST1", lane_answer="A", gold="A",
                     primary_answer="", primary_set=["A"], final_answer="A", step_failed=""),
                dict(dataset="a24", row_id="S2", cluster="TEST2", lane_answer="B", gold="C",
                     primary_answer="", primary_set=[], final_answer="B", step_failed="")]
        result = self.runner.summarize(rows)
        self.assertEqual((result["D1_new_correct"], result["new_errors"]), (1, 1))
        self.assertEqual((result["D6_delta_correct"], result["D6_delta_errors"]), (0, 1))
        self.assertEqual((result["D5_from_set1"], result["D5_from_refusal"]), (1, 1))
        self.assertEqual(result["conclusion"], "NEGATIVE")
        self.assertEqual(result["D2_cluster_ci"]["n_resamples"], 10000)

    def test_empty_lane_support_and_frozen_old_single(self):
        result = self.runner.summarize([dict(cluster="TEST", lane_answer="", gold="A", primary_answer="A",
                                            final_answer="A", primary_set=[], step_failed="PRIMARY_SINGLE")])
        self.assertIsNone(result["D2_accuracy"])
        self.assertEqual(result["D3_old_changed"], 0)

    def test_posthoc_d6_s1_on_both_sides_and_final_answer_priority(self):
        def row(primary="", final="", members=(), lane="", gold="A"):
            return dict(primary_answer=primary, final_answer=final, primary_set=list(members),
                        lane_answer=lane, gold=gold)
        rows = [row(primary="A", final="A"),
                row(members=("A",)),  # Singleton without LANE remains credited on both sides.
                row(final="A", members=("A",), lane="A"),
                row(final="B", members=("B", "C"), lane="B"),
                row(final="A", lane="A"),
                row(members=("B", "C")),
                row(final="B", members=("A",), lane="B")]
        result = self.runner.summarize_d6(rows)
        self.assertEqual((result["b3_s1_single"], result["b3_s1_correct"], result["b3_s1_errors"]), (6, 4, 2))
        self.assertEqual((result["primary_s1_single"], result["primary_s1_correct"], result["primary_s1_errors"]), (4, 4, 0))
        self.assertEqual((result["delta_single"], result["delta_correct"], result["delta_errors"]), (2, 0, 2))
        self.assertEqual(result["lane_singleton_overlap"], 1)
        self.assertEqual(self.runner.summarize_d6([])["delta_single"], 0)

    def test_posthoc_rejects_hash_mismatch_before_loading_gold(self):
        r = self.runner
        with patch.object(Path, "exists", return_value=False), \
             patch.object(r, "verify_frozen", side_effect=RuntimeError("Frozen answer digest mismatch")) as verify, \
             patch.object(r.GATE, "_load_pickle") as load:
            with self.assertRaisesRegex(RuntimeError, "digest mismatch"):
                r.posthoc_d6()
            verify.assert_called_once_with(posthoc=True)
            load.assert_not_called()

    def test_posthoc_groups_use_only_frozen_answers_and_gold(self):
        rows = [dict(dataset="a24", answer_source="set_to_single", lane_answer="A", gold="B"),
                dict(dataset="a24", answer_source="refusal_to_single", lane_answer="A", gold="A")]
        groups = self.runner.descriptive_groups(rows)
        indexed = {(r["dimension"], r["group"]): r for r in groups}
        self.assertEqual(indexed["dataset", "a24"]["errors"], 1)
        self.assertEqual(indexed["answer_source", "set_to_single"]["errors"], 1)
        self.assertEqual(indexed["answer_source", "refusal_to_single"]["correct"], 1)
        self.assertNotIn("pair_type", {r["dimension"] for r in groups})


if __name__ == "__main__":
    unittest.main()
