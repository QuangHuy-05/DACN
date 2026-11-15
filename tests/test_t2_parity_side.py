"""A16 parity -> side layer and cluster statistics, on synthetic metric geometry (no real data)."""

import importlib
import unittest

import shapely

from src.evaluation import t2_geo_combo as C
from src.evaluation import t2_parity_side as PS
from src.evaluation import t2_transfer_posthoc as P


def ctx_two_wards():
    """Old ward A north of y = 0, old ward B south of it; the new ward is their union (metres)."""
    a = shapely.box(0, 0, 400, 300)
    b = shapely.box(0, -300, 400, 0)
    new = shapely.box(0, -300, 400, 300)
    return C.WardContext(105.0, 21.0, new, new, {("p", "d", "a"): a, ("p", "d", "b"): b})


def ctx_one_side():
    a = shapely.box(0, -300, 400, 300)
    return C.WardContext(105.0, 21.0, a, a, {("p", "d", "a"): a, ("p", "d", "b"): shapely.box(500, 0, 600, 100)})


EAST = shapely.LineString([(5, 0), (395, 0)])  # along the boundary, heading east: left (north) is A


class BoundaryRunTest(unittest.TestCase):
    def test_along_boundary(self):
        br = PS.boundary_run(EAST, ctx_two_wards())
        self.assertEqual(br.status, "ALONG")
        self.assertEqual(br.pair, (("p", "d", "a"), ("p", "d", "b")))
        self.assertGreaterEqual(br.gamma, 0.8)

    def test_crossing_street_is_not_along(self):
        north = shapely.LineString([(200, -290), (200, 290)])
        self.assertEqual(PS.boundary_run(north, ctx_two_wards()).status, "NOT_ALONG")

    def test_street_inside_one_ward(self):
        self.assertEqual(PS.boundary_run(EAST, ctx_one_side()).status, "NOT_ALONG")


class ParityTest(unittest.TestCase):
    def points(self, odd_north=True, n=6):
        pts = []
        for k in range(n):
            x = 30 + 60 * k
            odd_y, even_y = (10, -10) if odd_north else (-10, 10)
            pts += [(x, odd_y, 2 * k + 1), (x, even_y, 2 * k + 2)]
        return pts

    def test_learned_mapping_and_decision(self):
        pm = PS.parity_mapping(self.points(odd_north=True), EAST)
        self.assertEqual((pm.status, pm.odd_side), ("LEARNED", PS.LEFT))
        br = PS.boundary_run(EAST, ctx_two_wards())
        self.assertEqual(PS.decide(br, pm, 17)[0], ("p", "d", "a"))
        self.assertEqual(PS.decide(br, pm, 18)[0], ("p", "d", "b"))

    def test_learned_right(self):
        pm = PS.parity_mapping(self.points(odd_north=False), EAST)
        self.assertEqual(pm.odd_side, PS.RIGHT)

    def test_inconsistent_mapping_abstains(self):
        pts = [(30 + 40 * k, 10 if k % 2 else -10, 2 * k + 1) for k in range(6)] + [(50, 10, 2), (90, -10, 4)]
        pm = PS.parity_mapping(pts, EAST)
        self.assertEqual(pm.status, "INCONSISTENT")
        br = PS.boundary_run(EAST, ctx_two_wards())
        self.assertIsNone(PS.decide(br, pm, 3)[0])

    def test_regulation_fallback_uses_direction(self):
        # three odd points only, numbers growing eastward: regulation puts odd on the LEFT of the line (north = A)
        pts = [(50, 10, 1), (150, 10, 5), (250, 10, 9)]
        pm = PS.parity_mapping(pts, EAST)
        self.assertEqual((pm.status, pm.odd_side), ("REGULATION", PS.LEFT))
        # numbers decreasing eastward: odd is on the left of the westward direction = right of the line
        pm = PS.parity_mapping([(50, 10, 9), (150, 10, 5), (250, 10, 1)], EAST)
        self.assertEqual(pm.odd_side, PS.RIGHT)

    def test_far_points_ignored_and_no_house(self):
        pm = PS.parity_mapping([(50, 200, 1), (150, 200, 3), (250, -200, 2)], EAST)
        self.assertEqual(pm.status, "NO_MAPPING")
        br = PS.boundary_run(EAST, ctx_two_wards())
        self.assertEqual(PS.decide(br, PS.ParityMap("LEARNED", PS.LEFT, 6, 1.0), None)[1], "P2_NO_HOUSE")

    def test_regulation_agreement(self):
        pts = self.points(odd_north=True)
        pm = PS.parity_mapping(pts, EAST)
        self.assertTrue(PS.regulation_agreement(pm, pts, EAST))


class NameInTextTest(unittest.TestCase):
    def test_unique_and_ambiguous(self):
        names = {"k1": "mẫu thử", "k2": "an hòa", "k3": "5"}
        self.assertEqual(PS.name_in_text("Thôn Mẫu Thử, ", names), "k1")
        self.assertIsNone(PS.name_in_text("Thôn Mẫu Thử An Hòa", names))
        self.assertIsNone(PS.name_in_text("Thôn Mẫu", names))
        self.assertIsNone(PS.name_in_text("Tổ 5", names))  # numbered names never match


class ClusterStatsTest(unittest.TestCase):
    def test_sign_flip_exact(self):
        a = [1, 1, 1, 1, 0, 0]
        b = [0, 0, 0, 0, 0, 0]
        t = P.cluster_sign_flip(a, b, ["g1", "g2", "g3", "g4", "g5", "g6"], seed=1)
        self.assertEqual(t["method"], "cluster_sign_flip_exact")
        self.assertEqual(t["nonzero_clusters"], 4)
        self.assertAlmostEqual(t["p_value"], 2 / 16)

    def test_sign_flip_no_change(self):
        self.assertEqual(P.cluster_sign_flip([1, 0], [1, 0], ["a", "b"], seed=1)["p_value"], 1.0)

    def test_macro_accuracy(self):
        self.assertAlmostEqual(P.macro_accuracy([1, 1, 0, 1], [1, 1, 1, 1], ["a", "a", "b", "b"]), 0.75)
        self.assertIsNone(P.macro_accuracy([0], [0], ["a"]))


class ScriptTest(unittest.TestCase):
    def test_combine(self):
        mod = importlib.import_module("scripts.101_run_t2_parity_side")
        from src.evaluation.t2_lookup import Resolution

        class Cand:
            def __init__(self, key):
                self.key = key

        ans = Resolution("x", "ANSWER", "STREET_EVIDENCE", [], Cand("a"))
        abst = Resolution("x", "ABSTAIN", "AMBIGUOUS", [], None)
        self.assertEqual(mod.combine(ans, "b", None, "VETO"), (None, "P2_VETO"))
        self.assertEqual(mod.combine(ans, "a", None, "VETO")[0], "a")
        self.assertEqual(mod.combine(abst, "b", None, "VETO")[0], None)
        self.assertEqual(mod.combine(abst, "b", None, "P2"), ("b", "P2_FILL"))
        self.assertEqual(mod.combine(abst, None, "c", "P2+B1"), ("c", "B1_FILL"))
        self.assertEqual(mod.combine(abst, None, "c", "P2")[0], None)


if __name__ == "__main__":
    unittest.main()
