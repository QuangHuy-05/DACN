"""Tests for package A8 (street geometry and building crosswalk); synthetic invented geometry only."""

import unittest

import numpy as np
import shapely

from src.evaluation import t2_geo_reverse as G
from src.evaluation import t2_reverse as R
from src.evaluation import t2_reverse_v2 as V
from src.evaluation.t2_lookup import Candidate


def rel(rid, level, name, members=()):
    return G.OldRelation(rid, level, name, "2025-01-01T00:00:00+00:00", list(members))


def cand(name):
    key = ("hà nội", "quận a", name)
    return Candidate("old", name, key, "Thành phố Hà Nội", "Quận A", name, "")


def evidence(cands, evidence_kind=R.EVIDENCE_PLURALITY, answer=None, reason=""):
    dec = R.ReverseDecision(tuple(cands), reason, answer, evidence_kind, 0.5, 1, 2, len(cands), None)
    return V.RowEvidence(dec, None, {}, {}, 0, 0, 0)


def box(x0, y0, x1, y1):
    return shapely.box(x0, y0, x1, y1)


class ResolveOldKeysTest(unittest.TestCase):
    EDGE_KEYS = {("hà nội", "quận a", "phường x"), ("hải phòng", "quận b", "phường x"), ("hà nội", "quận a", "phường y")}

    def test_parent_relations_disambiguate_equal_ward_names(self):
        rels = {
            1: rel(1, "4", "Thành phố Hà Nội", [("r", 2, "subarea")]),
            2: rel(2, "6", "Quận A", [("r", 3, "subarea")]),
            3: rel(3, "8", "Phường X"),
        }
        res = G.resolve_old_keys(rels, self.EDGE_KEYS)
        self.assertEqual(res[3].status, G.RESOLVED)
        self.assertEqual(res[3].key, ("hà nội", "quận a", "phường x"))
        self.assertEqual(res[3].basis, "NAME+DISTRICT+PROVINCE")

    def test_equal_name_without_parent_is_unresolved(self):
        res = G.resolve_old_keys({3: rel(3, "8", "Phường X")}, self.EDGE_KEYS)
        self.assertEqual(res[3].status, "UNRESOLVED_AMBIGUOUS")

    def test_unique_name_without_parent_resolves_by_name_only(self):
        res = G.resolve_old_keys({4: rel(4, "8", "Phường Y")}, self.EDGE_KEYS)
        self.assertEqual((res[4].status, res[4].basis), (G.RESOLVED, "NAME"))

    def test_unknown_name_and_duplicate_claims_are_unresolved(self):
        rels = {5: rel(5, "8", "Phường Z"), 6: rel(6, "8", "Phường Y"), 7: rel(7, "8", "Phường Y")}
        res = G.resolve_old_keys(rels, self.EDGE_KEYS)
        self.assertEqual(res[5].status, "UNRESOLVED_NAME_NOT_IN_EDGES")
        self.assertEqual(res[6].status, "UNRESOLVED_DUPLICATE")
        self.assertEqual(res[7].status, "UNRESOLVED_DUPLICATE")

    def test_parent_district_not_matching_edges_is_unresolved(self):
        rels = {2: rel(2, "6", "Quận Khác", [("r", 3, "subarea")]), 3: rel(3, "8", "Phường Y")}
        res = G.resolve_old_keys(rels, self.EDGE_KEYS)
        self.assertEqual(res[3].status, "UNRESOLVED_DISTRICT_NOT_IN_EDGES")


