import unittest
from agentops_handover_lab import HandoverReadinessPack, evaluate_handover_acceptance, run_reference_scenario


class TestAgentopsHandoverLab(unittest.TestCase):
    def test_premature_handover_rejected_and_day90_accepted(self):
        out = run_reference_scenario()
        self.assertFalse(out["premature_handover"][0])
        self.assertIn("KILL_SWITCH_DRILL_MISSING", out["premature_handover"][1])
        self.assertTrue(out["day90_ready"][0])


if __name__ == "__main__":
    unittest.main()
