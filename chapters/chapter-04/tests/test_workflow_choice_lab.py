import unittest
from workflow_choice_lab import *
class WorkflowChoiceTests(unittest.TestCase):
    def test_count(self): self.assertEqual(len(CANDIDATES),12)
    def test_top(self): self.assertEqual(shortlist(CANDIDATES)[0].name,'Engineering intelligence')
    def test_gate(self): self.assertNotIn('Autonomous deployment',[c.name for c in shortlist(CANDIDATES)])
    def test_noncompensatory(self): self.assertEqual(shortlist([Candidate('high',3,3,3,1)]),[])
    def test_duplicate(self):
        with self.assertRaises(ValueError): shortlist([CANDIDATES[0]]*2)
    def test_bad_score(self):
        with self.assertRaises(ValueError): shortlist([Candidate('bad',True,2,2,2)])
    def test_tie(self): self.assertEqual([c.name for c in shortlist([Candidate('b',2,2,2,2),Candidate('a',2,2,2,2)])],['a','b'])
    def test_baseline(self): self.assertEqual(baseline(PERIODS)['hours_per_item'],2)
    def test_campaign(self): self.assertEqual(baseline(PERIODS)['flagged'],['August'])
    def test_volume(self): self.assertEqual(baseline(PERIODS)['work_items'],126)
    def test_incomplete(self): self.assertEqual(baseline([PERIODS[0],Period('x',40,39,78,'ordinary')])['status'],'insufficient comparable complete periods')
    def test_duplicate_period(self):
        with self.assertRaises(ValueError): baseline([PERIODS[0]]*2)
    def test_bad_period(self):
        with self.assertRaises(ValueError): baseline([Period('x',1,2,2,'ordinary')])
    def test_timing(self): self.assertEqual(demo()['before'],demo()['after'])
    def test_parallel_effort(self): self.assertEqual(measure([Work('a',1,1,1,1)])['total_person_hours'],3)
    def test_empty(self):
        with self.assertRaises(ValueError): measure([])
    def test_bad_hours(self):
        with self.assertRaises(ValueError): measure([Work('a',1,1,-1,1)])
    def test_duplicate_work(self):
        with self.assertRaises(ValueError): measure([Work('a',1,1,1,1)]*2)
