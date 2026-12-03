import unittest
from fractions import Fraction as F
from assignment_lab import Arm, contrast, examples

class AssignmentTests(unittest.TestCase):
    def test_complete(self): self.assertEqual(examples()['complete']['assignment_difference'],F(1,10))
    def test_first_stage(self): self.assertEqual(examples()['complete']['uptake_difference'],F(1,2))
    def test_no_assumption(self): self.assertIsNone(examples()['complete']['conditional_wald_ratio'])
    def test_conditional_ratio(self): self.assertEqual(examples()['assumptions_explicit']['conditional_wald_ratio'],F(1,5))
    def test_unknown_bounds(self):
        x=examples()['unknown_outcomes']; self.assertEqual((x['lower'],x['upper']),(F(1,50),F(3,20))); self.assertIsNone(x['assignment_difference']); self.assertIsNone(x['conditional_wald_ratio'])
    def test_no_first_stage(self): self.assertIsNone(examples()['no_first_stage']['conditional_wald_ratio'])
    def test_reverse_first_stage(self): self.assertIsNone(contrast(Arm(10,1,6),Arm(10,8,5),assume_iv=True)['conditional_wald_ratio'])
    def test_invalid(self):
        for args in [(0,0,0),(10,11,1),(10,4,9,2),(10,-1,2),(True,0,0)]:
            with self.subTest(args=args), self.assertRaises(ValueError): Arm(*args)
    def test_unequal_denominators(self): self.assertEqual(contrast(Arm(20,10,12),Arm(10,1,5))['assignment_difference'],F(1,10))
