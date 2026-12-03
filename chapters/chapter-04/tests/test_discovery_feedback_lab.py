import unittest
from fractions import Fraction as F
from dataclasses import replace
from discovery_feedback_lab import assess, fixture, bounds, demo

class FeedbackTests(unittest.TestCase):
    def setUp(self): self.a,self.o=fixture()
    def run_case(self,**kwargs):
        return assess(**(dict(assignments=self.a,observations=self.o,experiment='handover',revision='v1',segments=('desk','field'))|kwargs))
    def test_desk(self): self.assertEqual(demo()['desk']['decision'],'ELIGIBLE_FOR_PRODUCT_REVIEW')
    def test_field(self): self.assertEqual(demo()['field']['decision'],'STOP_GUARDRAIL')
    def test_delta(self): self.assertEqual(demo()['desk']['delta'],(F(3,10),F(4,10)))
    def test_harm_bounds(self): self.assertEqual(demo()['desk']['arms']['candidate']['harm'],(0,F(1,10)))
    def test_bounds(self): self.assertEqual(bounds([True,False,None]),(F(1,3),F(2,3)))
    def test_empty(self):
        with self.assertRaises(ValueError): bounds([])
    def test_missing(self): self.assertEqual(self.run_case(observations=[])['desk']['decision'],'HOLD_HARM_UNRESOLVED')
    def test_stale(self): self.assertEqual(self.run_case(revision='v2')['desk']['decision'],'HOLD_HARM_UNRESOLVED')
    def test_idempotent(self): self.assertEqual(self.run_case(observations=self.o+self.o),demo())
    def test_duplicate_assignment(self):
        with self.assertRaises(ValueError): self.run_case(assignments=self.a+self.a[:1])
    def test_conflict(self):
        with self.assertRaises(ValueError): self.run_case(observations=self.o+[replace(self.o[0],success=False)])
    def test_unknown(self):
        with self.assertRaises(ValueError): self.run_case(observations=self.o+[replace(self.o[0],unit='unknown')])
    def test_bad_type(self):
        with self.assertRaises(ValueError): self.run_case(observations=[replace(self.o[0],harm=1)])
    def test_empty_arm(self):
        a=[x for x in self.a if x.arm=='candidate']; ids={x.unit for x in a}
        with self.assertRaises(ValueError): self.run_case(assignments=a,observations=[x for x in self.o if x.unit in ids])
    def test_threshold(self):
        with self.assertRaises(ValueError): self.run_case(max_harm=F(-1))
    def test_hold_outcome(self): self.assertEqual(self.run_case(minimum_gain=F(7,20))['desk']['decision'],'HOLD_OUTCOME_UNRESOLVED')
    def test_reconsider(self): self.assertEqual(self.run_case(minimum_gain=F(1,2))['desk']['decision'],'RECONSIDER_HYPOTHESIS')
    def test_stricter_harm(self): self.assertEqual(self.run_case(max_harm=F(1,20))['desk']['decision'],'HOLD_HARM_UNRESOLVED')
