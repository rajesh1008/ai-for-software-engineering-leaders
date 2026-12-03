import unittest
from dataclasses import replace
from calibrated_deferral_lab import Trial, select, evaluate, fixture, metrics, demo

class TestDeferral(unittest.TestCase):
    def setUp(self):
        self.rows = fixture('cal')
        self.groups = ('routine', 'consequential')
        self.policy = select(self.rows, 'A', (.6,.9), self.groups)
    def test_choice(self): self.assertEqual(self.policy['threshold'], .9)
    def test_b_defers(self): self.assertIsNone(demo()['B_calibration']['threshold'])
    def test_a_audit(self): self.assertTrue(demo()['A_audit']['audit_pass'])
    def test_shift(self): self.assertFalse(demo()['A_shifted_audit']['audit_pass'])
    def test_coverage(self): self.assertEqual(demo()['A_audit']['groups']['routine']['coverage'], .75)
    def test_count(self): self.assertEqual(demo()['A_audit']['groups']['consequential']['errors_or_unknown'],6)
    def test_multiplicity(self): self.assertEqual(self.policy['alpha_per_test'], .0125)
    def test_no_retained(self): self.assertIsNone(metrics(self.rows,1,.05)['hoeffding_upper'])
    def test_unknown_conservative(self): self.assertEqual(metrics([Trial('x','A','routine',.9,None)],.9,.05)['errors_or_unknown'],1)
    def test_gate(self): self.assertEqual(metrics([Trial('x','A','routine',1,True,False)],.9,.05)['retained'],0)
    def test_duplicate(self):
        with self.assertRaises(ValueError): select(self.rows+[self.rows[0]],'A',(.9,),self.groups)
    def test_config(self):
        with self.assertRaises(ValueError): evaluate(self.policy,fixture('test','B'))
    def test_leakage(self):
        with self.assertRaises(ValueError): evaluate(self.policy,self.rows)
    def test_missing_group(self): self.assertIsNone(select(self.rows[:400],'A',(.9,),self.groups)['threshold'])
    def test_missing_audit_group(self): self.assertFalse(evaluate(self.policy,fixture('test')[:400])['audit_pass'])
    def test_grid(self):
        with self.assertRaises(ValueError): select(self.rows,'A',(.9,.9),self.groups)
    def test_unknown_group(self):
        with self.assertRaises(ValueError): evaluate(self.policy,[replace(fixture('test')[0],group='other')])
    def test_nan(self):
        with self.assertRaises(ValueError): select([replace(self.rows[0],score=float('nan'))],'A',(.9,),self.groups)
    def test_bad_budget(self):
        with self.assertRaises(ValueError): select(self.rows,'A',(.9,),self.groups,budget=0)
    def test_all_defer(self): self.assertIsNone(demo()['B_audit']['risk'])
