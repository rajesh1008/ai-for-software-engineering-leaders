"""Chapter 11 Lab: Specification-driven oracle vs code-derived tautology (the 91% rounding bug autopsy) and mutation scoring."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from typing import Callable


def buggy_billing_round(amount: Decimal) -> Decimal:
    """Buggy legacy implementation: silently truncates half-pence via ROUND_DOWN instead of spec ROUND_HALF_UP."""
    return amount.quantize(Decimal("0.01"), rounding=ROUND_DOWN)


def spec_billing_round(amount: Decimal) -> Decimal:
    """Authoritative specification oracle: standard banking ROUND_HALF_UP to two decimal places."""
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class MutationResult:
    mutant_id: str
    killed_by_code_suite: bool
    killed_by_spec_suite: bool


def run_code_derived_suite(fn: Callable[[Decimal], Decimal]) -> bool:
    """Code-derived generated suite: asserts the buggy truncation output (91% line coverage, 0% defect detection!)."""
    # Asserts buggy behaviour on boundary case 10.005 -> 10.00!
    return fn(Decimal("10.005")) == Decimal("10.00") and fn(Decimal("2.341")) == Decimal("2.34")


def run_spec_derived_suite(fn: Callable[[Decimal], Decimal]) -> bool:
    """Specification-derived oracle suite: enforces authoritative half-up boundary contract."""
    cases = [
        (Decimal("10.005"), Decimal("10.01")),
        (Decimal("10.004"), Decimal("10.00")),
        (Decimal("0.015"), Decimal("0.02")),
        (Decimal("2.341"), Decimal("2.34")),
    ]
    return all(fn(inp) == exp for inp, exp in cases)


def evaluate_mutation_kill_score(mutants: list[tuple[str, Callable[[Decimal], Decimal]]]) -> dict[str, object]:
    """Compare mutation kill rate of code-derived tautology suite vs specification-derived oracle."""
    results: list[MutationResult] = []
    for mid, mfn in mutants:
        killed_code = not run_code_derived_suite(mfn)
        killed_spec = not run_spec_derived_suite(mfn)
        results.append(MutationResult(mid, killed_code, killed_spec))
    n = len(results)
    code_kills = sum(1 for r in results if r.killed_by_code_suite)
    spec_kills = sum(1 for r in results if r.killed_by_spec_suite)
    return {
        "total_mutants": n,
        "code_suite_mutation_score": round(code_kills / n, 4) if n else None,
        "spec_suite_mutation_score": round(spec_kills / n, 4) if n else None,
        "buggy_impl_passes_code_suite": run_code_derived_suite(buggy_billing_round),
        "buggy_impl_passes_spec_suite": run_spec_derived_suite(buggy_billing_round),
        "spec_impl_passes_spec_suite": run_spec_derived_suite(spec_billing_round),
    }


def run_reference_scenario() -> dict[str, object]:
    mutants = [
        ("M1-round-down-bug", buggy_billing_round),
        ("M2-always-zero", lambda x: Decimal("0.00")),
        ("M3-drop-half-cent-only", lambda x: Decimal("10.00") if x == Decimal("10.005") else spec_billing_round(x)),
        ("M4-off-by-one-cent", lambda x: spec_billing_round(x) + Decimal("0.01")),
    ]
    return evaluate_mutation_kill_score(mutants)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
