"""Chapter 18 Lab: Progressive canary evaluation, schema-backward-compatible rollback and dispatch vs readback verification."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class CanaryMetrics:
    control_err_rate: float
    canary_err_rate: float
    canary_p95_ms: int
    max_p95_ms: int
    schema_backward_compatible: bool
    dispatch_acked: bool
    readback_verified: bool


def evaluate_canary_promotion(m: CanaryMetrics, max_err_delta: float = 0.005) -> dict[str, object]:
    """Promote only when error delta, latency SLO, backward compatibility and readback verification all hold."""
    reasons: list[str] = []
    if (m.canary_err_rate - m.control_err_rate) > max_err_delta:
        reasons.append("CANARY_ERROR_RATE_BREACH")
    if m.canary_p95_ms > m.max_p95_ms:
        reasons.append("CANARY_LATENCY_SLO_BREACH")
    if not m.schema_backward_compatible:
        reasons.append("ROLLBACK_BROKEN_SCHEMA_INCOMPATIBLE")
    if not m.dispatch_acked:
        reasons.append("DISPATCH_NOT_ACKNOWLEDGED")
    if not m.readback_verified:
        reasons.append("EFFECT_NOT_VERIFIED_ON_READBACK")
    decision = "PROMOTE" if not reasons else ("ROLLBACK" if "CANARY_ERROR_RATE_BREACH" in reasons or "CANARY_LATENCY_SLO_BREACH" in reasons else "HOLD")
    return {"decision": decision, "reasons": reasons}


def run_reference_scenario() -> dict[str, object]:
    healthy = CanaryMetrics(0.002, 0.003, 180, 300, True, True, True)
    unverified_readback = CanaryMetrics(0.002, 0.003, 180, 300, True, True, False)
    breach = CanaryMetrics(0.002, 0.019, 620, 300, True, True, True)
    return {
        "healthy": evaluate_canary_promotion(healthy),
        "dispatch_only_held": evaluate_canary_promotion(unverified_readback),
        "slo_breach_rollback": evaluate_canary_promotion(breach),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
