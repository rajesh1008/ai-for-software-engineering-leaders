import unittest
from dataclasses import replace
from fractions import Fraction
from claim_revision_lab import *

class TestRevision(unittest.TestCase):
    def setUp(self): self.vendor=promote(BASE,VENDOR)
    def test_vendor(self): self.assertEqual(self.vendor.status,'vendor')
    def test_local(self): self.assertEqual(promote(self.vendor,LOCAL).status,'local_test')
    def test_inconclusive(self): self.assertEqual(promote(self.vendor,LOCAL).disposition,'inconclusive')
    def test_external(self):
        with self.assertRaisesRegex(ValueError,'external'): promote(self.vendor,replace(LOCAL,scope='OtherCo'))
    def test_revision(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,revision=2))
    def test_contract(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,contract='cycle-time'))
    def test_configuration(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,configuration='tool-v2'))
    def test_skip(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,target='production'))
    def test_stale(self):
        with self.assertRaises(ValueError): promote(self.vendor,VENDOR)
    def test_missing_reviewer(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,reviewer=' '))
    def test_empty_evidence(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,evidence=()))
    def test_duplicate_evidence(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,evidence=('a','a')))
    def test_backdated_cutoff(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,cutoff='2026-01-01'))
    def test_future_cutoff(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,cutoff='2026-04-01'))
    def test_bad_disposition(self):
        with self.assertRaises(ValueError): promote(self.vendor,replace(LOCAL,disposition='unassessed'))
    def test_routine(self): self.assertEqual(run()['routine_mix']['net'],'55')
    def test_difficult(self): self.assertEqual(run()['difficult_mix']['net'],'-85')
    def test_adverse(self): self.assertEqual(run()['adverse_mix']['net'],'-15')
    def test_zero(self):
        with self.assertRaises(ValueError): reweight((0,0,0,0),EFFECTS,0)
    def test_invalid_effect(self):
        with self.assertRaises(ValueError): reweight((1,1,1,1),(Fraction(2),)*4,0)
