import unittest
from dataclasses import replace
from assurance_projection_lab import evaluate, project, fixture, demo

class AssuranceTests(unittest.TestCase):
    def setUp(self):
        self.c,self.o,self.b,self.d=fixture()
    def run_report(self, o=None, c=None, b=None):
        return evaluate(self.c if c is None else c,self.o if o is None else o,cutoff=2100,scope='demo',bindings=self.b if b is None else b)
    def status(self, field, report=None):
        return next(r['status'] for r in (self.run_report() if report is None else report) if r['field']==field)
    def test_inventory(self): self.assertEqual(len(self.run_report()),24)
    def test_counts(self): self.assertEqual(demo()['counts'],{'ready':18,'unknown':2,'red':4})
    def test_missing(self): self.assertEqual(self.status('incident_verdict'),'unknown')
    def test_unknown_quality(self): self.assertEqual(self.status('review_event'),'unknown')
    def test_stale(self): self.assertEqual(self.status('scheduler_dependency'),'red')
    def test_wrong_binding(self): self.assertEqual(self.status('test_receipt'),'red')
    def test_entitlement(self): self.assertEqual(self.status('entitlement_decision'),'red')
    def test_secret(self): self.assertEqual(self.status('secret_scan'),'red')
    def test_duplicate(self):
        with self.assertRaises(ValueError): self.run_report(self.o+[self.o[0]])
    def test_duplicate_contract(self):
        with self.assertRaises(ValueError): self.run_report(c=self.c+[self.c[0]])
    def test_wrong_scope(self): self.assertEqual(self.status('change_id',self.run_report([replace(self.o[0],scope='other')]+self.o[1:])),'red')
    def test_future(self): self.assertEqual(self.status('change_id',self.run_report([replace(self.o[0],observed=2101)]+self.o[1:])),'red')
    def test_missing_binding(self): self.assertEqual(self.status('change_id',self.run_report(b={})), 'unknown')
    def test_denied_audience(self):
        with self.assertRaises(PermissionError): project(self.run_report(),self.d,audience='wrong',allowed_audiences={'right'},release_approved=True)
    def test_unapproved(self):
        with self.assertRaises(PermissionError): project(self.run_report(),self.d,audience='right',allowed_audiences={'right'},release_approved=False)
    def test_projection(self):
        p=demo()['client_projection']; self.assertEqual(sum(x['state']=='eligible_for_review' for x in p),1); self.assertTrue(all(set(x)=={'claim_id','state'} for x in p))
    def test_absent_dependency(self):
        p=project([],{'c':[('a','b')]},audience='right',allowed_audiences={'right'},release_approved=True); self.assertEqual(p[0]['state'],'withheld')
    def test_empty_dependency(self):
        with self.assertRaises(ValueError): project([],{'c':[]},audience='right',allowed_audiences={'right'},release_approved=True)
