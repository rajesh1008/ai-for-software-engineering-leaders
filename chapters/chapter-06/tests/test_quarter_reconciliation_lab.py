import unittest
from quarter_reconciliation_lab import *

class QuarterTests(unittest.TestCase):
    def setUp(self): self.rows=fixture()
    def test_dashboard(self):
        d=dashboard(self.rows); self.assertEqual(d[3]['mean_cycle'],100); self.assertEqual(d[4]['mean_cycle'],91)
        self.assertEqual(d[3]['cfr'],.05); self.assertEqual(d[4]['cfr'],.071)
    def test_rework(self): self.assertEqual(dashboard(self.rows)[4]['rework'],.15)
    def test_review(self): self.assertEqual(dashboard(self.rows)[4]['mean_review'],23.99)
    def test_activity(self): self.assertEqual(dashboard(self.rows)[4]['accepted_suggestions'],52500)
    def test_duplicate(self):
        with self.assertRaises(ValueError): dashboard(self.rows+[self.rows[0]])
    def test_missing(self):
        with self.assertRaises(ValueError): dashboard(self.rows[:-1])
    def test_bad_failure(self):
        self.rows[0]['failed']=501
        with self.assertRaises(ValueError): dashboard(self.rows)
    def test_bad_rework(self):
        self.rows[0]['reworked']=101
        with self.assertRaises(ValueError): dashboard(self.rows)
    def test_bad_review(self):
        self.rows[0]['review_hours']=999999
        with self.assertRaises(ValueError): dashboard(self.rows)
    def test_wilson(self):
        lo,hi=wilson(350,7000); self.assertLess(lo,.05); self.assertGreater(hi,.05)
    def test_zero(self):
        with self.assertRaises(ValueError): wilson(0,0)
    def test_bootstrap(self):
        a=paired_bootstrap(self.rows); self.assertAlmostEqual(a['equal_team_delta'],.021); self.assertEqual(a,paired_bootstrap(self.rows))
    def test_horizon_boundary(self): self.assertEqual(rework_state(0,14,[14],False),'reworked')
    def test_immature(self): self.assertEqual(rework_state(0,13,[1],True),'immature')
    def test_late(self): self.assertEqual(rework_state(0,20,[15],True),'not_reworked')
    def test_unknown(self): self.assertEqual(rework_state(0,20,[],False),'unknown')
    def test_stale_head(self): self.assertFalse(promotion('a','a','b','a',checks_pass=True,authority_verified=True))
    def test_unverified_authority(self): self.assertFalse(promotion('a','a','a','a',checks_pass=True,authority_verified=False))
    def test_valid(self): self.assertTrue(promotion('a','a','a','a',checks_pass=True,authority_verified=True))
