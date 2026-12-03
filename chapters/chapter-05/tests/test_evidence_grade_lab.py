import unittest
from dataclasses import replace
from fractions import Fraction
from evidence_grade_lab import FIXTURE, audit, ratio, comparable

class TestEvidence(unittest.TestCase):
    def test_inventory(self): self.assertEqual(len(audit(FIXTURE)['claims']),12)
    def test_unique(self): self.assertEqual(audit(FIXTURE)['unique_sources'],10)
    def test_shared(self): self.assertEqual(audit(FIXTURE)['repeated_sources'],{'survey-A':['C01','C02','C03']})
    def test_user_ratio(self): self.assertEqual(ratio(FIXTURE[0]),Fraction(1,2))
    def test_respondent_ratio(self): self.assertEqual(ratio(FIXTURE[1]),Fraction(3,10))
    def test_population(self): self.assertFalse(comparable(FIXTURE[0],FIXTURE[1]))
    def test_source_dependence(self): self.assertFalse(comparable(FIXTURE[0],FIXTURE[0]))
    def test_construct(self): self.assertFalse(comparable(FIXTURE[0],replace(FIXTURE[0],source='another',construct='speed')))
    def test_matching(self): self.assertTrue(comparable(FIXTURE[0],replace(FIXTURE[0],source='another')))
    def test_no_counts(self): self.assertIsNone(ratio(FIXTURE[3]))
    def test_missing(self):
        with self.assertRaises(ValueError): audit(FIXTURE[:-1])
    def test_duplicate(self):
        with self.assertRaises(ValueError): audit(FIXTURE[:-1]+(FIXTURE[0],))
    def test_zero_denominator(self):
        with self.assertRaises(ValueError): ratio(replace(FIXTURE[0],denominator=0))
    def test_bad_numerator(self):
        with self.assertRaises(ValueError): ratio(replace(FIXTURE[0],numerator=61))
    def test_partial_counts(self):
        with self.assertRaises(ValueError): ratio(replace(FIXTURE[0],numerator=None))
    def test_invalid_grade(self):
        with self.assertRaises(ValueError): audit((replace(FIXTURE[0],grade='F'),)+FIXTURE[1:])
    def test_blank_source(self):
        with self.assertRaises(ValueError): audit((replace(FIXTURE[0],source=''),)+FIXTURE[1:])
