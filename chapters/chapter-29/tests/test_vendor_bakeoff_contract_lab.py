import unittest
from vendor_bakeoff_contract_lab import run_reference_scenario


class TestVendorBakeoffContractLab(unittest.TestCase):
    def test_cheaper_vendor_missing_covenants_rejected(self):
        out = run_reference_scenario()
        self.assertTrue(out["vendor_a"]["admitted"])
        self.assertFalse(out["vendor_b"]["admitted"])
        self.assertIn("MISSING_ZERO_RETENTION_COVENANT", out["vendor_b"]["blockers"])
        self.assertIn("MISSING_EXIT_PORTABILITY", out["vendor_b"]["blockers"])


if __name__ == "__main__":
    unittest.main()
