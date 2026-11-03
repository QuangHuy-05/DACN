"""Tests for package P1 (OSM polygons and spatial T2) on hand-built shapes and a tiny synthetic history file."""

import math
from pathlib import Path
import tempfile
import unittest

import numpy as np
import shapely

from src.data import osm_boundaries as B
from src.evaluation import t2_spatial as P


def square(x0, y0, x1, y1):
    return shapely.box(x0, y0, x1, y1)


class ProjectionTests(unittest.TestCase):
    def test_spherical_cap_area_is_exact_at_projection_centre(self):
        radius_m = 100_000.0
        angular = radius_m / B.EARTH_RADIUS_M
        lons, lats = [], []
        for bearing in np.linspace(0, 2 * math.pi, 2000, endpoint=False):
            lat0 = math.radians(B.LAEA_CENTER_LAT)
            lat = math.asin(math.sin(lat0) * math.cos(angular) + math.cos(lat0) * math.sin(angular) * math.cos(bearing))
            lon = math.radians(B.LAEA_CENTER_LON) + math.atan2(
                math.sin(bearing) * math.sin(angular) * math.cos(lat0),
                math.cos(angular) - math.sin(lat0) * math.sin(lat))
            lats.append(math.degrees(lat))
            lons.append(math.degrees(lon))
        poly = shapely.Polygon(list(zip(lons, lats)))
        expected = 2 * math.pi * B.EARTH_RADIUS_M ** 2 * (1 - math.cos(angular)) / 1e6
        self.assertAlmostEqual(B.area_km2(poly) / expected, 1.0, places=3)

    def test_small_lonlat_box_matches_spherical_formula(self):
        box = square(105.0, 20.0, 105.1, 20.1)
        expected = B.EARTH_RADIUS_M ** 2 * math.radians(0.1) * (math.sin(math.radians(20.1)) - math.sin(math.radians(20.0))) / 1e6
        self.assertAlmostEqual(B.area_km2(box) / expected, 1.0, places=3)

    def test_distance_to_boundary_in_metres(self):
        box = square(105.0, 20.0, 105.02, 20.02)
        lon, lat = 105.01, 20.01  # centre: about 1.0 km from every side
        d = B.distance_to_boundary_m(box, lon, lat)
        expected = math.radians(0.01) * B.EARTH_RADIUS_M  # to the east/west sides is scaled by cos(lat)
        self.assertAlmostEqual(d, expected * math.cos(math.radians(20.01)), delta=2.0)


class AssemblyTests(unittest.TestCase):
    def ring_ways(self):
        a = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0]])
        b = np.array([[1.0, 1.0], [0.0, 1.0], [0.0, 0.0]])
        return [a, b]

    def test_two_ways_close_into_one_polygon(self):
        asm = B.assemble_multipolygon(self.ring_ways(), [])
        self.assertEqual(asm.status, B.STATUS_BUILT)
        self.assertAlmostEqual(asm.geometry.area, 1.0)

    def test_open_ring_is_reported_not_repaired(self):
        asm = B.assemble_multipolygon([self.ring_ways()[0]], [])
        self.assertEqual(asm.status, B.STATUS_UNCLOSED)
        self.assertIsNone(asm.geometry)

    def test_inner_ring_becomes_a_hole(self):
        hole = np.array([[0.4, 0.4], [0.6, 0.4], [0.6, 0.6], [0.4, 0.6], [0.4, 0.4]])
        asm = B.assemble_multipolygon(self.ring_ways(), [hole])
        self.assertEqual(asm.status, B.STATUS_BUILT)
        self.assertAlmostEqual(asm.geometry.area, 1.0 - 0.04)

    def test_self_crossing_ring_is_invalid_not_repaired(self):
        bow = np.array([[0.0, 0.0], [1.0, 1.0], [1.0, 0.0], [0.0, 1.0], [0.0, 0.0]])
        asm = B.assemble_multipolygon([bow], [])
        self.assertEqual(asm.status, B.STATUS_INVALID)
        self.assertIsNone(asm.geometry)

    def test_no_outer_member(self):
        self.assertEqual(B.assemble_multipolygon([], []).status, B.STATUS_NO_OUTER)


