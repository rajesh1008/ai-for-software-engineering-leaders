"""Chapter 13 Lab: Behavioural capture harness, dual-run legacy vs target comparator and three-role equivalence sign-off."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable


@dataclass(frozen=True)
class CapturedBatchRecord:
    record_id: str
    principal: Decimal
    rate_bps: int
    days: int


@dataclass(frozen=True)
class EquivalenceSignOff:
    domain_owner: str
    legacy_maintainer: str
    independent_verifier: str


def legacy_cobol_model(r: CapturedBatchRecord) -> Decimal:
    """Reference legacy semantics: ACT/365 simple interest rounded to 2dp."""
    raw = (r.principal * Decimal(r.rate_bps) * Decimal(r.days)) / Decimal(3650000)
    return raw.quantize(Decimal("0.01"))


def dual_run_compare(
    records: list[CapturedBatchRecord],
    legacy_fn: Callable[[CapturedBatchRecord], Decimal],
    target_fn: Callable[[CapturedBatchRecord], Decimal],
    signoff: EquivalenceSignOff,
) -> dict[str, object]:
    """Run legacy and translated target side by side; require 3 distinct human signers."""
    signers = {signoff.domain_owner.strip(), signoff.legacy_maintainer.strip(), signoff.independent_verifier.strip()}
    distinct_roles_ok = (len(signers) == 3) and all(signers)
    mismatches = []
    for rec in records:
        lv = legacy_fn(rec)
        tv = target_fn(rec)
        if lv != tv:
            mismatches.append({"record_id": rec.record_id, "legacy": str(lv), "target": str(tv)})
    return {
        "records_compared": len(records),
        "mismatches": mismatches,
        "distinct_three_signers": distinct_roles_ok,
        "admitted": (len(mismatches) == 0) and distinct_roles_ok and len(records) > 0,
    }


def run_reference_scenario() -> dict[str, object]:
    batch = [
        CapturedBatchRecord("B01", Decimal("10000.00"), 450, 30),
        CapturedBatchRecord("B02", Decimal("250000.00"), 325, 31),
    ]
    so = EquivalenceSignOff("Grace Oyinlola", "Colin Maddox", "Anita Bhargava")
    return dual_run_compare(batch, legacy_cobol_model, legacy_cobol_model, so)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
