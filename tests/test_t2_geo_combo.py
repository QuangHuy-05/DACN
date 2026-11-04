"""Tests for package A12 (layer combination for T2 new -> old); invented strings and synthetic geometry only."""

import unittest

import numpy as np
import shapely

from src.evaluation import t2_geo_combo as C
from src.evaluation import t2_geo_reverse as G
from src.evaluation import t2_reverse as R
from src.evaluation import t2_reverse_v2 as V
from src.evaluation.t2_lookup import Candidate


def cand(name):
    key = ("tỉnh thử", "quận thử", name)
    return Candidate("old", name, key, "Tỉnh Thử", "Quận Thử", name, "")


A, B_, X = cand("phường a"), cand("phường b"), cand("phường x")


def evidence(cands, kind=R.EVIDENCE_PLURALITY, answer=None, reason="", query=None):
    dec = R.ReverseDecision(tuple(cands), reason, answer, kind, 1.0 if answer else 0.0, 2 if answer else 0, 2, 1, None)
    return V.RowEvidence(dec, query, {}, {}, 0, 0, 0)


def geo(lengths_a, lengths_b, total, usable=True, counts=None):
    lengths = {b: {A.key: lengths_a, B_.key: lengths_b} for b in (0, 50)}
    counts = counts or {}
    return G.GeoEvidence(usable, "" if usable else "WARD_INCOMPLETE_OLD_POLYGONS", 1 if usable else 0, 1 if usable else 0,
                         lengths, {0: total, 50: total}, counts, sum(counts.values()))


def pe_nearest(key, delta):
    return C.PointEvidence(C.OK, 3, 3, nearest_key=key, delta=delta)


NO_PE = C.PointEvidence("NO_LOCATED_POINT")
NO_HE = C.HNEvidence("NO_QUERY_HOUSE")


def he_located(key, n=4, rho=0.9, mode=C.INTERPOLATED, extrap=0.0):
    return C.HNEvidence(C.OK, n, rho=rho, mode=mode, extrap_m=extrap, located=key, locate_status="HN_ONE_CANDIDATE")


P_CONS = {"buffer": 0, "min_len": 30.0, "tau_l": 0.9}
P_POINT = {**P_CONS, "delta_max": 10}
P_HN = {**P_POINT, "n_min": 3, "rho_min": 0.6, "d_max": 50.0}


def snap(eid, street, house, ward="Phường Bịa", text=None):
    typ, oid = eid.split(":")
    return {"OSM_Type": typ, "OSM_ID": oid, "SoNha": house, "TenDuong": street, "PhuongXa": ward, "QuanHuyen": "",
            "TinhThanh": "", "ChuoiDiaChi": text or f"{house}, {street}"}


class SnapshotFilterTest(unittest.TestCase):
    def test_leak_filters_and_ward_tag_not_required(self):
        rows = [snap("node:1", "Đường Bịa Một", "10"), snap("node:2", "Đường Bịa Một", "12", ward=""),
                snap("node:3", "Đường Bịa Một", "14"), snap("node:4", "Đường Bịa Một", "16", text="trùng"),
                snap("node:5", "Đường Bịa Một", "18"), snap("node:6", "Đường Khác", "20"),
                snap("node:7", "Đường Bịa Một", "22")]
        coords = {f"node:{i}": (105.8, 21.0) for i in range(1, 7)}  # node:7 has no point
        street = C.street_key("Đường Bịa Một")
        pts, counters = C.filter_snapshot_points(rows, coords, {street}, {"node:3"}, {C.normalize_for_overlap("trùng")},
                                                 {(C.normalize_for_overlap("18"), street)})
        self.assertEqual([p.element_id for p in pts], ["node:1", "node:2"])
        self.assertFalse(pts[1].has_ward_tag)
        self.assertEqual(counters["dropped_id_overlap"], 1)
        self.assertEqual(counters["dropped_text_overlap"], 1)
        self.assertEqual(counters["dropped_pair_overlap"], 1)
        self.assertEqual(counters["other_street"], 1)
        self.assertEqual(counters["dropped_no_point"], 1)
        self.assertEqual(counters["kept_without_ward_tag"], 1)

    def test_pair_filter_off_for_l1(self):
        rows = [snap("node:5", "Đường Bịa Một", "18")]
        pts, _ = C.filter_snapshot_points(rows, {"node:5": (105.8, 21.0)}, {C.street_key("Đường Bịa Một")}, set(), set(), None)
        self.assertEqual(len(pts), 1)