class GeometryTest(unittest.TestCase):
    def setUp(self):
        # New ward: 0.02 x 0.01 degrees near Hanoi; old wards split it at x = 105.81
        self.new = box(105.80, 21.00, 105.82, 21.01)
        self.old_a = box(105.79, 20.99, 105.81, 21.02)
        self.old_b = box(105.81, 20.99, 105.83, 21.02)

    def test_street_inside_one_candidate_touches_only_it(self):
        line = shapely.LineString([(105.801, 21.005), (105.805, 21.005)])
        lengths, totals, near = G.street_lengths([line], self.new, {"a": self.old_a, "b": self.old_b}, (0,))
        self.assertEqual(near, 1)
        self.assertGreater(lengths[0]["a"], 300)
        self.assertEqual(lengths[0]["b"], 0.0)
        self.assertAlmostEqual(totals[0], lengths[0]["a"], places=3)

    def test_street_crossing_the_split_touches_both(self):
        line = shapely.LineString([(105.805, 21.005), (105.815, 21.005)])
        lengths, _, _ = G.street_lengths([line], self.new, {"a": self.old_a, "b": self.old_b}, (0,))
        self.assertGreater(lengths[0]["a"], 100)
        self.assertGreater(lengths[0]["b"], 100)

    def test_street_outside_the_ward_has_zero_total(self):
        line = shapely.LineString([(105.90, 21.005), (105.91, 21.005)])
        lengths, totals, near = G.street_lengths([line], self.new, {"a": self.old_a, "b": self.old_b}, (0, 10))
        self.assertEqual(near, 0)
        self.assertEqual(totals[10], 0.0)

    def test_buffer_rescues_a_street_just_outside_the_ward(self):
        line = shapely.LineString([(105.801, 21.0105), (105.805, 21.0105)])  # ~55 m north of the ward
        _, totals, _ = G.street_lengths([line], self.new, {"a": self.old_a}, (0, 100))
        self.assertEqual(totals[0], 0.0)
        self.assertGreater(totals[100], 300)

    def test_building_counts_use_the_intersection_only(self):
        pts = np.array([[105.805, 21.005], [105.806, 21.006], [105.815, 21.005], [105.9, 21.0], [105.805, 21.015]])
        counts = G.building_counts(pts, self.new, {"a": self.old_a, "b": self.old_b, "c": None})
        self.assertEqual(counts, {"a": 2, "b": 1, "c": 0})

    def test_overlap_ratio_and_quality(self):
        a = box(0.0, 0.0, 0.01, 0.01)
        b = box(0.005, 0.0, 0.015, 0.01)  # half of a overlaps b
        ratios = G.polygon_overlap_ratios({"a": a, "b": b})
        self.assertAlmostEqual(ratios["a"], 0.5, places=2)
        q = G.new_ward_quality(box(0.0, 0.0, 0.01, 0.01), {"a": a, "b": b}, ratios, pure_merge=False)
        self.assertEqual(q.status, "OLD_OVERLAP")
        ok = G.new_ward_quality(self.new, {"a": self.old_a, "b": self.old_b}, {"a": 0.0, "b": 0.0}, pure_merge=False)
        self.assertEqual(ok.status, "QUALIFIED")
        self.assertEqual(G.new_ward_quality(None, {}, {}, False).status, "NO_NEW_POLYGON")
        self.assertEqual(G.new_ward_quality(self.new, {"a": None}, {}, False).status, "INCOMPLETE_OLD_POLYGONS")
        small = box(105.80, 21.0, 105.801, 21.001)
        self.assertEqual(G.new_ward_quality(self.new, {"a": small}, {"a": 0.0}, False).status, "NEW_NOT_COVERED")


