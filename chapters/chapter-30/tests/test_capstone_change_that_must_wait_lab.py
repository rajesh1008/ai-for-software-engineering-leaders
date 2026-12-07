import unittest
from capstone_change_that_must_wait_lab import run_reference_scenario


class TestCapstoneChangeThatMustWaitLab(unittest.TestCase):
    def test_six_of_seven_green_still_waits_for_uncovered_path(self):
        out = run_reference_scenario()
        held = out["initial_candidate_held"]
        self.assertEqual(held["decision"], "WAIT_AND_REMEDIATE")
        self.assertEqual(held["gates_passed"], 6)
        self.assertEqual(held["failed_gates"], ["GATE_3_UNCOVERED_NEGATIVE_BALANCE_PATH"])

    def test_remediated_candidate_clears_all_seven_invariants(self):
        out = run_reference_scenario()
        ok = out["remediated_candidate_admitted"]
        self.assertEqual(ok["decision"], "RELEASE_ADMITTED")
        self.assertEqual(ok["gates_passed"], 7)


if __name__ == "__main__":
    unittest.main()
