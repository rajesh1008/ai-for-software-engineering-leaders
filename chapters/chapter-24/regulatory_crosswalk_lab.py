"""Chapter 24 Lab: Cross-jurisdictional regulatory crosswalk (EU AI Act, DORA, ISO/IEC 42001, NIST AI RMF) distinguishing law vs guidance."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ControlMapping:
    control_id: str
    binding_law: bool  # True = statutory obligation, False = voluntary standard/guidance
    authority: str
    engineering_test: str
    last_verified_days_ago: int
    max_age_days: int = 90


def audit_compliance_crosswalk(mappings: list[ControlMapping]) -> dict[str, object]:
    """Verify every binding statutory obligation maps to an active, non-stale engineering test."""
    stale = [m.control_id for m in mappings if m.last_verified_days_ago > m.max_age_days]
    untested_law = [m.control_id for m in mappings if m.binding_law and not m.engineering_test.strip()]
    return {
        "total_controls": len(mappings),
        "binding_law_count": sum(1 for m in mappings if m.binding_law),
        "voluntary_guidance_count": sum(1 for m in mappings if not m.binding_law),
        "stale_controls": stale,
        "untested_binding_laws": untested_law,
        "audit_ready": (len(stale) == 0 and len(untested_law) == 0 and len(mappings) > 0),
    }


def run_reference_scenario() -> dict[str, object]:
    rows = [
        ControlMapping("CTRL-DORA-RES", True, "EU DORA ICT Operational Resilience", "test_canary_rollback_sla", 14),
        ControlMapping("CTRL-EUAI-OVS", True, "EU AI Act Art. 14 Human Oversight", "test_never_list_human_gate", 21),
        ControlMapping("CTRL-ISO42001", False, "ISO/IEC 42001 AIMS Clause 8", "test_gate_evidence_pack", 30),
        ControlMapping("CTRL-STALE-01", True, "UK PRA SS1/23 Model Risk", "test_shadow_drift_check", 140),
    ]
    return audit_compliance_crosswalk(rows)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
