import unittest
from regulatory_crosswalk_lab import ControlMapping, audit_compliance_crosswalk, run_reference_scenario


class TestRegulatoryCrosswalkLab(unittest.TestCase):
    def test_stale_binding_control_blocks_audit_readiness(self):
        out = run_reference_scenario()
        self.assertFalse(out["audit_ready"])
        self.assertEqual(out["stale_controls"], ["CTRL-STALE-01"])
        self.assertEqual(out["binding_law_count"], 3)
        self.assertEqual(out["voluntary_guidance_count"], 1)

    def test_fresh_tested_controls_pass(self):
        rows = [ControlMapping("C1", True, "Law", "test_ok", 10), ControlMapping("C2", False, "NIST", "test_g", 20)]
        self.assertTrue(audit_compliance_crosswalk(rows)["audit_ready"])


if __name__ == "__main__":
    unittest.main()
