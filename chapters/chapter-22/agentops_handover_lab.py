"""Chapter 22 Lab: Ready/Done/Accepted separation and 90-day vendor handover operational readiness checklist."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class HandoverReadinessPack:
    runbooks_verified_by_internal_ops: bool
    internal_team_ran_kill_switch_drill: bool
    eval_suite_owned_in_internal_repo: bool
    itsm_incident_routing_live: bool
    vendor_dependency_removed: bool


def evaluate_handover_acceptance(pack: HandoverReadinessPack) -> tuple[bool, list[str]]:
    """Separate sprint 'Done' from enterprise 'Accepted' operational handover."""
    missing = [
        k for k, ok in {
            "RUNBOOKS_UNVERIFIED": pack.runbooks_verified_by_internal_ops,
            "KILL_SWITCH_DRILL_MISSING": pack.internal_team_ran_kill_switch_drill,
            "EVAL_SUITE_NOT_OWNED_INTERNALLY": pack.eval_suite_owned_in_internal_repo,
            "ITSM_ROUTING_NOT_LIVE": pack.itsm_incident_routing_live,
            "VENDOR_LOCK_REMAINS": pack.vendor_dependency_removed,
        }.items()
        if not ok
    ]
    return (len(missing) == 0), missing


def run_reference_scenario() -> dict[str, object]:
    premature = HandoverReadinessPack(True, False, True, True, False)
    ready = HandoverReadinessPack(True, True, True, True, True)
    return {"premature_handover": evaluate_handover_acceptance(premature), "day90_ready": evaluate_handover_acceptance(ready)}


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
