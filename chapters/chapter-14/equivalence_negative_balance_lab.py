"""Chapter 14 Lab: Branch/path-covered differential equivalence and the Month-9 Negative-Balance Autopsy."""
from __future__ import annotations
from decimal import Decimal


def legacy_interest(balance: Decimal, rate: Decimal, overdraft_rate: Decimal) -> tuple[Decimal, str]:
    """Legacy COBOL semantics: positive balances earn rate; negative balances accrue overdraft_rate."""
    if balance > Decimal("0"):
        return (balance * rate).quantize(Decimal("0.01")), "PATH_POSITIVE"
    if balance == Decimal("0"):
        return Decimal("0.00"), "PATH_ZERO"
    return (balance * overdraft_rate).quantize(Decimal("0.01")), "PATH_NEGATIVE"


def flawed_translated_interest(balance: Decimal, rate: Decimal, overdraft_rate: Decimal) -> tuple[Decimal, str]:
    """Flawed translation: matches positive & zero 100%, but silently clamps negative balances to 0.00!"""
    if balance > Decimal("0"):
        return (balance * rate).quantize(Decimal("0.01")), "PATH_POSITIVE"
    return Decimal("0.00"), "PATH_CLAMPED_NONPOS"


def audit_differential_equivalence(
    balances: list[Decimal],
    required_paths: frozenset[str] = frozenset({"PATH_POSITIVE", "PATH_ZERO", "PATH_NEGATIVE"}),
) -> dict[str, object]:
    """Equivalence requires BOTH zero mismatches AND 100% required-path coverage."""
    rate = Decimal("0.04")
    overdraft = Decimal("0.18")
    covered: set[str] = set()
    mismatches: list[dict[str, str]] = []
    for b in balances:
        lv, lpath = legacy_interest(b, rate, overdraft)
        tv, tpath = flawed_translated_interest(b, rate, overdraft)
        covered.add(lpath)
        if lv != tv:
            mismatches.append({"balance": str(b), "legacy": str(lv), "target": str(tv), "path": lpath})
    missing_paths = sorted(required_paths - covered)
    return {
        "samples": len(balances),
        "covered_paths": sorted(covered),
        "missing_paths": missing_paths,
        "mismatches": mismatches,
        "claim_valid": (len(mismatches) == 0) and (len(missing_paths) == 0),
    }


def run_reference_scenario() -> dict[str, object]:
    pos_only = [Decimal("100.00"), Decimal("5000.00"), Decimal("0.00")]
    with_neg = [Decimal("100.00"), Decimal("0.00"), Decimal("-250.00")]
    return {
        "production_sample_only": audit_differential_equivalence(pos_only),
        "boundary_augmented": audit_differential_equivalence(with_neg),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
