import unittest
from durable_state_saga_lab import DurableEffectStore, run_reference_scenario


class TestDurableStateSagaLab(unittest.TestCase):
    def test_idempotent_register_and_stale_cas_rejected(self):
        out = run_reference_scenario()
        self.assertTrue(out["approve"][0])
        self.assertFalse(out["stale_rejected"][0])
        self.assertIn("STALE_FENCING_TOKEN", out["stale_rejected"][1])
        self.assertTrue(out["compensated"][0])

    def test_duplicate_idempotency_key_returns_existing(self):
        st = DurableEffectStore()
        r1 = st.register("E1", "k1")
        r2 = st.register("E1", "k1")
        self.assertEqual(r1.version, r2.version)


if __name__ == "__main__":
    unittest.main()