def ward_context():
    # new ward 105.80..105.82 x 21.00..21.01; old A west of 105.81, old B east
    new = shapely.box(105.80, 21.00, 105.82, 21.01)
    return C.WardContext.build(new, {A.key: shapely.box(105.79, 20.99, 105.81, 21.02),
                                     B_.key: shapely.box(105.81, 20.99, 105.83, 21.02)})


def sp(i, lon, lat, house, ward=True):
    return C.SnapshotPoint(f"node:{i}", "đường bịa", house, ward, lon, lat)


class LocateAndPointTest(unittest.TestCase):
    def setUp(self):
        self.ctx = ward_context()

    def test_locate_inside_ward_buffer_and_one_candidate(self):
        pts = [sp(1, 105.805, 21.005, 10), sp(2, 105.815, 21.005, 11), sp(3, 105.90, 21.005, 12),
               sp(4, 105.8002, 21.0102, 14)]  # 3 is far outside the ward; 4 is ~20 m outside, inside the buffer
        located = C.locate_points(pts, self.ctx)
        self.assertEqual([lp.point.element_id for lp in located], ["node:1", "node:2", "node:4"])
        self.assertEqual(located[0].located, A.key)
        self.assertEqual(located[1].located, B_.key)
        self.assertEqual(located[2].located, A.key)

    def test_overlapping_candidates_drop_the_point(self):
        ctx = C.WardContext.build(shapely.box(105.80, 21.00, 105.82, 21.01),
                                  {A.key: shapely.box(105.79, 20.99, 105.812, 21.02),
                                   B_.key: shapely.box(105.808, 20.99, 105.83, 21.02)})
        located = C.locate_points([sp(1, 105.81, 21.005, 10)], ctx)
        self.assertIsNone(located[0].located)
        self.assertEqual(located[0].n_containing, 2)

    def test_nearest_same_parity_and_ties(self):
        located = C.locate_points([sp(1, 105.805, 21.005, 10), sp(2, 105.815, 21.005, 15),
                                   sp(3, 105.816, 21.005, 30, ward=False)], self.ctx)
        pe = C.point_evidence(located, 26)
        self.assertEqual(pe.status, C.OK)
        self.assertEqual((pe.nearest_key, pe.delta), (B_.key, 4))
        self.assertEqual(pe.n_without_ward_tag, 1)
        self.assertIsNone(C.point_answer(pe, [A, B_], 2))
        self.assertEqual(C.point_answer(pe, [A, B_], 4), B_)
        tie = C.point_evidence(C.locate_points([sp(1, 105.805, 21.005, 10), sp(2, 105.815, 21.005, 14)], self.ctx), 12)
        self.assertEqual(tie.status, "POINT_TIE")
        self.assertIsNone(C.point_answer(tie, [A, B_], 50))
        self.assertEqual(C.point_evidence(located, None).status, "NO_QUERY_HOUSE")
        even = C.locate_points([sp(1, 105.805, 21.005, 10), sp(2, 105.815, 21.005, 14)], self.ctx)
        self.assertEqual(C.point_evidence(even, 11).status, "NO_SAME_PARITY_POINT")


