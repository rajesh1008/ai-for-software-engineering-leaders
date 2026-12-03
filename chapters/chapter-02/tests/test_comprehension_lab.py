import unittest
from fractions import Fraction as F
from comprehension_lab import Cohort, contrast_bounds, fixture

class ComprehensionTests(unittest.TestCase):
    def test_observed(self):
        self.assertEqual(Cohort(20,12,4,4).observed(), F(3,4))
    def test_comparison(self):
        self.assertEqual(Cohort(20,15,3,2).observed(), F(5,6))
    def test_bounds(self):
        self.assertEqual(contrast_bounds(Cohort(20,12,4,4), Cohort(20,15,3,2)), (F(-1,4), F(1,20)))
    def test_all_unknown(self):
        c = Cohort(3,0,0,3)
        self.assertIsNone(c.observed())
        self.assertEqual(c.bounds(), (F(0), F(1)))
    def test_complete(self):
        self.assertEqual(Cohort(4,3,1,0).bounds(), (F(3,4), F(3,4)))
    def test_mismatch(self):
        with self.assertRaises(ValueError): Cohort(4,3,1,1)
    def test_invalid(self):
        for counts in [(0,0,0,0),(4,-1,2,3),(4,True,2,1),(4,1.0,2,1)]:
            with self.subTest(counts=counts), self.assertRaises(ValueError): Cohort(*counts)
    def test_fixture(self):
        self.assertEqual(fixture()['contrast_bounds'], ['-1/4','1/20'])
