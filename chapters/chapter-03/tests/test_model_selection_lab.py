from fractions import Fraction as F
import unittest
from model_selection_lab import Trial, fixture, evaluate, instrument, admit_cascade, example

class ModelSelectionTest(unittest.TestCase):
    def setUp(self):
        self.rows,self.tasks=fixture()
        self.w={'routine':F(1,4),'hard':F(3,4)}
    def test_exact(self): self.assertEqual(instrument('record',True,True,0),'exact_lookup')
    def test_missing(self): self.assertEqual(instrument('record',False,True,10),'unresolved')
    def test_calculation(self): self.assertEqual(instrument('calculation',True,True,0),'deterministic')
    def test_hypothesis(self): self.assertEqual(instrument('hypothesis',True,True,1),'candidate_only')
    def test_no_budget(self): self.assertEqual(instrument('hypothesis',True,True,0),'unresolved')
    def test_denied(self): self.assertEqual(instrument('record',True,False,10),'blocked')
    def test_unknown_kind(self): self.assertEqual(instrument('other',True,True,10),'unresolved')
    def test_mix(self):
        r=example();self.assertEqual(r['benchmark']['fast']['lower'],F(3,4));self.assertEqual(r['benchmark']['deep']['lower'],F(3,4))
        self.assertEqual(r['local']['fast']['upper'],F(5,8));self.assertEqual(r['local']['deep']['lower'],F(11,12))
    def test_cost(self): self.assertEqual(example()['local']['fast']['cost_per_verified'],F(8,3))
    def test_invalid_mix(self):
        with self.assertRaises(ValueError): evaluate(self.rows,self.tasks,{'routine':F(1),'hard':F(1)},'fast')
    def test_missing_trial(self):
        with self.assertRaises(ValueError): evaluate(self.rows[1:],self.tasks,self.w,'fast')
    def test_duplicate(self):
        with self.assertRaises(ValueError): evaluate(self.rows+[self.rows[0]],self.tasks,self.w,'fast')
    def test_bad_status(self):
        with self.assertRaises(ValueError): evaluate([Trial('R1','routine','fast','maybe',2)]+self.rows[1:],self.tasks,self.w,'fast')
    def test_scope(self):
        with self.assertRaises(ValueError): evaluate([Trial('R1','hard','fast','accepted',2)]+self.rows[1:],self.tasks,self.w,'fast')
    def test_negative_cost(self):
        with self.assertRaises(ValueError): evaluate([Trial('R1','routine','fast','accepted',-2)]+self.rows[1:],self.tasks,self.w,'fast')
    def test_exact_budget(self): self.assertTrue(admit_cascade(10,2,3,5,True,True))
    def test_reserved_budget(self): self.assertFalse(admit_cascade(10,2,4,5,True,True))
    def test_dirty(self): self.assertFalse(admit_cascade(10,2,3,5,False,True))
    def test_denied_cascade(self): self.assertFalse(admit_cascade(10,2,3,5,True,False))
    def test_invalid_budget(self):
        with self.assertRaises(ValueError): admit_cascade(10,-2,3,5,True,True)
