import unittest
from dataclasses import replace
from board_paper_lab import LEDGER, GOOD, audit
class BoardPaperTest(unittest.TestCase):
    def run_audit(self, rows=GOOD, ledger=LEDGER, **kw):
        args=dict(decision='bounded investigation',uncertainty='causality unresolved',gate='no production authority'); args.update(kw)
        return audit(ledger,rows,**args)
    def test_good(self): self.assertTrue(self.run_audit()['ready_for_human_review'])
    def test_never_authorises(self): self.assertFalse(self.run_audit()['production_authorised'])
    def test_missing_cfr(self): self.assertIn('Q-CFR: missing statement',self.run_audit(GOOD[:-1])['errors'])
    def test_unknown(self): self.assertIn('X: unknown claim',self.run_audit((*GOOD,replace(GOOD[0],key='X')))['errors'])
    def test_duplicate(self): self.assertFalse(self.run_audit((*GOOD,GOOD[0]))['ready_for_human_review'])
    def test_scope(self): self.assertIn('F-REL: scope mismatch',self.run_audit((GOOD[0],replace(GOOD[1],scope='Harrowgate'),*GOOD[2:]))['errors'])
    def test_measure(self): self.assertIn('F-55: measure mismatch',self.run_audit((replace(GOOD[0],measure='time saved'),*GOOD[1:]))['errors'])
    def test_status(self): self.assertIn('F-55: status mismatch',self.run_audit((replace(GOOD[0],status='production'),*GOOD[1:]))['errors'])
    def test_revision(self): self.assertIn('F-55: revision mismatch',self.run_audit((replace(GOOD[0],revision=1),*GOOD[1:]))['errors'])
    def test_owner(self): self.assertIn('F-55: owner mismatch',self.run_audit((replace(GOOD[0],owner=''),*GOOD[1:]))['errors'])
    def test_source(self): self.assertIn('F-55: source mismatch',self.run_audit((replace(GOOD[0],source='slide'),*GOOD[1:]))['errors'])
    def test_value(self): self.assertIn('F-55: value mismatch',self.run_audit((replace(GOOD[0],value='9%'),*GOOD[1:]))['errors'])
    def test_decision(self): self.assertFalse(self.run_audit(decision='full rollout')['ready_for_human_review'])
    def test_uncertainty(self): self.assertFalse(self.run_audit(uncertainty='AI caused result')['ready_for_human_review'])
    def test_gate(self): self.assertFalse(self.run_audit(gate='production approved')['ready_for_human_review'])
    def test_duplicate_ledger(self):
        with self.assertRaises(ValueError): self.run_audit(ledger=(*LEDGER,LEDGER[0]))
    def test_missing_ledger(self):
        with self.assertRaises(ValueError): self.run_audit(ledger=LEDGER[:-1])
