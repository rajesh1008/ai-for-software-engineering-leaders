import unittest
from dataclasses import replace
from specification_trace_lab import assess, fixture, demo

class SpecificationTraceTests(unittest.TestCase):
    def setUp(self): self.c,self.l,self.r,self.v,self.a,self.e=fixture()
    def run_case(self, **kw):
        args=dict(criteria=self.c,links=self.l,results=self.r,revisions=self.v,artifact=self.a,environment=self.e)
        return assess(**(args|kw))
    def test_initial(self): self.assertEqual(demo()['initial']['verified'],1)
    def test_retested(self): self.assertTrue(demo()['retested']['eligible_for_review'])
    def test_conflict(self): self.assertFalse(demo()['conflicting']['eligible_for_review'])
    def test_new_artifact(self): self.assertEqual(demo()['new_artifact']['verified'],0)
    def test_stale_revision(self): self.assertEqual(self.run_case()['dispositions']['R-HANDOVER:2:next-action'],'NO_MATCHING_INDEPENDENT_RESULT')
    def test_wrong_environment(self): self.assertEqual(self.run_case(environment='other')['verified'],0)
    def test_wrong_digest(self): self.assertEqual(self.run_case(results=[replace(self.r[0],test_digest='old')])['verified'],0)
    def test_no_reviewed_link(self): self.assertEqual(self.run_case(links=[])['dispositions']['R-HANDOVER:2:missing-evidence'],'NO_REVIEWED_LINK')
    def test_unapproved_criterion(self): self.assertEqual(self.run_case(criteria=[replace(self.c[0],approved=False)]+self.c[1:])['verified'],0)
    def test_idempotent(self): self.assertEqual(self.run_case(results=self.r+self.r),self.run_case())
    def test_conflicting_id(self):
        with self.assertRaises(ValueError): self.run_case(results=self.r+[replace(self.r[0],verdict='FAIL')])
    def test_duplicate_criterion(self):
        with self.assertRaises(ValueError): self.run_case(criteria=self.c+self.c)
    def test_missing_criterion(self):
        with self.assertRaises(ValueError): self.run_case(criteria=self.c[:-1])
    def test_invalid_verdict(self):
        with self.assertRaises(ValueError): self.run_case(results=[replace(self.r[0],verdict='MAYBE')])
    def test_empty_baseline(self):
        with self.assertRaises(ValueError): self.run_case(revisions={})
    def test_fail(self): self.assertEqual(self.run_case(results=[replace(self.r[0],verdict='FAIL')])['dispositions']['R-HANDOVER:2:missing-evidence'],'FAILED')
    def test_nonindependent(self): self.assertEqual(self.run_case(results=[replace(self.r[0],independent=False)])['verified'],0)
    def test_unresolved(self): self.assertEqual(self.run_case(results=[replace(self.r[0],verdict='UNRESOLVED')])['dispositions']['R-HANDOVER:2:missing-evidence'],'UNRESOLVED_OR_CONFLICTING_RESULT')
    def test_unknown_requirement(self):
        with self.assertRaises(ValueError): self.run_case(revisions=self.v|{'NEW':1})
    def test_order_invariant(self): self.assertEqual(self.run_case(results=list(reversed(self.r))),self.run_case())
