import unittest
from sensitivity_remediation_lab import *
class TestSensitivity(unittest.TestCase):
    def test_heterogeneous(self):
        p=sensitivity(fixture()); self.assertEqual(p['teams'],14); self.assertLess(*p['percentile_range']); self.assertFalse(p['causal'])
    def test_reproducible(self): self.assertEqual(sensitivity(fixture()),sensitivity(fixture()))
    def test_distinct_estimands(self):
        p=sensitivity(fixture()); self.assertNotEqual(p['weighted_delta'],p['equal_team_delta'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): sensitivity([fixture()[0]]*2)
    def test_count(self):
        with self.assertRaises(ValueError): sensitivity([Team('a',0,1,2),fixture()[0]])
    def test_draws(self):
        with self.assertRaises(ValueError): sensitivity(fixture(),1)
    def test_bounded(self): self.assertEqual(mean_bounds(100,80,4800,240),(F(48),F(96)))
    def test_unbounded(self): self.assertEqual(mean_bounds(100,80,4800),(F(48),None))
    def test_complete(self): self.assertEqual(mean_bounds(10,10,50),(F(5),F(5)))
    def test_impossible_cap(self):
        with self.assertRaises(ValueError): mean_bounds(10,8,90,10)
    def test_wrong_inventory(self):
        with self.assertRaises(ValueError): mean_bounds(10,11,0)
    def test_no_observations(self): self.assertEqual(mean_bounds(10,0,0,10),(F(0),F(10)))
class TestRemediation(unittest.TestCase):
    def setUp(self): self.r=Remediation('field',1,'owner','steward'); self.c=submit(self.r,'owner',1,'digest')
    def test_ready(self): self.assertEqual(approve(self.c,'steward',1,'digest',True).state,'ready')
    def test_owner_not_reviewer(self):
        with self.assertRaises(ValueError): approve(self.c,'owner',1,'digest',True)
    def test_old_generation(self):
        with self.assertRaises(ValueError): approve(self.c,'steward',0,'digest',True)
    def test_changed_evidence(self):
        with self.assertRaises(ValueError): approve(self.c,'steward',1,'other',True)
    def test_failed_checks(self):
        with self.assertRaises(ValueError): approve(self.c,'steward',1,'digest',False)
    def test_invalidated(self): self.assertEqual((invalidate(self.c).generation,invalidate(self.c).state),(2,'red'))
    def test_unauthorised_submitter(self):
        with self.assertRaises(ValueError): submit(self.r,'other',1,'digest')
    def test_self_review_contract(self):
        with self.assertRaises(ValueError): submit(replace(self.r,reviewer='owner'),'owner',1,'digest')
