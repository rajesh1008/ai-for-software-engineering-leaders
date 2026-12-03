import unittest
from value_clock_lab import Project,cohort,fixture

class ValueClockTests(unittest.TestCase):
    def test_fixture(self):
        self.assertEqual(cohort(fixture(),90,60),{'counts':{'value':3,'cancelled':1,'open_at_horizon':4,'immature':2},'mature':8,'value_share':.375,'cancel_share':.125})
    def test_boundary(self):
        self.assertEqual(cohort([Project('A',0,'value',60)],60,60)['value_share'],1)
    def test_late(self):
        self.assertEqual(cohort([Project('A',0,'value',61)],90,60)['value_share'],0)
    def test_immature_early_success(self):
        self.assertIsNone(cohort([Project('A',50,'value',51)],60,60)['value_share'])
    def test_empty(self):
        self.assertIsNone(cohort([],90,60)['cancel_share'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): cohort([Project('A',0,'open')]*2,90,60)
    def test_future_start(self):
        with self.assertRaises(ValueError): cohort([Project('A',91,'open')],90,60)
    def test_future_event(self):
        with self.assertRaises(ValueError): cohort([Project('A',0,'value',91)],90,60)
    def test_event_before_start(self):
        with self.assertRaises(ValueError): cohort([Project('A',10,'cancelled',9)],90,60)
    def test_missing_event(self):
        with self.assertRaises(ValueError): cohort([Project('A',0,'value')],90,60)
    def test_open_event(self):
        with self.assertRaises(ValueError): cohort([Project('A',0,'open',20)],90,60)
    def test_invalid_event(self):
        with self.assertRaises(ValueError): cohort([Project('A',0,'paused')],90,60)
    def test_window(self):
        with self.assertRaises(ValueError): cohort([],90,0)
    def test_cancelled_not_value(self):
        self.assertEqual(cohort([Project('A',0,'cancelled',15)],90,60)['value_share'],0)
