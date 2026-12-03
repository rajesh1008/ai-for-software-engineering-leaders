from datetime import date
from dataclasses import replace
import unittest
from cohort_lab import fixture, report, wilson, descriptive_did, Link

class CohortTests(unittest.TestCase):
    def setUp(self):
        self.releases,self.links = fixture()
        self.as_of = date(2026,11,1)
    def test_distinct_failures(self):
        x = report(self.releases,self.links,self.as_of)
        self.assertEqual(x['cells']['access/post']['confirmed_failed'],3)
        self.assertEqual(x['cells']['access/post']['unresolved_only'],1)
        self.assertEqual(x['cells']['access/post']['worst_case'],.2)
        self.assertEqual(x['out_of_window_links'],1)
        self.assertAlmostEqual(descriptive_did(x['cells']),5)
    def test_exact_duplicate_idempotent(self):
        self.assertEqual(report(self.releases,self.links+[self.links[0]],self.as_of),report(self.releases,self.links,self.as_of))
    def test_conflicting_verdict_rejected(self):
        with self.assertRaisesRegex(ValueError,'conflicting'):
            report(self.releases,self.links+[replace(self.links[0],verdict='rejected')],self.as_of)
    def test_orphan_link(self):
        with self.assertRaisesRegex(ValueError,'orphan'):
            report(self.releases,self.links+[replace(self.links[0],release='missing')],self.as_of)
    def test_unmatured_and_unknown(self):
        rows=[r for r in self.releases if r.period=='pre']
        x=report(rows,[],date(2026,8,20),days=30)
        self.assertIsNone(x['cells']['access/pre']['rate'])
        self.assertIsNone(descriptive_did(x['cells']))
    def test_duplicate_release(self):
        with self.assertRaisesRegex(ValueError,'duplicate release'):
            report(self.releases+[self.releases[0]],self.links,self.as_of)
    def test_assignment_drift(self):
        rows=self.releases+[replace(self.releases[0],key='new',assigned='comparison')]
        with self.assertRaisesRegex(ValueError,'assignment drift'):
            report(rows,self.links,self.as_of)
    def test_boundary_exclusion(self):
        x=report(self.releases,self.links,self.as_of)
        self.assertEqual(x['cells']['access/post']['rate'],.15)
    def test_wilson(self):
        lo,hi=wilson(3,20)
        self.assertAlmostEqual(lo,.0523687,places=5)
        self.assertAlmostEqual(hi,.3604189,places=5)
        self.assertIsNone(wilson(0,0))
        with self.assertRaises(ValueError): wilson(1,0)
    def test_pre_release_event_rejected(self):
        with self.assertRaisesRegex(ValueError,'chronology'):
            report(self.releases,[replace(self.links[0],occurred=date(2026,7,1))],self.as_of)
    def test_unknown_verdict_rejected(self):
        with self.assertRaisesRegex(ValueError,'verdict'):
            report(self.releases,[replace(self.links[0],verdict='probably')],self.as_of)

if __name__=='__main__': unittest.main()
