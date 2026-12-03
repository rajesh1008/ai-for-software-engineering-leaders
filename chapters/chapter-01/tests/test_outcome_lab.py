from datetime import date
import unittest
from outcome_lab import D,S,Deployment,Suggestion,outcome,telemetry

class OutcomeTests(unittest.TestCase):
    def test_baseline(self):
        r=outcome(D,date(2026,11,1))
        self.assertEqual(r['before']['median_cycle_hours'],48)
        self.assertEqual(r['after']['median_cycle_hours'],44)
        self.assertEqual(r['before']['change_failure_rate'],0.25)
        self.assertEqual(r['after']['change_failure_rate'],0.5)
    def test_fanout_rejected(self):
        with self.assertRaisesRegex(ValueError,'duplicate deployment'):
            outcome(D+[D[0]],date(2026,11,1))
    def test_maturity(self):
        r=outcome(D,date(2026,10,8))
        self.assertEqual(r['after']['matured_deployments'],0)
        self.assertEqual(r['after']['excluded_immature'],4)
        self.assertIsNone(r['after']['change_failure_rate'])
    def test_missing_retention_preserved(self):
        self.assertEqual(telemetry(S,D),{'offered':7,'accepted':6,'retained':3,'removed':2,'unknown':1})
    def test_unmatched_change(self):
        with self.assertRaisesRegex(ValueError,'unmatched'):
            telemetry([Suggestion('x','missing',True,None)],D)
    def test_duplicate_suggestion(self):
        with self.assertRaisesRegex(ValueError,'duplicate suggestion'):
            telemetry(S+[S[0]],D)
    def test_impossible_state(self):
        with self.assertRaisesRegex(ValueError,'retention without acceptance'):
            telemetry([Suggestion('x','a1',False,True)],D)

if __name__=='__main__': unittest.main()