class RuleTest(unittest.TestCase):
    def setUp(self):
        self.a, self.b = cand("phường a"), cand("phường b")
        self.ev = evidence([self.a, self.b])
        self.ge = G.GeoEvidence(True, "", 3, 3, {0: {self.a.key: 120.0, self.b.key: 0.0}, 10: {self.a.key: 150.0, self.b.key: 12.0}},
                                {0: 120.0, 10: 160.0}, {self.a.key: 30, self.b.key: 10}, 40)

    def test_geom_one_candidate_answers(self):
        self.assertEqual(G.rule_geom(self.ev, self.ge, 0, 30.0)[0].key, self.a.key)

    def test_geom_two_candidates_over_min_length_abstains(self):
        ans, reason = G.rule_geom(self.ev, self.ge, 10, 10.0)
        self.assertIsNone(ans)
        self.assertEqual(reason, "GEOM_MULTI_CANDIDATE")

    def test_geom_no_candidate_and_street_cases(self):
        self.assertEqual(G.rule_geom(self.ev, self.ge, 0, 500.0)[1], "GEOM_NO_CANDIDATE")
        self.ge.n_lines_any = 0
        self.assertEqual(G.rule_geom(self.ev, self.ge, 0, 30.0)[1], "NO_STREET_GEOMETRY")
        self.ge.n_lines_any = 3
        self.ge.totals[0] = 0.0
        self.assertEqual(G.rule_geom(self.ev, self.ge, 0, 30.0)[1], "STREET_NOT_IN_WARD")

    def test_unusable_geometry_never_guesses(self):
        ge = G.GeoEvidence(False, "WARD_INCOMPLETE_OLD_POLYGONS")
        self.assertEqual(G.rule_geom(self.ev, ge, 0, 30.0), (None, "WARD_INCOMPLETE_OLD_POLYGONS"))
        self.assertEqual(G.rule_xwalk(self.ev, ge, 0.5), (None, "WARD_INCOMPLETE_OLD_POLYGONS"))

    def test_unique_candidate_is_answered_by_every_rule(self):
        ev = evidence([self.a], R.EVIDENCE_UNIQUE, self.a)
        ge = G.GeoEvidence(False, "NOT_NEEDED")
        for ans in (G.rule_geom(ev, ge, 0, 30.0), G.rule_xwalk(ev, ge, 0.9), G.rule_full(ev, ge, 0, 30.0, 0.9),
                    G.rule_xwalk_argmax(ev, ge)):
            self.assertEqual((ans[0].key, ans[1]), (self.a.key, "OK_UNIQUE"))

    def test_index_geom_conflict_abstains(self):
        ev = evidence([self.a, self.b], R.EVIDENCE_STREET, self.b)
        ans, reason = G.rule_index_geom(ev, self.ge, 0, 30.0)  # index says b, geometry says a
        self.assertEqual((ans, reason), (None, "INDEX_GEOM_CONFLICT"))
        agree = evidence([self.a, self.b], R.EVIDENCE_STREET, self.a)
        self.assertEqual(G.rule_index_geom(agree, self.ge, 0, 30.0)[0].key, self.a.key)

    def test_full_cascade_order(self):
        by_index = evidence([self.a, self.b], R.EVIDENCE_STREET, self.b)
        self.assertEqual(G.rule_full(by_index, self.ge, 0, 30.0, 0.9)[1], "STREET_EVIDENCE")
        self.assertEqual(G.rule_full(self.ev, self.ge, 0, 30.0, 0.9)[1], "GEOM_ONE_CANDIDATE")
        self.assertEqual(G.rule_full(self.ev, self.ge, 10, 10.0, 0.7)[1], "XWALK_SHARE")  # geom multi -> xwalk 0.75 >= 0.7
        self.assertEqual(G.rule_full(self.ev, self.ge, 10, 10.0, 0.9)[1], "XWALK_LOW_SHARE")

    def test_xwalk_ties_and_no_buildings(self):
        tie = G.GeoEvidence(True, "", 1, 1, {}, {}, {self.a.key: 5, self.b.key: 5}, 10)
        self.assertIsNone(G.rule_xwalk(self.ev, tie, 0.1)[0])
        none = G.GeoEvidence(True, "", 1, 1, {}, {}, {self.a.key: 0, self.b.key: 0}, 0)
        self.assertEqual(G.rule_xwalk(self.ev, none, 0.1)[1], "NO_BUILDINGS")
        self.assertIsNotNone(G.rule_xwalk_argmax(self.ev, none)[0])  # falls back to DEFAULT-MAIN order

    def test_xwalk_argmax_picks_the_larger_building_count(self):
        self.assertEqual(G.rule_xwalk_argmax(self.ev, self.ge)[0].key, self.a.key)

    def test_grids_are_declared_and_complete(self):
        self.assertEqual(len(G.param_grid(G.SYS_GEOM)), len(G.BUFFERS_M) * len(G.MIN_LEN_M))
        self.assertEqual(len(G.param_grid(G.SYS_FULL)), len(G.BUFFERS_M) * len(G.MIN_LEN_M) * len(G.TAU_X))
        for family, params in G.FIXED_POINTS.items():
            self.assertIn(params, G.param_grid(family))

    def test_to_resolution_warns_on_abstain(self):
        res = G.to_resolution("X", self.ev, self.ge, None, "GEOM_NO_CANDIDATE")
        self.assertEqual((res.status, res.warning), ("ABSTAIN", True))


