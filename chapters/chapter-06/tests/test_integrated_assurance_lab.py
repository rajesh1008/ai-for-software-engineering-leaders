import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from integrated_assurance_lab import Chain, fixture, arc_states, demo, ARCS

class TestChain(unittest.TestCase):
    def setUp(self):
        self.c,self.o,self.b,self.artifact,self.trace=fixture()
        self.chain=Chain(':memory:',self.c,self.o,self.b)
        self.addCleanup(self.chain.close)
    def freeze(self): return self.chain.freeze_chain(self.artifact,self.trace)
    def test_demo(self):
        d=demo(); self.assertTrue(d['new_reservation_after_cutoff_denied']); self.assertFalse(d['external_delivery'])
    def test_initial(self): self.assertEqual(set(arc_states(self.chain.assess(self.chain.state()[2],2100)).values()),{'ready'})
    def test_mutated_artifact(self):
        with self.assertRaises(PermissionError): self.chain.freeze_chain(b'changed',self.trace)
    def test_wrong_head(self):
        with self.assertRaises(PermissionError): self.chain.freeze_chain(self.artifact,{**self.trace,'head':'old'})
    def test_wrong_review(self):
        with self.assertRaises(ValueError): self.chain.freeze_chain(self.artifact,{**self.trace,'review':replace(self.trace['review'],subject='old')})
    def test_wrong_scope(self):
        with self.assertRaises(PermissionError): self.chain.freeze_chain(self.artifact,{**self.trace,'scope':'elsewhere'})
    def test_wrong_policy(self):
        with self.assertRaises(PermissionError): self.chain.freeze_chain(self.artifact,{**self.trace,'policy':'old'})
    def test_wrong_audience(self):
        with self.assertRaises(PermissionError): self.chain.freeze_chain(self.artifact,self.trace,audience='other')
    def test_projection_minimal(self):
        _,p=self.freeze(); text=json.dumps(p)
        for forbidden in ['private/a','private/b','reviewer2','author1','observations','prompt']:
            self.assertNotIn(forbidden,text)
    def test_wrong_steward(self):
        rid,_=self.freeze()
        with self.assertRaises(PermissionError): self.chain.approve_chain(rid,'author1')
    def test_missing_approval(self):
        rid,_=self.freeze()
        with self.assertRaises(PermissionError): self.chain.reserve_chain('r',rid)
    def test_stale_approval(self):
        rid,_=self.freeze(); self.chain.advance_cutoff(2300)
        with self.assertRaises(PermissionError): self.chain.approve_chain(rid,'release-steward')
    def test_historical_retry(self):
        rid,_=self.freeze(); self.chain.approve_chain(rid,'release-steward'); self.chain.reserve_chain('r',rid); self.chain.advance_cutoff(2300)
        self.assertEqual(self.chain.reserve_chain('r',rid)['state'],'historical_receipt_only')
        with self.assertRaises(PermissionError): self.chain.reserve_chain('new',rid)
    def test_request_collision(self):
        rid,_=self.freeze(); self.chain.approve_chain(rid,'release-steward'); self.chain.reserve_chain('r',rid)
        with self.assertRaises(ValueError): self.chain.reserve_chain('r','other')
    def test_mutated_db_report(self):
        rid,_=self.freeze(); self.chain.approve_chain(rid,'release-steward')
        self.chain.db.execute('UPDATE chain_reports SET payload=? WHERE id=?',('{}',rid))
        with self.assertRaises(PermissionError): self.chain.reserve_chain('r',rid)
    def test_every_field_red_or_missing(self):
        for i,obs in enumerate(self.o):
            for missing in (False,True):
                with self.subTest(field=obs.field,missing=missing):
                    changed=self.o[:i]+([] if missing else [replace(obs,quality=False)])+self.o[i+1:]
                    x=Chain(':memory:',self.c,changed,self.b)
                    try:
                        states=arc_states(x.assess(x.state()[2],2100))
                        self.assertEqual(states[obs.arc],'unknown' if missing else 'red')
                        for arc in ARCS:
                            if arc!=obs.arc: self.assertEqual(states[arc],'ready')
                        if obs.arc=='review-test':
                            with self.assertRaises(PermissionError): x.freeze_chain(self.artifact,self.trace)
                    finally: x.close()
    def test_two_connections(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'chain.db'; a=Chain(path,self.c,self.o,self.b); b=Chain(path,self.c,self.o,self.b)
            try:
                rid,_=a.freeze_chain(self.artifact,self.trace); a.approve_chain(rid,'release-steward'); b.advance_cutoff(2300)
                with self.assertRaises(PermissionError): a.reserve_chain('r',rid)
            finally: a.close(); b.close()
