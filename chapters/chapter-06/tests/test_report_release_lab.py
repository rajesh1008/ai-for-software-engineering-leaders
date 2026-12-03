import sqlite3, unittest
from dataclasses import replace
from report_release_lab import *

class ReportReleaseTests(unittest.TestCase):
    def setUp(self):
        self.expected,self.records,self.report=fixture(); self.db=sqlite3.connect(':memory:'); init(self.db)
    def tearDown(self): self.db.close()
    def run_release(self,group='abcde',request='A',**kwargs):
        return release(self.db,self.report,**request_args(self.report,group,request,**kwargs))
    def test_statuses(self): self.assertEqual({x['field']:x['status'] for x in self.report['rows']},{'change':'ready','reliability':'unknown','review':'red'})
    def test_order(self): self.assertEqual(reconcile(self.expected,list(reversed(self.records)),revision='r1',cutoff=20),self.report['rows'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): reconcile(self.expected,self.records+[self.records[0]],revision='r1',cutoff=20)
    def test_duplicate_receipt(self):
        with self.assertRaises(ValueError): reconcile(self.expected,[self.records[0],replace(self.records[1],receipt=self.records[0].receipt)],revision='r1',cutoff=20)
    def test_unexpected_source(self):
        with self.assertRaises(ValueError): reconcile(self.expected,[replace(self.records[0],source='alien')],revision='r1',cutoff=20)
    def test_missing(self): self.assertEqual(reconcile(self.expected,[],revision='r1',cutoff=20)[0]['status'],'unknown')
    def test_wrong_revision(self): self.assertEqual(reconcile(self.expected,[replace(self.records[0],revision='r0')],revision='r1',cutoff=20)[0]['status'],'red')
    def test_late_receipt_hidden(self): self.assertIsNone(self.report['rows'][1]['sources'][1]['receipt'])
    def test_cutoff(self): self.assertEqual(reconcile(self.expected,self.records,revision='r1',cutoff=22)[1]['status'],'ready')
    def test_projection(self): self.assertEqual([r['state'] for r in self.run_release()['claims']],['eligible_for_review','withheld','withheld'])
    def test_replay(self): self.assertEqual(self.run_release(),self.run_release()); self.assertEqual(self.db.execute('SELECT count(*) FROM releases').fetchone()[0],1)
    def test_collision(self):
        self.run_release()
        with self.assertRaises(ValueError): self.run_release('fghij')
    def test_history_missing(self):
        with self.assertRaises(PermissionError): self.run_release(history_complete=False)
    def test_policy(self):
        with self.assertRaises(PermissionError): self.run_release(policy='p2')
    def test_scope(self):
        with self.assertRaises(PermissionError): self.run_release(snapshot='s2')
    def test_wrong_approval(self):
        args=request_args(self.report,'abcde','A'); args['approval']['authority']='agent'
        with self.assertRaises(PermissionError): release(self.db,self.report,**args)
    def test_mutated_report(self):
        args=request_args(self.report,'abcde','A'); self.report['cutoff']=21
        with self.assertRaises(PermissionError): release(self.db,self.report,**args)
    def test_portfolio(self):
        self.run_release(); self.run_release('fghij','B')
        with self.assertRaises(PermissionError): self.run_release('abcdefghijk','C')
        self.assertEqual(self.db.execute('SELECT count(*) FROM releases').fetchone()[0],2)
    def test_changed_universe(self):
        self.run_release()
        with self.assertRaises(PermissionError): self.run_release('fghij','B',universe=tuple('abcdefghijkl'))
    def test_small(self):
        with self.assertRaises(PermissionError): self.run_release('abcd')
    def test_rollback(self):
        self.db.execute("CREATE TRIGGER bad BEFORE INSERT ON releases BEGIN SELECT RAISE(ABORT,'injected'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.run_release()
        self.assertEqual(self.db.execute('SELECT count(*) FROM releases').fetchone()[0],0)
    def test_no_internal_fields(self): self.assertEqual(set(self.run_release()),{'request','report_digest','policy','claims','status'})

if __name__=='__main__': unittest.main()