class ResolutionTests(unittest.TestCase):
    units = {
        "00001": {"province": "Tỉnh A", "name": "Phường X", "area_km2": 1.0},
        "00002": {"province": "Tỉnh B", "name": "Phường X", "area_km2": 1.0},
        "00003": {"province": "Tỉnh A", "name": "Xã Y", "area_km2": 1.0},
    }

    def resolve(self, wards, parent=None, polygon=None):
        return B.resolve_ward_units({r: {"name": n} for r, n in wards.items()}, self.units, parent or {}, polygon or {})

    def test_unique_name_resolves_without_province(self):
        res = self.resolve({1: "Xã Y"})
        self.assertEqual((res[1].status, res[1].code), (B.RESOLVED, "00003"))

    def test_duplicate_name_needs_province(self):
        self.assertTrue(self.resolve({1: "Phường X"})[1].status.startswith(B.UNRESOLVED_PREFIX))
        res = self.resolve({1: "Phường X"}, parent={1: "Tỉnh B"})
        self.assertEqual(res[1].code, "00002")

    def test_parent_and_polygon_disagreement_is_unresolved(self):
        res = self.resolve({1: "Phường X"}, parent={1: "Tỉnh A"}, polygon={1: "Tỉnh B"})
        self.assertEqual(res[1].status, "UNRESOLVED_PROVINCE_CONFLICT")

    def test_province_without_that_name_is_unresolved(self):
        res = self.resolve({1: "Xã Y"}, parent={1: "Tỉnh B"})
        self.assertEqual(res[1].status, "UNRESOLVED_PROVINCE_MISMATCH")

    def test_two_relations_for_one_unit_are_both_unresolved(self):
        res = self.resolve({1: "Xã Y", 2: "Xã Y"})
        self.assertTrue(all(r.status == "UNRESOLVED_DUPLICATE" for r in res.values()))

    def test_no_fuzzy_match_on_unit_type(self):
        self.assertEqual(self.resolve({1: "Xã X"})[1].status, "UNRESOLVED_NAME")


class PointResolutionTests(unittest.TestCase):
    def setUp(self):
        self.left = P.UnitPolygon("L", square(105.000, 20.0, 105.010, 20.01))
        self.right = P.UnitPolygon("R", square(105.010, 20.0, 105.020, 20.01))
        self.index = P.PolygonIndex([self.left, self.right])

    def test_inside_one_polygon(self):
        ans = P.resolve_point(self.index, 105.005, 20.005, None, 0.0)
        self.assertEqual((ans.code, ans.reason), ("L", ""))
        self.assertGreater(ans.distance_m, 400)

    def test_outside_every_polygon_abstains(self):
        self.assertEqual(P.resolve_point(self.index, 106.0, 20.005, None, 0.0).reason, "NO_POLYGON")

    def test_buffer_rejects_a_point_near_the_boundary(self):
        lon = 105.010 - 0.00005  # about 5 m from the shared side
        near = P.resolve_point(self.index, lon, 20.005, None, 0.0)
        self.assertEqual(near.code, "L")
        self.assertTrue(4.0 < near.distance_m < 6.0)
        self.assertEqual(P.resolve_point(self.index, lon, 20.005, None, 10.0).reason, "WITHIN_BUFFER")
        self.assertEqual(P.resolve_point(self.index, lon, 20.005, None, 5.0 - 2.0).code, "L")

    def test_candidate_set_filters_the_answer(self):
        ans = P.resolve_point(self.index, 105.005, 20.005, {"R"}, 0.0)
        self.assertEqual((ans.code, ans.reason), (None, "OUTSIDE_CANDIDATES"))

    def test_overlapping_polygons_abstain(self):
        overlap = P.UnitPolygon("O", square(105.004, 20.0, 105.008, 20.01))
        index = P.PolygonIndex([self.left, self.right, overlap])
        self.assertEqual(P.resolve_point(index, 105.006, 20.005, None, 0.0).reason, "OVERLAP")

    def test_unresolved_polygon_does_not_answer(self):
        index = P.PolygonIndex([P.UnitPolygon("", square(105.0, 20.0, 105.01, 20.01))])
        self.assertEqual(P.resolve_point(index, 105.005, 20.005, None, 0.0).reason, "UNRESOLVED_POLYGON")

    def test_system_names_keep_oracle(self):
        self.assertEqual(P.system_name(P.SYSTEM_ANY, 10.0), "T2-SPATIAL-ORACLE-ANY-B10")
        self.assertEqual(P.system_name(P.SYSTEM_CAND, 0.0), "T2-SPATIAL-ORACLE-CAND")


