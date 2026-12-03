import unittest
from datetime import date
from scoreboard_lab import D,S,REVIEWS,Review,scoreboard

class ScoreboardTests(unittest.TestCase):
    def evaluate(self,reviews=REVIEWS,as_of=date(2026,11,1),tc=None,rc=None):
        return scoreboard(D,S,reviews,as_of,{'after':True} if tc is None else tc,{'before':True,'after':True} if rc is None else rc)
    def test_join_without_fanout(self):
        s=self.evaluate();self.assertEqual(s['before']['review_minutes'],240);self.assertEqual(s['after']['review_minutes'],510);self.assertEqual(s['after']['matured_deployments'],4);self.assertEqual(s['after']['change_failure_rate'],.5)
    def test_coverage_not_zero(self):
        s=self.evaluate();self.assertIsNone(s['before']['suggestion_telemetry']);self.assertEqual(s['after']['suggestion_telemetry']['accepted'],6)
    def test_incomplete_review(self):
        self.assertIsNone(self.evaluate(rc={'after':False})['after']['review_minutes'])
    def test_immature(self):
        s=self.evaluate(as_of=date(2026,10,8));self.assertIsNone(s['after']['review_minutes']);self.assertIsNone(s['after']['suggestion_telemetry'])
    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,'duplicate review'):self.evaluate(REVIEWS+[REVIEWS[0]])
    def test_orphan(self):
        with self.assertRaisesRegex(ValueError,'invalid review'):self.evaluate(REVIEWS+[Review('x','missing',0)])
    def test_negative(self):
        with self.assertRaisesRegex(ValueError,'invalid review'):self.evaluate(REVIEWS+[Review('x','a1',-1)])
    def test_bad_coverage(self):
        with self.assertRaisesRegex(ValueError,'invalid coverage flag'):self.evaluate(tc={'after':1})
