import unittest
from dataclasses import replace
from workflow_ledger_lab import *
class WorkflowLedgerTest(unittest.TestCase):
    def test_total(self): self.assertEqual(assess()['total_item_minutes'],450)
    def test_unknown(self): self.assertEqual(assess()['item_minutes_by_state']['unknown'],30)
    def test_review(self): self.assertEqual(assess()['item_minutes_by_state']['review_wait'],110)
    def test_blocked(self): self.assertEqual(assess()['blocked_by_dependency_status'],{'recorded':70,'unrecorded':70})
    def test_rework(self): self.assertEqual(assess()['item_minutes_by_state']['incident_rework'],35)
    def test_no_effort(self): self.assertFalse(assess()['person_minutes_inferred'])
    def test_no_causality(self): self.assertFalse(assess()['causal_estimate'])
    def test_discard(self): self.assertEqual(assess()['proposal_dispositions']['discarded'],1)
    def test_missing_proposal(self):
        with self.assertRaises(ValueError): assess(proposals={k:v for k,v in PROPOSALS.items() if k!='P5'})
    def test_bad_disposition(self):
        with self.assertRaises(ValueError): assess(proposals=PROPOSALS|{'P4':'maybe'})
    def test_gap(self):
        with self.assertRaises(ValueError): assess((replace(ROWS[0],end=29),)+ROWS[1:])
    def test_overlap(self):
        with self.assertRaises(ValueError): assess((replace(ROWS[0],end=31),)+ROWS[1:])
    def test_missing_item(self):
        with self.assertRaises(ValueError): assess(tuple(r for r in ROWS if r.item!='W3'))
    def test_duplicate(self):
        with self.assertRaises(ValueError): assess(ROWS+(ROWS[0],))
    def test_missing_dependency(self):
        with self.assertRaises(ValueError): assess(dependencies={'D1':DEPENDENCIES['D1']})
    def test_owner_missing(self):
        with self.assertRaises(ValueError): assess(dependencies=DEPENDENCIES|{'D1':('recorded','')})
    def test_evidence_missing(self):
        with self.assertRaises(ValueError): assess((replace(ROWS[0],evidence=''),)+ROWS[1:])
    def test_role_totals(self): self.assertEqual([sum(x.values()) for x in ROLE_MIX.values()],[10,10,10])