class QualityTests(unittest.TestCase):
    def test_overlap_and_neighbours(self):
        polys = {"A": square(105.0, 20.0, 105.01, 20.01), "B": square(105.009, 20.0, 105.02, 20.01),
                 "C": square(106.0, 21.0, 106.01, 21.01)}
        out = P.overlap_and_neighbours(polys)
        self.assertGreater(out["A"]["overlap_km2"], 0)
        self.assertAlmostEqual(out["A"]["overlap_km2"], out["B"]["overlap_km2"])
        self.assertEqual(out["A"]["neighbours"], ["B"])
        self.assertEqual(out["C"]["neighbours"], [])
        self.assertEqual(out["C"]["overlap_km2"], 0.0)

    def test_province_gap(self):
        prov = square(105.0, 20.0, 105.02, 20.01)
        gap = P.province_gap(prov, [square(105.0, 20.0, 105.01, 20.01)])
        self.assertAlmostEqual(gap["gap_km2"] / gap["province_km2"], 0.5, places=3)
        self.assertAlmostEqual(gap["outside_km2"], 0.0, places=3)  # float noise on the shared edge only

    def test_ward_union_holes_counts_enclosed_gap_only(self):
        # shared vertices on every common edge (as real boundary ways share nodes), so no projection slivers
        bottom = shapely.Polygon([(0, 0), (1, 0), (1, .4), (.6, .4), (.4, .4), (0, .4)])
        top = shapely.Polygon([(0, 1), (1, 1), (1, .6), (.6, .6), (.4, .6), (0, .6)])
        left = shapely.Polygon([(0, .4), (.4, .4), (.4, .6), (0, .6)])
        right = shapely.Polygon([(.6, .4), (1, .4), (1, .6), (.6, .6)])
        ring = [bottom, top, left, right]
        out = P.ward_union_holes(ring)
        self.assertEqual(out["n_enclosed_gaps"], 1)
        self.assertGreater(out["enclosed_gap_km2"], 0)
        touching = P.ward_union_holes([square(0, 0, 1, 1), square(1, 0, 2, 1)])
        self.assertEqual(touching["n_enclosed_gaps"], 0)

    def test_unit_quality_tiers(self):
        self.assertEqual(P.unit_quality("BUILT_VALID", 0.05, 0.0), "QUALIFIED")
        self.assertEqual(P.unit_quality("BUILT_VALID", 0.2, 0.0), "FAILED_WARN")
        self.assertEqual(P.unit_quality("BUILT_VALID", 0.3, 0.0), "FAILED")
        self.assertEqual(P.unit_quality("BUILT_VALID", 0.0, 0.2), "FAILED")
        self.assertEqual(P.unit_quality("UNCLOSED_RING", None, None), "NO_POLYGON")

    def test_area_error_summary(self):
        s = P.area_error_summary([0.05, -0.2, 0.3])
        self.assertEqual((s["n"], s["over_10pct"], s["over_25pct"]), (3, 2, 1))
        self.assertEqual(P.area_error_summary([])["status"], "NOT_EVALUABLE_NO_SUPPORT")


class RepresentativePointTests(unittest.TestCase):
    def test_closed_way_point_is_inside_the_ring(self):
        ring = np.array([[0, 0], [4, 0], [4, 4], [0, 4], [0, 0]], dtype=float)
        x, y = B.representative_point_of_way(ring)
        self.assertTrue(shapely.Polygon(ring).contains(shapely.Point(x, y)))

    def test_open_way_point_is_the_midpoint(self):
        x, y = B.representative_point_of_way(np.array([[0.0, 0.0], [2.0, 0.0]]))
        self.assertAlmostEqual(x, 1.0)


