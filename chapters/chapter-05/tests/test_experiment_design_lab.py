import unittest
from dataclasses import replace
from fractions import Fraction as F
from experiment_design_lab import *

class DesignTests(unittest.TestCase):
    def test_independent(self): self.assertEqual(planning(1,4)['n_per_arm'],252)
    def test_power(self): self.assertGreaterEqual(planning(1,4)['normal_power'],.8)
    def test_cluster(self): self.assertEqual(planning(1,4,m=20,rho=.1)['n_per_arm'],740)
    def test_de(self): self.assertAlmostEqual(design_effect(20,.1),2.9)
    def test_mde(self): self.assertAlmostEqual(mde(4,100,m=20,rho=.1)/mde(4,100),sqrt(2.9))
    def test_quadruple(self): self.assertAlmostEqual(mde(4,100)/mde(4,400),2)
    def test_small_effect(self): self.assertGreater(planning(.5,4)['n_per_arm'],planning(1,4)['n_per_arm'])
    def test_icc(self):
        with self.assertRaises(ValueError): design_effect(20,-.1)
    def test_whole_clusters(self):
        with self.assertRaises(ValueError): mde(4,99,m=20,rho=.1)
    def test_invalid_alpha(self):
        with self.assertRaises(ValueError): planning(1,4,alpha=0)
    def test_invalid_power(self):
        with self.assertRaises(ValueError): planning(1,4,target=.01)
    def test_nan(self):
        with self.assertRaises(ValueError): planning(float('nan'),4)
    def test_bounds(self): self.assertEqual(itt(fixture())['difference_bounds'],(F(1,6),F(1,2)))
    def test_usage_invariance(self): self.assertEqual(itt([replace(r,used=not r.used) for r in fixture()])['difference_bounds'],itt(fixture())['difference_bounds'])
    def test_duplicates(self):
        with self.assertRaises(ValueError): itt(fixture()+fixture()[:1])
    def test_missing_arm(self):
        with self.assertRaises(ValueError): itt(fixture()[:6])
    def test_unresolved_test(self):
        with self.assertRaises(ValueError): randomisation_p(fixture())
    def test_exact(self): self.assertEqual(randomisation_p([Unit(str(i),'offer' if i<2 else 'control',False,i<2) for i in range(4)]),F(1,3))
    def test_ties(self): self.assertEqual(randomisation_p([replace(r,accepted=True) for r in fixture()]),1)
    def test_enum_limit(self):
        with self.assertRaises(ValueError): randomisation_p([Unit(str(i),'offer' if i<15 else 'control',False,True) for i in range(30)])
