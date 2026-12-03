import unittest
from dataclasses import replace
from team_coverage_lab import audit,fixture,Seat,Report

class TestTeamCoverage(unittest.TestCase):
    def setUp(self): self.s,self.r=fixture()
    def run_audit(self,s=None,r=None,**kw): return audit(self.s if s is None else s,self.r if r is None else r,**kw)
    def test_inventory(self):
        c=self.run_audit()['restricted_quality']['inventory']; self.assertEqual((c['eligible'],c['supported'],c['observed'],c['missing'],c['unsupported']),(16,15,14,1,1))
    def test_small(self): self.assertEqual(self.run_audit()['candidate_team_view']['Small'],{'status':'withheld'})
    def test_partial(self): self.assertEqual(self.run_audit()['candidate_team_view']['Partial'],{'status':'withheld'})
    def test_complete(self): self.assertEqual(self.run_audit()['candidate_team_view']['Complete'],{'status':'eligible_for_review','observed_acceptances':21})
    def test_no_total(self): self.assertEqual(set(self.run_audit()['candidate_team_view']),{'Small','Complete','Partial'})
    def test_not_authority(self): self.assertFalse(self.run_audit()['release_authority'])
    def test_roster_duplicate(self):
        with self.assertRaises(ValueError): self.run_audit(s=self.s+[self.s[0]])
    def test_overlap(self):
        with self.assertRaises(ValueError): self.run_audit(s=self.s+[replace(self.s[0],team='Other')])
    def test_report_duplicate(self):
        with self.assertRaises(ValueError): self.run_audit(r=self.r+[self.r[0]])
    def test_wrong_day(self):
        with self.assertRaises(ValueError): self.run_audit(r=[replace(self.r[0],day='2026-10-02')])
    def test_unknown_person(self):
        with self.assertRaises(ValueError): self.run_audit(r=[replace(self.r[0],person='Unknown')])
    def test_unsupported(self):
        with self.assertRaises(ValueError): self.run_audit(r=self.r+[Report('Partial-5','2026-10-01',2)])
    def test_negative(self):
        with self.assertRaises(ValueError): self.run_audit(r=[replace(self.r[0],accepted=-1)])
    def test_boolean(self):
        with self.assertRaises(ValueError): self.run_audit(r=[replace(self.r[0],accepted=True)])
    def test_sparse_positive(self):
        r=[replace(x,accepted=0) if x.person in ('Complete-0','Complete-1') else x for x in self.r]; self.assertEqual(self.run_audit(r=r)['candidate_team_view']['Complete'],{'status':'withheld'})
    def test_missing_even_above_floor(self):
        r=[x for x in self.r if x.person!='Complete-0']; self.assertEqual(self.run_audit(r=r)['candidate_team_view']['Complete'],{'status':'withheld'})
    def test_threshold(self):
        with self.assertRaises(ValueError): self.run_audit(minimum=4)
    def test_order(self): self.assertEqual(self.run_audit(),self.run_audit(s=self.s[::-1],r=self.r[::-1]))
