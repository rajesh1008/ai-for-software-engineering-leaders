"""Chapter 21 Lab: Cost per independently verified outcome, managed vs self-hosted GPU break-even and vendor exit readiness."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class DeploymentOption:
    name: str
    monthly_fixed_usd: float
    variable_usd_per_1k_tasks: float
    verified_success_rate: float  # 0..1


def cost_per_verified_outcome(opt: DeploymentOption, monthly_tasks: int) -> float | None:
    """True FinOps metric: total monthly cost divided by independently verified successful outcomes."""
    verified = monthly_tasks * opt.verified_success_rate
    if verified <= 0:
        return None
    total_cost = opt.monthly_fixed_usd + (monthly_tasks / 1000.0) * opt.variable_usd_per_1k_tasks
    return round(total_cost / verified, 4)


def run_reference_scenario() -> dict[str, object]:
    managed = DeploymentOption("Managed API", monthly_fixed_usd=2000.0, variable_usd_per_1k_tasks=420.0, verified_success_rate=0.78)
    self_hosted = DeploymentOption("Self-Hosted Sovereign GPU", monthly_fixed_usd=18500.0, variable_usd_per_1k_tasks=95.0, verified_success_rate=0.74)
    return {
        "at_20k_tasks": {
            "managed_cpvo": cost_per_verified_outcome(managed, 20000),
            "self_hosted_cpvo": cost_per_verified_outcome(self_hosted, 20000),
        },
        "at_80k_tasks": {
            "managed_cpvo": cost_per_verified_outcome(managed, 80000),
            "self_hosted_cpvo": cost_per_verified_outcome(self_hosted, 80000),
        },
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
