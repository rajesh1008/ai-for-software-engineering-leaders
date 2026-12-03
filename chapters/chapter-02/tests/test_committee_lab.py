import unittest
from dataclasses import replace
from committee_lab import fixture,validate,demo

class CommitteeTests(unittest.TestCase):
    def setUp(self):
        self.rows=fixture()
        self.scope=dict(scope='July rehearsal',start='2026-07-01',end='2026-08-01')
    def run_valid(self, rows=None):
        return validate(self.rows if rows is None else rows,**self.scope)
    def reject(self, **changes):
        with self.assertRaises(ValueError): self.run_valid([replace(self.rows[0],**changes)]+self.rows[1:])
    def test_valid_not_authorised(self):
        self.assertTrue(self.run_valid()['structure_valid'])
        self.assertFalse(self.run_valid()['authorises_commitment'])
    def test_all_unresolved(self): self.assertEqual(len(self.run_valid()['non_production_arcs']),4)
    def test_missing(self):
        with self.assertRaises(ValueError): self.run_valid(self.rows[:-1])
    def test_duplicate(self):
        with self.assertRaises(ValueError): self.run_valid(self.rows[:-1]+[self.rows[0]])
    def test_scope(self): self.reject(scope='Other')
    def test_period(self): self.reject(end='2026-08-02')
    def test_synthetic_upgrade(self): self.reject(status='production')
    def test_unknown_status(self): self.reject(status='approved')
    def test_unknown_source(self): self.reject(source_kind='vendor')
    def test_owner(self): self.reject(owner=' ')
    def test_evidence_id(self): self.reject(evidence_id='')
    def test_next_check(self): self.reject(next_check=' ')
    def test_empty_period(self):
        with self.assertRaises(ValueError): validate(self.rows,scope='July rehearsal',start='2026-08-01',end='2026-08-01')
    def test_demo(self): self.assertEqual(len(demo()['rejections']),3)
