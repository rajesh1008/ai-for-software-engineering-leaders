import unittest,tempfile
from pathlib import Path
from engineering_event_store import Store,event,demo,canonical
A='2026-11-03T00:00:00Z'; B='2026-11-08T00:00:00Z'; S='2026-11-01T00:00:00Z'; E='2026-12-01T00:00:00Z'
class EventTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.path=Path(self.tmp.name)/'db'; self.s=Store(self.path)
    def put(self,rows,offset=1,known=A):return self.s.ingest('harrowgate','release',offset,rows,known)
    def snap(self,known=A):return self.s.snapshot('harrowgate',S,E,known)
    def test_replay(self):d=demo();self.assertEqual(d['before'],d['replayed']);self.assertEqual(d['revised'][0]['status'],'failed')
    def test_dedup(self):self.assertEqual(self.put([event(),event()])['duplicates'],1);self.assertEqual(len(self.snap()),1)
    def test_conflict_atomic(self):
        with self.assertRaises(ValueError):self.put([event(),event(status='failed')])
        self.assertEqual(self.snap(),[]);self.put([event()])
    def test_scope(self):
        with self.assertRaises(ValueError):self.put([event(tenant='other')])
    def test_gap(self):
        with self.assertRaises(ValueError):self.put([event()],2)
    def test_persistent(self):self.put([event()]);self.s=Store(self.path);self.assertEqual(len(self.snap()),1)
    def test_revised_window(self):self.put([event()]);self.put([event(revision=2,event_time=E)],2,B);self.assertEqual(self.snap(B),[])
    def test_out_of_order_revision(self):self.put([event(revision=2,status='failed')]);self.put([event()],2,B);self.assertEqual(self.snap(B)[0]['revision'],2)
    def test_unmapped(self):self.put([event()]);self.assertEqual(self.snap()[0]['link_state'],'unmapped')
    def test_alias_late(self):self.put([event()]);self.s.alias('harrowgate','release','repo1','svc',S,E,B);self.assertIsNone(self.snap()[0]['service']);self.assertEqual(self.snap(B)[0]['service'],'svc')
    def test_alias_ambiguous(self):self.put([event()]);self.s.alias('harrowgate','release','repo1','a',S,E,A);self.s.alias('harrowgate','release','repo1','b','2026-11-02T00:00:00Z',E,A);self.assertEqual(self.snap()[0]['link_state'],'ambiguous')
    def test_tenant(self):self.put([event()]);self.assertEqual(self.s.snapshot('other',S,E,A),[])
    def test_schema(self):
        with self.assertRaises(ValueError):canonical(event(schema=99))
    def test_time(self):
        with self.assertRaises(ValueError):canonical(event(event_time='2026-11-02T09:00:00'))
    def test_status(self):
        with self.assertRaises(ValueError):canonical(event(status='unknown'))
    def test_unknown_field(self):
        with self.assertRaises(ValueError):canonical(dict(event(),secret='not accepted'))
    def test_equivalent_time(self):self.assertEqual(self.put([event(),event(event_time='2026-11-02T10:00:00+01:00')])['duplicates'],1)
    def test_corrected_alias(self):self.put([event()]);self.s.alias('harrowgate','release','repo1','a',S,E,A);self.s.alias('harrowgate','release','repo1','b',S,E,B);self.assertEqual(self.snap(B)[0]['service'],'b')
    def test_sources(self):self.put([event()]);self.s.ingest('harrowgate','other',1,[event(source='other')],A);self.assertEqual(len(self.snap()),2)
    def test_boundary(self):self.put([event(event_time=E)]);self.assertEqual(self.snap(),[])
