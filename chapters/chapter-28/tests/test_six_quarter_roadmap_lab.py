import unittest
from six_quarter_roadmap_lab import QuarterSnapshot, evaluate_tranche_release, run_reference_scenario


class TestSixQuarterRoadmapLab(unittest.TestCase):
    def test_six_quarter_trajectory_earns_next_tranche(self):
        out = run_reference_scenario()
        self.assertTrue(out["next_tranche_admitted"])
        self.assertEqual(out["lead_time_delta_h"], -17.0)
        self.assertEqual(out["cfr_delta_pp"], -13.1)

    def test_open_gate_refusal_holds_tranche(self):
        out = evaluate_tranche_release([QuarterSnapshot("Q1", 40.0, 9.0, 8.0, 100.0, 1)])
        self.assertFalse(out["next_tranche_admitted"])


if __name__ == "__main__":
    unittest.main()
