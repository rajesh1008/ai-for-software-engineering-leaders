import unittest
from dataclasses import replace
from readiness_lineage_lab import *

class ReadinessLineageTests(unittest.TestCase):
    def setUp(self):
        self.f,self.i,self.d,self.a,self.r,self.auth,self.base,self.sub,self.dom=fixture()
    def ready(self,t=26): return readiness(self.f,t,self.i)
    def trace(self,t=24): return trace(self.d,self.a,self.r,self.auth,cutoff=t)['d1']
    def test_initial_green(self): self.assertTrue(all(x['status']=='green' for x in self.ready(1).values()))
    def test_staleness_all(self): self.assertTrue(all(x['status']=='red' for x in self.ready(24).values()))
    def test_stale_freshness_contradiction(self): self.assertEqual(self.ready()['review-test/identity']['reasons'],['freshness'])
    def test_entitlement_denied(self): self.assertIn('entitlement',self.ready()['assistant/evidence']['reasons'])
    def test_missing(self):
        self.f=[x for x in self.f if (x.arc,x.key)!=('intelligence','identity')]
        self.assertEqual(self.ready()['intelligence/identity']['reasons'],['missing'])
    def test_tied_correction(self):
        self.f.append(replace(self.f[-1],version='other'))
        self.assertEqual(self.ready()['review-test/identity']['reasons'],['ambiguous_revision'])
    def test_duplicate_field(self):
        self.f.append(self.f[-1]); self.assertRaises(ValueError,self.ready)
    def test_future_watermark(self):
        self.f[-1]=replace(self.f[-1],fresh_through=27); self.assertRaises(ValueError,self.ready)
    def test_bad_owner(self):
        self.f[-1]=replace(self.f[-1],owner='',fresh_through=25)
        self.assertEqual(self.ready()['review-test/identity']['reasons'],['owner'])
    def test_edges(self): self.assertEqual(len(self.trace()['edges']),3)
    def test_account_is_not_authority(self): self.assertIn('no_bound_review:digest-A:r2',self.trace()['issues'])
    def test_late_observation(self): self.assertTrue(self.trace(28)['evidence_complete'])
    def test_after_build_review(self):
        self.r[-1]=replace(self.r[-1],decided=13); self.assertFalse(self.trace(28)['evidence_complete'])
    def test_self_review(self):
        self.r[-1]=replace(self.r[-1],decision_maker='author'); self.assertFalse(self.trace(28)['evidence_complete'])
    def test_wrong_policy(self):
        self.r[-1]=replace(self.r[-1],policy='p0'); self.assertFalse(self.trace(28)['evidence_complete'])
    def test_rejection_supersedes(self):
        self.r.append(replace(self.r[-1],event='q4',decided=10,decision='reject'))
        self.assertFalse(self.trace(28)['evidence_complete'])
    def test_wrong_service(self):
        self.a[-1]=replace(self.a[-1],service='wrong'); self.assertIn('unverified_artefact:digest-B',self.trace(28)['issues'])
    def test_duplicate_artefact(self):
        self.a.append(self.a[-1]); self.assertRaises(ValueError,self.trace)
    def test_no_provenance(self):
        self.a[-1]=replace(self.a[-1],provenance_verified=False); self.assertFalse(self.trace(28)['evidence_complete'])
    def test_no_release_authority(self): self.assertFalse(self.trace(28)['release_authority'])
    def test_eligible(self): self.assertEqual(disclosure(self.base)['status'],'eligible_for_review')
    def test_subset(self): self.assertIn('overlaps_prior_release',disclosure(self.sub,[self.base])['reasons'])
    def test_dominant(self): self.assertIn('dominant_contributor',disclosure(self.dom)['reasons'])
    def test_small(self): self.assertIn('small_positive_cohort',disclosure(replace(self.base,contributions=self.base.contributions[:4]))['reasons'])
    def test_partial_window(self): self.assertEqual(disclosure(replace(self.base,start=12,end=36),[self.base])['status'],'withhold')
    def test_adjacent_window_not_proof(self):
        result=disclosure(replace(self.base,start=24,end=48),[self.base]); self.assertFalse(result['release_authority'])
    def test_no_duplicate_person(self): self.assertRaises(ValueError,disclosure,replace(self.base,contributions=self.base.contributions+self.base.contributions[:1]))
    def test_no_negative_counter(self): self.assertRaises(ValueError,disclosure,replace(self.base,contributions=(('p',-1),)))
