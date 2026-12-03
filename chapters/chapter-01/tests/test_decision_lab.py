import unittest
from dataclasses import replace
from fractions import Fraction as F
from decision_lab import Evidence,screen,fixtures
class DecisionTest(unittest.TestCase):
    def test_candidate_requires_human(self): self.assertEqual(screen(Evidence())['action'],'ELIGIBLE_FOR_HUMAN_REVIEW')
    def test_approval_only_after_gates(self): self.assertEqual(screen(replace(Evidence(),owner_approved=True))['action'],'APPROVED_FOR_BOUNDED_EXPANSION')
    def test_severe_precedence(self): self.assertEqual(screen(replace(Evidence(),severe=1,complete=False,owner_approved=True))['action'],'PAUSE_AND_ESCALATE')
    def test_missing(self): self.assertEqual(screen(replace(Evidence(),complete=False,owner_approved=True))['action'],'HOLD_FOR_EVIDENCE')
    def test_unknown(self): self.assertEqual(screen(replace(Evidence(),unknown=6))['action'],'HOLD_FOR_EVIDENCE')
    def test_queue_and_cost(self): self.assertEqual(fixtures()['queue_and_cost']['reasons'],['review_tail_exceeds_limit','nonpositive_downside_value'])
    def test_consequential(self): self.assertEqual(fixtures()['consequential_same_records']['action'],'HOLD_FOR_EVIDENCE')
    def test_quality(self): self.assertEqual(fixtures()['quality_floor_missed']['action'],'REDESIGN_OR_REMEASURE')
    def test_value_bounds(self): self.assertEqual(screen(Evidence())['net_value_bounds'],['100','460'])
    def test_good_bounds(self): self.assertEqual(screen(Evidence())['good_bounds'],['93/100','19/20'])
    def test_zero_downside(self): self.assertEqual(screen(replace(Evidence(),incremental_cost=600))['action'],'REDESIGN_OR_REMEASURE')
    def test_invalid_scope(self):
        with self.assertRaises(ValueError): screen(replace(Evidence(),scope='unknown'))
    def test_invalid_counts(self):
        with self.assertRaises(ValueError): screen(replace(Evidence(),good=99,unknown=2))
    def test_invalid_bounds(self):
        with self.assertRaises(ValueError): screen(replace(Evidence(),realisation_low=F(9,10)))
    def test_invalid_flag(self):
        with self.assertRaises(ValueError): screen(replace(Evidence(),complete='yes'))
