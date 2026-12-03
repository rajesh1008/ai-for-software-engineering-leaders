import unittest
from dataclasses import replace
from team_uncertainty_lifecycle_lab import *

class PanelTests(unittest.TestCase):
    def test_four_metrics(self): self.assertEqual(set(panel(fixture(),100)['metrics']),set(METRICS))
    def test_cycle(self): self.assertAlmostEqual(panel(fixture(),100)['metrics']['cycle_hours']['pooled_delta'],-9)
    def test_review(self): self.assertAlmostEqual(panel(fixture(),100)['metrics']['review_hours']['pooled_delta'],4)
    def test_rework(self): self.assertAlmostEqual(panel(fixture(),100)['metrics']['rework_rate']['pooled_delta'],.03)
    def test_cfr(self): self.assertAlmostEqual(panel(fixture(),100)['metrics']['failure_rate']['pooled_delta'],.021)
    def test_reproducible(self): self.assertEqual(panel(fixture(),100),panel(fixture(),100))
    def test_no_cause(self): self.assertFalse(panel(fixture(),100)['causal'])
    def test_missing(self):
        with self.assertRaises(ValueError): panel(fixture()[:-1],100)
    def test_duplicate(self):
        r=fixture()
        with self.assertRaises(ValueError): panel(r+r[:1],100)
    def test_draws(self):
        with self.assertRaises(ValueError): panel(fixture(),99)
    def test_zero_denominator(self):
        r=fixture(); r[0].update(mature=0,reworked=0)
        with self.assertRaises(ValueError): panel(r,100)
    def test_nonfinite(self):
        r=fixture(); r[0]['cycle_hours']=float('inf')
        with self.assertRaises(ValueError): panel(r,100)
    def test_unequal_weights(self):
        r=fixture(); a=next(x for x in r if x['team']=='T01' and x['quarter']==4); a.update(merged=200,cycle_hours=a['cycle_hours']*2,review_hours=a['review_hours']*2)
        m=panel(r,100)['metrics']['cycle_hours'];self.assertNotAlmostEqual(m['pooled_delta'],m['equal_team_delta'])

class LifecycleTests(unittest.TestCase):
    def setUp(self): self.r=Record('r','A','T01',30,REQUIRED_STORES)
    def test_own(self): self.assertEqual(access(self.r,'A','employee','own_record_review',29,authority=True),'restricted_own_record')
    def test_other(self): self.assertEqual(access(self.r,'B','employee','own_record_review',29,authority=True),'denied')
    def test_manager(self): self.assertEqual(access(self.r,'M','manager','performance',29,authority=True),'denied')
    def test_missing_authority(self): self.assertEqual(access(self.r,'A','employee','own_record_review',29),'denied')
    def test_steward(self): self.assertEqual(access(self.r,'S','privacy_steward','rights_case',29,authority=True),'restricted_case')
    def test_expiry(self): self.assertEqual(access(self.r,'A','employee','own_record_review',30,authority=True),'denied')
    def test_early(self):
        with self.assertRaises(ValueError): start_erasure(self.r,29)
    def test_early_authorised(self): self.assertTrue(start_erasure(self.r,29,authorised_request=True).tombstone)
    def test_missing_store(self):
        with self.assertRaises(ValueError): start_erasure(replace(self.r,stores=('primary',)),30)
    def test_hold(self):
        h=start_erasure(replace(self.r,hold=True),30);self.assertEqual(disposition(h),'held_restricted')
        with self.assertRaises(ValueError): confirm(h,'primary',verified=True)
    def test_unverified(self):
        with self.assertRaises(ValueError): confirm(start_erasure(self.r,30),'primary')
    def test_unknown(self):
        with self.assertRaises(ValueError): confirm(start_erasure(self.r,30),'extra',verified=True)
    def test_pending_complete(self):
        r=start_erasure(self.r,30)
        for s in REQUIRED_STORES[:-1]: r=confirm(r,s,verified=True)
        self.assertEqual(disposition(r),'pending');self.assertEqual(disposition(confirm(r,'backup',verified=True)),'complete_for_declared_stores')
    def test_restore(self): self.assertFalse(restore_allowed(start_erasure(self.r,30)))
    def test_idempotent(self):
        r=confirm(start_erasure(self.r,30),'primary',verified=True);self.assertEqual(confirm(r,'primary',verified=True),r)
    def test_restricted_after_tombstone(self): self.assertEqual(access(start_erasure(self.r,29,authorised_request=True),'A','employee','own_record_review',29,authority=True),'denied')
