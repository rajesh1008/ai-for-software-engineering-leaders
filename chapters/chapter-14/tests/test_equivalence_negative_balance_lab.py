import unittest
from decimal import Decimal
from equivalence_negative_balance_lab import audit_differential_equivalence, run_reference_scenario


class TestEquivalenceNegativeBalanceLab(unittest.TestCase):
    def test_positive_only_sample_has_zero_mismatches_but_fails_coverage_claim(self):
        out = run_reference_scenario()["production_sample_only"]
        self.assertEqual(out["mismatches"], [])
        self.assertEqual(out["missing_paths"], ["PATH_NEGATIVE"])
        self.assertFalse(out["claim_valid"])

    def test_boundary_negative_balance_exposes_silent_divergence(self):
        out = run_reference_scenario()["boundary_augmented"]
        self.assertEqual(out["missing_paths"], [])
        self.assertEqual(len(out["mismatches"]), 1)
        self.assertEqual(out["mismatches"][0]["legacy"], "-45.00")
        self.assertEqual(out["mismatches"][0]["target"], "0.00")
        self.assertFalse(out["claim_valid"])


if __name__ == "__main__":
    unittest.main()
