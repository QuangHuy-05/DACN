import unittest

import numpy as np
from shapely.geometry import LineString, MultiLineString, Point

from src.evaluation.s5_o1_gates import (
    assign_buildings, building_mask, cell_ids, cells_along, line_parts, local_xy,
    overture_street_keys, share_distribution, top_share,
)


class O1HelpersTest(unittest.TestCase):
    def test_street_keys(self):
        self.assertEqual(overture_street_keys("Đường Nguyễn Huệ", None), {"nguyễn huệ"})
        self.assertEqual(overture_street_keys("Phố Lê Lợi", "Đường Lê Lợi"), {"lê lợi"})
        self.assertEqual(overture_street_keys("", float("nan")), set())
        self.assertNotEqual(overture_street_keys("Đường 1", None), overture_street_keys("Đường 10", None))

    def test_building_mask(self):
        mask = building_mask([0.69, 0.7, 0.9, 0.9, 0.9], [100, 100, 14.9, 15, 1000.1])
        self.assertEqual(mask.tolist(), [False, True, False, True, False])

    def test_cells_cover_neighbours(self):
        line = LineString([(105.001, 20.001), (105.004, 20.001)])
        cells = cells_along(line)
        base = int(cell_ids([105.001], [20.001])[0])
        self.assertIn(base, cells)
        self.assertIn(base + 100000 + 1, cells)

    def test_line_parts(self):
        self.assertEqual(len(line_parts(MultiLineString([[(0, 0), (1, 0)], [(2, 0), (3, 0)]]))), 2)
        self.assertEqual(line_parts(Point(0, 0)), [])
        self.assertEqual(line_parts(None), [])

    def test_assign_and_share(self):
        pieces = {"a": LineString([(0, 0), (100, 0)]), "b": LineString([(0, 100), (100, 100)])}
        pts = np.array([[10, 5], [20, -10], [30, 95], [50, 300], [60, 50]])
        counts = assign_buildings(pieces, pts)
        self.assertEqual(counts, {"a": 2, "b": 1})
        total, share = top_share(counts)
        self.assertEqual(total, 3)
        self.assertAlmostEqual(share, 2 / 3)
        self.assertEqual(top_share({"a": 0}), (0, None))
        self.assertEqual(share_distribution([0.5, 0.65, 0.85, 0.95]),
                         {">=0.6": 3, ">=0.7": 2, ">=0.8": 2, ">=0.9": 1})

    def test_local_xy_scale(self):
        x, y = local_xy([105.0, 105.001], [20.0, 20.0], 20.0)
        self.assertAlmostEqual(float(x[1] - x[0]), 111320.0 * np.cos(np.radians(20.0)) * 0.001, places=3)


if __name__ == "__main__":
    unittest.main()
