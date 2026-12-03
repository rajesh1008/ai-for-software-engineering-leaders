import unittest
from fractions import Fraction as F
from itertools import product
from longitudinal_inference_lab import *

class LongitudinalInferenceTests(unittest.TestCase):
    def setUp(self):
        self.u=[Unit('a',1,(20,25,30,35)),Unit('b',2,(30,33,38,41)),Unit('c',None,(40,43,46,49))]
    def test_cells(self): self.assertEqual([c['contrast'] for c in fixture()['cells']],[2,4,6,2,2])
    def test_aggregate(self): self.assertEqual(fixture()['treated_cell_weighted_contrast'],F(16,5))
    def test_control_support(self): self.assertEqual(group_time(self.u,1,2)['controls'],1)
    def test_never_only(self): self.assertEqual(group_time(self.u,1,1,never_only=True)['controls'],1)
    def test_anticipation(self): self.assertEqual(group_time(self.u,2,2,anticipation=1)['base'],0)
    def test_no_controls(self):
        with self.assertRaises(ValueError): group_time(self.u[:2],1,2)
    def test_duplicate(self):
        with self.assertRaises(ValueError): group_time(self.u+[self.u[0]],1,1)
    def test_missing(self):
        with self.assertRaises(ValueError): group_time(self.u+[Unit('d',None,(1,2))],1,1)
    def test_outcome_none(self):
        with self.assertRaises(ValueError): group_time([Unit('a',1,(0,None)),Unit('c',None,(0,0))],1,1)
    def test_pre_period(self):
        with self.assertRaises(ValueError): group_time(self.u,1,0)
    def test_duplicate_cell(self):
        c=group_time(self.u,1,1)
        with self.assertRaises(ValueError): aggregate([c,c])
    def test_drift(self): self.assertEqual(drift_bounds(6,3,F(1,2)),(F(9,2),F(15,2)))
    def test_drift_invalid(self):
        with self.assertRaises(ValueError): drift_bounds(6,3,-1)
    def test_uniform_prior(self): self.assertEqual(beta_tail(0,0,1,1,F(1,4)),F(3,4))
    def test_posterior(self): self.assertEqual(beta_tail(1,0,1,1,F(1,2)),F(3,4))
    def test_beta_edges(self): self.assertEqual((beta_tail(3,2,1,1,0),beta_tail(3,2,1,1,1)),(1,0))
    def test_bad_prior(self):
        with self.assertRaises(ValueError): beta_tail(2,3,0,1,F(1,2))
    def test_e_expected_null(self):
        self.assertEqual(sum(e_path(x,F(1,2),F(4,5))[-1] for x in product((0,1),repeat=5))/32,1)
    def test_e_expected_subnull(self):
        p=F(1,4); e=sum(e_path(x,F(1,2),F(4,5))[-1]*p**sum(x)*(1-p)**(4-sum(x)) for x in product((0,1),repeat=4))
        self.assertLess(e,1)
    def test_crossing(self): self.assertEqual(fixture()['first_crossing_alpha_05'],7)
    def test_no_crossing(self): self.assertIsNone(crossing(e_path([0]*8,F(1,2),F(4,5)),F(1,20)))
    def test_bad_e(self):
        with self.assertRaises(ValueError): e_path([1,None],F(1,2),F(4,5))
    def test_bad_alpha(self):
        with self.assertRaises(ValueError): crossing([],0)

if __name__=='__main__': unittest.main()
