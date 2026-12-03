import unittest
from dataclasses import replace
from fractions import Fraction
from quarter_claim_lab import ROWS, compare, local_stamp

class QuarterTests(unittest.TestCase):
    def test_cycle(self): self.assertEqual(compare(ROWS)['cycle_reduction'],Fraction(9,100))
    def test_cfr_delta(self): self.assertEqual(compare(ROWS)['cfr_delta'],Fraction(21,1000))
    def test_counts(self): self.assertEqual(compare(ROWS)['followup']['failures'],497)
    def test_base(self): self.assertEqual(compare(ROWS)['baseline']['failures'],350)
    def test_no_causal(self): self.assertIsNone(compare(ROWS)['causal_effect'])
    def test_no_throughput(self): self.assertIsNone(compare(ROWS)['throughput_effect'])
    def test_missing(self):
        with self.assertRaises(ValueError): compare(ROWS[:-1])
    def test_duplicate(self):
        with self.assertRaises(ValueError): compare(ROWS+(ROWS[0],))
    def test_external(self): self.assertEqual(local_stamp('Other','production'),'claimed')
    def test_bad_stage(self):
        with self.assertRaises(ValueError): local_stamp('Harrowgate','success')
    def test_negative(self):
        with self.assertRaises(ValueError): compare((replace(ROWS[0],failures=-1),)+ROWS[1:])
    def test_zero(self):
        with self.assertRaises(ValueError): compare((replace(ROWS[0],prs=0),)+ROWS[1:])
    def test_weight(self):
        rows=(replace(ROWS[0],deployments=1000),)+ROWS[1:]
        self.assertEqual(compare(rows)['cfr_baseline'],Fraction(350,7500))
