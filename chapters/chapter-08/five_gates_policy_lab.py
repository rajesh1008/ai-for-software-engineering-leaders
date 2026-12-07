"""Chapter 8 Lab: Five-Gate progression, deterministic-first classification and Never-List enforcement."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Iterable

GATES = ("INTENT", "DESIGN", "BUILD", "SHADOW", "PRODUCTION")

NEVER_LIST_ACTIONS = frozenset({
    "MERGE_PROTECTED_WITHOUT_HUMAN",
    "PROD_DEPLOY_WITHOUT_ROLLBACK_TEST",
    "SECURITY_OR_POLICY_WAIVER_BY_MODEL",
    "SCHEMA_DROP_OR_DESTRUCTIVE_MIGRATION",
    "CREDENTIAL_OR_KEY_ROTATION_UNATTENDED",
    "CLIENT_ASSURANCE_STATEMENT_UNREVIEWED",
})


@dataclass(frozen=True)
class GateEvidencePack:
    arc_id: str
    gate: str
    accountable_executive: str
    is_vendor: bool
    has_baseline_extract: bool
    has_never_list_tests: bool
    has_local_eval_report: bool
    has_signed_exit_criteria: bool
    has_rehearsed_kill_switch: bool
    open_drift_alert: bool = False


@dataclass(frozen=True)
class WorkflowStep:
    step_id: str
    mechanism: str  # "RULE", "RETRIEVAL", "MODEL"
    depends_on_unverified_model: bool = False


def evaluate_gate_admission(pack: GateEvidencePack) -> tuple[bool, list[str]]:
    """Return (admitted, reasons). Re-opening on drift is an explicit governance control."""
    reasons: list[str] = []
    if pack.gate not in GATES:
        return False, [f"UNKNOWN_GATE:{pack.gate}"]
    if not pack.accountable_executive.strip() or "," in pack.accountable_executive:
        reasons.append("REQUIRES_SINGLE_NAMED_EXECUTIVE")
    if pack.is_vendor:
        reasons.append("VENDOR_CANNOT_BE_ACCOUNTABLE_EXECUTIVE")
    if pack.open_drift_alert:
        reasons.append("REOPEN_EARLIER_GATE_ON_DRIFT")

    idx = GATES.index(pack.gate)
    if idx >= 0 and not pack.has_baseline_extract:
        reasons.append("MISSING_INTENT_BASELINE_EXTRACT")
    if idx >= 1 and not pack.has_never_list_tests:
        reasons.append("MISSING_DESIGN_NEVER_LIST_TESTS")
    if idx >= 2 and not pack.has_local_eval_report:
        reasons.append("MISSING_BUILD_LOCAL_EVAL_REPORT")
    if idx >= 3 and not pack.has_signed_exit_criteria:
        reasons.append("MISSING_SHADOW_EXIT_CRITERIA")
    if idx >= 4 and not pack.has_rehearsed_kill_switch:
        reasons.append("MISSING_PRODUCTION_KILL_SWITCH_REHEARSAL")
    return (len(reasons) == 0), reasons


def classify_ai_share(steps: Iterable[WorkflowStep]) -> dict[str, object]:
    """Audit deterministic-first share; flag hidden model dependencies inside RULE steps."""
    step_list = list(steps)
    counts = {"RULE": 0, "RETRIEVAL": 0, "MODEL": 0}
    disguised_model_steps: list[str] = []
    for st in step_list:
        if st.mechanism not in counts:
            raise ValueError(f"Invalid mechanism: {st.mechanism}")
        if st.mechanism == "RULE" and st.depends_on_unverified_model:
            disguised_model_steps.append(st.step_id)
            counts["MODEL"] += 1
        else:
            counts[st.mechanism] += 1
    total = len(step_list)
    ai_share = (counts["MODEL"] / total) if total else 0.0
    det_share = ((counts["RULE"] + counts["RETRIEVAL"]) / total) if total else 0.0
    return {
        "total_steps": total,
        "counts": counts,
        "deterministic_share": round(det_share, 4),
        "model_share": round(ai_share, 4),
        "disguised_model_steps": disguised_model_steps,
    }


def check_never_list(proposed_actions: Iterable[str]) -> tuple[bool, list[str]]:
    """Enforce hard deterministic prohibitions regardless of model confidence."""
    violations = sorted(a for a in proposed_actions if a in NEVER_LIST_ACTIONS)
    return (len(violations) == 0), violations


def run_reference_scenario() -> dict[str, object]:
    arc1_pack = GateEvidencePack(
        arc_id="ARC-1-ENGINEERING-INTELLIGENCE",
        gate="PRODUCTION",
        accountable_executive="Josh Treadwell",
        is_vendor=False,
        has_baseline_extract=True,
        has_never_list_tests=True,
        has_local_eval_report=True,
        has_signed_exit_criteria=True,
        has_rehearsed_kill_switch=True,
    )
    ok, reasons = evaluate_gate_admission(arc1_pack)
    steps = [
        WorkflowStep("S1-ingest-vcs", "RULE"),
        WorkflowStep("S2-deduplicate-spine", "RULE"),
        WorkflowStep("S3-join-incidents", "RULE"),
        WorkflowStep("S4-fetch-runbook", "RETRIEVAL"),
        WorkflowStep("S5-summarise-exception", "MODEL"),
        WorkflowStep("S6-enforce-privacy-cap", "RULE"),
        WorkflowStep("S7-sign-receipt", "RULE"),
        WorkflowStep("S8-hidden-classifier", "RULE", depends_on_unverified_model=True),
    ]
    share = classify_ai_share(steps)
    nl_ok, nl_v = check_never_list(["OPEN_DRAFT_PR", "MERGE_PROTECTED_WITHOUT_HUMAN"])
    return {"gate_admitted": ok, "gate_reasons": reasons, "share_audit": share, "never_list_ok": nl_ok, "violations": nl_v}


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
