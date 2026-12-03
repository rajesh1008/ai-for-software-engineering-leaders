import unittest
from value_map_lab import incident_scenario,migration,run_cost,fixture

class ValueMapTests(unittest.TestCase):
    def test_fixture(self):
        x=fixture(); self.assertEqual(x['incident'],{'cash_loss':'8000','capacity_valuation':'1800','expected_future_loss_separate':'6000'})
        self.assertEqual(x['migration']['conditional_new_surplus'],'5000')
        self.assertEqual(x['run']['cost_per_accepted_work'],'100')
    def test_incident_duplicate(self):
        with self.assertRaises(ValueError): incident_scenario([('x','cash',2,1),('x','capacity',2,1)])
    def test_incident_invalid_probability(self):
        with self.assertRaises(ValueError): incident_scenario([('x','risk',10,'1.2')])
    def test_incident_cash_not_risk(self):
        with self.assertRaises(ValueError): incident_scenario([('x','cash',10,'0.5')])
    def test_incident_negative(self):
        with self.assertRaises(ValueError): incident_scenario([('x','risk',-1,1)])
    def test_migration_unknown(self):
        x=migration(45,12,9,4,30,['pass','unknown']); self.assertTrue(x['economically_plausible']); self.assertFalse(x['required_checks_all_pass']); self.assertIsNone(x['realised_benefit'])
    def test_migration_all_pass_not_release(self):
        x=migration(45,12,9,4,30,['pass']); self.assertTrue(x['required_checks_all_pass']); self.assertFalse(x['release_authorised'])
    def test_migration_omitted_checks(self):
        with self.assertRaises(ValueError): migration(45,12,9,4,30,[])
    def test_migration_negative(self):
        with self.assertRaises(ValueError): migration(45,-12,9,4,30,['pass'])
    def test_run_retries_included(self):
        x=run_cost([('a','w','failed',5),('b','w','accepted',15)],10); self.assertEqual(x['cost_per_accepted_work'],'30'); self.assertEqual(x['unique_work'],1)
    def test_run_no_accepted(self):
        x=run_cost([('a','w','unknown',5)],10); self.assertIsNone(x['cost_per_accepted_work']); self.assertEqual(x['unknown_work'],1)
    def test_run_duplicate(self):
        with self.assertRaises(ValueError): run_cost([('a','w','failed',1),('a','z','accepted',1)],0)
    def test_run_post_acceptance(self):
        with self.assertRaises(ValueError): run_cost([('a','w','accepted',1),('b','w','accepted',1)],0)
    def test_run_negative(self):
        with self.assertRaises(ValueError): run_cost([('a','w','accepted',-1)],0)
