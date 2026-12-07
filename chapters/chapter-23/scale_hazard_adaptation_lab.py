"""Chapter 23 Lab: Hazard- and scale-adaptive assurance policy across small studios, regulated banking, embedded and public sector."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class DomainProfile:
    sector: str  # "STUDIO_40", "BANKING_FINTECH", "EMBEDDED_HIL", "PUBLIC_SECTOR"
    hazard_level: str  # "LOW", "HIGH", "SAFETY_CRITICAL"
    reversibility_minutes: int


def required_assurance_controls(prof: DomainProfile) -> list[str]:
    """Scale documentation lightly for small studios, never weaken verification on safety-critical hazards."""
    controls = ["BASELINE_DENOMINATOR", "HUMAN_REVIEW_PROTECTED_MAIN", "NEVER_LIST_IN_CI"]
    if prof.sector == "STUDIO_40":
        controls.append("LIGHTWEIGHT_WEEKLY_GIT_LEDGER")
    if prof.hazard_level in ("HIGH", "SAFETY_CRITICAL"):
        controls.extend(["DUAL_SIDE_GATEWAY_SCAN", "MUTATION_ORACLE_GATE"])
    if prof.sector == "EMBEDDED_HIL" or prof.hazard_level == "SAFETY_CRITICAL":
        controls.extend(["HARDWARE_IN_LOOP_VERIFICATION", "ZERO_AUTONOMOUS_ACTUATION"])
    if prof.sector == "PUBLIC_SECTOR":
        controls.extend(["WCAG_22_ACCESSIBILITY_GATE", "PUBLIC_PROCUREMENT_AUDIT_TRAIL"])
    return controls


def run_reference_scenario() -> dict[str, list[str]]:
    return {
        "oldcastle_40": required_assurance_controls(DomainProfile("STUDIO_40", "LOW", 10)),
        "embedded_hil": required_assurance_controls(DomainProfile("EMBEDDED_HIL", "SAFETY_CRITICAL", 10080)),
        "public_sector": required_assurance_controls(DomainProfile("PUBLIC_SECTOR", "HIGH", 1440)),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
