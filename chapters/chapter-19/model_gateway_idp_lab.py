"""Chapter 19 Lab: Governed Model Gateway separating UI surfaces from policy, tenant quotas, MCP routing and fallback."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class GatewayRequest:
    tenant_id: str
    surface: str  # "IDE", "PR_VIEW", "CI_PIPELINE", "DASHBOARD"
    data_class: str  # "PUBLIC", "INTERNAL", "REGULATED_BANK"
    est_tokens: int
    budget_remaining_tokens: int


def route_model_request(req: GatewayRequest) -> dict[str, object]:
    """Enforce residency, surface isolation and tenant quota before selecting model backend."""
    if req.est_tokens > req.budget_remaining_tokens:
        return {"admitted": False, "route": None, "reason": "TENANT_QUOTA_EXCEEDED"}
    if req.data_class == "REGULATED_BANK":
        return {"admitted": True, "route": "sovereign-eu-vllm-cluster", "reason": "RESIDENCY_PINNED"}
    if req.surface == "IDE":
        return {"admitted": True, "route": "low-latency-tier-fast", "reason": "INTERACTIVE_SLO"}
    return {"admitted": True, "route": "reasoning-tier-standard", "reason": "ASYNC_BATCH_ROUTE"}


def run_reference_scenario() -> dict[str, object]:
    return {
        "regulated": route_model_request(GatewayRequest("bank-core", "PR_VIEW", "REGULATED_BANK", 12000, 50000)),
        "quota_hit": route_model_request(GatewayRequest("sandbox-team", "IDE", "INTERNAL", 90000, 10000)),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