class HouseNumberTest(unittest.TestCase):
    def test_spearman(self):
        self.assertAlmostEqual(C.spearman([1, 2, 3, 4], [10, 20, 35, 40]), 1.0)
        self.assertAlmostEqual(C.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertIsNone(C.spearman([1, 1, 1], [1, 2, 3]))
        self.assertIsNone(C.spearman([1], [1]))
        self.assertAlmostEqual(C.spearman([1, 2, 2, 3], [1, 2, 2, 3]), 1.0)

    def test_estimate_position(self):
        self.assertEqual(C.estimate_position([2, 4, 4], [0.0, 10.0, 20.0], 4), (15.0, C.INTERPOLATED, 0.0))
        pos, mode, ex = C.estimate_position([2, 10], [0.0, 80.0], 6)
        self.assertEqual((pos, mode, ex), (40.0, C.INTERPOLATED, 0.0))
        pos, mode, ex = C.estimate_position([2, 4, 6], [0.0, 10.0, 20.0], 10)
        self.assertEqual(mode, C.EXTRAPOLATED)
        self.assertAlmostEqual(pos, 40.0)
        self.assertAlmostEqual(ex, 20.0)
        pos, mode, ex = C.estimate_position([6, 8], [100.0, 110.0], 2)
        self.assertAlmostEqual(pos, 80.0)
        self.assertAlmostEqual(ex, 20.0)

    def test_merge_street_line(self):
        ctx = ward_context()
        a = shapely.LineString([(105.801, 21.005), (105.809, 21.005)])
        b = shapely.LineString([(105.809, 21.005), (105.819, 21.005)])
        status, line = C.merge_street_line([a, b], ctx)
        self.assertEqual(status, C.OK)
        self.assertGreater(line.length, 1800)
        far = shapely.LineString([(105.801, 21.008), (105.805, 21.008)])
        self.assertEqual(C.merge_street_line([a, far], ctx)[0], "NON_LINEAR_STREET")
        self.assertEqual(C.merge_street_line([], ctx)[0], "NO_STREET_GEOMETRY")
        away = shapely.LineString([(106.5, 21.5), (106.6, 21.5)])
        self.assertEqual(C.merge_street_line([away], ctx)[0], "STREET_NOT_IN_WARD")

    def test_hn_extrapolates_into_the_other_candidate_on_the_points_side(self):
        ctx = ward_context()
        _, line = C.merge_street_line([shapely.LineString([(105.801, 21.005), (105.819, 21.005)])], ctx)
        # even numbers 2..10 on the north side of the street, inside A, increasing eastwards (~100 m per 2 numbers)
        pts = [sp(i, 105.8015 + 0.00095 * i, 21.0051, 2 * i) for i in range(1, 6)]
        located = C.locate_points(pts, ctx)
        he = C.hn_evidence(ctx, C.OK, line, located, 30)
        self.assertEqual(he.status, C.OK)
        self.assertEqual(he.n_points, 5)
        self.assertAlmostEqual(he.rho, 1.0)
        self.assertEqual(he.mode, C.EXTRAPOLATED)
        self.assertGreater(he.side_offset_m, 0)  # north of an eastward line is its left side
        self.assertEqual(he.located, B_.key)
        self.assertEqual(C.hn_gate(he, 3, 0.6, 50.0), "HN_EXTRAPOLATION_TOO_FAR")
        self.assertEqual(C.hn_gate(he, 3, 0.6, 2000.0), "")
        self.assertEqual(C.hn_answer(he, [A, B_], 3, 0.6, 2000.0), B_)
        self.assertEqual(C.hn_gate(he, 6, 0.6, 2000.0), "HN_FEW_POINTS")
        inside = C.hn_evidence(ctx, C.OK, line, located, 6)
        self.assertEqual((inside.mode, inside.located), (C.INTERPOLATED, A.key))
        self.assertEqual(C.hn_evidence(ctx, "NON_LINEAR_STREET", None, located, 6).status, "NON_LINEAR_STREET")
        self.assertEqual(C.hn_evidence(ctx, C.OK, line, located[:1], 6).status, "TOO_FEW_POINTS")

    def test_hn_near_other_candidate_abstains(self):
        ctx = ward_context()
        _, line = C.merge_street_line([shapely.LineString([(105.801, 21.005), (105.819, 21.005)])], ctx)
        pts = [sp(1, 105.8096, 21.0051, 2), sp(2, 105.80995, 21.0051, 4), sp(3, 105.8103, 21.0051, 6)]
        he = C.hn_evidence(ctx, C.OK, line, C.locate_points(pts, ctx), 4)
        self.assertEqual(he.locate_status, "HN_NEAR_OTHER_CANDIDATE")
        self.assertIsNone(he.located)

    def test_hn_low_rho(self):
        he = C.HNEvidence(C.OK, 5, rho=0.3, mode=C.INTERPOLATED, located=A.key)
        self.assertEqual(C.hn_gate(he, 3, 0.6, 50.0), "HN_LOW_RHO")


class RuleTest(unittest.TestCase):
    def test_len_share_keeps_or_rejects_the_index_answer(self):
        ev = evidence([A, B_], R.EVIDENCE_STREET, A)
        keep = C.RowLayers(ev, geo(980.0, 20.0, 1000.0), NO_PE, NO_HE)
        self.assertEqual(C.rule_consensus(keep, P_CONS), (A, "STREET_EVIDENCE"))
        cross = C.RowLayers(ev, geo(600.0, 400.0, 1000.0), NO_PE, NO_HE)
        self.assertEqual(C.rule_consensus(cross, P_CONS), (None, "INDEX_MULTI_TOUCH"))
        self.assertEqual(G.rule_index_geom(ev, cross.ge, 0, 30.0)[0], A)  # A8 kept it
        unusable = C.RowLayers(ev, geo(0.0, 0.0, 0.0, usable=False), NO_PE, NO_HE)
        self.assertEqual(C.rule_consensus(unusable, P_CONS), (A, "STREET_EVIDENCE_LEN_SHARE_NA"))
        conflict = C.RowLayers(ev, geo(0.0, 900.0, 900.0), NO_PE, NO_HE)
        self.assertEqual(C.rule_consensus(conflict, P_CONS), (None, "INDEX_GEOM_CONFLICT"))

    def test_geometry_only_rows_follow_geom(self):
        ev = evidence([A, B_], R.EVIDENCE_NONE)
        self.assertEqual(C.rule_consensus(C.RowLayers(ev, geo(500.0, 0.0, 500.0), NO_PE, NO_HE), P_CONS),
                         (A, "GEOM_ONE_CANDIDATE"))

    def test_point_answers_rejected_rows_unless_it_contradicts_geom(self):
        ev = evidence([A, B_], R.EVIDENCE_STREET, A)
        L = C.RowLayers(ev, geo(600.0, 400.0, 1000.0), pe_nearest(B_.key, 4), NO_HE)
        self.assertEqual(C.rule_consensus_point(L, P_POINT), (B_, "POINT_NEAREST"))
        self.assertEqual(C.rule_consensus_point(L, {**P_POINT, "delta_max": 2}), (None, "INDEX_MULTI_TOUCH"))
        ev_none = evidence([A, B_, X], R.EVIDENCE_NONE)
        lengths = geo(600.0, 400.0, 1000.0)
        lengths.lengths[0][X.key] = 0.0
        L2 = C.RowLayers(ev_none, lengths, pe_nearest(X.key, 0), NO_HE)
        self.assertEqual(C.rule_consensus_point(L2, P_POINT), (None, "POINT_GEOM_CONFLICT"))

    def test_hn_fills_and_vetoes(self):
        ev = evidence([A, B_], R.EVIDENCE_STREET, A)
        cross = geo(600.0, 400.0, 1000.0)
        fill = C.RowLayers(ev, cross, NO_PE, he_located(B_.key))
        self.assertEqual(C.rule_consensus_point_hn(fill, P_HN), (B_, "HN_POSITION"))
        veto = C.RowLayers(ev, geo(990.0, 10.0, 1000.0), NO_PE, he_located(B_.key))
        self.assertEqual(C.rule_consensus_point_hn(veto, P_HN), (None, "HN_CONFLICT"))
        agree = C.RowLayers(ev, geo(990.0, 10.0, 1000.0), NO_PE, he_located(A.key))
        self.assertEqual(C.rule_consensus_point_hn(agree, P_HN), (A, "STREET_EVIDENCE"))
        too_far = C.RowLayers(ev, cross, NO_PE, he_located(B_.key, mode=C.EXTRAPOLATED, extrap=120.0))
        self.assertEqual(C.rule_consensus_point_hn(too_far, P_HN), (None, "INDEX_MULTI_TOUCH"))

    def test_terminal_rows(self):
        unique = evidence([A], R.EVIDENCE_UNIQUE, A)
        failed = evidence([], R.EVIDENCE_NONE, reason="NO_MATCH")
        for fam in C.FAMILIES:
            p = C.FIXED_POINTS[fam]
            self.assertEqual(C.apply_family(C.RowLayers(unique, G.GeoEvidence(False), NO_PE, NO_HE), fam, p), (A, "OK_UNIQUE"))
            self.assertEqual(C.apply_family(C.RowLayers(failed, G.GeoEvidence(False), NO_PE, NO_HE), fam, p),
                             (None, "NO_MATCH"))

    def test_vote(self):
        ev = evidence([A, B_], R.EVIDENCE_STREET, A)
        p = {**C.FIXED_LAYERS, "buffer": 0, "m": 2}
        two = C.RowLayers(ev, geo(990.0, 0.0, 1000.0), pe_nearest(A.key, 30), NO_HE)  # INDEX + GEOM agree
        self.assertEqual(C.rule_vote(two, p), (A, "VOTE_2"))
        self.assertEqual(C.rule_vote(two, {**p, "m": 3}), (None, "VOTE_TOO_FEW"))
        clash = C.RowLayers(ev, geo(990.0, 0.0, 1000.0), pe_nearest(B_.key, 2), NO_HE)
        self.assertEqual(C.rule_vote(clash, p), (None, "VOTE_CONFLICT"))

    def test_xwalk_vote_needs_density(self):
        ev = evidence([A, B_], R.EVIDENCE_NONE)
        ge = geo(500.0, 500.0, 1000.0, counts={A.key: 90, B_.key: 10})
        p = {**C.FIXED_LAYERS, "buffer": 0, "m": 1, "density": 1000.0}
        self.assertEqual(C.rule_vote(C.RowLayers(ev, ge, NO_PE, NO_HE, 500.0), p), (None, "VOTE_NO_LAYER"))
        self.assertEqual(C.rule_vote(C.RowLayers(ev, ge, NO_PE, NO_HE, 1500.0), p), (A, "VOTE_1"))
        self.assertEqual(C.rule_vote(C.RowLayers(ev, ge, NO_PE, NO_HE, 1500.0), {**p, "density": None}),
                         (None, "VOTE_NO_LAYER"))


class GridScoreVerdictTest(unittest.TestCase):
    def test_grid_sizes_and_nesting(self):
        self.assertEqual(len(C.param_grid(C.SYS_CONS)), 20)
        self.assertEqual(len(C.param_grid(C.SYS_CONS_POINT)), 100)
        self.assertEqual(len(C.param_grid(C.SYS_CONS_POINT_HN)), 800)
        self.assertEqual(C.param_grid(C.SYS_CONS)[0], {"buffer": 0, "min_len": 30.0, "tau_l": 0.6})
        with self.assertRaises(ValueError):
            C.param_grid("nope")

    def test_score_candidate_order_and_features(self):
        ev = evidence([A, B_], R.EVIDENCE_NONE)
        L = C.RowLayers(ev, geo(500.0, 500.0, 1000.0, counts={A.key: 30, B_.key: 70}), pe_nearest(A.key, 4), NO_HE)
        ans, layer = C.score_candidate(L)
        self.assertEqual((ans, layer), (A, "POINT"))
        f = C.score_features(L, ans)
        self.assertEqual(len(f), len(C.SCORE_FEATURES))
        self.assertEqual(f[list(C.SCORE_FEATURES).index("building_share_answer")], 0.3)
        none = C.RowLayers(ev, geo(500.0, 500.0, 1000.0, counts={A.key: 30, B_.key: 70}), NO_PE, NO_HE)
        self.assertEqual(C.score_candidate(none), (B_, "XWALK"))

    def test_flags(self):
        ev = evidence([A, B_], R.EVIDENCE_STREET, A)
        L = C.RowLayers(ev, geo(980.0, 20.0, 1000.0, counts={A.key: 9, B_.key: 1}), pe_nearest(B_.key, 2), NO_HE)
        res = C.to_resolution("S", L, A, "STREET_EVIDENCE", P_CONS)
        self.assertEqual(res.flags["decided_by"], "INDEX")
        self.assertEqual(res.flags["agree"], ["GEOM", "INDEX"])
        self.assertEqual(res.flags["conflict"], ["POINT"])
        self.assertEqual(res.flags["len_share_answer"], 0.98)
        self.assertEqual(res.flags["building_share_answer"], 0.9)
        self.assertFalse(res.warning)
        self.assertTrue(C.to_resolution("S", L, None, "INDEX_MULTI_TOUCH", P_CONS).warning)

    def test_density(self):
        new = shapely.box(105.80, 21.00, 105.82, 21.01)
        d = C.ward_density(new, {A.key: shapely.box(105.79, 20.99, 105.81, 21.02), B_.key: None}, {A.key: 100})
        self.assertGreater(d["parts"][A.key]["area_km2"], 1.0)
        self.assertAlmostEqual(d["min_density"], 100 / d["parts"][A.key]["area_km2"])
        self.assertIsNone(d["parts"][B_.key]["density"])

    def test_verdicts(self):
        self.assertEqual(C.improvement_verdict(300, 15, 378, 24, 260, -0.005, -0.2), "IMPROVED_RISK")
        self.assertEqual(C.improvement_verdict(300, 15, 378, 24, 260, 0.001, -0.2), "INDISTINGUISHABLE")
        self.assertEqual(C.improvement_verdict(250, 10, 378, 24, 260, -0.02, -0.3), "NOT_IMPROVED")
        self.assertEqual(C.improvement_verdict(400, 24, 378, 24, 260, 0.0, 0.01), "IMPROVED_COVERAGE")
        self.assertEqual(C.improvement_verdict(400, 20, 378, 24, 260, -0.001, 0.01), "IMPROVED_RISK+IMPROVED_COVERAGE")
        self.assertEqual(C.improvement_verdict(378, 24, 378, 24, 260, 0.0, 0.0), "NOT_IMPROVED")
        self.assertEqual(C.a8_verdict(378, 24, 260, 24, 0.01, 0.06), "IMPROVED")
        self.assertEqual(C.a8_verdict(200, 5, 260, 24, -0.03, -0.1), "NOT_IMPROVED")

    def test_decided_by(self):
        self.assertEqual(C.decided_by("SCORE:HN"), "HN")
        self.assertEqual(C.decided_by("VOTE_3"), "VOTE")
        self.assertEqual(C.decided_by("STREET_EVIDENCE_LEN_SHARE_NA"), "INDEX")


if __name__ == "__main__":
    unittest.main()
