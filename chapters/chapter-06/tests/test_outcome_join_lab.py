import unittest
from outcome_join_lab import audit, fixture

class OutcomeJoinTests(unittest.TestCase):
    def setUp(self): self.d=fixture()
    def test_join(self): self.assertEqual(audit(self.d)['linked_changes'],13)
    def test_wrong_service(self): self.assertIn(['d14','invalid_change_service_or_time'],audit(self.d)['issues'])
    def test_corrected_service(self):
        self.d['deployments'][-1]['service']='s14'; self.assertEqual(audit(self.d)['linked_changes'],14)
    def test_duplicate(self):
        self.d['deployments'].append(self.d['deployments'][0]); self.assertRaises(ValueError,audit,self.d)
    def test_missing_review(self): self.assertEqual(audit(self.d)['missing_review_changes'],['c13'])
    def test_late_review(self):
        self.d['reviews'][0]['at']=11; self.assertIn('c01',audit(self.d)['missing_review_changes'])
    def test_missing_build(self):
        self.d['builds'].pop(0); self.assertEqual(audit(self.d)['valid_deployments'],12)
    def test_build_after_deploy(self):
        self.d['builds'][0]['at']=13; self.assertEqual(audit(self.d)['valid_deployments'],12)
    def test_incident_dedup(self):
        self.d['incidents'].append(dict(self.d['incidents'][0],incident='new')); self.assertEqual(audit(self.d)['linked_incident_deployments'],2)
    def test_incident_service(self):
        self.d['incidents'][0]['service']='s03'; self.assertEqual(audit(self.d)['linked_incident_deployments'],1)
    def test_late_observation(self): self.assertEqual(audit(self.d,cutoff=13)['linked_incident_deployments'],0)
    def test_unmature(self): self.assertEqual(audit(self.d,cutoff=13)['mature_linked_deployments'],0)
    def test_late_deployment(self):
        self.d['deployments'][0]['observed']=16; self.assertEqual(audit(self.d)['valid_deployments'],12)
    def test_retention(self): self.assertEqual(audit(self.d,cutoff=14)['retention']['7'],dict(retained=10,removed=2,unknown=1,immature=1))
    def test_day_retention(self): self.assertEqual(audit(self.d,cutoff=14)['retention']['1'],dict(retained=13,removed=0,unknown=1,immature=0))
    def test_invalid_time(self):
        self.d['incidents'][0]['observed']=0; self.assertRaises(ValueError,audit,self.d)
    def test_release(self): self.assertFalse(audit(self.d)['release_authority'])
