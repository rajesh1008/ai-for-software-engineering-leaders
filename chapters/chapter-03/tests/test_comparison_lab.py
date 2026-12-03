import unittest
from comparison_lab import demo, score, paired, reconcile_labels, key_inventory
from field_lab import fixture, authored_candidate

class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.r=fixture(); self.d={r['revision']:authored_candidate(r) for r in self.r}
    def test_denominator(self):
        s,_=score(self.r,self.d); self.assertEqual((s['opportunities'],s['known'],s['unknown']),(60,43,17))
    def test_perfect(self):
        s,_=score(self.r,self.d); self.assertEqual(s['fully_resolved'],60)
    def test_missing_response(self):
        del self.d[self.r[0]['revision']]; s,_=score(self.r,self.d); self.assertEqual(s['counts']['missing'],3)
    def test_missing_field(self):
        del self.d[self.r[0]['revision']]['pipeline']; s,_=score(self.r,self.d); self.assertEqual(s['counts']['missing'],1)
    def test_wrong_provenance(self):
        self.d[self.r[0]['revision']]['pipeline']['revision']='other'; s,_=score(self.r,self.d); self.assertEqual(s['value_correct'],43); self.assertEqual(s['supported'],42)
    def test_invented(self):
        self.d['fictional-rev-04']['pipeline']['value']='passed'; s,_=score(self.r,self.d); self.assertEqual(s['counts']['invented'],1)
    def test_duplicate_inventory(self):
        with self.assertRaises(ValueError): key_inventory(self.r+[self.r[0]])
    def test_unexpected_revision(self):
        with self.assertRaises(ValueError): score(self.r,{'other':{}})
    def test_unexpected_field(self):
        self.d[self.r[0]['revision']]['other']={}
        with self.assertRaises(ValueError): score(self.r,self.d)
    def test_invalid_shape(self):
        self.d[self.r[0]['revision']]['pipeline']='passed'; s,_=score(self.r,self.d); self.assertEqual(s['counts']['invalid'],1)
    def test_unmatched_pairs(self):
        with self.assertRaises(ValueError): paired({('a','b'):'supported'},{})
    def test_pair_conservation(self):
        self.assertEqual(sum(demo()['paired_B_C'].values()),60)
    def test_disagreement(self):
        self.assertEqual(demo()['annotation_reconciliation']['disagreements'],[['fictional-rev-04','pipeline']])
    def test_missing_label(self):
        self.assertEqual(demo()['annotation_reconciliation']['missing'],[['fictional-rev-12','pipeline']])
    def test_empty_responses(self):
        s,_=score(self.r,{}); self.assertEqual(s['counts']['missing'],60)
    def test_no_model_calls(self):
        self.assertEqual(demo()['model_calls'],0)
