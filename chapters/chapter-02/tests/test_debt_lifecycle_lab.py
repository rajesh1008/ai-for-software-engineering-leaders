import unittest
from decimal import Decimal as D
from debt_lifecycle_lab import Change, Design, compare, fixture
class DebtLifecycleTest(unittest.TestCase):
    def setUp(self): self.a,self.b=fixture()
    def test_zero_discount(self):
        x=compare(self.a,self.b,discount=D(0)); self.assertEqual(x['rapid_minus_sustainable'],'2400.00'); self.assertEqual(x['first_rapid_more_expensive_month'],4)
    def test_component_touches(self): self.assertEqual(compare(self.a,self.b)['component_touches'],[18,6])
    def test_discount(self): self.assertEqual(compare(self.a,self.b)['first_rapid_more_expensive_month'],4)
    def test_cash_only(self):
        x=compare(self.a,self.b,rate=D(0)); self.assertEqual(x['rapid_minus_sustainable'],'0.00'); self.assertIsNone(x['first_rapid_more_expensive_month'])
    def test_equal(self): self.assertEqual(compare(self.a,self.a)['rapid_minus_sustainable'],'0.00')
    def test_scope(self):
        with self.assertRaises(ValueError): compare(self.a,Design(0,0,()))
    def test_horizon(self):
        with self.assertRaises(ValueError): compare(self.a,self.b,horizon=5)
    def test_duplicate_request(self):
        with self.assertRaises(ValueError): Design(0,0,(self.a.changes[0],)*2)
    def test_duplicate_components(self):
        with self.assertRaises(ValueError): Change('x',1,('a','a'),1,1)
    def test_negative_hours(self):
        with self.assertRaises(ValueError): Change('x',1,('a',),-1,1)
    def test_negative_rate(self):
        with self.assertRaises(ValueError): compare(self.a,self.b,rate=D(-1))
    def test_nonfinite(self):
        with self.assertRaises(ValueError): compare(self.a,self.b,discount=D('NaN'))
    def test_mismatched_timing(self):
        altered=Design(64,200,(Change('R1',2,('rules',),4,2,20),)+self.b.changes[1:])
        with self.assertRaises(ValueError): compare(self.a,altered)
    def test_initial_difference(self): self.assertEqual(compare(self.a,self.b)['rapid_pv'][0],'4200.00')
    def test_review_cost(self):
        x=compare(Design(0,0,(Change('r',1,('a',),0,2),)),Design(0,0,(Change('r',1,('a',),0,0),)),discount=D(0)); self.assertEqual(x['rapid_minus_sustainable'],'200.00')
