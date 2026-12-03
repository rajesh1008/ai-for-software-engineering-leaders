import unittest
from dataclasses import replace
from record_contract_lab import Record,retrieve,strict_json,score_raw,selective_metrics,demo

class RecordContractTests(unittest.TestCase):
    def setUp(self):
        self.r=Record('H','repo','b','test','id',95,frozenset({'read'}),'passed',1)
        self.kw=dict(tenant='H',repository='repo',revision='b',kind='test',cutoff=100,max_age=20,scopes=frozenset({'read'}))
    def test_valid(self): self.assertEqual(retrieve([self.r],**self.kw),[self.r])
    def test_wrong_tenant(self): self.assertFalse(retrieve([replace(self.r,tenant='O')],**self.kw))
    def test_wrong_repo(self): self.assertFalse(retrieve([replace(self.r,repository='other')],**self.kw))
    def test_revision(self): self.assertFalse(retrieve([replace(self.r,revision='a')],**self.kw))
    def test_kind(self): self.assertFalse(retrieve([replace(self.r,kind='review')],**self.kw))
    def test_acl(self): self.assertFalse(retrieve([replace(self.r,scopes=frozenset({'admin'}))],**self.kw))
    def test_future(self): self.assertFalse(retrieve([replace(self.r,observed=101)],**self.kw))
    def test_stale(self): self.assertFalse(retrieve([replace(self.r,observed=79)],**self.kw))
    def test_inclusive_window(self): self.assertTrue(retrieve([replace(self.r,observed=80)],**self.kw))
    def test_duplicate(self):
        with self.assertRaises(ValueError): retrieve([self.r,self.r],**self.kw)
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): strict_json('{"a":{"x":1,"x":2}}')
    def test_nonfinite_json(self):
        with self.assertRaises(ValueError): strict_json('{"a":NaN}')
    def test_invalid_response(self): self.assertFalse(score_raw({'revision':'b','pipeline':'failed','review':None,'incident':None},'not json')['parse_valid'])
    def test_demo(self): self.assertEqual(demo()['retrieved'],['valid'])
    def test_separate_scores(self): self.assertEqual((demo()['scores']['summary']['value_matches'],demo()['scores']['summary']['provenance_matches']),(1,0))
    def test_abstention(self): self.assertEqual(demo()['scores']['unknowns']['abstentions'],1)
    def test_empty_coverage(self): self.assertIsNone(demo()['thresholds']['1']['selective_error'])
    def test_threshold(self): self.assertEqual(demo()['thresholds']['0.8']['accepted'],4)
    def test_invalid_threshold(self):
        with self.assertRaises(ValueError): selective_metrics([(.5,1)],1.1)
    def test_invalid_label(self):
        with self.assertRaises(ValueError): selective_metrics([(.5,2)],.5)
