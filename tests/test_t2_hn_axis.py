"""Tests for package A13 (street axis for the HN layer, T2 new -> old); invented strings and synthetic geometry only."""

import importlib
import json
from pathlib import Path
import unittest

import shapely

from src.evaluation import t2_geo_combo as C
from src.evaluation import t2_geo_reverse as G
from src.evaluation import t2_hn_axis as H
from src.evaluation import t2_reverse as R
from src.evaluation import t2_reverse_v2 as V
from src.evaluation.t2_lookup import Candidate

REPO = Path(__file__).resolve().parents[1]
RUN = REPO / "data/processed/evaluation/sprint04/t2_hn_axis_20261104_v2"


def cand(name):
    return Candidate("old", name, ("tỉnh thử", "quận thử", name), "Tỉnh Thử", "Quận Thử", name, "")


A, B_ = cand("phường a"), cand("phường b")


def evidence(cands, kind=R.EVIDENCE_PLURALITY, answer=None, reason=""):
    dec = R.ReverseDecision(tuple(cands), reason, answer, kind, 1.0 if answer else 0.0, 2 if answer else 0, 2, 1, None)
    return V.RowEvidence(dec, 10, {}, {}, 0, 0, 0)


def geo(len_a, len_b, total):
    lengths = {b: {A.key: len_a, B_.key: len_b} for b in G.BUFFERS_M_GADM}
    return G.GeoEvidence(True, "", 1, 1, lengths, {b: total for b in G.BUFFERS_M_GADM}, {}, 0)


def he_located(key):
    return C.HNEvidence(C.OK, 4, rho=0.9, mode=C.INTERPOLATED, located=key, locate_status="HN_ONE_CANDIDATE")


NO_HE = C.HNEvidence("TOO_FEW_POINTS")
NO_PE = C.PointEvidence("NO_LOCATED_POINT")
P = {"buffer": 0, "min_len": 30.0, "n_min": 3, "rho_min": 0.6, "d_max": 50.0}


def line(*xy):
    return shapely.LineString(xy)


class StreetAxisTest(unittest.TestCase):
    def test_small_gap_is_bridged(self):
        kind, axis, info = H.street_axis([line((0, 0), (500, 0)), line((508, 0), (1000, 0))])
        self.assertEqual(kind, H.AXIS)
        self.assertEqual(info.n_components, 1)
        self.assertAlmostEqual(info.cover, 1.0)
        self.assertGreater(axis.length, 995)

    def test_dual_carriageway_gives_one_carriageway_not_a_fold(self):
        # two one-way carriageways 20 m apart, joined by short links at both ends: a loop
        north = line((0, 20), (1000, 20))
        south = line((1000, 0), (0, 0))
        links = [line((0, 0), (0, 20)), line((1000, 20), (1000, 0))]
        kind, axis, info = H.street_axis([north, south, *links])
        self.assertEqual(kind, H.AXIS)
        self.assertLess(axis.length, 1100)  # one carriageway (+ at most one link), never ~2000 m folded back
        self.assertGreater(axis.length, 990)
        self.assertAlmostEqual(info.cover, 1.0)

    def test_long_branch_is_low_cover(self):
        main = line((0, 0), (1000, 0))
        branch = line((500, 0), (500, 800))
        kind, axis, info = H.street_axis([line((0, 0), (500, 0)), line((500, 0), (1000, 0)), branch])
        self.assertEqual(kind, H.AXIS_LOW_COVER)
        self.assertIsNone(axis)
        self.assertLess(info.cover, H.AXIS_MIN_COVER)
        self.assertGreater(main.length, 0)

    def test_short_branch_is_accepted(self):
        kind, axis, info = H.street_axis([line((0, 0), (500, 0)), line((500, 0), (1000, 0)), line((500, 0), (500, 30))])
        self.assertEqual(kind, H.AXIS)
        self.assertGreaterEqual(info.cover, H.AXIS_MIN_COVER)

    def test_far_disconnected_piece_is_low_cover(self):
        kind, _, info = H.street_axis([line((0, 0), (600, 0)), line((900, 0), (1500, 0))])
        self.assertEqual(kind, H.AXIS_LOW_COVER)
        self.assertEqual(info.n_components, 2)

    def test_closed_piece_only_has_no_path(self):
        ring = line((0, 0), (100, 0), (100, 100), (0, 0))
        self.assertEqual(H.street_axis([ring])[0], H.AXIS_NO_PATH)
        self.assertEqual(H.street_axis([])[0], H.AXIS_NO_PATH)

    def test_piece_order_does_not_change_the_axis(self):
        pieces = [line((0, 20), (1000, 20)), line((1000, 0), (0, 0)), line((0, 0), (0, 20)),
                  line((1000, 20), (1000, 0)), line((400, 20), (400, 35))]
        first = H.street_axis(pieces)
        second = H.street_axis(pieces[::-1])
        self.assertEqual(first[0], second[0])
        self.assertAlmostEqual(first[1].length, second[1].length)
        self.assertEqual(first[2].cover, second[2].cover)

    def test_reversed_piece_is_oriented(self):
        kind, axis, _ = H.street_axis([line((0, 0), (500, 0)), line((1000, 0), (505, 0))])
        self.assertEqual(kind, H.AXIS)
        xs = [c[0] for c in axis.coords]
        self.assertTrue(xs == sorted(xs) or xs == sorted(xs, reverse=True))


