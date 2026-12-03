import unittest
from dataclasses import replace
from opportunity_evidence_lab import Opportunity, Observation, assess, fixture, demo

class OpportunityEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.r,self.o=fixture()
        self.groups=('service-desk','field-operations')
    def run_assess(self, r=None,o=None,revision='v1',groups=None):
        return assess(self.r if r is None else r,self.o if o is None else o,revision,self.groups if groups is None else groups)
    def test_totals(self):
        self.assertEqual(demo()['all'],{'registered':12,'confirmed':6,'refuted':2,'unresolved':4,'lower':'1/2','upper':'5/6'})
    def test_desk(self):
        self.assertEqual(demo()['segments']['service-desk']['lower'],'5/8')
        self.assertEqual(demo()['segments']['service-desk']['upper'],'3/4')
    def test_field(self):
        self.assertEqual(demo()['segments']['field-operations']['lower'],'1/4')
        self.assertEqual(demo()['segments']['field-operations']['upper'],'1')
    def test_model_not_evidence(self):
        self.assertEqual(self.run_assess(o=self.o[:-1]),demo())
    def test_idempotent(self):
        self.assertEqual(self.run_assess(o=self.o+[self.o[0]]),demo())
    def test_conflicting_id(self):
        with self.assertRaises(ValueError): self.run_assess(o=self.o+[replace(self.o[0],disposition='refuted')])
    def test_multiple_current(self):
        with self.assertRaises(ValueError): self.run_assess(o=self.o+[replace(self.o[0],id='other')])
    def test_stale(self):
        self.assertEqual(self.run_assess(revision='v2')['all']['lower'],'0')
    def test_stale_upper(self):
        self.assertEqual(self.run_assess(revision='v2')['all']['upper'],'1')
    def test_unknown_opportunity(self):
        with self.assertRaises(ValueError): self.run_assess(o=self.o+[replace(self.o[0],id='x',opportunity='absent')])
    def test_duplicate_opportunity(self):
        with self.assertRaises(ValueError): self.run_assess(r=self.r+[self.r[0]])
    def test_missing_segment(self):
        with self.assertRaises(ValueError): self.run_assess(r=self.r[:8],o=[])
    def test_bad_segment(self):
        with self.assertRaises(ValueError): self.run_assess(r=self.r+[Opportunity('x','unregistered')])
    def test_duplicate_segment(self):
        with self.assertRaises(ValueError): self.run_assess(groups=self.groups+self.groups)
    def test_empty_source(self):
        with self.assertRaises(ValueError): self.run_assess(o=[replace(self.o[0],source='')])
    def test_bad_disposition(self):
        with self.assertRaises(ValueError): self.run_assess(o=[replace(self.o[0],disposition='guess')])
    def test_unreviewed(self):
        self.assertEqual(self.run_assess(o=[replace(self.o[0],independent=False)])['all']['unresolved'],12)
    def test_new_independent(self):
        a=self.run_assess(o=self.o+[Observation('R10','O10','v1','refuted','event-10','reviewer',True)])
        self.assertEqual(a['all']['upper'],'3/4')
    def test_order_invariance(self):
        self.assertEqual(self.run_assess(r=list(reversed(self.r)),o=list(reversed(self.o))),demo())
    def test_empty_revision(self):
        with self.assertRaises(ValueError): self.run_assess(revision='')
