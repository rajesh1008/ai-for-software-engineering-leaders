import unittest
from dataclasses import replace
from decimal import Decimal as D
from resource_observation_lab import fixture, snapshot, Observation

class ObservationTests(unittest.TestCase):
    def setUp(self): self.e,self.f,self.o=fixture()
    def run_at(self,d): return snapshot(self.e,self.f,self.o,d)
    def test_missing(self): self.assertEqual(self.run_at(5)['missing'],[('C','review')])
    def test_no_upper(self): self.assertIsNone(self.run_at(5)['resource_upper'])
    def test_late_outcome(self): self.assertEqual(self.run_at(5)['pending'],1)
    def test_range(self): self.assertEqual((self.run_at(8)['resource_lower'],self.run_at(8)['resource_upper']),(D(3740),D(4340)))
    def test_settlement(self): self.assertEqual(self.run_at(9)['resource_upper'],D(4040))
    def test_replay(self): self.assertEqual(self.run_at(8),snapshot(self.e[:-1],self.f,self.o,8))
    def test_duplicate(self): self.assertEqual(self.run_at(9),snapshot(self.e+self.e,self.f,self.o,9))
    def test_conflict(self):
        with self.assertRaises(ValueError): snapshot(self.e+[replace(self.e[0],upper=9)],self.f,self.o,9)
    def test_identity(self):
        with self.assertRaises(ValueError): snapshot(self.e[:-1]+[replace(self.e[-1],task='B')],self.f,self.o,9)
    def test_revision_gap(self):
        with self.assertRaises(ValueError): snapshot(self.e[:-1]+[replace(self.e[-1],version=3)],self.f,self.o,9)
    def test_negative(self):
        with self.assertRaises(ValueError): snapshot([replace(self.e[0],lower=-1)],self.f,self.o,9)
    def test_no_success(self): self.assertIsNone(self.run_at(0)['per_verified_lower'])
    def test_denominator(self): self.assertEqual(self.run_at(9)['per_verified_upper'],D(2020))
    def test_cash(self): self.assertEqual(self.run_at(9)['cash_upper'],D(290))
    def test_forecast(self): self.assertEqual(self.run_at(9)['forecast'],D(3900))
    def test_variance(self): self.assertEqual(self.run_at(9)['variance_upper'],D(140))
    def test_cohort(self):
        with self.assertRaises(ValueError): snapshot(self.e,self.f,{},9)
    def test_revision_time(self):
        with self.assertRaises(ValueError): snapshot(self.e[:-1]+[replace(self.e[-1],recorded=7)],self.f,self.o,9)
