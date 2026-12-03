import sqlite3, unittest
from dataclasses import replace
from comparative_release_lab import *

class ComparisonTests(unittest.TestCase):
    def test_totals(self):
        x=compare(fixture(),{'A','B'}); self.assertEqual([x['periods'][p]['items'] for p in ('before','after')],[40,40]);self.assertEqual(x['periods']['after']['prs'],60)
    def test_missing_review(self): self.assertIsNone(compare(fixture(),{'A','B'})['periods']['after']['review_coverage'])
    def test_strategy(self): self.assertEqual(compare(fixture(),{'A','B'})['changed_strategy'],['A'])
    def test_noncausal(self): self.assertFalse(compare(fixture(),{'A','B'})['causal_claim'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): compare(fixture()+fixture()[:1],{'A','B'})
    def test_incomplete(self):
        with self.assertRaises(ValueError): compare(fixture()[:-1],{'A','B'})
    def test_invalid_review(self):
        with self.assertRaises(ValueError): compare([replace(fixture()[0],reviews=21)]+fixture()[1:],{'A','B'})
    def test_negative(self):
        with self.assertRaises(ValueError): compare([replace(fixture()[0],items=-1)]+fixture()[1:],{'A','B'})

class PromotionTests(unittest.TestCase):
    def setUp(self): self.db=sqlite3.connect(':memory:',isolation_level=None);setup(self.db)
    def tearDown(self): self.db.close()
    def call(self, **kw):
        args=dict(request='r',base='base1',candidate='c1',generation=1,policy='p1',tested='c1',approved='c1',authority=True);args.update(kw);return promote(self.db,**args)
    def test_apply(self): self.assertEqual(self.call(),'applied');self.assertEqual(self.db.execute('select head,generation from target').fetchone(),('c1',2))
    def test_retry(self): self.call();self.assertEqual(self.call(),'already_applied');self.assertEqual(self.db.execute('select count(*) from receipt').fetchone()[0],1)
    def test_conflict(self): self.call();self.assertEqual(self.call(candidate='c2',tested='c2',approved='c2'),'request_conflict')
    def test_wrong_test(self): self.assertEqual(self.call(tested='c0'),'denied')
    def test_wrong_approval(self): self.assertEqual(self.call(approved='c0'),'denied')
    def test_no_authority(self): self.assertEqual(self.call(authority=False),'denied')
    def test_stale_generation(self): self.assertEqual(self.call(generation=0),'stale')
    def test_stale_policy(self): self.assertEqual(self.call(policy='p0'),'stale')
    def test_competing_request(self): self.call();self.assertEqual(self.call(request='r2',candidate='c2',tested='c2',approved='c2'),'stale')
    def test_rollback(self):
        self.db.execute("CREATE TRIGGER fail_receipt BEFORE INSERT ON receipt BEGIN SELECT RAISE(ABORT,'injected'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.call()
        self.assertEqual(self.db.execute('select head,generation from target').fetchone(),('base1',1))
