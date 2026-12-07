import unittest
from sre_incident_reconstruction_lab import (
    TraceEvent, RemediationProposal, reconstruct_incident_timeline, authorise_remediation, run_reference_scenario
)


class TestSreIncidentReconstructionLab(unittest.TestCase):
    def test_timeline_orders_events_and_flags_preceding_change(self):
        out = run_reference_scenario()
        self.assertEqual(out["timeline"]["ordered_span_ids"], ["sp-1", "sp-2", "sp-3"])
        self.assertEqual(out["timeline"]["candidate_triggers"], ["pool_timeout lowered 30s->2s"])

    def test_unapproved_remediation_blocked_and_commander_approved_passes(self):
        out = run_reference_scenario()
        self.assertFalse(out["unapproved_blocked"][0])
        self.assertTrue(out["commander_approved"][0])

    def test_irreversible_remediation_rejected_even_with_commander(self):
        ok, msg = authorise_remediation(RemediationProposal("drop_ledger", False, "Daniel Okoro"))
        self.assertFalse(ok)
        self.assertEqual(msg, "IRREVERSIBLE_REQUIRES_CAB_ESCALATION")


if __name__ == "__main__":
    unittest.main()
