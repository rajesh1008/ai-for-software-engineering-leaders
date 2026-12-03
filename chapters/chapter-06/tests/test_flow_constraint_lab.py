import unittest
from fractions import Fraction
from flow_constraint_lab import simulate, summary, inventory_area, mm1, demo, Day

class FlowTests(unittest.TestCase):
    def test_baseline(self): self.assertEqual(demo()['baseline']['verified'],30)
    def test_faster(self): self.assertEqual(demo()['faster_build']['verified'],50)
    def test_migration(self): self.assertEqual(demo()['faster_build']['review_queue'],30)
    def test_cap(self): self.assertEqual(demo()['faster_build_capped']['verified'],50)
    def test_external(self): self.assertEqual(demo()['faster_build_capped']['external'],25)
    def test_elevate(self): self.assertEqual(demo()['review_elevated']['verified'],70)
    def test_conservation(self):
        for b in range(1,5):
            for r in range(1,5):
                for cap in (None,1,3,8):
                    days=simulate((0,5,1,7,0),b,r,cap)
                    n=0; done=0
                    for d in days:
                        n+=d.demand; done+=d.verified
                        self.assertEqual(n,done+d.external+d.build_queue+d.review_queue)
                        if cap: self.assertLessEqual(d.build_queue+d.review_queue,cap)
    def test_no_demand(self): self.assertEqual(summary(simulate((0,0),1,1))['verified'],0)
    def test_bad_demand(self):
        for d in ((),(-1,),(True,),(1.2,)):
            with self.assertRaises(ValueError): simulate(d,1,1)
    def test_bad_capacity(self):
        for n in (0,-1,True,1.2):
            with self.assertRaises(ValueError): simulate((1,),n,1)
    def test_bad_cap(self):
        for n in (0,-1,True,1.2):
            with self.assertRaises(ValueError): simulate((1,),1,1,n)
    def test_bad_summary(self):
        with self.assertRaises(ValueError): summary([Day(1,1,0,0,0,0,0,0)])
    def test_window(self): self.assertEqual(inventory_area([(-2,2),(1,4),(3,8)],0,5),{'area':7,'mean_inventory':'7/5','completions':2})
    def test_empty_window(self): self.assertEqual(inventory_area([],0,10)['area'],0)
    def test_edges(self): self.assertEqual(inventory_area([(-2,0),(5,8),(1,1)],0,5)['area'],0)
    def test_invalid_window(self):
        with self.assertRaises(ValueError): inventory_area([],1,1)
    def test_invalid_interval(self):
        with self.assertRaises(ValueError): inventory_area([(2,1)],0,3)
    def test_mm1(self): self.assertEqual(mm1(Fraction(4),Fraction(5))['mean_system_time'],'1')
    def test_near_capacity(self): self.assertEqual(mm1(Fraction(49,10),Fraction(5))['mean_system_time'],'10')
    def test_unstable(self):
        with self.assertRaises(ValueError): mm1(Fraction(5),Fraction(5))
    def test_little(self):
        d=mm1(Fraction(3),Fraction(5)); self.assertEqual(Fraction(d['mean_inventory']),3*Fraction(d['mean_system_time']))
