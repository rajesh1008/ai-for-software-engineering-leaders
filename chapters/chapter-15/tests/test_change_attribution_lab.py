import unittest
from change_attribution_lab import ReleaseChangeRecord, build_client_assurance_statement, run_reference_scenario


class TestChangeAttributionLab(unittest.TestCase):
    def test_shadow_unattributed_ai_change_blocks_assurance_pack(self):
        out = run_reference_scenario()
        self.assertFalse(out["assurance_ready"])
        self.assertEqual(out["unattributed_ai_changes"], ["c3d4e5f6070803"])

    def test_internal_prompt_text_never_leaks_to_client_rows(self):
        out = run_reference_scenario()
        self.assertNotIn("client_secret_hint", str(out["client_rows"]))

    def test_fully_attributed_reviewed_and_ip_cleared_release_passes(self):
        ch = [ReleaseChangeRecord("abc123456789", "PR-1", "GW-1", True, "Josh", True, "internal prompt")]
        out = build_client_assurance_statement("REL-OK", ch)
        self.assertTrue(out["assurance_ready"])


if __name__ == "__main__":
    unittest.main()
