import unittest
from dataclasses import replace
from fractions import Fraction as F
from attribution_lab import Observation, contrast, fixture

class AttributionTests(unittest.TestCase):
    def setUp(self):
        self.rows=[Observation('a',False,False,F(1200)),Observation('b',True,False,F(1000)),
                   Observation('c',False,True,F(1100)),Observation('d',True,True,F(700))]
    def test_joint_only_refuses_components(self):
        r=fixture()['joint_only'];self.assertEqual(r['joint_cost_reduction'],'500');self.assertIsNone(r['component_contrasts'])
    def test_complete(self):
        r=contrast(self.rows);self.assertEqual(r['component_contrasts']['ai_equal_weight_contrast'],'300');self.assertEqual(r['component_contrasts']['pr_equal_weight_contrast'],'200')
    def test_interaction(self):
        self.assertEqual(contrast(self.rows)['component_contrasts']['interaction_on_cost_reduction_scale'],'200')
    def test_review_never_authorises_causality(self):
        r=contrast(self.rows,assignment_reviewed=True);self.assertFalse(r['causal_claim_authorised']);self.assertEqual(r['status'],'conditional_on_external_design_review')
    def test_missing_outcome(self):
        r=contrast(self.rows+[replace(self.rows[1],key='b2',cost=None)]);self.assertIsNone(r['component_contrasts']);self.assertEqual(r['cell_missing_outcomes']['10'],1)
    def test_zero_valid(self):
        r=contrast([replace(x,cost=F(0)) for x in self.rows]);self.assertEqual(r['joint_cost_reduction'],'0')
    def test_negative_cost(self):
        with self.assertRaises(ValueError):contrast([replace(self.rows[0],cost=F(-1))])
    def test_duplicate(self):
        with self.assertRaises(ValueError):contrast(self.rows+[self.rows[0]])
    def test_currency(self):
        with self.assertRaises(ValueError):contrast(self.rows+[replace(self.rows[0],key='x',currency='GBP')])
    def test_horizon(self):
        with self.assertRaises(ValueError):contrast(self.rows+[replace(self.rows[0],key='x',horizon='month')])
    def test_population(self):
        with self.assertRaises(ValueError):contrast(self.rows+[replace(self.rows[0],key='x',population='changed')])
    def test_flags(self):
        with self.assertRaises(ValueError):contrast([replace(self.rows[0],ai=1)])
    def test_equal_weight_not_pooled(self):
        r=contrast(self.rows+[replace(self.rows[1],key='b2')]);self.assertEqual(r['component_contrasts']['ai_equal_weight_contrast'],'300')
    def test_fractional_cost(self):
        r=contrast([replace(self.rows[0],cost=F(1201,2)),self.rows[3]]);self.assertEqual(r['joint_cost_reduction'],'-199/2')
    def test_empty(self):
        self.assertEqual(contrast([])['status'],'incomplete_cells')

if __name__=='__main__':unittest.main()
