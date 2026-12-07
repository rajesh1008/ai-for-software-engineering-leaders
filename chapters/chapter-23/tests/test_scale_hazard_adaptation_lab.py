import unittest
from scale_hazard_adaptation_lab import DomainProfile, required_assurance_controls, run_reference_scenario


class TestScaleHazardAdaptationLab(unittest.TestCase):
    def test_small_studio_keeps_core_invariants_with_lightweight_ledger(self):
        out = run_reference_scenario()["oldcastle_40"]
        self.assertIn("NEVER_LIST_IN_CI", out)
        self.assertIn("LIGHTWEIGHT_WEEKLY_GIT_LEDGER", out)

    def test_embedded_requires_hil_and_zero_autonomous_actuation(self):
        out = run_reference_scenario()["embedded_hil"]
        self.assertIn("HARDWARE_IN_LOOP_VERIFICATION", out)
        self.assertIn("ZERO_AUTONOMOUS_ACTUATION", out)

    def test_public_sector_requires_wcag_and_audit_trail(self):
        out = run_reference_scenario()["public_sector"]
        self.assertIn("WCAG_22_ACCESSIBILITY_GATE", out)


if __name__ == "__main__":
    unittest.main()
