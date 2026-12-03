import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from runtime_acceptance_lab import *

class RuntimeTests(unittest.TestCase):
    def setUp(self): self.a=Action('verify-fixture','candidate_worker_c069.py','rev',8,3)
    def test_valid(self): self.assertEqual(admit(self.a,PROFILE,'rev'),'eligible')
    def test_network(self): self.assertEqual(admit(self.a,replace(PROFILE,network='public'),'rev'),'escalate-profile')
    def test_credentials(self): self.assertEqual(admit(self.a,replace(PROFILE,credentials=True),'rev'),'escalate-profile')
    def test_generation(self): self.assertEqual(admit(replace(self.a,generation=7),PROFILE,'rev'),'escalate-stale')
    def test_revision(self): self.assertEqual(admit(self.a,PROFILE,'other'),'escalate-stale')
    def test_timeout(self): self.assertEqual(admit(replace(self.a,seconds=11),PROFILE,'rev'),'escalate-budget')
    def test_bool(self): self.assertEqual(admit(replace(self.a,seconds=True),PROFILE,'rev'),'escalate-budget')
    def test_shell(self): self.assertEqual(admit(replace(self.a,verb='shell'),PROFILE,'rev'),'deny-scope')
    def test_path(self): self.assertEqual(admit(replace(self.a,path='../candidate_worker_c069.py'),PROFILE,'rev'),'deny-scope')
    def test_write(self): self.assertEqual(admit(replace(self.a,verb='write-result',path='scratch/result.json'),PROFILE,'rev'),'eligible')
    def test_inclusive(self): self.assertEqual(verify_fixture('inclusive',candidate_id('inclusive'))['verdict'],'pass')
    def test_exclusive(self): self.assertEqual([x['case'] for x in verify_fixture('exclusive',candidate_id('exclusive'))['failures']],[30])
    def test_always(self): self.assertEqual([x['case'] for x in verify_fixture('always-allow',candidate_id('always-allow'))['failures']],[31,60])
    def test_mismatch(self):
        with self.assertRaises(ValueError): verify_fixture('exclusive',candidate_id('inclusive'))
    def test_checklist(self):
        cid=candidate_id('inclusive'); r=verify_fixture('inclusive',cid)
        self.assertEqual(checklist(r,cid,PROFILE,scope_ok=True,reviewer_authorised=True,unresolved=False),'eligible-for-human-review')
        self.assertEqual(checklist(r,cid,replace(PROFILE,generation=9),scope_ok=True,reviewer_authorised=True,unresolved=False),'withheld')
        self.assertEqual(checklist(r,cid,PROFILE,scope_ok=True,reviewer_authorised=True,unresolved=True),'withheld')
        self.assertEqual(checklist(r,cid,PROFILE,scope_ok=False,reviewer_authorised=True,unresolved=False),'withheld')
        self.assertEqual(checklist(r,cid,PROFILE,scope_ok=True,reviewer_authorised=False,unresolved=False),'withheld')

class SettlementTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory(); self.path=Path(self.tmp.name)/'db'; self.s=Settlement(self.path); self.s.init(10,8)
        self.addCleanup(self.tmp.cleanup); self.addCleanup(self.s.close)
    def test_reserve(self): self.assertEqual(self.s.reserve('a',6,8),'reserved'); self.assertEqual(self.s.balance()['available'],4)
    def test_concurrent_account(self):
        self.s.reserve('a',6,8); other=Settlement(self.path)
        try:
            with self.assertRaisesRegex(ValueError,'insufficient'): other.reserve('b',5,8)
        finally: other.close()
    def test_retry(self): self.s.reserve('a',6,8); self.assertEqual(self.s.reserve('a',6,8),'historical')
    def test_collision(self):
        self.s.reserve('a',6,8)
        with self.assertRaises(ValueError): self.s.reserve('a',5,8)
    def test_stale(self):
        with self.assertRaises(ValueError): self.s.reserve('a',6,7)
    def test_ambiguous(self): self.s.reserve('a',6,8); self.s.ambiguous('a'); self.assertEqual(self.s.balance()['held'],6)
    def test_untrusted(self):
        self.s.reserve('a',6,8)
        with self.assertRaises(ValueError): self.s.settle('a',2,'r',8)
        self.assertEqual(self.s.balance()['held'],6)
    def test_settle(self): self.s.reserve('a',6,8); self.assertEqual(self.s.settle('a',2,'r',8,trusted=True),'settled'); self.assertEqual(self.s.balance()['available'],8)
    def test_overrun(self):
        self.s.reserve('a',6,8); self.assertEqual(self.s.settle('a',11,'r',8,trusted=True),'overrun'); self.assertEqual(self.s.balance()['available'],-1)
        with self.assertRaises(ValueError): self.s.reserve('b',1,8)
    def test_exact_retry(self): self.s.reserve('a',6,8); self.s.settle('a',2,'r',8,trusted=True); self.assertEqual(self.s.settle('a',2,'r',8,trusted=True),'historical')
    def test_changed_retry(self):
        self.s.reserve('a',6,8); self.s.settle('a',2,'r',8,trusted=True)
        with self.assertRaises(ValueError): self.s.settle('a',3,'r',8,trusted=True)
    def test_reused_receipt(self):
        self.s.reserve('a',3,8); self.s.reserve('b',3,8); self.s.settle('a',2,'r',8,trusted=True)
        with self.assertRaises(ValueError): self.s.settle('b',2,'r',8,trusted=True)
    def test_wrong_generation(self):
        self.s.reserve('a',6,8)
        with self.assertRaises(ValueError): self.s.settle('a',2,'r',7,trusted=True)
    def test_no_ambiguous_after_settle(self):
        self.s.reserve('a',6,8); self.s.settle('a',2,'r',8,trusted=True)
        with self.assertRaises(ValueError): self.s.ambiguous('a')

if __name__=='__main__': unittest.main()
