import unittest
from board_pack_verifier_lab import run_reference_scenario


class TestBoardPackVerifierLab(unittest.TestCase):
    def test_clean_six_page_board_pack_passes_and_unsubstantiated_slide_fails(self):
        out = run_reference_scenario()
        self.assertTrue(out["clean_pack"]["board_ready"])
        self.assertFalse(out["unverified_slide_pack"]["board_ready"])
        self.assertTrue(any("UNSUBSTANTIATED_HEADLINE" in v for v in out["unverified_slide_pack"]["violations"]))


if __name__ == "__main__":
    unittest.main()
