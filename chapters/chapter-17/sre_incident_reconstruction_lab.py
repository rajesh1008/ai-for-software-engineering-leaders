"""Chapter 17 Lab: Distributed trace timeline reconstruction, bounded remediation proposals and human incident command."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class TraceEvent:
    ts_sec: int
    service: str
    span_id: str
    status: str  # "OK", "ERROR", "DEPLOY", "CONFIG_CHANGE"
    detail: str


@dataclass(frozen=True)
class RemediationProposal:
    action: str
    reversible: bool
    commander_signed: str


def reconstruct_incident_timeline(events: list[TraceEvent]) -> dict[str, object]:
    """Order telemetry causally by timestamp; identify earliest correlated change before first error."""
    ordered = sorted(events, key=lambda e: e.ts_sec)
    first_err = next((e for e in ordered if e.status == "ERROR"), None)
    suspect_changes = [
        e.detail for e in ordered
        if e.status in ("DEPLOY", "CONFIG_CHANGE") and (first_err is None or e.ts_sec <= first_err.ts_sec)
    ]
    return {
        "ordered_span_ids": [e.span_id for e in ordered],
        "first_error_service": first_err.service if first_err else None,
        "candidate_triggers": suspect_changes,
        "evidence_preserved": True,
    }


def authorise_remediation(prop: RemediationProposal) -> tuple[bool, str]:
    """Human incident commander retains final authority; irreversible actions cannot auto-execute."""
    if not prop.commander_signed.strip():
        return False, "REQUIRES_HUMAN_INCIDENT_COMMANDER"
    if not prop.reversible:
        return False, "IRREVERSIBLE_REQUIRES_CAB_ESCALATION"
    return True, "APPROVED_BOUNDED_REMEDIATION"


def run_reference_scenario() -> dict[str, object]:
    ev = [
        TraceEvent(120, "payments-api", "sp-3", "ERROR", "502 downstream timeout"),
        TraceEvent(90, "edge-router", "sp-2", "CONFIG_CHANGE", "pool_timeout lowered 30s->2s"),
        TraceEvent(30, "payments-api", "sp-1", "OK", "steady state"),
    ]
    tl = reconstruct_incident_timeline(ev)
    auto_try = authorise_remediation(RemediationProposal("revert_pool_timeout", True, ""))
    cmd_ok = authorise_remediation(RemediationProposal("revert_pool_timeout", True, "Daniel Okoro"))
    return {"timeline": tl, "unapproved_blocked": auto_try, "commander_approved": cmd_ok}


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
