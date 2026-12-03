import unittest
from dataclasses import replace
from capability_portfolio_lab import *

class PortfolioTest(unittest.TestCase):
    def setUp(self):
        self.w=Workflow('x','r1','consequential','owner')
        self.r=Rating('x','r1','consequential','a','eligible','a'*64,9)
        self.s=replace(self.r,assessor='b')
    def runp(self, ratings, workflows=None, cutoff=10, max_age=3):
        return portfolio([self.w] if workflows is None else workflows,ratings,cutoff=cutoff,max_age=max_age)
    def state(self,rs): return self.runp(rs)['rows']['x']['state']
    def test_concordant(self): self.assertEqual(self.state([self.r,self.s]),'eligible')
    def test_missing(self): self.assertEqual(self.state([]),'unknown')
    def test_unpaired(self): self.assertEqual(self.state([self.r]),'unknown')
    def test_disagree(self): self.assertEqual(self.runp([self.r,replace(self.s,label='blocked')])['rows']['x']['reason'],'disagreement')
    def test_different_evidence(self): self.assertEqual(self.runp([self.r,replace(self.s,evidence_digest='b'*64)])['rows']['x']['reason'],'different_evidence')
    def test_owner(self): self.assertEqual(self.runp([self.r,replace(self.s,assessor='owner')])['rows']['x']['reason'],'not_independent')
    def test_stale(self): self.assertEqual(self.runp([self.r,self.s],cutoff=13)['rows']['x']['reason'],'stale')
    def test_revision(self): self.assertEqual(self.runp([self.r,self.s],[replace(self.w,revision='r2')])['rows']['x']['state'],'unknown')
    def test_profile(self): self.assertEqual(self.runp([self.r,self.s],[replace(self.w,profile='advisory')])['rows']['x']['state'],'unknown')
    def test_future(self): self.assertEqual(self.state([self.r,replace(self.s,observed_day=11)]),'unknown')
    def test_ambiguous(self): self.assertEqual(self.state([self.r,self.s,replace(self.s,label='blocked')]),'unknown')
    def test_inconclusive(self): self.assertEqual(self.state([replace(self.r,label='inconclusive'),replace(self.s,label='inconclusive')]),'unknown')
    def test_blocked(self): self.assertEqual(self.state([replace(self.r,label='blocked'),replace(self.s,label='blocked')]),'blocked')
    def test_duplicate_inventory(self):
        with self.assertRaises(ValueError): self.runp([], [self.w,self.w])
    def test_unknown_workflow(self):
        with self.assertRaises(ValueError): self.runp([replace(self.r,workflow='z')])
    def test_bad_digest(self):
        with self.assertRaises(ValueError): self.runp([replace(self.r,evidence_digest='x'*64)])
    def test_empty(self):
        a=self.runp([],[]); self.assertIsNone(a['overall']['eligible_lower']); self.assertFalse(a['all_registered_eligible_for_review'])
    def test_digest_reorder(self): self.assertEqual(self.runp([self.r,self.s])['snapshot_sha256'],self.runp([self.s,self.r])['snapshot_sha256'])
    def test_digest_revision(self): self.assertNotEqual(self.runp([])['snapshot_sha256'],self.runp([],[replace(self.w,revision='r2')])['snapshot_sha256'])
    def test_historical_cutoff(self): self.assertEqual(self.runp([self.r,self.s])['snapshot_sha256'],self.runp([self.r,self.s,replace(self.s,observed_day=12,label='blocked')])['snapshot_sha256'])
    def test_bounds(self):
        p=demonstration()['portfolio']; self.assertEqual(p['overall']['eligible_lower'],'4/9'); self.assertEqual(p['overall']['eligible_upper'],'7/9'); self.assertEqual(p['overall']['eligible_among_resolved'],'2/3'); self.assertFalse(p['all_registered_eligible_for_review']); self.assertFalse(p['authorised'])
    def test_consequential(self): self.assertEqual(demonstration()['portfolio']['strata']['consequential']['eligible_lower'],'0')
    def test_empty_stratum(self): self.assertIsNone(self.runp([self.r,self.s])['strata']['advisory']['resolved_fraction'])
    def test_calibration(self):
        c=demonstration()['calibration']; self.assertEqual(c['observed_agreement'],'5/6'); self.assertEqual(c['false_eligible'],[1,1]); self.assertEqual(c['false_eligible_rate_on_blocked'],['1/3','1/3']); self.assertEqual(c['cohen_kappa'],'17/23')
    def test_constant_calibration(self): self.assertIsNone(calibration([('1','eligible','eligible','eligible')])['cohen_kappa'])
    def test_empty_calibration(self): self.assertIsNone(calibration([])['observed_agreement'])
    def test_duplicate_calibration(self):
        with self.assertRaises(ValueError): calibration([('1','eligible','eligible','eligible')]*2)
    def test_priority_dependency(self):
        order=[x['task'] for x in demonstration()['proposed_remediation_order']]; self.assertLess(order.index('source'),order.index('recovery')); self.assertLess(order.index('recovery'),order.index('oracle'))
    def test_cycle(self):
        with self.assertRaises(ValueError): remediation_order([self.w],[Remediation('a','o',('b',),('x',)),Remediation('b','o',('a',),())])
    def test_unknown_dependency(self):
        with self.assertRaises(ValueError): remediation_order([self.w],[Remediation('a','o',('b',),('x',))])
    def test_no_beneficiary(self):
        with self.assertRaises(ValueError): remediation_order([self.w],[Remediation('a','o',(),())])
    def test_unknown_beneficiary(self):
        with self.assertRaises(ValueError): remediation_order([self.w],[Remediation('a','o',(),('z',))])
