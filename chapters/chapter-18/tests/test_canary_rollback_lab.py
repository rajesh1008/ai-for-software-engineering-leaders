import unittest
from canary_rollback_lab import CanaryMetrics, evaluate_canary_promotion, run_reference_scenario


class TestCanaryRollbackLab(unittest.TestCase):
    def test_healthy_verified_canary_promotes(self):
        self.assertEqual(run_reference_scenario()["healthy"]["decision"], "PROMOTE")

    def test_dispatch_without_readback_holds(self):
        out = run_reference_scenario()["dispatch_only_held"]
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("EFFECT_NOT_VERIFIED_ON_READBACK", out["reasons"])

    def test_error_spike_triggers_rollback(self):
        out = run_reference_scenario()["slo_breach_rollback"]
        self.assertEqual(out["decision"], "ROLLBACK")

    def test_incompatible_schema_blocks_promotion(self):
        out = evaluate_canary_promotion(CanaryMetrics(0.001, 0.001, 120, 300, False, True, True))
        self.assertEqual(out["decision"], "HOLD")
        self.assertIn("ROLLBACK_BROKEN_SCHEMA_INCOMPATIBLE", out["reasons"])


if __name__ == "__main__":
    unittest.main()
