import unittest
from cicd_merge_queue_lab import MaintenanceProposal, admit_ci_maintenance, run_reference_scenario


class TestCicdMergeQueueLab(unittest.TestCase):
    def test_reproducible_patch_admitted(self):
        ok, reasons = admit_ci_maintenance(MaintenanceProposal("C1", "DEP_PATCH", "OPEN_PR", "sha256:abc", 5, 5))
        self.assertTrue(ok)
        self.assertEqual(reasons, [])

    def test_prod_deploy_trigger_forbidden(self):
        ok, reasons = admit_ci_maintenance(MaintenanceProposal("C2", "PROD_DEPLOY", "TRIGGER_PROD_DEPLOY", "sha256:abc", 5, 5))
        self.assertFalse(ok)
        self.assertIn("FORBIDDEN_CI_AUTHORITY", reasons)

    def test_flaky_assertion_deletion_blocked(self):
        out = run_reference_scenario()
        self.assertFalse(out["delete_assertion_blocked"][0])


if __name__ == "__main__":
    unittest.main()
