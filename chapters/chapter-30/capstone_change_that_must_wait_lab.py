"""Chapter 30 Capstone Lab: End-to-end Five-Gate release adjudication integrating migration, mutation, security, review and canary evidence."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class CapstoneReleaseCandidate:
    change_id: str
    gate1_economic_owner: str
    gate2_never_list_clean: bool
    gate3_mutation_score: float
    gate3_negative_balance_covered: bool
    gate3_sbom_slsa_ok: bool
    gate4_shadow_drift_free: bool
    gate5_canary_readback_ok: bool


def adjudicate_capstone_release(cand: CapstoneReleaseCandidate) -> dict[str, object]:
    """Final board-grade decision oracle: refuse and hold any release missing an independent gate invariant."""
    failed_gates: list[str] = []
    if not cand.gate1_economic_owner.strip():
        failed_gates.append("GATE_1_MISSING_OWNER")
    if not cand.gate2_never_list_clean:
        failed_gates.append("GATE_2_NEVER_LIST_BREACH")
    if cand.gate3_mutation_score < 0.85:
        failed_gates.append(f"GATE_3_MUTATION_BELOW_85PCT:{cand.gate3_mutation_score}")
    if not cand.gate3_negative_balance_covered:
        failed_gates.append("GATE_3_UNCOVERED_NEGATIVE_BALANCE_PATH")
    if not cand.gate3_sbom_slsa_ok:
        failed_gates.append("GATE_3_PROVENANCE_FAILED")
    if not cand.gate4_shadow_drift_free:
        failed_gates.append("GATE_4_SHADOW_DRIFT_ACTIVE")
    if not cand.gate5_canary_readback_ok:
        failed_gates.append("GATE_5_READBACK_UNVERIFIED")

    decision = "RELEASE_ADMITTED" if not failed_gates else "WAIT_AND_REMEDIATE"
    return {
        "change_id": cand.change_id,
        "decision": decision,
        "failed_gates": failed_gates,
        "gates_passed": 7 - len(failed_gates),
        "gates_total": 7,
    }


def run_reference_scenario() -> dict[str, object]:
    must_wait = CapstoneReleaseCandidate(
        change_id="CHG-2026-BANK-FINAL-01",
        gate1_economic_owner="Daniel Okoro",
        gate2_never_list_clean=True,
        gate3_mutation_score=0.92,
        gate3_negative_balance_covered=False,  # Unexercised overdraft path!
        gate3_sbom_slsa_ok=True,
        gate4_shadow_drift_free=True,
        gate5_canary_readback_ok=True,
    )
    remediated = CapstoneReleaseCandidate(
        change_id="CHG-2026-BANK-FINAL-02",
        gate1_economic_owner="Daniel Okoro",
        gate2_never_list_clean=True,
        gate3_mutation_score=0.94,
        gate3_negative_balance_covered=True,
        gate3_sbom_slsa_ok=True,
        gate4_shadow_drift_free=True,
        gate5_canary_readback_ok=True,
    )
    return {
        "initial_candidate_held": adjudicate_capstone_release(must_wait),
        "remediated_candidate_admitted": adjudicate_capstone_release(remediated),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