class ComplementTest(unittest.TestCase):
    NEW = box(0.0, 0.0, 0.02, 0.02)

    def test_exactly_one_missing_builds_the_remaining_part(self):
        left = box(-0.01, -0.01, 0.01, 0.03)  # covers the left half of NEW
        key, comp = G.complement_for(self.NEW, {"a": left, "b": None})
        self.assertEqual(key, "b")
        self.assertEqual(comp.status, G.COMPLEMENT_VALID)
        self.assertAlmostEqual(comp.share_of_new, 0.5, places=2)
        # the complement is the right half: contains a right-half point, not a left-half point
        self.assertTrue(comp.geometry.contains(shapely.Point(0.015, 0.01)))
        self.assertFalse(comp.geometry.contains(shapely.Point(0.005, 0.01)))

    def test_two_missing_is_not_built(self):
        key, comp = G.complement_for(self.NEW, {"a": box(-1, -1, 1, 1), "b": None, "c": None})
        self.assertIsNone(key)
        self.assertEqual(comp.status, "MISSING_NOT_ONE")

    def test_present_candidates_overlapping_too_much_are_rejected(self):
        a = box(-0.01, -0.01, 0.012, 0.03)
        b = box(0.004, -0.01, 0.014, 0.03)  # overlaps a strongly inside NEW
        _, comp = G.complement_for(self.NEW, {"a": a, "b": b, "c": None})
        self.assertEqual(comp.status, "PRESENT_OVERLAP")

    def test_shattered_complement_is_rejected(self):
        # present polygon covers NEW except five equal separate squares -> largest piece 20% of the complement
        holes = [box(0.002 + 0.0035 * i, 0.002, 0.004 + 0.0035 * i, 0.004) for i in range(5)]
        present = self.NEW.difference(shapely.union_all(holes))
        _, comp = G.complement_for(self.NEW, {"a": present, "b": None})
        self.assertEqual(comp.status, "FRAGMENTED")

    def test_empty_and_tiny_complements_are_rejected(self):
        _, empty = G.complement_for(self.NEW, {"a": box(-1, -1, 1, 1), "b": None})
        self.assertEqual(empty.status, "EMPTY")
        almost = box(-0.01, -0.01, 0.0199, 0.03)  # leaves a 0.0001 x 0.02 sliver
        _, tiny = G.complement_for(self.NEW, {"a": almost, "b": None})
        self.assertEqual(tiny.status, "TOO_SMALL")

    def test_complement_flag_is_set_on_geometry_answers_only(self):
        a, b = cand("phường a"), cand("phường b")
        ev = evidence([a, b])
        ge = G.GeoEvidence(True, "", 1, 1, {0: {a.key: 100.0, b.key: 0.0}}, {0: 100.0}, {a.key: 5, b.key: 1}, 6, b.key)
        geom = G.to_resolution("X", ev, ge, a, "GEOM_ONE_CANDIDATE")
        index = G.to_resolution("X", ev, ge, a, "STREET_EVIDENCE")
        self.assertTrue(geom.flags["COMPLEMENT"] and geom.flags["COMPLEMENT_USED"])
        self.assertTrue(index.flags["COMPLEMENT"] and not index.flags["COMPLEMENT_USED"])

    def test_new_ward_coverage(self):
        self.assertAlmostEqual(G.new_ward_coverage(self.NEW, [box(-0.01, -0.01, 0.01, 0.03)]), 0.5, places=2)


def gpkg_blob(geom, envelope=True, empty=False):
    import struct

    flags = 0x01 | (0x02 if envelope else 0x00) | (0x10 if empty else 0x00)
    header = b"GP" + bytes([0, flags]) + struct.pack("<i", 4326)
    if envelope:
        minx, miny, maxx, maxy = geom.bounds
        header += struct.pack("<4d", minx, maxx, miny, maxy)
    return header + (b"" if empty else shapely.to_wkb(geom))


