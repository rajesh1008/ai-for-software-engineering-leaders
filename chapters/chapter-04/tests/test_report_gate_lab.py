import unittest
from report_gate_lab import evaluate, fixture

class ReportTests(unittest.TestCase):
    def setUp(self):
        self.p, self.e = fixture()
    def check(self):
        return evaluate(self.p, self.e)
    def test_ready(self):
        self.assertEqual(self.check()['intelligence']['disposition'], 'restricted-investigation-ready')
    def test_review_conflict(self):
        self.assertIn({'name':'ownership','status':'conflict'}, self.check()['review']['blockers'])
    def test_reference_missing(self):
        self.assertIn({'name':'reference_input','status':'missing'}, self.check()['modernisation']['blockers'])
    def test_no_production(self):
        self.assertTrue(all(not r['production_authority'] for r in self.check().values()))
    def test_production_claim(self):
        self.p['production_authority']=True
        with self.assertRaises(ValueError): self.check()
    def test_arc_missing(self):
        self.p['arcs'].pop()
        with self.assertRaises(ValueError): self.check()
    def test_arc_duplicate(self):
        self.p['arcs'][1]=self.p['arcs'][0]
        with self.assertRaises(ValueError): self.check()
    def test_condition_missing(self):
        self.p['arcs'][0]['conditions'].pop()
        with self.assertRaises(ValueError): self.check()
    def test_stale_revision(self):
        c=self.p['arcs'][1]['conditions'][0]; c.update(status='checked',revision=1)
        with self.assertRaises(ValueError): self.check()
    def test_partial_resolution(self):
        self.p['arcs'][1]['conditions'][0]['status']='checked'
        self.assertEqual(self.check()['review']['disposition'],'defer-or-restrict')
    def test_resolved_review(self):
        for c in self.p['arcs'][1]['conditions']: c['status']='checked'
        self.assertEqual(self.check()['review']['disposition'],'restricted-investigation-ready')
    def test_missing_evidence(self):
        del self.e[self.p['arcs'][0]['conditions'][0]['evidence_id']]
        with self.assertRaises(ValueError): self.check()
    def test_wrong_evidence(self):
        self.p['arcs'][0]['conditions'][0]['evidence_id']='review:ownership'
        with self.assertRaises(ValueError): self.check()
    def test_bad_status(self):
        self.p['arcs'][2]['conditions'][0]['status']='probably'
        with self.assertRaises(ValueError): self.check()
    def test_blank_comparator(self):
        self.p['arcs'][0]['comparator']=' '
        with self.assertRaises(ValueError): self.check()
