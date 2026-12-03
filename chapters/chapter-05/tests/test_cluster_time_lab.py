import unittest
from fractions import Fraction as F
from cluster_time_lab import *

class ClusterTimeTests(unittest.TestCase):
    def test_paired(self): self.assertEqual(paired_randomisation([(6,8),(5,8),(9,10),(4,8)]),(F(-5,2),F(1,8)))
    def test_ties(self): self.assertEqual(paired_randomisation([(1,1)])[1],1)
    def test_empty(self):
        with self.assertRaises(ValueError): paired_randomisation([])
    def test_swap(self): self.assertEqual(paired_randomisation([(1,2),(3,5)])[1],paired_randomisation([(2,1),(5,3)])[1])
    def test_wedge(self): self.assertEqual(fixture()['wedge_concurrent_average'],2)
    def test_pooled_bias(self): self.assertNotEqual(fixture()['wedge_pooled'],2)
    def test_incomplete(self):
        with self.assertRaises(ValueError): wedge_contrasts([('a',0,0,1),('b',1,1,2)])
    def test_duplicate(self):
        with self.assertRaises(ValueError): wedge_contrasts([('a',0,0,1)]*2)
    def test_reversal(self):
        with self.assertRaises(ValueError): wedge_contrasts([('a',0,0,1),('a',1,1,2),('a',2,0,3)])
    def test_no_overlap(self):
        with self.assertRaises(ValueError): wedge_contrasts([('a',0,0,1),('a',1,1,2)])
    def test_lag(self): self.assertEqual(fixture()['design_expectations'],{0:F(2),1:F(5),2:F(5)})
    def test_counts(self): self.assertEqual(exposure_ht([0,0,1,1],[1,1,1,1],1)[1],[1,1])
    def test_zero_exposure(self): self.assertEqual(exposure_ht([0,1,0,1],[1,1,1,1],1),(0,[0,0]))
    def test_bad_length(self):
        with self.assertRaises(ValueError): exposure_ht([0,1],[1],1)
    def test_bad_assignment(self):
        with self.assertRaises(ValueError): exposure_ht([0,2],[1,1],1)
    def test_bad_lag(self):
        with self.assertRaises(ValueError): exposure_ht([0,1],[1,1],2)
