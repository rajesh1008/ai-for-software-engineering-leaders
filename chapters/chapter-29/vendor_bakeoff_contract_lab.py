"""Chapter 29 Lab: Blinded local vendor bake-off scoring and mandatory commercial contract clauses (audit, exit, IP)."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class VendorProposal:
    vendor: str
    local_pass_k: float
    cpvo_usd: float
    zero_data_retention: bool
    ip_indemnity_uncapped_core: bool
    audit_rights_included: bool
    thirty_day_exit_portability: bool


def evaluate_vendor_contract(v: VendorProposal, min_pass_k: float = 0.75) -> dict[str, object]:
    """Price and demos never override missing zero-retention, audit rights or 30-day exit portability."""
    blockers = []
    if v.local_pass_k < min_pass_k:
        blockers.append(f"LOCAL_EVAL_BELOW_FLOOR:{v.local_pass_k}<{min_pass_k}")
    if not v.zero_data_retention:
        blockers.append("MISSING_ZERO_RETENTION_COVENANT")
    if not v.audit_rights_included:
        blockers.append("MISSING_AUDIT_RIGHTS")
    if not v.thirty_day_exit_portability:
        blockers.append("MISSING_EXIT_PORTABILITY")
    return {"vendor": v.vendor, "cpvo_usd": v.cpvo_usd, "admitted": len(blockers) == 0, "blockers": blockers}


def run_reference_scenario() -> dict[str, object]:
    v_a = VendorProposal("Forgeline Pro", 0.82, 0.58, True, True, True, True)
    v_b = VendorProposal("FlashCode Cheap", 0.79, 0.34, False, False, False, False)
    return {"vendor_a": evaluate_vendor_contract(v_a), "vendor_b": evaluate_vendor_contract(v_b)}


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