def ward_context():
    new = shapely.box(105.80, 21.00, 105.82, 21.01)
    return C.WardContext.build(new, {A.key: shapely.box(105.79, 20.99, 105.81, 21.02),
                                     B_.key: shapely.box(105.81, 20.99, 105.83, 21.02)})


class MergeTest(unittest.TestCase):
    def test_single_line_is_unchanged_from_a12(self):
        ctx = ward_context()
        a = line((105.801, 21.005), (105.809, 21.005))
        b = line((105.809, 21.005), (105.819, 21.005))
        st_a12, ln_a12 = C.merge_street_line([a, b], ctx)
        st, ln, info = H.merge_street_axis([a, b], ctx)
        self.assertEqual((st, info.kind), (st_a12, H.SINGLE))
        self.assertTrue(ln.equals(ln_a12))
        self.assertEqual(H.merge_street_line_axis([], ctx)[0], "NO_STREET_GEOMETRY")
        away = line((106.5, 21.5), (106.6, 21.5))
        self.assertEqual(H.merge_street_line_axis([away], ctx)[0], "STREET_NOT_IN_WARD")

    def test_dual_carriageway_in_lonlat_now_linear(self):
        ctx = ward_context()
        n = line((105.801, 21.0052), (105.819, 21.0052))  # about 22 m north of the other carriageway
        s = line((105.819, 21.0050), (105.801, 21.0050))
        self.assertEqual(C.merge_street_line([n, s], ctx)[0], "NON_LINEAR_STREET")
        st, ln, info = H.merge_street_axis([n, s], ctx)
        self.assertEqual(st, C.OK)
        self.assertEqual(info.kind, H.AXIS)
        self.assertLess(ln.length, 1.2 * info.total_m / 2)

    def test_far_parallel_street_stays_non_linear(self):
        ctx = ward_context()
        a = line((105.801, 21.005), (105.809, 21.005))
        far = line((105.801, 21.008), (105.805, 21.008))
        self.assertEqual(H.merge_street_line_axis([a, far], ctx)[0], "NON_LINEAR_STREET")


class RuleTest(unittest.TestCase):
    def setUp(self):
        self.ev_index = evidence([A, B_], R.EVIDENCE_STREET, A)
        self.ev_none = evidence([A, B_], R.EVIDENCE_NONE)

    def layers(self, ev, ge, he):
        return C.RowLayers(ev, ge, NO_PE, he)

    def test_without_hn_both_rules_equal_index_geom(self):
        for ev in (self.ev_index, self.ev_none):
            for ge in (geo(990.0, 10.0, 1000.0), geo(600.0, 400.0, 1000.0)):
                L = self.layers(ev, ge, NO_HE)
                want = G.rule_index_geom(ev, ge, P["buffer"], P["min_len"])
                self.assertEqual(H.rule_ig_hn_veto(L, P), want)
                self.assertEqual(H.rule_ig_hn_override(L, P), want)

    def test_veto_withdraws_and_never_adds(self):
        cross = geo(600.0, 400.0, 1000.0)
        self.assertEqual(H.rule_ig_hn_veto(self.layers(self.ev_index, cross, he_located(B_.key)), P), (None, "HN_VETO"))
        self.assertEqual(H.rule_ig_hn_veto(self.layers(self.ev_index, cross, he_located(A.key)), P),
                         (A, "STREET_EVIDENCE"))
        ans, _ = H.rule_ig_hn_veto(self.layers(self.ev_none, cross, he_located(B_.key)), P)
        self.assertIsNone(ans)

    def test_override_replaces_fills_and_respects_geometry(self):
        cross = geo(600.0, 400.0, 1000.0)
        self.assertEqual(H.rule_ig_hn_override(self.layers(self.ev_index, cross, he_located(B_.key)), P),
                         (B_, "HN_OVERRIDE"))
        self.assertEqual(H.rule_ig_hn_override(self.layers(self.ev_none, cross, he_located(B_.key)), P),
                         (B_, "HN_POSITION"))
        only_a = geo(990.0, 10.0, 1000.0)  # the street only touches A: an HN position in B contradicts the geometry
        self.assertEqual(H.rule_ig_hn_override(self.layers(self.ev_index, only_a, he_located(B_.key)), P),
                         (None, "HN_GEOM_CONFLICT"))

    def test_terminal_rows_untouched(self):
        unique = evidence([A], R.EVIDENCE_UNIQUE, A)
        L = self.layers(unique, geo(0.0, 0.0, 0.0), he_located(B_.key))
        for fam in H.FAMILIES:
            self.assertEqual(H.apply_family(L, fam, P), (A, "OK_UNIQUE"))

    def test_grid_and_fixed_points(self):
        for fam in H.FAMILIES:
            grid = H.param_grid(fam)
            self.assertEqual(len(grid), len(G.param_grid(G.SYS_INDEX_GEOM)) * 8)
            self.assertEqual({k: grid[0][k] for k in ("buffer", "min_len")}, G.param_grid(G.SYS_INDEX_GEOM)[0])
            self.assertEqual(grid[1]["d_max"], C.HN_D_MAX_M[1])  # HN gates vary fastest
            self.assertEqual(H.FIXED_POINTS[fam]["n_min"], C.FIXED_LAYERS["n_min"])
        with self.assertRaises(ValueError):
            H.param_grid("UNKNOWN")


class ScriptHelpersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.S = importlib.import_module("scripts.94_run_t2_hn_axis")

    def test_names(self):
        S = self.S
        self.assertEqual(S.axis_name(C.SYS_VOTE + "-FIXED"), C.SYS_VOTE + "-AXIS-FIXED")
        self.assertEqual(S.axis_name(C.SYS_SCORE + S.LOCO), C.SYS_SCORE + "-AXIS" + S.LOCO)
        self.assertEqual(S.axis_name(C.SYS_CONS), C.SYS_CONS)
        self.assertEqual(S.family_of(C.SYS_CONS_POINT + "-FIXED"), C.SYS_CONS_POINT)
        self.assertEqual(S.family_of(C.SYS_CONS_POINT_HN + "-FIXED"), C.SYS_CONS_POINT_HN)
        self.assertEqual(S.a12_counterpart(C.SYS_VOTE + "-AXIS" + S.LOCO), C.SYS_VOTE + S.LOCO)
        self.assertEqual(S.a12_counterpart(H.SYS_IG_HN_VETO), G.SYS_INDEX_GEOM)
        self.assertEqual(S.a12_counterpart(H.SYS_IG_HN_OVERRIDE + S.LOCO), G.SYS_INDEX_GEOM + S.LOCO)
        self.assertIsNone(S.a12_counterpart(H.SYS_IG_HN_VETO + "-FIXED"))

    def test_axis_merge_is_restored(self):
        original = C.merge_street_line
        with self.assertRaises(RuntimeError):
            with self.S.axis_merge():
                self.assertIs(C.merge_street_line, H.merge_street_line_axis)
                raise RuntimeError("boom")
        self.assertIs(C.merge_street_line, original)

    def test_refuses_existing_out_dir(self):
        import argparse
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            run = self.S.AxisRun.__new__(self.S.AxisRun)
            run.out = Path(tmp)
            run.geo = argparse.Namespace(t0=0)
            self.assertEqual(self.S.AxisRun.execute(run), 3)


@unittest.skipUnless((RUN / "run_manifest.json").exists(), "A13 run not present")
class FrozenRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((RUN / "run_manifest.json").read_text(encoding="utf-8"))

    def test_completed_and_declared(self):
        m = self.manifest
        self.assertEqual(m["stage"], "completed")
        self.assertEqual(m["axis_rule"]["status"], "DECLARED_BEFORE_SCORING")
        self.assertTrue(all(v["ok"] for v in m["reproduction_a12"].values()))
        for p, digest in m["output_sha256"].items():
            if p.endswith(".jsonl") and not (RUN / p).exists():
                continue  # predictions are git-ignored
            self.assertEqual(G_sha(RUN / p), digest, p)

    def test_no_coordinates_or_text_in_outputs(self):
        banned = ("lon", "lat", "wkb", "x", "y", "DiaChi_Cu", "DiaChi_Moi", "ChuoiDiaChi")
        for path in (RUN / "tables").glob("*.csv"):
            header = path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")
            self.assertFalse(set(header) & set(banned), path.name)


def G_sha(path):
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    unittest.main()
