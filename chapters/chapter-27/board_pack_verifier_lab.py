"""Chapter 27 Lab: Six-page evidence-based board pack audit enforcing claim status, uncertainty intervals and named owners."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class BoardMetricRow:
    metric: str
    claim_status: str  # "VERIFIED_LOCAL", "BOUNDED_ESTIMATE", "UNSUBSTANTIATED"
    gate_status: str
    owner: str
    has_uncertainty_interval: bool
    has_baseline: bool


def audit_board_pack(rows: list[BoardMetricRow]) -> dict[str, object]:
    """Every number in the six-page board pack must declare owner, baseline, interval and claim status."""
    violations = []
    for r in rows:
        if r.claim_status == "UNSUBSTANTIATED":
            violations.append(f"UNSUBSTANTIATED_HEADLINE:{r.metric}")
        if not r.owner.strip():
            violations.append(f"MISSING_OWNER:{r.metric}")
        if not r.has_baseline or not r.has_uncertainty_interval:
            violations.append(f"MISSING_BASELINE_OR_INTERVAL:{r.metric}")
    return {"metrics_checked": len(rows), "violations": violations, "board_ready": len(violations) == 0 and len(rows) > 0}


def run_reference_scenario() -> dict[str, object]:
    clean = [
        BoardMetricRow("Lead Time", "VERIFIED_LOCAL", "GATE_5", "Daniel Okoro", True, True),
        BoardMetricRow("Change Failure Rate", "VERIFIED_LOCAL", "GATE_5", "Josh Treadwell", True, True),
        BoardMetricRow("Net Cost / Outcome", "BOUNDED_ESTIMATE", "GATE_4", "Rosalind Quayle", True, True),
    ]
    bad = clean + [BoardMetricRow("55% Productivity Slide", "UNSUBSTANTIATED", "NONE", "", False, False)]
    return {"clean_pack": audit_board_pack(clean), "unverified_slide_pack": audit_board_pack(bad)}


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
