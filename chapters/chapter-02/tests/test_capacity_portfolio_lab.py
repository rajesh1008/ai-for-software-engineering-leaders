import unittest
from dataclasses import replace
from capacity_portfolio_lab import Option, optimise, fixture, demo
class PortfolioTests(unittest.TestCase):
    def test_baseline(self): self.assertEqual(optimise(fixture(),90,26,8)['selected'],['control','customer-feature','debt-repair'])
    def test_review_expansion(self): self.assertEqual(optimise(fixture(),90,32,8)['selected'],['agent-pilot','control','debt-repair','test-foundation'])
    def test_required(self): self.assertIn('control',optimise(fixture(),90,26,8)['selected'])
    def test_exclusion(self): self.assertNotIn('unsafe-autonomy',optimise(fixture(),90,40,8)['selected'])
    def test_dependency(self): self.assertIn('test-foundation',optimise(fixture(),90,40,8)['selected'])
    def test_infeasible(self): self.assertIsNone(optimise(fixture(),9,40,8))
    def test_cash(self): self.assertEqual(optimise(fixture(),90,40,1)['selected'],['control'])
    def test_empty(self): self.assertEqual(optimise([],0,0,0)['value'],0)
    def test_negative_value(self): self.assertEqual(optimise([Option('a',0,0,0,-1)],0,0,0)['selected'],[])
    def test_unknown(self):
        with self.assertRaises(ValueError): optimise([Option('a',1,1,1,1,('b',))],3,3,3)
    def test_cycle(self):
        with self.assertRaises(ValueError): optimise([Option('a',1,1,1,1,('b',)),Option('b',1,1,1,1,('a',))],3,3,3)
    def test_duplicate(self):
        with self.assertRaises(ValueError): optimise([fixture()[0]]*2,3,3,3)
    def test_negative_capacity(self):
        with self.assertRaises(ValueError): optimise(fixture(),-1,3,3)
    def test_float(self):
        with self.assertRaises(ValueError): Option('a',1.5,1,1,1)
    def test_ineligible_required(self): self.assertIsNone(optimise([replace(fixture()[0],eligible=False)],10,4,1))
    def test_order(self): self.assertEqual(optimise(fixture(),90,32,8),optimise(reversed(fixture()),90,32,8))
    def test_monotonic(self): self.assertEqual(sorted(x['value'] for x in demo().values()),[x['value'] for x in demo().values()])
    def test_tie(self): self.assertEqual(optimise([Option('a',1,1,2,1),Option('b',1,1,1,1)],1,1,2)['selected'],['b'])
    def test_valuation_reversal(self):
        options=[replace(o,value=21) if o.key=="agent-pilot" else o for o in fixture()]
        self.assertEqual(optimise(options,90,32,8)["value"],35)
        self.assertIn("customer-feature",optimise(options,90,32,8)["selected"])
