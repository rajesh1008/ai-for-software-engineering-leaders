import unittest
from field_lab import fixture,check,authored_candidate,demo

class FieldTests(unittest.TestCase):
    def setUp(self): self.r=fixture()[0]; self.p=authored_candidate(self.r)
    def test_fixture_count(self): self.assertEqual(len({r['revision'] for r in fixture()}),20)
    def test_exact(self): self.assertEqual(set(check(self.r,self.p).values()),{'supported_exact_value'})
    def test_unknown(self):
        r=fixture()[3]; self.assertEqual(check(r,authored_candidate(r))['pipeline'],'appropriate_abstention')
    def test_unsupported(self):
        r=fixture()[3]; p=authored_candidate(r); p['pipeline']['value']='passed'; self.assertEqual(check(r,p)['pipeline'],'unsupported_value')
    def test_mismatch(self):
        self.p['pipeline']['value']='failed'; self.assertEqual(check(self.r,self.p)['pipeline'],'value_mismatch')
    def test_stale(self):
        self.p['pipeline']['revision']='old'; self.assertEqual(check(self.r,self.p)['pipeline'],'provenance_mismatch')
    def test_wrong_field(self):
        self.p['pipeline']['field']='review'; self.assertEqual(check(self.r,self.p)['pipeline'],'provenance_mismatch')
    def test_omission(self):
        self.p['pipeline']['value']=None; self.assertEqual(check(self.r,self.p)['pipeline'],'omission')
    def test_missing(self):
        del self.p['pipeline']; self.assertEqual(check(self.r,self.p)['pipeline'],'missing_output')
    def test_shape(self):
        self.p['pipeline']='passed'; self.assertEqual(check(self.r,self.p)['pipeline'],'invalid_shape')
    def test_extra(self):
        self.p['other']='x'
        with self.assertRaises(ValueError): check(self.r,self.p)
    def test_invalid_source(self):
        with self.assertRaises(ValueError): check({'revision':'x'},self.p)
    def test_demo(self):
        x=demo(); self.assertEqual(sum(x['counts'].values()),60); self.assertEqual(x['model_calls'],0); self.assertEqual(x['counts']['unsupported_value'],1)
