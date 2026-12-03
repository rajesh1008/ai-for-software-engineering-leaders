import unittest, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from retrieval_reservation_lab import *

class RetrievalTests(unittest.TestCase):
    def setUp(self): self.docs=fixture()
    def pack(self, keys=('spec','consumer'), gen=7): return assemble(list(keys),self.docs,{'spec','consumer'},gen)
    def test_precision(self): self.assertAlmostEqual(evaluate(['old','spec','consumer'],{'spec','consumer'},2)['precision'],.5)
    def test_recall(self): self.assertEqual(evaluate(['old','spec','consumer'],{'spec','consumer'},3)['recall'],1)
    def test_no_gold(self): self.assertIsNone(evaluate(['old'],[],1)['recall'])
    def test_empty(self): self.assertIsNone(evaluate([],['spec'],2)['precision'])
    def test_duplicate(self): self.assertRaises(ValueError,evaluate,['spec','spec'],['spec'],2)
    def test_bad_k(self): self.assertRaises(ValueError,evaluate,[],[],0)
    def test_ready(self): self.assertEqual(self.pack()[0],'ready')
    def test_missing(self): self.assertEqual(self.pack(['spec'])[0],'abstain-missing')
    def test_no_current(self):
        self.docs.pop('spec'); self.assertEqual(assemble(['old'],self.docs,[],7)[0],'abstain-authority')
    def test_conflict_even_if_unselected(self):
        self.docs['conflict']=Evidence('conflict','current','60 inclusive','conflict'); self.assertEqual(self.pack()[0],'abstain-authority')
    def test_unknown(self): self.assertRaises(ValueError,self.pack,['spec','private'])
    def test_duplicate_selected(self): self.assertRaises(ValueError,self.pack,['spec','spec'])
    def test_order(self): self.assertNotEqual(digest(self.pack()[1]),digest(self.pack(['consumer','spec'])[1]))
    def test_generation(self): self.assertNotEqual(digest(self.pack()[1]),digest(self.pack(gen=8)[1]))
    def test_text_change(self):
        before=digest(self.pack()[1]); self.docs['consumer']=Evidence('consumer','evidence','','Changed'); self.assertNotEqual(before,digest(self.pack()[1]))

class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'b.db'; self.a=Budget(self.path); self.a.init(5,'ctx')
    def tearDown(self): self.a.close(); self.tmp.cleanup()
    def test_retry(self):
        self.assertEqual(self.a.reserve('r','local-test',5,'ctx'),'reserved'); self.assertEqual(self.a.reserve('r','local-test',5,'ctx'),'historical')
    def test_conflict(self):
        self.a.reserve('r','local-test',2,'ctx'); self.assertRaises(ValueError,self.a.reserve,'r','local-test',3,'ctx')
    def test_permission(self): self.assertRaises(ValueError,self.a.reserve,'r','network',1,'ctx')
    def test_stale(self): self.assertRaises(ValueError,self.a.reserve,'r','local-test',1,'old')
    def test_bad_units(self):
        for units in (0,-1,True,1.5): self.assertRaises(ValueError,self.a.reserve,'r','local-test',units,'ctx')
    def test_concurrent(self):
        def attempt(r):
            b=Budget(self.path)
            try: return b.reserve(r,'local-test',3,'ctx')
            except ValueError as e: return str(e)
            finally: b.close()
        with ThreadPoolExecutor(2) as pool: results=list(pool.map(attempt,['a','b']))
        self.assertCountEqual(results,['reserved','budget exhausted'])
    def test_rollback(self):
        self.assertRaises(ValueError,self.a.reserve,'x','local-test',6,'ctx'); self.assertEqual(self.a.reserve('x','local-test',5,'ctx'),'reserved')
