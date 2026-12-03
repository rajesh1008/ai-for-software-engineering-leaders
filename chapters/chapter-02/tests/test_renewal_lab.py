import unittest
from renewal_lab import threshold, fixture

class RenewalTests(unittest.TestCase):
    def test_boundary(self):
        x=fixture()['ordinary']; self.assertEqual(x['break_even_realisation'],'3/5'); self.assertTrue(x['feasible_from_capacity_alone'])
    def test_range(self):
        self.assertEqual(fixture()['ordinary']['net_positive_capacity_opportunity_less_outlay'],['-1000','1000'])
    def test_constraint(self):
        x=fixture()['review_constrained']; self.assertEqual(x['break_even_realisation'],'3/2'); self.assertFalse(x['feasible_from_capacity_alone'])
    def test_no_capacity(self):
        self.assertIsNone(threshold(2,1,1,100,30,(0,1))['break_even_realisation'])
    def test_deficit(self):
        x=threshold(2,3,1,100,0,(0,1)); self.assertEqual(x['capacity_deficit_hours_excluded_from_valuation'],'2'); self.assertFalse(x['feasible_from_capacity_alone'])
    def test_negative(self):
        with self.assertRaises(ValueError): threshold(2,-1,0,100,20,(0,1))
    def test_bad_range(self):
        for bounds in [(1,0),(0,2),(-1,1)]:
            with self.assertRaises(ValueError): threshold(2,0,0,100,20,bounds)
    def test_zero_rate(self):
        self.assertIsNone(threshold(2,0,0,0,10,(0,1))['break_even_realisation'])
    def test_no_cash_roi(self):
        self.assertIsNone(fixture()['ordinary']['cash_roi'])
    def test_exact_break_even(self):
        self.assertTrue(threshold(3,0,0,10,30,(1,1))['feasible_from_capacity_alone'])