OSH = """<?xml version='1.0' encoding='UTF-8'?>
<osm version="0.6" generator="test">
 <node id="1" version="1" timestamp="2025-01-01T00:00:00Z" lat="20.0" lon="105.0"/>
 <node id="1" version="2" timestamp="2025-08-01T00:00:00Z" lat="20.5" lon="105.5"/>
 <node id="2" version="1" timestamp="2025-01-01T00:00:00Z" lat="20.0" lon="105.1"/>
 <node id="2" version="2" timestamp="2025-09-01T00:00:00Z" visible="false"/>
 <node id="3" version="1" timestamp="2025-09-01T00:00:00Z" lat="20.1" lon="105.1"/>
 <way id="10" version="1" timestamp="2025-01-01T00:00:00Z"><nd ref="1"/><nd ref="2"/></way>
 <way id="10" version="2" timestamp="2025-09-01T00:00:00Z"><nd ref="1"/><nd ref="3"/></way>
 <relation id="100" version="1" timestamp="2025-02-01T00:00:00Z">
  <member type="way" ref="10" role="outer"/><tag k="boundary" v="administrative"/><tag k="admin_level" v="8"/>
  <tag k="name" v="Phường Cũ"/></relation>
 <relation id="100" version="2" timestamp="2025-09-01T00:00:00Z" visible="false"/>
 <relation id="300" version="1" timestamp="2025-01-01T00:00:00Z">
  <member type="way" ref="10" role="outer"/><tag k="boundary" v="administrative"/><tag k="admin_level" v="8"/>
  <tag k="name" v="Phường Sửa"/></relation>
 <relation id="300" version="2" timestamp="2025-03-01T00:00:00Z">
  <member type="way" ref="10" role="outer"/><tag k="boundary" v="historic"/><tag k="admin_level" v="8"/>
  <tag k="name" v="Phường Sửa"/></relation>
 <relation id="200" version="1" timestamp="2025-09-01T00:00:00Z">
  <member type="way" ref="10" role="outer"/><tag k="boundary" v="administrative"/><tag k="admin_level" v="6"/>
  <tag k="name" v="Phường Mới"/></relation>
</osm>
"""


class HistoryReaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "tiny.osh"
        self.path.write_text(OSH, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_relations_cur_and_old_views(self):
        cur, prov, old, stats = B.read_relations(self.path, {"Phường Mới"}, set(), ("Phường ",))
        self.assertEqual(set(cur), {200})
        self.assertEqual(prov, {})
        self.assertEqual(set(old), {100, 300})  # 100 deleted afterwards, but alive at the cutoff
        self.assertEqual(stats["relation_versions"], 5)
        # 300 was re-tagged historic before the cutoff: kept by the generous rule, absent from the strict one
        self.assertEqual(stats["old_strict_ids"], [100])

    def test_ways_have_both_views(self):
        views = B.read_ways(self.path, [10])
        self.assertEqual(views[10].old.tolist(), [1, 2])
        self.assertEqual(views[10].cur.tolist(), [1, 3])

    def test_nodes_cutoff_and_deleted(self):
        nodes = B.read_nodes(self.path, [1, 2, 3])
        self.assertEqual(nodes.point(1, "old"), (105.0, 20.0))
        self.assertEqual(nodes.point(1, "cur"), (105.5, 20.5))
        self.assertEqual(nodes.point(2, "old"), (105.1, 20.0))
        self.assertIsNone(nodes.point(2, "cur"))  # deleted in the last version
        self.assertIsNone(nodes.point(3, "old"))  # created after the cutoff

    def test_element_point_reasons(self):
        ways = B.read_ways(self.path, [10])
        nodes = B.read_nodes(self.path, [1, 2, 3])
        lon, lat, why = B.element_point("way:10", ways, nodes, "old")
        self.assertEqual(why, "")
        self.assertAlmostEqual(lon, 105.05)
        self.assertEqual(B.element_point("way:10", ways, nodes, "cur")[2], "")  # node 3 exists in the last version
        self.assertEqual(B.element_point("node:3", ways, nodes, "old")[2], "NODE_NO_LOCATION_AT_CUTOFF")
        self.assertEqual(B.element_point("way:99", ways, nodes, "old")[2], "WAY_ABSENT_AT_CUTOFF")


if __name__ == "__main__":
    unittest.main()
