"""Chapter 9 Lab: Risk-tiered code review routing, reviewer load ceilings and agent finding precision."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

PROTECTED_PATH_PREFIXES = ("payments/", "payroll/rounding/", "auth/", "migrations/", "infra/iam/")


@dataclass(frozen=True)
class PullRequest:
    pr_id: str
    lines_changed: int
    paths: tuple[str, ...]
    touches_public_contract: bool
    author: str


@dataclass(frozen=True)
class Reviewer:
    name: str
    domains: frozenset[str]
    max_weekly_hours: float
    assigned_hours: float = 0.0


@dataclass(frozen=True)
class AgentFinding:
    finding_id: str
    pr_id: str
    severity: str
    actioned_by_human: bool
    prevented_defect: bool


def classify_risk_tier(pr: PullRequest) -> str:
    """Small diffs touching protected paths are NEVER low risk."""
    if any(p.startswith(PROTECTED_PATH_PREFIXES) for p in pr.paths):
        return "CRITICAL"
    if pr.touches_public_contract or pr.lines_changed > 400:
        return "HIGH"
    if pr.lines_changed > 150:
        return "MEDIUM"
    return "LOW"


def required_review_hours(pr: PullRequest) -> float:
    tier = classify_risk_tier(pr)
    base = {"LOW": 0.4, "MEDIUM": 1.0, "HIGH": 2.2, "CRITICAL": 3.5}[tier]
    return round(base + min(3.0, pr.lines_changed / 400.0), 2)


def route_pull_requests(prs: Iterable[PullRequest], reviewers: list[Reviewer]) -> dict[str, object]:
    """Assign PRs respecting reviewer load ceilings and author-independence."""
    load = {r.name: r.assigned_hours for r in reviewers}
    cap = {r.name: r.max_weekly_hours for r in reviewers}
    assignments: list[dict[str, object]] = []
    queued_overflow: list[str] = []

    for pr in prs:
        tier = classify_risk_tier(pr)
        hrs = required_review_hours(pr)
        candidates = [
            r for r in reviewers
            if r.name != pr.author and (load[r.name] + hrs <= cap[r.name])
        ]
        if not candidates:
            queued_overflow.append(pr.pr_id)
            continue
        chosen = min(candidates, key=lambda r: load[r.name] / max(0.1, cap[r.name]))
        load[chosen.name] = round(load[chosen.name] + hrs, 2)
        assignments.append({
            "pr_id": pr.pr_id,
            "tier": tier,
            "reviewer": chosen.name,
            "hours": hrs,
            "human_approval_required": True,  # Agent findings NEVER grant merge authority
        })
    return {"assignments": assignments, "overflow_queue": queued_overflow, "final_load": load}


def score_agent_findings(findings: Iterable[AgentFinding]) -> dict[str, float | int | None]:
    """Distinguish emitted findings from human-actioned findings and prevented defects."""
    flist = list(findings)
    total = len(flist)
    if total == 0:
        return {"total": 0, "actioned": 0, "actioned_rate": None, "defect_precision": None}
    actioned = sum(1 for f in flist if f.actioned_by_human)
    prevented = sum(1 for f in flist if f.prevented_defect)
    return {
        "total": total,
        "actioned": actioned,
        "actioned_rate": round(actioned / total, 4),
        "defect_precision": round(prevented / total, 4),
    }


def run_reference_scenario() -> dict[str, object]:
    prs = [
        PullRequest("PR-101", 12, ("payments/rounding_rule.py",), False, "dev_a"),  # Failure injection: tiny diff, critical path!
        PullRequest("PR-102", 90, ("ui/help_banner.tsx",), False, "dev_b"),
        PullRequest("PR-103", 520, ("api/orders.py",), True, "dev_c"),
        PullRequest("PR-104", 210, ("payroll/rounding/tax.py",), True, "dev_a"),
    ]
    revs = [
        Reviewer("Josh Treadwell", frozenset({"payments", "payroll"}), max_weekly_hours=6.0),
        Reviewer("Grace Oyinlola", frozenset({"api", "ui", "payroll"}), max_weekly_hours=6.0),
    ]
    routing = route_pull_requests(prs, revs)
    findings = [
        AgentFinding("F1", "PR-101", "HIGH", True, True),
        AgentFinding("F2", "PR-102", "LOW", False, False),
        AgentFinding("F3", "PR-103", "HIGH", True, False),
        AgentFinding("F4", "PR-104", "CRITICAL", True, True),
    ]
    return {"routing": routing, "agent_findings": score_agent_findings(findings)}


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
