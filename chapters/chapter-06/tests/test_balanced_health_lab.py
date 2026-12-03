import unittest
from dataclasses import replace
from fractions import Fraction as F
from balanced_health_lab import *

class HealthTests(unittest.TestCase):
    def setUp(self): self.a,self.b=fixture()
    def test_delivery(self): self.assertEqual(health(self.b)['delivery'],F(4,5))
    def test_customer(self): self.assertEqual(health(self.b)['customer'],(F(51,100),F(91,100)))
    def test_failure(self): self.assertEqual(health(self.b)['failure'],F(1,10))
    def test_flow(self): self.assertEqual(health(self.b)['flow'],F(2,5))
    def test_review(self): self.assertEqual(health(self.b)['review_share'],F(5,14))
    def test_experience(self): self.assertEqual(health(self.b)['experience'],(F(2,5),F(4,5)))
    def test_suppression(self): self.assertIsNone(health(replace(self.b,responded=7,favourable=5))['experience'])
    def test_cost(self): self.assertEqual(health(self.b)['cost_per_verified_customer_success'],F(14000,51))
    def test_no_composite(self): self.assertNotIn('score',health(self.b))
    def test_investigate(self): self.assertEqual(compare(self.a,self.b)['review_status'],'INVESTIGATE')
    def test_reasons(self): self.assertEqual(len(compare(self.a,self.b)['reasons']),3)
    def test_revision(self):
        with self.assertRaises(ValueError): compare(self.a,replace(self.b,revision='v2'))
    def test_team(self):
        with self.assertRaises(ValueError): compare(self.a,replace(self.b,team='another'))
    def test_period(self):
        with self.assertRaises(ValueError): compare(self.a,self.a)
    def test_negative(self):
        with self.assertRaises(ValueError): health(replace(self.a,cost=-1))
    def test_invalid_denominator(self):
        with self.assertRaises(ValueError): health(replace(self.a,customer_observed=61))
    def test_invalid_bool(self):
        with self.assertRaises(ValueError): health(replace(self.a,failed=True))
    def test_empty(self): self.assertIsNone(bounds(0,0,0))
    def test_monotonic_bounds(self):
        for n in range(1,20):
            for k in range(n):
                lo,hi=bounds(k,k,n); a,b=bounds(k,k+1,n)
                self.assertEqual(lo,a);self.assertLess(b,hi)
    def test_pass_review(self):
        a=replace(self.a,customer_observed=60,customer_success=10,responded=20,favourable=10,failed=4)
        b=replace(self.b,customer_observed=80,customer_success=75,responded=20,favourable=15,failed=0)
        # a upper is .5, b lower .75; experience .75 >= .5.
        self.assertEqual(compare(a,b)['review_status'],'ELIGIBLE_FOR_REVIEW')
