import unittest
import tempfile
from pathlib import Path
from dataclasses import replace
from readiness_revision_lab import Register, fixture, repaired_observations, demo

class TestRevision(unittest.TestCase):
    def setUp(self):
        self.c,self.o,self.b,_=fixture(); self.r=Register(':memory:',self.c,self.o,self.b)
        self.addCleanup(self.r.close)
    def repair(self,o,**kwargs):
        g,_,_=self.r.state(); owner=next(x['accountable_role'] for x in self.c if x['field']==o.field)
        params=dict(generation=g,owner=owner,steward='independent-steward',checked=True);params.update(kwargs)
        return self.r.replace_observation(o,**params)
    def ready(self):
        for o in repaired_observations(): self.repair(o)
        return self.r.freeze()[0]
    def test_initial_counts(self): self.assertEqual(self.r.freeze()[1]['counts'],{'ready':18,'red':4,'unknown':2})
    def test_initial_denied(self):
        with self.assertRaises(PermissionError): self.r.approve(self.r.freeze()[0],'release-steward')
    def test_single_repair(self):
        self.repair(repaired_observations()[0]);self.assertFalse(self.r.freeze()[1]['eligible'])
    def test_both_repairs(self): self.ready();self.assertTrue(self.r.freeze()[1]['eligible'])
    def test_stale_repair(self):
        with self.assertRaises(PermissionError): self.repair(repaired_observations()[0],generation=0)
    def test_wrong_owner(self):
        with self.assertRaises(PermissionError): self.repair(repaired_observations()[0],owner='other')
    def test_self_approval(self):
        with self.assertRaises(PermissionError): self.repair(repaired_observations()[0],steward='repository owner')
    def test_wrong_binding(self):
        with self.assertRaises(ValueError): self.repair(replace(repaired_observations()[0],binding='wrong'))
        self.assertEqual(self.r.state()[0],1)
    def test_stale_source(self):
        with self.assertRaises(ValueError): self.repair(replace(repaired_observations()[0],event=540))
    def test_denied_source(self):
        with self.assertRaises(ValueError): self.repair(replace(repaired_observations()[0],entitled=False))
    def test_unapproved_reservation(self):
        with self.assertRaises(PermissionError): self.r.reserve('a',self.ready())
    def test_unauthorised_approval(self):
        with self.assertRaises(PermissionError): self.r.approve(self.ready(),'other')
    def test_approved_reservation(self):
        rid=self.ready(); self.r.approve(rid,'release-steward');self.assertEqual(self.r.reserve('a',rid),'reserved_not_delivered')
    def test_old_report_stale(self):
        rid=self.ready();self.r.approve(rid,'release-steward');self.r.advance_cutoff(2300)
        with self.assertRaises(PermissionError): self.r.reserve('a',rid)
    def test_historical_retry_only(self):
        rid=self.ready();self.r.approve(rid,'release-steward');self.r.reserve('a',rid);self.r.advance_cutoff(2300)
        self.assertEqual(self.r.reserve('a',rid),'historical_receipt_only')
    def test_collision(self):
        rid=self.ready();self.r.approve(rid,'release-steward');self.r.reserve('a',rid)
        with self.assertRaises(ValueError): self.r.reserve('a','wrong')
    def test_audience(self):
        with self.assertRaises(PermissionError): self.r.freeze('other')
    def test_cutoff(self):
        with self.assertRaises(ValueError): self.r.advance_cutoff(2100)
    def test_actual_reclassification(self):
        self.ready();self.r.advance_cutoff(2300); self.assertFalse(self.r.freeze()[1]['eligible'])
    def test_persisted_two_connections(self):
        with tempfile.TemporaryDirectory() as d:
            a=Register(Path(d)/'db',self.c,self.o,self.b); b=Register(Path(d)/'db',self.c,self.o,self.b)
            try:
                a.advance_cutoff(2300); self.assertEqual(b.state()[:2],(2,2300))
                with self.assertRaises(PermissionError): b.replace_observation(repaired_observations()[0],generation=1,owner='repository owner',steward='independent-steward',checked=True)
            finally: a.close();b.close()
    def test_demo(self): self.assertTrue(demo()['stale_release_denied'])
