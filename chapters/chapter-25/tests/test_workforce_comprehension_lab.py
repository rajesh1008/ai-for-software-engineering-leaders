import unittest
from workforce_comprehension_lab import ModuleSuccession, assess_succession_health, run_reference_scenario


class TestWorkforceComprehensionLab(unittest.TestCase):
    def test_bus_factor_and_comprehension_erosion_detected(self):
        out = run_reference_scenario()
        self.assertFalse(out["healthy"])
        self.assertEqual(len(out["at_risk"]), 1)
        self.assertIn("COMPREHENSION_EROSION", out["at_risk"][0]["flags"])

    def test_balanced_apprenticeship_healthy(self):
        out = assess_succession_health([ModuleSuccession("core", 2, 2, 0.85)])
        self.assertTrue(out["healthy"])


if __name__ == "__main__":
    unittest.main()
