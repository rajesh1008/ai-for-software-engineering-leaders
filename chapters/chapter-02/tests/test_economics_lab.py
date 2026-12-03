import unittest
from dataclasses import replace
from fractions import Fraction as F
from economics_lab import Entry, evaluate, fixture

class EconomicsTests(unittest.TestCase):
    def setUp(self):
        self.e=Entry('a',('work1',),'cash','Q1','USD',(F(100),F(100)),'isolated')
    def test_fixture(self):
        r=fixture();self.assertEqual(r['cash_net_identified_bounds'],['-50','-50']);self.assertEqual(r['isolated_gross_bounds']['capacity'],['200','500']);self.assertIsNone(r['blended_net'])
    def test_overlap(self):
        with self.assertRaises(ValueError):evaluate([self.e,replace(self.e,key='b',category='capacity')],[])
    def test_duplicate_identity(self):
        with self.assertRaises(ValueError):evaluate([self.e,replace(self.e,resources=('work2',))],[])
    def test_duplicate_cost(self):
        with self.assertRaises(ValueError):evaluate([], [('c',1,'Q1','USD'),('c',1,'Q1','USD')])
    def test_wrong_period(self):
        with self.assertRaises(ValueError):evaluate([replace(self.e,period='Q2')],[])
    def test_wrong_currency(self):
        with self.assertRaises(ValueError):evaluate([self.e],[('c',1,'Q1','GBP')])
    def test_negative_benefit(self):
        with self.assertRaises(ValueError):evaluate([replace(self.e,bounds=(F(-1),F(1)))],[])
    def test_unknown_is_not_zero(self):
        r=evaluate([replace(self.e,bounds=None)],[]);self.assertEqual(r['unknown_benefit_ids'],['a']);self.assertTrue(r['cash_net_is_partial'])
    def test_scenario_not_identified(self):
        r=evaluate([replace(self.e,attribution='scenario')],[]);self.assertEqual(r['scenario_only_ids'],['a']);self.assertEqual(r['isolated_gross_bounds']['cash'],['0','0'])
    def test_break_even(self):
        r=evaluate([self.e],[('c',100,'Q1','USD')]);self.assertEqual(r['cash_net_identified_bounds'],['0','0']);self.assertFalse(r['cash_net_is_partial'])
