import unittest
from dataclasses import replace
from fractions import Fraction as F
from portfolio_lab import Cell, FIXTURE, evaluate

class PortfolioTests(unittest.TestCase):
    def setUp(self): self.w={'routine':F(1,2),'complex':F(1,2)}
    def test_reversal(self):
        r=evaluate(FIXTURE,self.w)
        self.assertEqual(r['raw_confirmed_delta'],F(12,100))
        self.assertEqual(r['standard_confirmed_delta'],F(-3,40))
    def test_bounds(self): self.assertEqual(evaluate(FIXTURE,self.w)['standard_delta_bounds'],[F(-1,8),F(0)])
    def test_rates(self): self.assertEqual(evaluate(FIXTURE,self.w)['periods']['after']['good_per_hour'],F(78,185))
    def test_no_missing(self):
        c=[replace(x,bad=x.bad+x.unknown,unknown=0) for x in FIXTURE]
        self.assertEqual(evaluate(c,self.w)['standard_delta_bounds'],[F(-3,40)]*2)
    def test_duplicate(self):
        with self.assertRaises(ValueError): evaluate(FIXTURE+[FIXTURE[0]],self.w)
    def test_missing_cell(self):
        with self.assertRaises(ValueError): evaluate(FIXTURE[:-1],self.w)
    def test_bad_weights(self):
        for w in ({'routine':F(1),'complex':F(1)}, {'routine':F(1),'complex':F(0)}, {'routine':.5,'complex':.5}):
            with self.subTest(w=w), self.assertRaises(ValueError): evaluate(FIXTURE,w)
    def test_reconcile(self):
        with self.assertRaises(ValueError): evaluate([replace(FIXTURE[0],good=17)]+FIXTURE[1:],self.w)
    def test_invalid_hours(self):
        with self.assertRaises(ValueError): evaluate([replace(FIXTURE[0],hours=0)]+FIXTURE[1:],self.w)
    def test_wrong_period(self):
        with self.assertRaises(ValueError): evaluate([replace(FIXTURE[0],period='later')]+FIXTURE[1:],self.w)
    def test_negative(self):
        with self.assertRaises(ValueError): evaluate([replace(FIXTURE[0],bad=-1)]+FIXTURE[1:],self.w)
    def test_input_order(self): self.assertEqual(evaluate(FIXTURE,self.w),evaluate(list(reversed(FIXTURE)),self.w))
