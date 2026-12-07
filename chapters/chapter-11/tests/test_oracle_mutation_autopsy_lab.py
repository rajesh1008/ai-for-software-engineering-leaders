import unittest
from decimal import Decimal
from oracle_mutation_autopsy_lab import (
    buggy_billing_round, spec_billing_round, run_code_derived_suite, run_spec_derived_suite, run_reference_scenario
)


class TestOracleMutationAutopsyLab(unittest.TestCase):
    def test_code_derived_suite_passes_buggy_implementation(self):
        # Demonstrates the 91% coverage failure: code-derived assertions preserve the defect!
        self.assertTrue(run_code_derived_suite(buggy_billing_round))

    def test_spec_derived_suite_catches_bug_and_accepts_fix(self):
        self.assertFalse(run_spec_derived_suite(buggy_billing_round))
        self.assertTrue(run_spec_derived_suite(spec_billing_round))

    def test_spec_suite_achieves_higher_mutation_score(self):
        out = run_reference_scenario()
        self.assertGreater(out["spec_suite_mutation_score"], out["code_suite_mutation_score"])
        self.assertEqual(out["spec_suite_mutation_score"], 1.0)


if __name__ == "__main__":
    unittest.main()
