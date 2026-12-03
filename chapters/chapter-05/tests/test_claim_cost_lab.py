import unittest
from dataclasses import replace
from decimal import Decimal as D
from claim_cost_lab import Allocation,FIXTURE,worksheet
class TestCost(unittest.TestCase):
    def test_gross(self): self.assertEqual(worksheet(1000,820,FIXTURE)['gross_hours'],180)
    def test_upper(self): self.assertEqual(worksheet(1000,820,FIXTURE)['net_hours_upper'],60)
    def test_lower(self): self.assertEqual(worksheet(1000,820,FIXTURE)['net_hours_lower'],20)
    def test_value_upper(self): self.assertEqual(worksheet(1000,820,FIXTURE)['opportunity_gbp_upper'],'500.00')
    def test_value_lower(self): self.assertEqual(worksheet(1000,820,FIXTURE)['opportunity_gbp_lower'],'-1500.00')
    def test_resolve(self):
        r=worksheet(1000,820,[*FIXTURE[:3],replace(FIXTURE[3],status='confirmed')]); self.assertEqual(r['net_hours_lower'],r['net_hours_upper'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): worksheet(1000,820,[*FIXTURE,FIXTURE[0]])
    def test_category(self):
        with self.assertRaises(ValueError): worksheet(1000,820,[replace(FIXTURE[0],category='other')])
    def test_negative(self):
        with self.assertRaises(ValueError): worksheet(1000,820,[replace(FIXTURE[0],hours=-1)])
    def test_bad_status(self):
        with self.assertRaises(ValueError): worksheet(1000,820,[replace(FIXTURE[0],status='probably')])
    def test_invalid_realisation(self):
        with self.assertRaises(ValueError): worksheet(1000,820,FIXTURE,realisation=D('1.5'))
    def test_negative_net(self): self.assertEqual(worksheet(0,10,[],tooling=D('0'))['opportunity_gbp_upper'],'-1000.00')
    def test_excluded(self): self.assertEqual(worksheet(1000,820,[replace(FIXTURE[0],status='excluded')])['net_hours_upper'],180)
