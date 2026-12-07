import unittest
from five_gates_policy_lab import (
    GateEvidencePack, WorkflowStep, evaluate_gate_admission, classify_ai_share, check_never_list, run_reference_scenario
)


class TestFiveGatesPolicyLab(unittest.TestCase):
    def test_valid_production_pack_admitted(self):
        pack = GateEvidencePack("ARC-1", "PRODUCTION", "Josh Treadwell", False, True, True, True, True, True)
        ok, reasons = evaluate_gate_admission(pack)
        self.assertTrue(ok)
        self.assertEqual(reasons, [])

    def test_committee_or_vendor_rejected(self):
        pack = GateEvidencePack("ARC-2", "INTENT", "Vanessa, Daniel", True, True, False, False, False, False)
        ok, reasons = evaluate_gate_admission(pack)
        self.assertFalse(ok)
        self.assertIn("REQUIRES_SINGLE_NAMED_EXECUTIVE", reasons)
        self.assertIn("VENDOR_CANNOT_BE_ACCOUNTABLE_EXECUTIVE", reasons)

    def test_drift_alert_reopens_gate(self):
        pack = GateEvidencePack("ARC-1", "PRODUCTION", "Josh Treadwell", False, True, True, True, True, True, open_drift_alert=True)
        ok, reasons = evaluate_gate_admission(pack)
        self.assertFalse(ok)
        self.assertIn("REOPEN_EARLIER_GATE_ON_DRIFT", reasons)

    def test_disguised_model_step_reclassified(self):
        res = classify_ai_share([
            WorkflowStep("s1", "RULE"),
            WorkflowStep("s2", "RETRIEVAL"),
            WorkflowStep("s3", "RULE", depends_on_unverified_model=True),
        ])
        self.assertEqual(res["counts"]["MODEL"], 1)
        self.assertEqual(res["disguised_model_steps"], ["s3"])

    def test_never_list_blocks_prohibited_action(self):
        ok, v = check_never_list(["RUN_TESTS", "MERGE_PROTECTED_WITHOUT_HUMAN", "SECURITY_OR_POLICY_WAIVER_BY_MODEL"])
        self.assertFalse(ok)
        self.assertEqual(len(v), 2)

    def test_reference_scenario_deterministic(self):
        out = run_reference_scenario()
        self.assertTrue(out["gate_admitted"])
        self.assertFalse(out["never_list_ok"])
        self.assertEqual(out["share_audit"]["disguised_model_steps"], ["S8-hidden-classifier"])


if __name__ == "__main__":
    unittest.main()
