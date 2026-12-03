import unittest, sqlite3, tempfile, concurrent.futures
from pathlib import Path
from dataclasses import replace
from action_contract_lab import *
class ActionTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:'); initialise(self.db)
        self.args=dict(caller='worker',grants=GRANTS,policy='policy-1',now=10)
    def tearDown(self): self.db.close()
    def run_action(self,p=P,a=None,**kw): return execute(self.db,p,approval(p) if a is None else a,**(self.args|kw))
    def revision(self): return self.db.execute('SELECT revision FROM target').fetchone()[0]
    def test_commit(self): self.assertEqual(self.run_action()['revision'],8)
    def test_replay(self):
        self.run_action(); self.assertEqual(self.run_action()['status'],'replayed_receipt'); self.assertEqual(self.revision(),8)
    def test_conflict(self):
        self.run_action()
        with self.assertRaisesRegex(Denied,'key conflict'): self.run_action(replace(P,label='triaged'))
    def test_principal(self):
        with self.assertRaisesRegex(Denied,'capability'): self.run_action(caller='other')
    def test_grants(self):
        with self.assertRaisesRegex(Denied,'capability'): self.run_action(grants=set())
    def test_tenant(self):
        with self.assertRaisesRegex(Denied,'capability'): self.run_action(replace(P,tenant='other'))
    def test_policy(self):
        with self.assertRaisesRegex(Denied,'policy'): self.run_action(policy='policy-2')
    def test_label(self):
        with self.assertRaisesRegex(Denied,'policy'): self.run_action(replace(P,label='approved'))
    def test_digest(self):
        with self.assertRaisesRegex(Denied,'approval'): self.run_action(replace(P,label='triaged'),approval())
    def test_expired(self):
        with self.assertRaisesRegex(Denied,'approval'): self.run_action(now=100)
    def test_self_approval(self):
        with self.assertRaisesRegex(Denied,'approval'): self.run_action(a=Approval(P.digest(),'worker',100))
    def test_stale(self):
        with self.assertRaisesRegex(Denied,'revision precondition'): self.run_action(replace(P,revision=6))
    def test_lost_response(self):
        with self.assertRaises(LostResponse): self.run_action(lose_response=True)
        self.assertTrue(readback(self.db,P,caller='worker',read_grants=READ)['still_current'])
        self.assertEqual(self.run_action()['status'],'replayed_receipt'); self.assertEqual(self.revision(),8)
    def test_abort(self):
        with self.assertRaisesRegex(RuntimeError,'rollback'): self.run_action(abort_before_commit=True)
        self.assertEqual(self.revision(),7); self.assertEqual(readback(self.db,P,caller='worker',read_grants=READ)['status'],'no_receipt')
    def test_read_denied(self):
        with self.assertRaisesRegex(Denied,'read capability'): readback(self.db,P,caller='worker',read_grants=set())
    def test_superseded(self):
        self.run_action(); self.run_action(replace(P,key='second',revision=8,label='triaged'))
        r=readback(self.db,P,caller='worker',read_grants=READ); self.assertFalse(r['still_current']); self.assertEqual(r['receipt_revision'],8); self.assertEqual(r['current_revision'],9)
    def test_replay_revoked(self):
        self.run_action()
        with self.assertRaisesRegex(Denied,'capability'): self.run_action(grants=set())
    def test_two_connections(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'fixture.db'
            with sqlite3.connect(path) as db: initialise(db)
            def attempt(p):
                db=sqlite3.connect(path)
                try: return execute(db,p,approval(p),**self.args)['status']
                except Denied as e: return str(e)
                finally: db.close()
            with concurrent.futures.ThreadPoolExecutor(2) as pool: results=list(pool.map(attempt,[P,replace(P,key='other')]))
            self.assertCountEqual(results,['committed','revision precondition'])
            with sqlite3.connect(path) as db: self.assertEqual(db.execute('SELECT count(*) FROM receipt').fetchone()[0],1)
if __name__=='__main__': unittest.main()
