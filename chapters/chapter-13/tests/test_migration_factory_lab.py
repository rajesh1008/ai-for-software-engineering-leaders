import unittest
from decimal import Decimal
from migration_factory_lab import CapturedBatchRecord, EquivalenceSignOff, legacy_cobol_model, dual_run_compare, run_reference_scenario


class TestMigrationFactoryLab(unittest.TestCase):
    def test_exact_match_with_three_distinct_signers_admitted(self):
        out = run_reference_scenario()
        self.assertTrue(out["admitted"])
        self.assertEqual(out["mismatches"], [])

    def test_duplicate_signer_rejected(self):
        batch = [CapturedBatchRecord("B1", Decimal("1000.00"), 500, 30)]
        so = EquivalenceSignOff("Grace", "Grace", "Anita")
        out = dual_run_compare(batch, legacy_cobol_model, legacy_cobol_model, so)
        self.assertFalse(out["admitted"])
        self.assertFalse(out["distinct_three_signers"])

    def test_divergent_translation_flagged(self):
        batch = [CapturedBatchRecord("B1", Decimal("10000.00"), 450, 30)]
        bad_target = lambda r: legacy_cobol_model(r) + Decimal("0.01")
        so = EquivalenceSignOff("Grace", "Colin", "Anita")
        out = dual_run_compare(batch, legacy_cobol_model, bad_target, so)
        self.assertFalse(out["admitted"])
        self.assertEqual(len(out["mismatches"]), 1)


if __name__ == "__main__":
    unittest.main()
