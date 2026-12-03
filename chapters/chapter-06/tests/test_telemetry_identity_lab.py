import unittest
from dataclasses import replace
from telemetry_identity_lab import Event,audit,fixture

class TestTelemetry(unittest.TestCase):
    def setUp(self): self.rows,self.changes=fixture()
    def run_audit(self, rows=None, cutoff=30): return audit(self.rows if rows is None else rows,self.changes,cutoff)
    def test_counts(self):
        r=self.run_audit(); self.assertEqual((r['shown'],r['accepted'],r['mature_accepted'],r['immature']),(8,6,5,1))
    def test_bounds(self): self.assertEqual(self.run_audit()['retention_bounds'],[.4,.6])
    def test_rate(self): self.assertEqual(self.run_audit()['acceptance_rate'],.75)
    def test_join(self): self.assertEqual((self.run_audit()['joined'],self.run_audit()['unjoined']),(3,2))
    def test_replay(self): self.assertEqual(self.run_audit(),self.run_audit(self.rows+self.rows))
    def test_order(self): self.assertEqual(self.run_audit(),self.run_audit(self.rows[::-1]))
    def test_conflict(self):
        with self.assertRaises(ValueError): self.run_audit(self.rows+[replace(self.rows[0],observed=3)])
    def test_schema(self):
        with self.assertRaises(ValueError): self.run_audit([replace(self.rows[0],schema=2)])
    def test_missing_shown(self):
        with self.assertRaises(ValueError): self.run_audit(self.rows[1:])
    def test_bad_clock(self):
        with self.assertRaises(ValueError): self.run_audit([replace(self.rows[0],minute=9)])
    def test_late(self):
        rows=[replace(e,observed=40) if e.event_id=='o1' else e for e in self.rows]; self.assertEqual(self.run_audit(rows)['retention_bounds'],[.2,.6])
    def test_empty(self): self.assertIsNone(self.run_audit([])['acceptance_rate'])
    def test_wrong_horizon(self):
        with self.assertRaises(ValueError): self.run_audit([replace(e,minute=12) if e.event_id=='o1' else e for e in self.rows])
    def test_wrong_change(self):
        with self.assertRaises(ValueError): self.run_audit([replace(e,change='other') if e.event_id=='o1' else e for e in self.rows])
    def test_double_terminal(self):
        with self.assertRaises(ValueError): self.run_audit(self.rows+[Event('ide','new','1','reverted',13,14,'c1')])
    def test_namespace(self):
        self.assertEqual(self.run_audit(self.rows+[Event('other','s1','1','shown',1,2)])['shown'],9)
