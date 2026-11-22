import unittest
from src.evaluation.s5_mondrian import cp_lower, stratum, decide, choose_extra


class MondrianTest(unittest.TestCase):
    def test_cp(self):
        self.assertAlmostEqual(cp_lower(10, 10), .05 ** .1, places=12)
        self.assertAlmostEqual(cp_lower(5, 10), .2224411010, places=8)
        self.assertEqual(cp_lower(0, 10), 0)
        self.assertEqual(cp_lower(0, 0), 0)
        with self.assertRaises(ValueError): cp_lower(11, 10)

    def test_strata(self):
        self.assertEqual(stratum(dict(answered=1, key=['a'], set_keys=[], source='STREET')), 'single:STREET')
        self.assertEqual(stratum(dict(answered=0, key=None, set_keys=[['a']], source='x')), 'single:singleton')
        self.assertEqual(stratum(dict(answered=0, key=None, set_keys=[['a'], ['b']], source='x')), 'set:other')
        self.assertIsNone(stratum(dict(answered=0, key=None, set_keys=[], source='x')))

    def test_decisions(self):
        a = dict(answered=1, key=['a'], set_keys=[], source='STREET')
        self.assertEqual(decide(a, .88, ('b',))[1], 'KEEP')
        self.assertEqual(decide(a, .879, ('b',))[0], [('a',), ('b',)])
        self.assertEqual(decide(a, .879, None)[1], 'ABSTAIN')
        a = dict(answered=0, key=None, set_keys=[['a'], ['b'], ['c']], source='x')
        self.assertEqual(decide(a, .92, ('d',))[1], 'ABSTAIN')
        self.assertIsNone(choose_extra([('a',)], [('a',), ('b',), ('c',)], [1, .5, .5]))
        self.assertEqual(choose_extra([('a',)], [('a',), ('b',), ('c',)], [1, .6, .5]), ('b',))


if __name__ == '__main__': unittest.main()
