import unittest
from acceptance_challenge import variant, request_lead_times
from scoreboard_lab import D

class AcceptanceChallengeTests(unittest.TestCase):
    def test_equal_cycle_medians(self):
        r = variant()
        self.assertEqual(r['before']['median_cycle_hours'], 48)
        self.assertEqual(r['after']['median_cycle_hours'], 48)
    def test_failure_and_acceptance_unchanged(self):
        r = variant()
        self.assertEqual(r['before']['change_failure_rate'], .25)
        self.assertEqual(r['after']['change_failure_rate'], .5)
        self.assertEqual(r['after']['suggestion_telemetry']['accepted'], 6)
        self.assertEqual(r['after']['suggestion_telemetry']['offered'], 7)
        self.assertIsNone(r['before']['suggestion_telemetry'])
    def test_original_immutable(self):
        self.assertEqual([d.cycle_hours for d in D if d.period == 'after'], [36,44,44,48])
        variant()
        self.assertEqual([d.cycle_hours for d in D if d.period == 'after'], [36,44,44,48])

    def test_request_lead_time_explicit(self):
        self.assertEqual(request_lead_times(), {"before": 96.0, "after": 96.0})
