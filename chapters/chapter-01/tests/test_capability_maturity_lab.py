import unittest
from dataclasses import replace
from capability_maturity_lab import CHALLENGES, assess, fixture, demonstration

class CapabilityMaturityTests(unittest.TestCase):
    def setUp(self): self.rows=fixture()
    def run_assessment(self, rows=None, **kw):
        args=dict(scope='demo-repo',revision='r1',cutoff=10,max_age=10,profile='bounded_patch')
        args.update(kw)
        return assess(self.rows if rows is None else rows,**args)
    def changed(self, record_id, **kw):
        return [replace(e,**kw) if e.record_id==record_id else e for e in self.rows]
    def test_no_compensation(self):
        r=self.run_assessment(); self.assertEqual(r['dimensions']['verification']['demonstrated_prefix'],1); self.assertEqual(r['disposition'],'not_ready'); self.assertEqual(len(r['blocking_gaps']),1)
    def test_higher_pass_cannot_skip(self): self.assertEqual(self.run_assessment()['dimensions']['verification']['checks'][3]['status'],'pass')
    def test_advisory_different_profile(self): self.assertEqual(self.run_assessment(profile='advisory')['disposition'],'eligible_for_review_only')
    def test_eligibility_never_grants_authority(self): self.assertFalse(self.run_assessment(profile='advisory')['authorised'])
    def test_missing(self):
        r=self.run_assessment([e for e in self.rows if e.record_id!='context-1']); self.assertEqual(r['dimensions']['context']['demonstrated_prefix'],0); self.assertIn({'dimension':'context','challenge':'owned_source','status':'missing'},r['blocking_gaps'])
    def test_other_scope_not_evidence(self): self.assertEqual(self.run_assessment(scope='another-repo')['dimensions']['outcomes']['demonstrated_prefix'],0)
    def test_other_revision_not_evidence(self): self.assertEqual(self.run_assessment(revision='r2')['dimensions']['outcomes']['checks'][0]['status'],'missing')
    def test_nonindependent(self):
        r=self.run_assessment(self.changed('context-1',reviewer='context-owner')); self.assertEqual(r['dimensions']['context']['checks'][0]['status'],'not_independent')
    def test_staleness(self): self.assertEqual(self.run_assessment(cutoff=18)['dimensions']['context']['checks'][0]['status'],'stale')
    def test_boundary_age_inclusive(self): self.assertEqual(self.run_assessment(cutoff=17)['dimensions']['context']['checks'][0]['status'],'pass')
    def test_inconclusive(self): self.assertEqual(self.run_assessment(self.changed('context-1',result='inconclusive'))['dimensions']['context']['checks'][0]['status'],'inconclusive')
    def test_ambiguous_latest(self):
        e=next(e for e in self.rows if e.record_id=='context-1'); r=self.run_assessment(self.rows+[replace(e,record_id='conflict',result='fail')]); self.assertEqual(r['dimensions']['context']['checks'][0]['status'],'ambiguous')
    def test_duplicate_id(self):
        with self.assertRaises(ValueError): self.run_assessment(self.rows+[self.rows[0]])
    def test_future_test_rejected(self):
        with self.assertRaises(ValueError): self.run_assessment(self.changed('context-1',tested_day=9))
    def test_boolean_cutoff_rejected(self):
        with self.assertRaises(ValueError): self.run_assessment(cutoff=True)
    def test_invalid_hash(self):
        with self.assertRaises(ValueError): self.run_assessment(self.changed('context-1',artefact_sha256='wrong'))
    def test_unknown_profile(self):
        with self.assertRaises(ValueError): self.run_assessment(profile='maximum')
    def test_replay(self):
        d=demonstration(); self.assertEqual(d['initial_bounded_patch'],d['old_snapshot_replay'])
    def test_retest(self): self.assertEqual(demonstration()['corrected_bounded_patch']['disposition'],'eligible_for_review_only')
    def test_expiration(self): self.assertEqual(demonstration()['expired_bounded_patch']['disposition'],'not_ready')
    def test_input_order_independent(self): self.assertEqual(self.run_assessment(self.rows),self.run_assessment(list(reversed(self.rows))))
    def test_policy_bound(self): self.assertNotEqual(self.run_assessment()['snapshot_sha256'],self.run_assessment(profile='advisory')['snapshot_sha256'])
    def test_scope_binding(self): self.assertNotEqual(self.run_assessment()['snapshot_sha256'],self.run_assessment(scope='another')['snapshot_sha256'])
    def test_consequential_needs_revocation(self):
        r=self.run_assessment(self.changed('authority-4',result='fail'),profile='consequential'); self.assertIn({'dimension':'authority','challenge':'revocation_rehearsal','status':'fail'},r['blocking_gaps'])
    def test_all_dimensions_present(self): self.assertEqual(set(self.run_assessment([])['dimensions']),set(CHALLENGES))

if __name__=='__main__': unittest.main()
