import unittest
from fractions import Fraction as F
from cohort_missingness_lab import Cell,estimate,compare,release_current,demo
class TestCohort(unittest.TestCase):
    def test_invalid_cells(self):
        for a in [('A',0,0,0),('A',1,2,0),('A',2,1,2),('A',2,1,-1),('',2,1,0),('A',True,1,0)]:
            with self.subTest(a=a),self.assertRaises(ValueError): Cell(*a)
    def test_roster_missing(self):
        with self.assertRaises(ValueError): estimate([Cell('A',1,1,0)],['A','B'])
    def test_roster_duplicate(self):
        with self.assertRaises(ValueError): estimate([Cell('A',1,1,0)]*2,['A'])
    def test_roster_duplicate_expected(self):
        with self.assertRaises(ValueError): estimate([Cell('A',1,1,0)],['A','A'])
    def test_no_observation(self):
        r=estimate([Cell('A',5,0,0)],['A']); self.assertIsNone(r['observed_rate']); self.assertEqual((r['lower'],r['upper']),(0,1))
    def test_complete_bounds(self):
        r=estimate([Cell('A',5,5,1)],['A']); self.assertEqual((r['lower'],r['upper']),(F(1,5),F(1,5)))
    def test_missing_bounds(self):
        r=estimate([Cell('A',10,4,2)],['A']); self.assertEqual((r['lower'],r['upper']),(F(1,5),F(4,5)))
    def test_both_periods_missing(self):
        r=compare([Cell('A',10,8,1)],[Cell('A',10,5,2)],['A']); self.assertEqual((r['lower_change'],r['upper_change']),(F(-1,10),F(6,10)))
    def test_missing_no_equal_team(self): self.assertIsNone(demo()['incomplete_change']['equal_team_change'])
    def test_simpson(self):
        r=demo()['complete_change']; self.assertAlmostEqual(r['lower_change'],.14); self.assertAlmostEqual(r['equal_team_change'],-.02); self.assertAlmostEqual(r['fixed_baseline_weight_change'],-.02)
    def test_release_valid(self): self.assertTrue(release_current({'x':1},{'x':1},set()))
    def test_release_empty(self): self.assertFalse(release_current({}, {},set()))
    def test_release_stale(self): self.assertFalse(release_current({'x':1},{'x':2},set()))
    def test_release_revoked(self): self.assertFalse(release_current({'x':1},{'x':1},{'x'}))
    def test_release_missing(self): self.assertFalse(release_current({'x':1},{},set()))