class GadmTest(unittest.TestCase):
    def test_parser_reads_blobs_with_and_without_envelope(self):
        poly = box(0.0, 0.0, 1.0, 2.0)
        for envelope in (True, False):
            got = G.parse_gpkg_geometry(gpkg_blob(poly, envelope))
            self.assertTrue(got.equals(poly))

    def test_parser_empty_and_bad_blobs(self):
        self.assertIsNone(G.parse_gpkg_geometry(gpkg_blob(box(0, 0, 1, 1), envelope=False, empty=True)))
        with self.assertRaises(ValueError):
            G.parse_gpkg_geometry(b"XX" + bytes(6))

    @staticmethod
    def grow(n1, n2, n3, t3):
        return {"NAME_1": n1, "NAME_2": n2, "NAME_3": n3, "TYPE_3": t3}

    def test_exact_match_ignores_district_type_prefix_only(self):
        rows = [self.grow("Hà Nội", "Ba Đình", "Đội Cấn", "Phường"), self.grow("Hà Nội", "Ba Đình", "Kim Mã", "Phường")]
        keys = [("hà nội", "quận ba đình", "phường đội cấn"), ("hà nội", "quận ba đình", "phường văn miếu"),
                ("hà nội", "quận ba đình", "xã kim mã")]
        got = G.match_edge_keys_to_gadm(keys, rows)
        self.assertEqual(got[keys[0]].status, G.RESOLVED)
        self.assertEqual(got[keys[0]].index, 0)
        self.assertEqual(got[keys[1]].status, "UNRESOLVED_NOT_IN_GADM")
        self.assertEqual(got[keys[2]].status, "UNRESOLVED_NOT_IN_GADM")  # unit type is part of the exact name

    def test_ambiguous_and_shared_rows_are_unresolved(self):
        dup = [self.grow("Hà Nội", "Ba Đình", "Đội Cấn", "Phường")] * 2
        key = ("hà nội", "quận ba đình", "phường đội cấn")
        self.assertEqual(G.match_edge_keys_to_gadm([key], dup)[key].status, "UNRESOLVED_AMBIGUOUS_GADM")
        one = [self.grow("Hà Nội", "Tân Phú", "An Bình", "Phường")]
        k1 = ("hà nội", "quận tân phú", "phường an bình")
        k2 = ("hà nội", "huyện tân phú", "phường an bình")  # both edges keys reduce to the same GADM key
        got = G.match_edge_keys_to_gadm([k1, k2], one)
        self.assertEqual({got[k1].status, got[k2].status}, {"UNRESOLVED_SHARED_GADM_ROW"})

    def test_province_prefix_is_handled_like_edges_csv(self):
        rows = [self.grow("Hà Nội", "Ba Đình", "Đội Cấn", "Phường")]
        key = ("hà nội", "quận ba đình", "phường đội cấn")  # province_key already drops 'Thành phố'
        self.assertEqual(G.match_edge_keys_to_gadm([key], rows)[key].status, G.RESOLVED)

    def test_profile_switch_changes_grids_and_restores(self):
        base = len(G.param_grid(G.SYS_GEOM))
        G.use_profile("gadm")
        try:
            self.assertEqual(G.buffers(), G.BUFFERS_M_GADM)
            self.assertEqual(len(G.param_grid(G.SYS_GEOM)), len(G.BUFFERS_M_GADM) * len(G.MIN_LEN_M))
            for family, params in G.fixed_points().items():
                self.assertIn(params, G.param_grid(family))
        finally:
            G.use_profile("osm")
        self.assertEqual(len(G.param_grid(G.SYS_GEOM)), base)

    def test_coverage_buffer_absorbs_a_boundary_offset(self):
        new = box(0.0, 0.0, 0.02, 0.02)
        shifted = box(0.0005, 0.0, 0.0205, 0.02)  # ~55 m offset on the left edge
        strict = G.new_ward_quality(new, {"a": shifted}, {"a": 0.0}, False)
        self.assertEqual(strict.status, "QUALIFIED")  # offset too small to matter for 90% coverage
        gap = box(0.0, 0.0, 0.0175, 0.02)  # leaves 12.5% uncovered
        self.assertEqual(G.new_ward_quality(new, {"a": gap}, {"a": 0.0}, False).status, "NEW_NOT_COVERED")
        self.assertEqual(G.new_ward_quality(new, {"a": gap}, {"a": 0.0}, False, 0.003).status, "QUALIFIED")


if __name__ == "__main__":
    unittest.main()
