import unittest
from dataclasses import replace
from snapshot_lab import Snapshot, Approval, fingerprint, disposition, fixtures

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.s=Snapshot('A','v1','2026-10-31T00:00:00Z','r1','cfg1','p1',100,93,2,0)
        self.a=Approval(fingerprint(self.s),'routine')
    def test_stable(self): self.assertEqual(fingerprint(self.s),fingerprint(replace(self.s)))
    def test_each_identity_binds(self):
        for k in ('cohort','contract','cutoff','dataset_revision','intervention','policy'):
            with self.subTest(k=k): self.assertNotEqual(fingerprint(self.s),fingerprint(replace(self.s,**{k:'changed'})))
    def test_counts_bind(self): self.assertNotEqual(fingerprint(self.s),fingerprint(replace(self.s,good=92)))
    def test_match_is_not_permission(self): self.assertEqual(disposition(self.s,'routine',self.a),'MATCH_ONLY_RECHECK_CURRENT_GATES')
    def test_wrong_scope(self): self.assertEqual(disposition(self.s,'consequential',self.a),'REASSESS_CHANGED_EVIDENCE_OR_SCOPE')
    def test_stale_approval(self): self.assertEqual(disposition(replace(self.s,dataset_revision='r2'),'routine',self.a),'REASSESS_CHANGED_EVIDENCE_OR_SCOPE')
    def test_late_severe_priority(self): self.assertEqual(disposition(replace(self.s,severe=1),'routine',self.a),'PAUSE_AND_ESCALATE')
    def test_absent_approval(self): self.assertEqual(disposition(self.s,'routine',None),'NO_MATCHING_APPROVAL')
    def test_invalid_counts(self):
        for s in (replace(self.s,eligible=0),replace(self.s,unknown=10),replace(self.s,good=True),replace(self.s,severe=-1)):
            with self.subTest(s=s), self.assertRaises(ValueError): fingerprint(s)
    def test_missing_identity(self):
        with self.assertRaises(ValueError): fingerprint(replace(self.s,policy=' '))
    def test_invalid_scope(self):
        with self.assertRaises(ValueError): disposition(self.s,'all',self.a)
    def test_fixture_length(self): self.assertEqual(len(fixtures()),6)
