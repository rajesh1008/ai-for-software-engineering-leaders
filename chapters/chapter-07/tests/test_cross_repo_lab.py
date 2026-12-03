import tempfile, unittest
from pathlib import Path
from cross_repo_lab import *

class CrossRepoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.repos,cls.old,cls.new=fixture(Path(cls.tmp.name))
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def read(self,pins=None,req=REQUESTS,allowed=None,budget=500):
        return materialise(self.repos,pins or self.new,req,set(REQUESTS) if allowed is None else allowed,budget)
    def test_current(self): self.assertTrue(functional_accept(self.read()[1]))
    def test_old(self): self.assertFalse(functional_accept(self.read(self.old)[1]))
    def test_partial_provider(self): self.assertFalse(functional_accept(self.read(dict(self.old,returns=self.new['returns']))[1]))
    def test_partial_consumer(self): self.assertFalse(functional_accept(self.read(dict(self.old,checkout=self.new['checkout']))[1]))
    def test_pinned_not_head(self): self.assertEqual(json.loads(self.read(self.old)[1][REQUESTS[0]])['days'],60)
    def test_digest(self):
        m,d=self.read(); self.assertEqual(m['records'][0]['sha256'],digest(d[REQUESTS[0]]))
    def test_budget_exact(self): self.assertEqual(self.read(budget=self.read()[0]['total_bytes'])[0],self.read()[0])
    def test_budget_short(self):
        with self.assertRaises(Denied): self.read(budget=self.read()[0]['total_bytes']-1)
    def test_scope(self):
        with self.assertRaises(Denied): self.read(allowed={REQUESTS[0]})
    def test_duplicate(self):
        with self.assertRaises(Denied): self.read(req=REQUESTS+REQUESTS[:1])
    def test_head(self):
        with self.assertRaises(Denied): self.read(dict(self.new,returns='HEAD'))
    def test_missing_pin(self):
        with self.assertRaises(Denied): self.read({'returns':self.new['returns']})
    def test_missing_path(self):
        with self.assertRaises(Denied): self.read(req=[('returns','absent')],allowed={('returns','absent')})
    def test_traversal(self):
        with self.assertRaises(Denied): self.read(req=[('returns','../policy.json')],allowed={('returns','../policy.json')})
    def test_graph(self): self.assertEqual(affected({'pins':self.new,'edges':{'a':['b'],'b':['a']}},self.new,['a']),['a','b'])
    def test_stale_graph(self):
        with self.assertRaises(Denied): affected({'pins':self.old,'edges':{'a':[]}},self.new,['a'])
    def test_unknown_endpoint(self):
        with self.assertRaises(Denied): affected({'pins':self.new,'edges':{'a':['b']}},self.new,['a'])
    def test_unknown_change(self):
        with self.assertRaises(Denied): affected({'pins':self.new,'edges':{'a':[]}},self.new,['b'])
    def test_action(self): self.assertEqual(admit_action('test',{'test'},2,5,3),5)
    def test_network(self):
        with self.assertRaises(Denied): admit_action('network',{'test'},0,5,1)
    def test_overrun(self):
        with self.assertRaises(Denied): admit_action('test',{'test'},2,5,4)
    def test_negative(self):
        with self.assertRaises(Denied): admit_action('test',{'test'},2,5,-1)
