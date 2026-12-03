import unittest
from fractions import Fraction as F
from horizon_lab import present_value, compare, expansion, demo

class HorizonTests(unittest.TestCase):
    def test_zero_rate(self): self.assertEqual(present_value([-100,110],F(0)),10)
    def test_time(self): self.assertEqual(present_value([-100,110],F(1,10)),0)
    def test_unknown(self): self.assertIsNone(present_value([0,None],F(1,10)))
    def test_rate(self):
        for r in (-1,0.1,True):
            with self.assertRaises(ValueError): present_value([1],r)
    def test_invalid_flow(self):
        with self.assertRaises(ValueError): present_value([None,1.1],F(1,10))
    def test_empty(self):
        with self.assertRaises(ValueError): present_value([],0)
    def test_mismatch(self):
        with self.assertRaises(ValueError): compare([0],[0,1],0,gate='passed')
    def test_invalid_gate(self):
        with self.assertRaises(ValueError): compare([0],[1],0,gate='maybe')
    def test_unknown_gate(self): self.assertFalse(compare([0],[1],0,gate='unknown')['eligible_for_owner_decision'])
    def test_passed_gate(self): self.assertTrue(compare([0],[1],0,gate='passed')['eligible_for_owner_decision'])
    def test_loss(self): self.assertEqual(compare([0],[-1],0,gate='passed')['preference'],'retain')
    def test_tie(self): self.assertFalse(compare([0],[0],0,gate='passed')['eligible_for_owner_decision'])
    def test_unknown_exit(self): self.assertEqual(demo()['unknown_exit']['preference'],'unresolved')
    def test_switching(self):
        d=demo()['comparisons']; self.assertGreater(d['0']['delta'],0); self.assertLess(d['1/5']['delta'],0)
    def test_capacity(self): self.assertEqual(demo()['baseline_slots'],demo()['expanded_slots'])
    def test_invalid_slots(self):
        with self.assertRaises(ValueError): expansion(-1,3,4)
