import math
import unittest

from src.evaluation.s5_meta import random_effects, sample_size, student_quantile, wilson


class MetaTests(unittest.TestCase):
    def test_wilson(self):
        low, high = wilson(50, 100)
        self.assertAlmostEqual(low, 0.4038315, places=6)
        self.assertAlmostEqual(high, 0.5961685, places=6)
        self.assertAlmostEqual(wilson(0, 10)[1], 0.2775328, places=6)

    def test_student(self):
        self.assertAlmostEqual(student_quantile(.975, 1), 12.7062047, places=5)
        self.assertAlmostEqual(student_quantile(.975, 4), 2.7764451, places=5)

    def test_dl_hk_equal_weights(self):
        result = random_effects([(9, 10), (9, 10), (9, 10)])
        self.assertAlmostEqual(result['estimate'], .9)
        self.assertEqual(result['tau2'], 0)
        self.assertAlmostEqual(result['hk_scale'], 0)
        self.assertAlmostEqual(result['hk_ci'][0], .9)

    def test_dl_nonzero(self):
        result = random_effects([(5, 10), (9, 10), (5, 10)])
        y = math.log(9); weights = [2.5, .9, 2.5]
        mean = weights[1]*y/sum(weights)
        q = weights[0]*mean**2 + weights[1]*(y-mean)**2 + weights[2]*mean**2
        c = sum(weights)-sum(x*x for x in weights)/sum(weights)
        self.assertAlmostEqual(result['tau2'], max(0,(q-2)/c))
        self.assertGreater(result['hk_ci'][1], result['hk_ci'][0])

    def test_power(self):
        self.assertEqual(sample_size(.9, .87), 670)
        self.assertEqual(sample_size(.85, .9), 283)


if __name__ == '__main__': unittest.main()
