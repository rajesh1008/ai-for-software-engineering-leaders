import unittest
from approval_lab import Action,FIXTURE,reconcile
from dataclasses import replace

class ApprovalTests(unittest.TestCase):
    def test_fixture(self):
        r=reconcile(FIXTURE)
        self.assertEqual((r['required_review_actions'],r['known_executed_required'],r['confirmed_reviewed_executions'],r['uncovered_executions'],r['unresolved_execution_required']),(5,3,2,1,1))
        self.assertEqual(r['confirmed_coverage_of_known_executions'],'2/3')
        self.assertEqual(r['disposition'],'investigate')
    def test_duplicate(self):
        with self.assertRaises(ValueError): reconcile(FIXTURE+[FIXTURE[0]])
    def test_empty_identity(self):
        with self.assertRaises(ValueError): reconcile([replace(FIXTURE[0],id='')])
    def test_invalid_state(self):
        with self.assertRaises(ValueError): reconcile([replace(FIXTURE[0],execution='maybe')])
    def test_incompatible_evidence(self):
        with self.assertRaises(ValueError): reconcile([replace(FIXTURE[0],decision='denied')])
    def test_denied_execution(self):
        r=reconcile([replace(FIXTURE[2],execution='executed')]); self.assertEqual(r['denied_but_executed'],1); self.assertEqual(r['disposition'],'investigate')
    def test_unknown_not_safe(self):
        r=reconcile([FIXTURE[3]]); self.assertIsNone(r['confirmed_coverage_of_known_executions']); self.assertEqual(r['disposition'],'investigate')
    def test_automatic_not_denominator(self):
        r=reconcile([FIXTURE[4]]); self.assertEqual(r['required_review_actions'],0); self.assertIsNone(r['confirmed_coverage_of_known_executions'])
    def test_confirmed(self):
        self.assertEqual(reconcile([FIXTURE[0]])['disposition'],'no_gap_detected')
    def test_bad_boolean(self):
        with self.assertRaises(ValueError): reconcile([replace(FIXTURE[0],requires_review=1)])
