"""Synthetic A2/A4 rules and freeze/label boundary checks."""
import importlib
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from src.evaluation import t2_a1_a4 as A


class A2Tests(unittest.TestCase):
    def test_tone(self):
        self.assertEqual(A.key1("Hoà Bình"), A.key1("Hòa Bình"))

    def test_iy(self):
        self.assertEqual(A.key1("Lý Tự Trọng"), A.key1("Lí Tự Trọng"))

    def test_zero(self):
        self.assertEqual(A.key1("03/02"), A.key1("3 tháng 2"))

    def test_holiday(self):
        self.assertEqual(A.key1("Ba Tháng Hai"), A.key1("3/2"))
        self.assertEqual(A.key1("Ba Mươi Tháng Tư"), A.key1("30/4"))
        self.assertEqual(A.key1("Mười Chín Tháng Năm"), A.key1("19/5"))

    def test_abbreviations(self):
        for a, b in (("QL1", "Quốc lộ 1"), ("ĐT 05", "Tỉnh lộ 5"),
                     ("HL 2", "Hương lộ 2"), ("Đ. ABC", "ABC"),
                     ("Đường số 03", "3"), ("Đại lộ ABC", "ABC"), ("Hẻm ABC", "ABC"), ("Kiệt ABC", "ABC")):
            self.assertEqual(A.key2(a), A.key2(b), (a, b))

    def test_accent_last(self):
        self.assertNotEqual(A.key2("Nguyễn Trãi"), A.key2("Nguyen Trai"))
        self.assertEqual(A.key3("Nguyễn Trãi"), A.key3("Nguyen Trai"))
        self.assertEqual(A.key3("Duong Nguyen Trai"), A.key3("Nguyễn Trãi"))
        self.assertEqual(A.key3("Quoc lo 05"), A.key3("QL5"))
        self.assertEqual(A.key3("Ba Thang Hai"), A.key3("3/2"))
        self.assertEqual(A.key3("Ba Muoi Thang Tu"), A.key3("30/4"))

    def test_holiday_after_abbreviated_type(self):
        self.assertEqual(A.key2("Đ. 03/02"), A.key2("Ba Tháng Hai"))
        self.assertEqual(A.key2("Đại lộ 03 tháng 02"), A.key2("3/2"))

    def test_unique_in_scope(self):
        match = A.unique_match("Hòa", ["hoà", "hòa"], lambda n: n == "hoà")
        self.assertEqual((match["status"], match["tier"], match["name"]), ("UNIQUE", "K1", "hoà"))

    def test_ambiguity_stops(self):
        self.assertEqual(A.unique_match("Hòa", ["hoà", "hòa"], lambda n: True)["status"], "AMBIGUOUS")

    def test_no_invented_holiday(self):
        self.assertEqual(A.unique_match("3/2", ["3/3"], lambda n: True)["status"], "NO_MATCH")

    def test_preserves_all_existing(self):
        for original in ({"answered": 1, "set_size": 0}, {"answered": 0, "set_size": 1}, {"answered": 0, "set_size": 3}):
            self.assertIs(A.preserve_existing(original, {}), original)

    def test_target_no_gold(self):
        row = {"street": "X", "L": SimpleNamespace(ge=SimpleNamespace(unusable_reason="", usable=True, n_lines_near=0))}
        primary = {"answered": 0, "set_size": 0}
        self.assertEqual(A.target_bucket(row, primary, {"cands": {}, "new": object()}, 0), "NO_STREET_GEOMETRY")
        self.assertEqual(A.target_bucket(row, primary, {"cands": {}, "new": object()}, 2), "STREET_NOT_IN_NEW_WARD")

    def test_incomplete_blocks(self):
        row = {"street": "X", "L": SimpleNamespace(ge=SimpleNamespace(unusable_reason=""))}
        self.assertEqual(A.target_bucket(row, {"answered": 0, "set_size": 0}, {"cands": {"a": None}}, 0), "INCOMPLETE")

    def test_criteria(self):
        self.assertTrue(all(A.criteria(20, 18, 20, 19, 40, .01, 0).values()))
        self.assertFalse(any(A.criteria(0, 0, 0, 0, 0, 1, 1).values()))

    def test_projection_has_no_gold(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        row = {key: None for key in runner.FIELDS}
        data = runner.project(dict(rows=[{**row, "gold": "secret", "gold_status": "secret"}], geo={}, lines={}))
        self.assertNotIn("gold", data["rows"][0])
        self.assertNotIn("gold_status", data["rows"][0])

    def test_hash_refuses_tamper(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "answers.json"
            path.write_text("frozen")
            digest = runner.sha(path)
            path.write_text("tampered")
            with self.assertRaises(ValueError):
                runner.verify_hashes({str(path): digest})

    def test_missing_c1_never_rebuilds(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner, "OUT", Path(tmp)), patch.object(runner, "build_c1") as build:
            with self.assertRaises(FileNotFoundError):
                runner.existing_c1()
            build.assert_not_called()

    def test_union_requires_every_candidate(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        row = {"street": "X", "cands": [SimpleNamespace(key="a"), SimpleNamespace(key="b")]}
        match = runner.scoped_match(row, {"cands": {"a": None}}, {})
        self.assertEqual(match["status"], "INCOMPLETE_UNION")

    def test_scope_priority_and_union_fallback(self):
        from shapely.geometry import box, LineString
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        row = {"street": "Alpha", "cands": [SimpleNamespace(key="a")]}
        catalog = {"alpha": [LineString([(0, 0), (.0001, 0)])]}
        geometry = {"new": box(-.001, -.001, .001, .001), "cands": {"a": box(-.001, -.001, .001, .001)}}
        self.assertEqual(runner.scoped_match(row, geometry, catalog)["scope"], "NEW")
        geometry["new"] = box(1, 1, 2, 2)
        self.assertEqual(runner.scoped_match(row, geometry, catalog)["scope"], "OLD_UNION_50M")

    def test_gate_failure_blocks_answers(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runner.write_json(root / "a2/gate.json", {"status": "GATE_FAIL"})
            with patch.object(runner, "OUT", root), patch.object(runner, "load") as read_dump:
                with self.assertRaisesRegex(ValueError, "GATE_FAIL"):
                    runner.answers()
                read_dump.assert_not_called()

    def test_tampered_answer_stops_before_label_dump(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runner.write_json(root / "a2/answers_without_gold.json", {"rows": []})
            runner.write_json(root / "a2/gate.json", {"status": "GATE_PASS"})
            runner.write_json(root / "a2/answers_manifest.json", {
                "input_sha256": {}, "code_sha256": {}, "answer_sha256": "tampered",
                "gate_sha256": runner.sha(root / "a2/gate.json")})
            with patch.object(runner, "OUT", root), patch.object(runner, "load") as read_gold:
                with self.assertRaisesRegex(ValueError, "before gold"):
                    runner.score()
                read_gold.assert_not_called()


class A4Tests(unittest.TestCase):
    def setUp(self):
        from shapely.geometry import box, LineString
        self.old = dict(answered=0, key=None, set_size=3, set_keys=("a", "b", "c"), source="SET")
        self.polygons = {"a": box(0, 0, 1, 1), "b": box(1, 0, 2, 1), "c": box(2, 0, 3, 1)}
        self.roads = [LineString([(0, .5), (3, .5)])]

    def test_narrow_keeps_k_and_unique_neighbour(self):
        outcome, reason = A.a4_narrow(self.old, "a", self.roads, self.polygons)
        self.assertEqual(reason, "")
        self.assertEqual(outcome["set_keys"], ("a", "b"))
        self.assertEqual((outcome["answered"], outcome["set_size"]), (0, 2))
        self.assertEqual(self.old["set_size"], 3)

    def test_narrow_ambiguous_neighbour_stops(self):
        outcome, reason = A.a4_narrow(self.old, "b", self.roads, self.polygons)
        self.assertIs(outcome, self.old)
        self.assertEqual(reason, "NO_UNIQUE_ROAD_NEIGHBOUR")

    def test_narrow_missing_polygon_cannot_create_uniqueness(self):
        outcome, reason = A.a4_narrow(self.old, "b", self.roads, {**self.polygons, "c": None})
        self.assertIs(outcome, self.old)
        self.assertEqual(reason, "INCOMPLETE_NEIGHBOUR_GEOMETRY")

    def test_narrow_neighbour_must_lie_on_road(self):
        outcome, reason = A.a4_narrow(self.old, "a", [self.roads[0].parallel_offset(3)], self.polygons)
        self.assertIs(outcome, self.old)
        self.assertEqual(reason, "NO_UNIQUE_ROAD_NEIGHBOUR")

    def test_narrow_never_promotes_small_set_or_refusal(self):
        for size in (0, 1, 2):
            old = {**self.old, "set_size": size, "set_keys": self.old["set_keys"][:size]}
            self.assertIs(A.a4_narrow(old, "a", self.roads, self.polygons)[0], old)

    def test_narrow_conflicting_bracket_keeps_set(self):
        self.assertIs(A.a4_narrow(self.old, "other", self.roads, self.polygons)[0], self.old)

    def test_strict_keeps_original_nearest_pair(self):
        anchors = [dict(number=10, source="a"), dict(number=30, source="a"),
                   dict(number=8, source="b"), dict(number=32, source="b")]
        lo, hi, stop = A.a4_pair(self.old, 20, True, anchors)
        self.assertEqual(stop, "")
        self.assertEqual((lo["number"], hi["number"]), (10, 30))
        self.assertFalse(A.a4_has_house_anchor(lo, hi))
        candidate = dict(lane_answer="a", step_failed="", answered=1, key="a", set_size=0, set_keys=())
        self.assertIs(A.a4_strict(self.old, candidate, lo, hi)[0], self.old)

    def test_strict_accepts_mixed_pair_only_after_b3_passes(self):
        lo, hi = dict(source="a"), dict(source="b")
        candidate = dict(lane_answer="a", step_failed="", answered=1, key="a", set_size=0, set_keys=())
        outcome, stop = A.a4_strict(self.old, candidate, lo, hi)
        self.assertEqual((outcome["key"], stop), ("a", ""))
        failed = dict(lane_answer=None, step_failed="STEP3_SEGMENT_SHARE")
        self.assertEqual(A.a4_strict(self.old, failed, lo, hi), (self.old, "STEP3_SEGMENT_SHARE"))

    def test_existing_single_and_s1_preserved(self):
        for old in ({**self.old, "answered": 1, "key": "a", "set_size": 0},
                    {**self.old, "set_size": 1, "set_keys": ("a",)}):
            self.assertEqual(A.a4_pair(old, 20, True, [])[2], "PRIMARY_SINGLE_OR_S1")
            self.assertIs(A.a4_strict(old, {}, None, None)[0], old)

    def test_canonical_answers_do_not_carry_stale_legacy_cids(self):
        old = A.a4_outcome({**self.old, "answer_cid": "", "set_cids": ("A", "B", "C")})
        outcome, _ = A.a4_narrow(old, "a", self.roads, self.polygons)
        self.assertNotIn("set_cids", outcome)
        self.assertNotIn("answer_cid", outcome)
        self.assertEqual(outcome["set_keys"], ("a", "b"))

    def test_strict_c1_gate_cannot_be_rescued_by_old_data(self):
        self.assertEqual(A.a4_gates(15, 100, 14), {"narrow": "GATE_PASS", "strict": "GATE_FAIL"})
        self.assertEqual(A.a4_gates(14, 15, 15), {"narrow": "GATE_FAIL", "strict": "GATE_PASS"})

    def test_b3_reused_geometry_and_number_gap(self):
        from src.evaluation import t2_lane_bracket as B
        from shapely.geometry import Point
        anchors = [dict(number=10, point=Point(.2, .5), source="a"),
                   dict(number=30, point=Point(.8, .5), source="b")]
        b3 = B.decide(self.old, 20, True, anchors, self.roads, self.polygons, set(self.polygons))
        self.assertEqual(A.a4_strict(self.old, b3, *anchors)[0]["key"], "a")
        anchors[1]["number"] = 130
        self.assertEqual(B.decide(self.old, 20, True, anchors, self.roads, self.polygons, set(self.polygons))["step_failed"],
                         "STEP2_NUMBER_GAP")

    def test_failed_gates_skip_answers_and_gold(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = dict(branches={"narrow": "GATE_FAIL", "strict": "GATE_FAIL"}, input_sha256={}, code_sha256={})
            runner.write_json(root / "a4/gate.json", report)
            with patch.object(runner, "OUT", root), patch.object(runner, "a4_verified_gate", return_value=report), \
                 patch.object(runner, "load") as dump:
                runner.a4_answers()
                runner.a4_score()
                dump.assert_not_called()
                self.assertFalse((root / "a4/answers_without_gold.json").exists())

    def test_a4_tampered_answer_rejected_before_gold(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gate = dict(branches={"narrow": "GATE_PASS", "strict": "GATE_FAIL"})
            runner.write_json(root / "a4/gate.json", gate)
            runner.write_json(root / "a4/answers_without_gold.json", dict(rows=[]))
            runner.write_json(root / "a4/answers_manifest.json", dict(stage="ANSWERS_FROZEN_NO_GOLD",
                gate_sha256=runner.sha(root / "a4/gate.json"), input_sha256={}, code_sha256={}, answer_sha256="bad"))
            with patch.object(runner, "OUT", root), patch.object(runner, "a4_verified_gate", return_value=gate), \
                 patch.object(runner, "load") as gold:
                with self.assertRaisesRegex(ValueError, "before gold"):
                    runner.a4_score()
                gold.assert_not_called()


class A3Tests(unittest.TestCase):
    def setUp(self):
        from shapely.geometry import box, Point
        self.new = box(0, 0, 3, 2)
        self.polys = {"a": box(0, 0, 1, 2), "b": box(1, 0, 2, 2), "c": box(2, 0, 3, 2)}
        self.feature = dict(osm="node/1", name="Chợ Hòa Bình", geom=Point(.5, .5))

    def test_hidden_road_inside_building_parentheses(self):
        self.assertEqual(A.hidden_streets("Tòa nhà Alpha (đường Nguyễn Trãi), phường X"), ("đường Nguyễn Trãi",))

    def test_hidden_road_without_commas_stops_at_administrative_unit(self):
        self.assertEqual(A.hidden_streets("Tòa nhà A đường Nguyễn Trãi phường X"), ("đường Nguyễn Trãi",))

    def test_hidden_khu_pho_not_a_street_and_no_subword(self):
        self.assertEqual(A.hidden_streets("Khu phố 1, Trường An"), ())
        self.assertEqual(A.hidden_streets("Tòa nhà Alpha, Phường X, Thành phố Hà Nội"), ())
        self.assertEqual(A.hidden_streets("Khu phố 1; THÀNH   PHỐ Hà Nội"), ())

    def test_hidden_numbered_roads_and_multiple_phrases(self):
        self.assertEqual(A.hidden_streets("TL12; QL 1; ĐT 05; đại lộ Hòa Bình"),
                         ("TL12", "QL 1", "ĐT 05", "đại lộ Hòa Bình"))

    def test_poi_tone_and_abbreviation(self):
        self.assertEqual(A.poi_keys("UBND Hoà Bình")[1], A.poi_keys("Ủy ban nhân dân Hòa Bình")[1])
        f = {**self.feature, "name": "Bệnh viện Hòa Bình"}
        self.assertEqual(A.match_poi("BV Hoà Bình", [f], self.new)["tier"], "K2")

    def test_generic_and_single_word_names_rejected(self):
        for name in ("UBND", "Ủy ban nhân dân", "Trường học", "Bệnh viện", "Alpha", "123 456"):
            self.assertFalse(A.usable_poi_name(name), name)
        self.assertTrue(A.usable_poi_name("Chợ Hòa Bình"))

    def test_poi_requires_full_phrase_and_accents(self):
        for text in ("Hòa Bình", "Chợ Hòa BìnhLong", "Cho Hoa Binh"):
            self.assertEqual(A.match_poi(text, [self.feature], self.new)["status"], "NO_MATCH")

    def test_poi_same_name_two_ids_is_ambiguous(self):
        other = {**self.feature, "osm": "way/2"}
        self.assertEqual(A.match_poi("Chợ Hòa Bình", [self.feature, other], self.new)["status"], "AMBIGUOUS")

    def test_two_different_poi_names_do_not_choose_one(self):
        other = {**self.feature, "osm": "node/2", "name": "Chợ Tân An"}
        self.assertEqual(A.match_poi("Chợ Hòa Bình cạnh Chợ Tân An", [self.feature, other], self.new)["status"], "AMBIGUOUS")

    def test_unique_in_new_ward_and_no_buffer(self):
        from shapely.geometry import Point
        other = {**self.feature, "osm": "node/2", "geom": Point(3.000001, .5)}
        self.assertEqual(A.match_poi("Chợ Hòa Bình", [self.feature, other], self.new)["status"], "UNIQUE")
        self.assertEqual(A.match_poi("Chợ Hòa Bình", [self.feature], None)["status"], "NO_NEW_POLYGON")

    def test_poi_footprint_must_be_wholly_in_new_ward(self):
        from shapely.geometry import box
        feature = {**self.feature, "geom": box(2.9, .5, 3.1, 1)}
        self.assertEqual(A.match_poi("Chợ Hòa Bình", [feature], self.new)["status"], "NO_MATCH")

    def test_poi_single_requires_full_geometry_not_majority(self):
        from shapely.geometry import box
        self.assertEqual(A.locate_poi(box(.1, .1, .9, 1.9), self.polys), ("SINGLE", ("a",)))
        self.assertEqual(A.locate_poi(box(.1, .1, 1.001, 1.9), self.polys), ("SET", ("a", "b")))

    def test_poi_point_on_boundary_is_a_set(self):
        from shapely.geometry import Point
        self.assertEqual(A.locate_poi(Point(1, 1), self.polys), ("SET", ("a", "b")))

    def test_poi_missing_polygons_cannot_invent_uniqueness(self):
        self.assertEqual(A.locate_poi(self.feature["geom"], {**self.polys, "b": None}), ("INCOMPLETE_POLYGONS", ()))

    def test_poi_partial_uncovered_and_four_wards_abstain(self):
        from shapely.geometry import box
        self.assertEqual(A.locate_poi(box(-.1, .1, .5, 1), self.polys)[0], "NOT_FULLY_LOCATED")
        self.assertEqual(A.locate_poi(box(.1, .1, 3.9, 1), {**self.polys, "d": box(3, 0, 4, 2)})[1], ())

    def test_target_preserves_existing_and_main_set(self):
        row = dict(scored=True, street="")
        self.assertTrue(A.a3_target(row, dict(answered=0, set_size=0)))
        for answer in (dict(answered=1, set_size=0), dict(answered=0, set_size=1), dict(answered=0, set_size=2)):
            self.assertFalse(A.a3_target(row, answer))
        self.assertFalse(A.a3_target({**row, "scored": False}, dict(answered=0, set_size=0)))

    def test_a3_criteria_distinct_from_a2(self):
        self.assertTrue(all(A.a3_criteria(10, 9, 20, 19, 15, 5, 0).values()))
        self.assertFalse(A.a3_criteria(10, 9, 20, 19, 15, 4, 0)["new_clusters_ge5"])
        self.assertFalse(A.a3_criteria(10, 9, 0, 0, 15, 5, 0)["set_hit_ge95"])

    def test_failed_gate_skips_answers_and_labels(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gate = dict(status="GATE_FAIL", input_sha256={}, code_sha256={})
            runner.write_json(root / "a3/gate.json", gate)
            with patch.object(runner, "OUT", root), patch.object(runner, "a3_verified_gate", return_value=gate), \
                 patch.object(runner, "load") as read:
                runner.a3_answers()
                runner.a3_score()
                read.assert_not_called()
                self.assertFalse((root / "a3/answers_without_gold.json").exists())

    def test_tamper_rejected_before_label_access(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gate = dict(status="GATE_PASS")
            runner.write_json(root / "a3/gate.json", gate)
            runner.write_json(root / "a3/answers_without_gold.json", dict(rows=[]))
            runner.write_json(root / "a3/answers_manifest.json", dict(stage="ANSWERS_FROZEN_NO_GOLD",
                gate_sha256=runner.sha(root / "a3/gate.json"), input_sha256={}, code_sha256={}, answer_sha256="bad"))
            with patch.object(runner, "OUT", root), patch.object(runner, "a3_verified_gate", return_value=gate), \
                 patch.object(runner, "load") as read:
                with self.assertRaisesRegex(ValueError, "before gold"):
                    runner.a3_score()
                read.assert_not_called()

    def test_history_catalog_last_version_cutoff_deletion_x1_and_footprints(self):
        import pickle
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        xml = '''<osm version="0.6" generator="synthetic-test">
<node id="1" version="1" timestamp="2025-01-01T00:00:00Z" lat="0.5" lon="0.5"><tag k="name" v="Removed Shop"/><tag k="shop" v="yes"/></node>
<node id="1" version="2" timestamp="2025-06-01T00:00:00Z" lat="0.5" lon="0.5"/>
<node id="2" version="1" timestamp="2025-01-01T00:00:00Z" lat="0.5" lon="0.5"><tag k="name" v="Old Shop"/><tag k="shop" v="yes"/></node>
<node id="2" version="2" timestamp="2025-07-01T00:00:00Z" lat="8" lon="8"><tag k="name" v="New Shop"/><tag k="shop" v="yes"/></node>
<node id="3" version="1" timestamp="2025-01-01T00:00:00Z" lat="0.5" lon="0.5"><tag k="name" v="Deleted Shop"/><tag k="shop" v="yes"/></node>
<node id="3" version="2" visible="false" timestamp="2025-06-30T23:59:59Z"/>
<node id="4" version="1" timestamp="2025-01-01T00:00:00Z" lat="0.5" lon="0.5"><tag k="name" v="X1 Shop"/><tag k="shop" v="yes"/></node>
<node id="5" version="1" timestamp="2025-07-01T00:00:00Z" lat="0.5" lon="0.5"><tag k="name" v="Future Shop"/><tag k="shop" v="yes"/></node>
<node id="10" version="1" timestamp="2025-01-01T00:00:00Z" lat="0" lon="0"/>
<node id="10" version="2" timestamp="2025-07-01T00:00:00Z" lat="9" lon="9"/>
<node id="11" version="1" timestamp="2025-01-01T00:00:00Z" lat="0" lon="1"/>
<node id="12" version="1" timestamp="2025-01-01T00:00:00Z" lat="1" lon="1"/>
<node id="13" version="1" timestamp="2025-01-01T00:00:00Z" lat="1" lon="0"/>
<way id="100" version="1" timestamp="2025-06-30T23:59:59Z"><nd ref="10"/><nd ref="11"/><nd ref="12"/><nd ref="13"/><nd ref="10"/><tag k="building" v="yes"/><tag k="name" v="Alpha Tower"/></way>
<relation id="200" version="1" timestamp="2025-06-30T23:59:59Z"><member type="way" ref="100" role="outer"/><tag k="type" v="multipolygon"/><tag k="amenity" v="hospital"/><tag k="name" v="Alpha Hospital"/></relation>
</osm>'''
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "history.osm").write_text(xml, encoding="utf-8")
            with (root / "places.pkl").open("wb") as stream:
                pickle.dump(dict(features=[dict(osm="node/4")]), stream)
            with patch.object(runner, "REPO", root), patch.object(runner, "A3_CATALOG", root / "cache"), \
                 patch.object(runner.S24.GS, "OSM_PBF", Path("history.osm")), \
                 patch.object(runner.S24, "PLACES_PKL", Path("places.pkl")), \
                 patch.object(runner, "code_hashes", return_value={}):
                runner.a3_extract_pois()
            with (root / "cache/catalog.pkl").open("rb") as stream:
                features = {f["osm"]: f for f in pickle.load(stream)["features"]}
            self.assertEqual(set(features), {"node/2", "way/100", "relation/200"})
            self.assertEqual(features["node/2"]["name"], "Old Shop")
            self.assertEqual(features["node/2"]["geom"].x, .5)
            self.assertEqual(features["way/100"]["geom"].area, 1)
            self.assertEqual(features["relation/200"]["geom"].area, 1)


class A1Tests(unittest.TestCase):
    def test_default_reconstructed_from_candidate_rank_without_gold(self):
        a = SimpleNamespace(key="a", main_rank=lambda: (2, 1))
        b = SimpleNamespace(key="b", main_rank=lambda: (1, 2))
        row = dict(cands=[a, b], lookup_reason="")
        self.assertEqual(A.a1_default_key(row), "b")
        self.assertIsNone(A.a1_default_key({**row, "lookup_reason": "NO_MATCH"}))
        self.assertIsNone(A.a1_default_key({**row, "default_key": None}))

    def test_cluster_document_code_only_for_failed_empty_lookup(self):
        self.assertEqual(A.a1_cluster(dict(code="00001", cluster="00002", cands=[1])), "00001")
        self.assertEqual(A.a1_cluster(dict(code="", cluster="00002", cands=[])), "00002")
        with self.assertRaises(ValueError):
            A.a1_cluster(dict(code="", cluster="unknown", cands=[]))
        with self.assertRaises(ValueError):
            A.a1_cluster(dict(code="", cluster="00002", cands=[1]))

    def test_features_row_index_split_and_log_support(self):
        import numpy as np
        row = dict(keys=("a", "b"), default_key="a", measurable=True, support={"a": 3, "b": 2},
            vectors={"share": {"a": .7, "b": .3}, "touched": {"a": 1, "b": 1},
                     "b1": {"b": 1}, "b1_project": {}, "place": {"a": .5, "b": .5}})
        x = A.a1_features(row)
        np.testing.assert_allclose(x[:, 2], np.log1p([3, 2]))
        np.testing.assert_array_equal(x[:, 3], [0, 0])
        row["measurable"] = False
        np.testing.assert_allclose(A.a1_features(row)[:, 3], np.log1p([3, 2]))

    def test_softmax_stable_and_normalized(self):
        import numpy as np
        np.testing.assert_allclose(A.a1_softmax([10000., 10001.]), A.a1_softmax([0., 1.]))
        self.assertAlmostEqual(sum(A.a1_softmax([0., 1., 2.], .5)), 1.)

    def test_conditional_logit_recovers_synthetic_signal(self):
        import numpy as np
        rng = np.random.default_rng(20261014)
        features = [rng.normal(size=(3, 8)) for _ in range(1800)]
        # Equal name coefficients obey the preregistered inequality.
        beta = np.asarray([1., .6, .4, .3, .5, .7, .7, .2])
        targets = [int(rng.choice(3, p=A.a1_softmax(x @ beta))) for x in features]
        model = A.a1_fit(features, targets)
        np.testing.assert_allclose(model["beta"], beta, atol=.18)
        self.assertLess(model["projected_gradient"], 1e-4)
        self.assertLessEqual(model["beta"][6], model["beta"][5])

    def test_unhelpful_feature_on_boundary_and_empty_rejected(self):
        import numpy as np
        matrix = np.zeros((2, 8))
        matrix[1, 0] = 1.
        model = A.a1_fit([matrix] * 20, [0] * 20)
        self.assertEqual(model["beta"], [0.] * 8)
        with self.assertRaises(ValueError):
            A.a1_fit([], [])

    def test_temperature_recovers_known_value(self):
        import numpy as np
        rng = np.random.default_rng(19)
        logits = [rng.normal(size=4) * 2 for _ in range(5000)]
        targets = [int(rng.choice(4, p=A.a1_softmax(u, 1.7))) for u in logits]
        self.assertLessEqual(abs(A.a1_temperature(logits, targets) - 1.7), .1 + 1e-12)

    def test_lac_sizes_universal_set_and_ties(self):
        self.assertEqual(A.a1_lac([.9, .1], .2), [])
        self.assertEqual(A.a1_lac([.4, .3, .2, .1], .25), [0, 1])
        self.assertEqual(A.a1_lac([.25] * 4, .2), [])
        self.assertEqual(A.a1_lac([.25] * 4, .3), [0, 1])
        self.assertEqual(A.a1_lac([.6, .2, .2], .3), [0, 1])

    def test_lac_empirical_hit_synthetic_exchangeable(self):
        import numpy as np
        rng = np.random.default_rng(48)
        p = [.96, .03, .01]
        subset = A.a1_lac(p, .04)
        targets = rng.choice(3, size=10000, p=p)
        self.assertAlmostEqual(float(np.mean(np.isin(targets, subset))), .99, delta=.005)

    @staticmethod
    def row(i, cluster=None):
        import numpy as np
        return dict(id=("synthetic", str(i)), cluster=str(i) if cluster is None else cluster,
            keys=("a", "b", "c"), X=np.asarray([[1., 1., 0, 0, 1, 0, 0, 0],
                [.1, 1., 0, 0, 0, 0, 0, 0], [0., 0., 0, 0, 0, 0, 0, 0]]),
            primary=dict(answered=1, key="a", set_keys=(), set_size=0, source="STREET"),
            primary_index=0, stratum="street_geometry")

    def test_policy_utility_and_set_constraint(self):
        rows = [self.row(i) for i in range(20)]
        p = [[.6, .35, .05]] * 10 + [[.95, .04, .01]] * 10
        targets = [1] * 10 + [0] * 10
        policy = A.a1_choose_policy(rows, p, targets)
        self.assertGreater(policy["threshold"], .6)
        self.assertLessEqual(policy["threshold"], .95)
        self.assertEqual(policy["downgraded"], 10)
        self.assertEqual(policy["utility"], 10)

    def test_apply_never_new_single_and_invalid_lac_keeps_old(self):
        row = self.row(1)
        policy = dict(threshold=.8, lambdas={"street_geometry": .3})
        new, why = A.a1_apply(row, [.6, .35, .05], policy)
        self.assertEqual(why, "DOWNGRADED")
        self.assertEqual(new["set_keys"], ["a", "b"])
        other = {**row, "primary_index": None}
        self.assertIs(A.a1_apply(other, [.6, .35, .05], policy)[0], row["primary"])
        self.assertIs(A.a1_apply(row, [.6, .4], policy)[0], row["primary"])

    def test_nested_no_heldout_label_reads_and_cluster_boundaries(self):
        rows = [self.row(i, str(i // 2)) for i in range(20)]
        allowed = {r["id"]: "a" for r in rows[:16]}
        class Guard(dict):
            def __getitem__(self, key):
                if key not in self:
                    raise AssertionError("Held-out label accessed")
                return super().__getitem__(key)
        predictions, receipt = A.a1_nested_predict(rows, Guard(allowed), range(16), range(16, 20))
        self.assertEqual(set(predictions), set(range(16, 20)))
        self.assertFalse(set(receipt["training_clusters"]) & set(receipt["test_clusters"]))
        for model in receipt["models"]:
            self.assertFalse(set(model["train_clusters"]) & set(model["validation_clusters"]))
        with self.assertRaisesRegex(ValueError, "cluster crosses"):
            A.a1_nested_predict(rows, Guard(allowed), range(15), [15])

    def test_ece_bias_correction_and_no_support(self):
        p = [.1, .3, .5, .7, .9] * 20
        y = [0, 0, 1, 1, 1] * 20
        metric = A.a1_ece(p, y, list(range(100)), n_resamples=100, seed=7)
        self.assertAlmostEqual(metric["estimate"], max(0., 2*metric["raw"] - (metric["raw"]+metric["estimated_bias"])))
        self.assertEqual(len(metric["bins"]), 5)
        self.assertIsNone(A.a1_ece([], [], [])["estimate"])

    def test_nested_excludes_invalid_training_target_without_dropping_test_row(self):
        rows = [self.row(i) for i in range(17)]
        labels = {r["id"]: "a" for r in rows[:16]}
        labels[rows[0]["id"]] = "outside"
        predictions, receipt = A.a1_nested_predict(rows, labels, range(16), [16])
        self.assertEqual(receipt["excluded_training_targets_outside_candidates"], 1)
        self.assertIn(16, predictions)

    def test_no_evidence_does_not_change_outcome(self):
        row = self.row(0)
        result, _ = A.a1_apply(row, None, dict(threshold=.98, lambdas={}))
        self.assertIs(result, row["primary"])

    def test_all_five_criteria_and_no_support_not_pass(self):
        values = (-6, 5, 1, 20, 19, 0, .03, .02, .04)
        self.assertTrue(all(A.a1_criteria(*values).values()))
        self.assertFalse(A.a1_criteria(-6, 4, 1, 20, 19, 0, .03, .02, .04)["C1"])
        self.assertFalse(A.a1_criteria(-6, 5, 1, 0, 0, 0, .03, .02, .04)["C3"])
        self.assertFalse(A.a1_criteria(-6, 5, 1, 20, 19, 0, .03, .04, .04)["C5"])

    def test_score_tamper_rejected_before_label_access(self):
        runner = importlib.import_module("scripts.119_run_t2_a1_a4")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runner.write_json(root / "a1/answers_oof.json", dict(rows=[]))
            runner.write_json(root / "a1/answers_manifest.json", dict(input_sha256={}, code_sha256={}, answer_sha256="bad"))
            with patch.object(runner, "OUT", root), patch.object(runner, "a1_verified_gate", return_value={}), \
                 patch.object(runner, "a1_labels") as read:
                with self.assertRaisesRegex(ValueError, "before gold"):
                    runner.a1_score()
                read.assert_not_called()


if __name__ == "__main__":
    unittest.main()
