import unittest
from fractions import Fraction as F
from dataclasses import replace
from comparison_contract_lab import *

class ComparisonTests(unittest.TestCase):
    def test_forward(self): self.assertEqual(effort_to_output(F(1,5)),F(1,4))
    def test_reverse(self): self.assertEqual(output_to_effort(F(1,4)),F(1,5))
    def test_negative(self): self.assertEqual(effort_to_output(F(-1,20)),F(-1,21))
    def test_zero(self): self.assertEqual(effort_to_output(F(0)),0)
    def test_invalid_effort(self):
        with self.assertRaises(ValueError): effort_to_output(F(1))
    def test_invalid_output(self):
        with self.assertRaises(ValueError): output_to_effort(F(-1))
    def test_float_rejected(self):
        with self.assertRaises(ValueError): effort_to_output(.2)
    def test_equal_contract(self): self.assertEqual(rejection_reasons(A,B),[])
    def test_missing_fields(self):
        for field in FIELDS:
            with self.subTest(field=field): self.assertIn('missing '+field,rejection_reasons(A,replace(B,**{field:''})))
    def test_different_fields(self):
        for field in FIELDS:
            with self.subTest(field=field): self.assertIn('different '+field,rejection_reasons(A,replace(B,**{field:'other'})))
    def test_shared_source(self): self.assertIn('shared source',rejection_reasons(A,A))
    def test_missing_source(self): self.assertIn('missing source',rejection_reasons(A,replace(B,source='')))
    def test_quality(self): self.assertIn('unestablished constant_quality',rejection_reasons(A,replace(B,constant_quality=False)))
    def test_divisible(self): self.assertIn('unestablished divisible_work',rejection_reasons(A,replace(B,divisible_work=False)))
    def test_no_approval(self): self.assertFalse(run()['causal_or_pooling_approval'])
