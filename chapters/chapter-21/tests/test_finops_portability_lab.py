import unittest
from finops_portability_lab import DeploymentOption, cost_per_verified_outcome, run_reference_scenario


class TestFinopsPortabilityLab(unittest.TestCase):
    def test_managed_cheaper_at_low_volume_self_hosted_wins_at_high_volume(self):
        out = run_reference_scenario()
        self.assertLess(out["at_20k_tasks"]["managed_cpvo"], out["at_20k_tasks"]["self_hosted_cpvo"])
        self.assertLess(out["at_80k_tasks"]["self_hosted_cpvo"], out["at_80k_tasks"]["managed_cpvo"])

    def test_zero_verified_rate_returns_none(self):
        opt = DeploymentOption("Broken", 1000.0, 100.0, 0.0)
        self.assertIsNone(cost_per_verified_outcome(opt, 10000))


if __name__ == "__main__":
    unittest.main()
