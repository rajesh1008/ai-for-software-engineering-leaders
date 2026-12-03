import unittest
from flow_lab import Review,queue,capacity,fixture
class FlowTests(unittest.TestCase):
    def test_smooth(self):
        q=fixture()['smooth']; self.assertEqual((q['completed'],q['mean_projected_wait'],q['busy_fraction']),(10,0,.75))
    def test_burst(self):
        q=fixture()['burst']; self.assertEqual((q['completed'],q['mean_projected_wait'],q['busy_fraction']),(10,6.75,.75))
    def test_overload(self):
        q=fixture()['overload']; self.assertEqual((q['completed'],q['open_at_cut'],q['drain_at']),(13,7,30))
    def test_boundary(self): self.assertEqual(queue([Review('a',0,2)],2)['completed'],1)
    def test_empty(self): self.assertIsNone(queue([],2)['mean_projected_wait'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): queue([Review('a',0,1),Review('a',1,1)],2)
    def test_invalid(self):
        for r in [Review('a',2,1),Review('a',0,0),Review('a',float('nan'),1)]:
            with self.assertRaises(ValueError): queue([r],2)
    def test_capacity(self): self.assertEqual(fixture()['capacity']['0.6']['net_economic_value'],0)
    def test_missing_category(self):
        with self.assertRaises(ValueError): capacity({}, {},.5,100,10)
    def test_negative_hours(self):
        b=dict(creation=1,verification=0,coordination=0,other=0);a=dict(b,creation=2)
        self.assertEqual(capacity(b,a,0,100,0)['net_economic_value'],-100)
    def test_invalid_factor(self):
        b=dict(creation=1,verification=0,coordination=0,other=0)
        with self.assertRaises(ValueError): capacity(b,b,1.1,100,0)
