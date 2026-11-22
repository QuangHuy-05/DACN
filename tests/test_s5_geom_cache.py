import unittest

from shapely.geometry import LineString, box

from src.evaluation.s5_geom_cache import GeometryCache
from src.evaluation.t2_geo_reverse import street_lengths


class GeometryCacheTests(unittest.TestCase):
    def test_buffer_key_includes_geometry_radius_and_frame(self):
        cache = GeometryCache()
        polygon = box(0, 0, 1, 1)
        first = cache.buffer(polygon, 0.1)
        self.assertIs(first, cache.buffer(box(0, 0, 1, 1), 0.1))
        self.assertEqual(first.wkb, polygon.buffer(0.1).wkb)
        self.assertNotEqual(first.wkb, cache.buffer(polygon, 0.2).wkb)
        self.assertNotEqual(first.wkb, cache.buffer(box(0, 0, 2, 1), 0.1).wkb)
        self.assertIsNot(cache.buffer(polygon, 2, (0, 0)), cache.buffer(polygon, 2, (1, 0)))
        self.assertEqual(cache.hits, 1)

    def test_street_lengths_exact(self):
        cache = GeometryCache()
        new = box(106, 10, 106.01, 10.01)
        candidates = {('a',): box(106, 10, 106.005, 10.01), ('b',): box(106.005, 10, 106.01, 10.01), ('missing',): None}
        lines = [LineString([(105.999, 10.005), (106.011, 10.005)])]
        for line_set in (lines, [], [LineString([(100, 0), (101, 0)])]):
            self.assertEqual(street_lengths(line_set, new, candidates, [0, 20, 50]),
                             cache.street_lengths(line_set, new, candidates, [0, 20, 50]))
        self.assertEqual(street_lengths(lines, new, candidates, [0, 20]),
                         cache.street_lengths(lines, new, candidates, [0, 20]))
        self.assertGreater(cache.hits, 0)


if __name__ == '__main__':
    unittest.main()
