import unittest

from shapely.geometry import box, Polygon
from src.evaluation.s5_crosswalk import area_fraction, clip_flags, clip_geometry, match_record, match_unique, remainder, valid_projected
from src.evaluation.s5_resolution_layer import development_summary


class CrosswalkPrimitivesTests(unittest.TestCase):
    def test_projection_repair_does_not_modify_valid_geometry(self):
        valid = box(0, 0, 1, 1)
        self.assertIs(valid_projected(valid), valid)
        invalid = Polygon([(0, 0), (1, 1), (1, 0), (0, 1), (0, 0)])
        self.assertFalse(invalid.is_valid)
        self.assertTrue(valid_projected(invalid).is_valid)
        self.assertFalse(invalid.is_valid)

    def test_clip_and_layer_thresholds(self):
        self.assertEqual(clip_flags(.99, 'GADM_EXACT_NAME'), (False, False))
        self.assertEqual(clip_flags(.5, 'X6_CANON_SAME_DISTRICT'), (True, False))
        self.assertEqual(clip_flags(.49, 'X6_TYPEFREE'), (True, True))
        self.assertEqual(clip_flags(.49, 'X6_MERGE:resolution'), (True, False))

    def test_clip_union_and_fraction(self):
        old = box(0, 0, 10, 10)
        result = clip_geometry(old, [box(0, 0, 3, 10), box(7, 0, 11, 10)])
        self.assertAlmostEqual(area_fraction(result, old), .6)

    def test_remainder_threshold(self):
        new = box(0, 0, 10, 10)
        self.assertIsNone(remainder(new, [box(0, 0, 9.6, 10)]))
        self.assertAlmostEqual(area_fraction(remainder(new, [box(0, 0, 9.5, 10)]), new), .05)

    def test_unique_matching_and_ambiguity(self):
        rows = [{'code': '01', 'name': ('p', 'a')}, {'code': '02', 'name': ('p', 'b')},
                {'code': '03', 'name': ('p', 'b')}]
        codes, names = match_unique(rows, lambda r: r['code'], lambda r: r['name'])
        self.assertEqual(match_record('01', ('p', 'b'), codes, names)[0], 'CODE')
        self.assertEqual(match_record('99', ('p', 'a'), codes, names)[0], 'NAME')
        self.assertEqual(match_record('99', ('p', 'b'), codes, names)[0], 'AMBIGUOUS_NAME')
        self.assertEqual(match_record('99', ('q', 'a'), codes, names)[0], 'NOT_FOUND')

    def test_b1_scoring_new_single_changed_set_and_error_repair(self):
        def answer(single=None, keys=()):
            return dict(answered=single is not None, key=single, set_keys=list(keys), set_size=len(keys))
        a, b, c = ['p', 'd', 'a'], ['p', 'd', 'b'], ['p', 'd', 'c']
        rows = [
            dict(cluster='1', gold=a, v6=answer(keys=[a, b]), v7=answer(single=a)),
            dict(cluster='2', gold=a, v6=answer(keys=[b, c]), v7=answer(keys=[a, c])),
            dict(cluster='3', gold=a, v6=answer(single=b), v7=answer(single=a)),
            dict(cluster='4', gold=a, v6=answer(), v7=answer(single=b)),
        ]
        result = development_summary(rows, with_ci=False)
        self.assertEqual((result['new_single'], result['new_correct']), (2, 1))
        self.assertEqual((result['new_sets'], result['new_set_hits']), (1, 1))
        self.assertEqual((result['gained_info'], result['lost_info']), (1, 0))
        self.assertEqual((result['introduced_errors'], result['repaired_errors']), (0, 1))
        self.assertEqual(result['conclusion'], 'NEGATIVE')

    def test_b1_empty_denominators_do_not_pass(self):
        result = development_summary([], with_ci=False)
        self.assertFalse(result['criteria']['C1'])
        self.assertFalse(result['criteria']['C2'])


if __name__ == '__main__':
    unittest.main()
