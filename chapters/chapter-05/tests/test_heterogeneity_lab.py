import unittest
from fractions import Fraction as F
from heterogeneity_lab import Cell,Segment,standardise,interaction_bounds,fixture

class HeterogeneityTests(unittest.TestCase):
    def test_no_missing(self): self.assertEqual(Cell(10,7,3).bounds(),(F(7,10),)*2)
    def test_all_missing(self): self.assertEqual(Cell(10,0,0).bounds(),(0,1))
    def test_invalid_counts(self):
        for x in [(0,0,0),(10,8,3),(10,-1,2),(True,0,0),(10,1.5,2)]:
            with self.subTest(x=x),self.assertRaises(ValueError): Cell(*x)
    def test_resolved_denominator(self): self.assertEqual(Cell(10,4,1).resolved_rate(),F(4,5))
    def test_no_resolved(self):
        with self.assertRaises(ValueError): Cell(10,0,0).resolved_rate()
    def test_sensitivity_endpoints(self):
        c=Cell(10,4,1); self.assertEqual((c.sensitivity(0),c.sensitivity(1)),c.bounds())
    def test_sensitivity_invalid(self):
        with self.assertRaises(ValueError): Cell(10,4,1).sensitivity(F(11,10))
    def test_routine(self): self.assertEqual(fixture()['segments']['routine']['bounds'],(F(1,5),F(17,50)))
    def test_consequential(self): self.assertEqual(fixture()['segments']['consequential']['bounds'],(F(-6,25),0))
    def test_pilot(self): self.assertEqual(fixture()['pilot'],(F(14,125),F(34,125)))
    def test_target(self): self.assertEqual(fixture()['target'],(F(-19,125),F(17,250)))
    def test_interaction(self): self.assertEqual(fixture()['interaction'],(F(1,5),F(29,50)))
    def test_unsupported_target(self):
        with self.assertRaises(ValueError): standardise({}, {'new':1})
    def test_weights_sum(self):
        s={'a':Segment(Cell(1,1,0),Cell(1,1,0))}
        with self.assertRaises(ValueError): standardise(s,{'a':F(1,2)})
    def test_negative_weights(self):
        s={k:Segment(Cell(1,1,0),Cell(1,1,0)) for k in ('a','b')}
        with self.assertRaises(ValueError): standardise(s,{'a':2,'b':-1})
    def test_sensitivity_inside_bounds(self):
        s=Segment(Cell(10,4,1),Cell(10,6,1)); lo,hi=s.bounds()
        for a in (0,F(1,2),1):
            for b in (0,F(1,2),1): self.assertTrue(lo<=s.sensitivity(a,b)<=hi)
    def test_arm_swap(self):
        a,b=Cell(10,4,2),Cell(10,6,3); lo,hi=Segment(a,b).bounds()
        self.assertEqual(Segment(b,a).bounds(),(-hi,-lo))
    def test_complete_target(self):
        s={'a':Segment(Cell(10,4,6),Cell(10,8,2))}; self.assertEqual(standardise(s,{'a':1}),(F(2,5),)*2)
