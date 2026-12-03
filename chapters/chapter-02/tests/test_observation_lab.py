import unittest
from dataclasses import replace
from observation_lab import *
class ObservationTest(unittest.TestCase):
    def setUp(self): self.r=assess(FIXTURE,FRAME)
    def test_naive(self): self.assertEqual(self.r['naive'],F(7,19))
    def test_standardised(self): self.assertEqual(self.r['standardised'],F(29,105))
    def test_lower(self): self.assertEqual(self.r['lower'],F(31,120))
    def test_upper(self): self.assertEqual(self.r['upper'],F(17,60))
    def test_known(self): self.assertEqual(self.r['known'],19)
    def test_minutes(self): self.assertEqual(self.r['observed_person_minutes'],95)
    def test_agent_not_person_time(self):
        changed=tuple(replace(s,agent_running=True) for s in FIXTURE)
        self.assertEqual(assess(changed,FRAME)['observed_person_minutes'],95)
    def test_duplicate(self):
        with self.assertRaises(ValueError): assess(FIXTURE+(FIXTURE[0],),FRAME)
    def test_missing_slot(self):
        with self.assertRaises(ValueError): assess(FIXTURE[:-1],FRAME)
    def test_unknown_not_wait(self): self.assertEqual(self.r['periods']['release']['mix']['wait'],0)
    def test_bad_label(self):
        with self.assertRaises(ValueError): assess((replace(FIXTURE[0],activity='both'),)+FIXTURE[1:],FRAME)
    def test_role_drift(self):
        with self.assertRaises(ValueError): assess((replace(FIXTURE[0],role='reviewer'),)+FIXTURE[1:],FRAME)
    def test_bad_period(self):
        with self.assertRaises(ValueError): assess((replace(FIXTURE[0],period='holiday'),)+FIXTURE[1:],FRAME)
    def test_bad_weights(self):
        with self.assertRaises(ValueError): assess(FIXTURE,FRAME,{'ordinary':F(1,2),'release':F(1,4)})
    def test_no_known_stratum(self):
        changed=tuple(replace(s,activity='unknown') if s.period=='release' else s for s in FIXTURE)
        self.assertIsNone(assess(changed,FRAME)['standardised'])
    def test_no_causal_claim(self): self.assertFalse(self.r['causal_estimate'])
    def test_no_population_inference(self): self.assertFalse(self.r['population_inference'])
