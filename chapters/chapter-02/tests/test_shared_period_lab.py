import unittest
from datetime import date
from shared_period_lab import delivery, allocate, incidents, paired_risk, seats, fixture

class SharedPeriodTest(unittest.TestCase):
    def test_fixture_population(self):
        d=fixture()['delivery']; self.assertEqual((d['eligible'],d['released'],d['mature_complete']),(4,3,2)); self.assertEqual(d['released_median_days'],'9'); self.assertFalse(d['all_outcomes_known'])
    def test_maturity_boundary(self):
        d=date.fromisoformat; result=delivery([('x',d('2026-07-01'),d('2026-08-01'),0)],d('2026-07-01'),d('2026-08-01'),d('2026-08-15')); self.assertEqual(result['mature_complete'],1)
    def test_duplicate_request(self):
        d=date.fromisoformat; row=('x',d('2026-07-01'),None,None)
        with self.assertRaises(ValueError): delivery([row,row],d('2026-07-01'),d('2026-08-01'),d('2026-08-15'))
    def test_outside_period(self):
        d=date.fromisoformat
        with self.assertRaises(ValueError): delivery([('x',d('2026-08-01'),None,None)],d('2026-07-01'),d('2026-08-01'),d('2026-08-15'))
    def test_allocation(self):
        f=fixture()['events']; self.assertEqual(f['identified_totals'],{'incidents:USD':'2000','incidents:hours':'6','rework:hours':'6'}); self.assertFalse(f['complete'])
    def test_distinct_ids_same_event_overallocated(self):
        with self.assertRaises(ValueError): allocate([('e','USD',100)],[('a','e','rework',1),('b','e','incidents',1)])
    def test_unallocated(self):
        self.assertEqual(allocate([('e','USD',100)],[('a','e','rework','1/2')])['unallocated_share'],{'e':'1/2'})
    def test_missing_original(self):
        with self.assertRaises(ValueError): allocate([], [('a','e','legacy',1)])
    def test_rate_severity(self):
        f=fixture(); self.assertEqual(f['incident_candidate']['incidents_per_100_service_days'],'3/2'); self.assertFalse(f['incident_candidate']['severity_complete']); self.assertEqual(f['incident_candidate']['counts']['critical'],1)
    def test_exposure(self):
        with self.assertRaises(ValueError): incidents([],0)
    def test_risk_paired_range(self):
        f=fixture()['risk']; self.assertEqual(f['known_pair_range'],['-500','500']); self.assertFalse(f['all_pairs_known'])
    def test_probability_mass(self):
        with self.assertRaises(ValueError): paired_risk([('s',1,[(1,10),(1,10)],[])])
    def test_seat_cost(self):
        f=fixture()['seats']; self.assertEqual(f['cost_per_active'],'125'); self.assertEqual(f['next_period_contract_delta'],'600'); self.assertFalse(f['renewal_authorised'])
    def test_no_active(self):
        self.assertIsNone(seats(40,36,0,75,2400,'unknown')['cost_per_active'])
    def test_joint_only(self):
        f=fixture(); self.assertEqual(f['joint_only_days']['joint_cost_reduction'],'4'); self.assertIsNone(f['joint_only_days']['component_contrasts'])
    def test_four_cells(self):
        f=fixture()['four_cell_days']; self.assertEqual(f['component_contrasts']['ai_equal_weight_contrast'],'3/2'); self.assertEqual(f['component_contrasts']['pr_equal_weight_contrast'],'5/2'); self.assertFalse(f['causal_claim_authorised'])
    def test_no_blended_return(self): self.assertIsNone(fixture()['portfolio_roi'])
