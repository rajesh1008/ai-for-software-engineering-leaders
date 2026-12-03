import unittest
from lineage_renewal_lab import reconcile,compare,transition_threshold,fixture

class LineageRenewalTests(unittest.TestCase):
    def test_missing(self): self.assertEqual(fixture()['activity']['missing'],['act-E'])
    def test_allocation(self): self.assertEqual(fixture()['activity']['identified_hours_by_work'],{'incident-i1':'6','w1':'3','w2':'3'})
    def test_complete(self): self.assertTrue(reconcile(['a'],[('a',3)],[('a','w',3)])['complete'])
    def test_missing_not_complete(self): self.assertFalse(fixture()['activity']['complete'])
    def test_unexpected(self): self.assertEqual(reconcile([], [('a',1)],[])['unexpected'],['a'])
    def test_overallocation(self):
        with self.assertRaises(ValueError): reconcile(['a'],[('a',3)],[('a','w',2),('a','x',2)])
    def test_unknown(self): self.assertEqual(reconcile(['a'],[('a',None)],[])['unknown'],['a'])
    def test_duplicate_source(self):
        with self.assertRaises(ValueError): reconcile(['a'],[('a',3),('a',3)],[])
    def test_residual(self): self.assertEqual(reconcile(['a'],[('a',3)],[('a','w',1)])['unassigned_hours'],{'a':'2'})
    def test_switch_bounds(self):
        x=fixture()['renewal']['options']['switch']; self.assertEqual((x['cost_low'],x['cost_high'],x['saving_low'],x['saving_high']),('3150','3950','-250','550'))
    def test_unbounded(self): self.assertIsNone(fixture()['renewal']['options']['unbounded']['saving_low'])
    def test_gate(self): self.assertFalse(fixture()['renewal']['options']['switch']['strictly_cheaper_under_bounds'])
    def test_threshold(self): self.assertEqual(transition_threshold(3700,3250),450)
    def test_incompatible(self):
        with self.assertRaises(ValueError): compare([('retain','EUR','pass',{})],'USD')
    def test_no_authorisation(self): self.assertFalse(fixture()['renewal']['renewal_authorised'])
