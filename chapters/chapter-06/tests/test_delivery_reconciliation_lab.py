import unittest
from dataclasses import replace
from delivery_reconciliation_lab import *

class TestCoverage(unittest.TestCase):
    def setUp(self):
        self.c=load_contracts(); self.rows=[{'arc':x['arc'],'field':x['field'],'status':'ready'} for x in self.c]
    def test_all_ready(self):
        self.assertEqual(set(dispositions(self.c,self.rows).values()),{'eligible_for_review'})
    def test_all_24_red_dependencies(self):
        for i,row in enumerate(self.rows):
            with self.subTest(field=row['field']):
                rows=[dict(x) for x in self.rows]; rows[i]['status']='red'
                self.assertEqual(dispositions(self.c,rows)[row['arc']+':full_readiness'],'withheld')
    def test_all_24_missing_dependencies(self):
        for i,row in enumerate(self.rows):
            with self.subTest(field=row['field']):
                self.assertEqual(dispositions(self.c,self.rows[:i]+self.rows[i+1:])[row['arc']+':full_readiness'],'unknown')
    def test_incomplete_contract(self):
        with self.assertRaises(ValueError): catalogue(self.c[:-1])
    def test_duplicate_contract(self):
        with self.assertRaises(ValueError): catalogue(self.c+[self.c[0]])
    def test_duplicate_row(self):
        with self.assertRaises(ValueError): dispositions(self.c,self.rows+[self.rows[0]])
    def test_unknown_field(self):
        with self.assertRaises(ValueError): dispositions(self.c,self.rows+[{'arc':'a','field':'b','status':'ready'}])
    def test_invalid_state(self):
        self.rows[0]['status']='green'
        with self.assertRaises(ValueError): dispositions(self.c,self.rows)
    def test_narrow_not_full(self):
        self.rows[1]['status']='unknown'; d=dispositions(self.c,self.rows)
        self.assertEqual(d['intelligence:change_inventory'],'eligible_for_review'); self.assertEqual(d['intelligence:full_readiness'],'unknown')
    def test_fixture(self):
        d=demo(); self.assertEqual(d['mapped_fields'],24); self.assertEqual(d['claim_states']['assistant:full_readiness'],'withheld')

class TestDelivery(unittest.TestCase):
    def setUp(self):
        self.r=Reservation('r','recipient','digest',False); self.d=Delivery(self.r); self.p=Receipt('r','recipient','digest','provider','accepted')
    def test_blind_retry(self):
        self.d.begin(); self.d.lost_response()
        with self.assertRaises(RuntimeError): self.d.begin()
    def test_idempotent_retry(self):
        d=Delivery(replace(self.r,idempotency_supported=True)); self.assertEqual(d.begin(),'r'); d.lost_response(); self.assertEqual(d.begin(),'r'); self.assertEqual(d.attempts,2)
    def test_acceptance(self):
        self.d.begin(); self.assertEqual(self.d.reconcile(self.p),'provider_accepted')
    def test_lost_then_confirmed(self):
        self.d.begin(); self.d.lost_response(); self.assertEqual(self.d.reconcile(self.p),'provider_accepted')
    def test_no_retry_after_accept(self):
        self.d.begin(); self.d.reconcile(self.p)
        with self.assertRaises(RuntimeError): self.d.begin()
    def test_wrong_identity(self):
        self.d.begin()
        for k in ('request','recipient','payload_digest'):
            with self.subTest(k=k), self.assertRaises(ValueError): self.d.reconcile(replace(self.p,**{k:'other'}))
    def test_explicit_nonapplication(self):
        self.d.begin(); self.d.lost_response(); self.d.reconcile(replace(self.p,state='confirmed_not_applied')); self.assertEqual(self.d.begin(),'r')
    def test_duplicate_receipt(self):
        self.d.begin(); self.d.reconcile(self.p); self.assertEqual(self.d.reconcile(self.p),'provider_accepted')
    def test_conflicting_receipt(self):
        self.d.begin(); self.d.reconcile(self.p)
        with self.assertRaises(RuntimeError): self.d.reconcile(replace(self.p,provider_id='other'))
    def test_no_pending_attempt(self):
        with self.assertRaises(RuntimeError): self.d.reconcile(self.p)
    def test_empty_provider(self):
        self.d.begin()
        with self.assertRaises(ValueError): self.d.reconcile(replace(self.p,provider_id=''))
    def test_unknown_provider_disposition(self):
        self.d.begin()
        with self.assertRaises(ValueError): self.d.reconcile(replace(self.p,state='read'))
    def test_no_loss_before_attempt(self):
        with self.assertRaises(RuntimeError): self.d.lost_response()
