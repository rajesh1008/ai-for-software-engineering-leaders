"""Chapter 26 Lab: Team-level adoption diagnostics from gateway logs with minimum cohort privacy k-anonymity guard."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class TeamAdoptionCohort:
    team_id: str
    headcount: int
    active_gateway_users: int
    verified_outcome_delta_pct: float
    friction_tickets_open: int


def publish_safe_adoption_view(cohorts: list[TeamAdoptionCohort], min_cohort_size: int = 5) -> dict[str, object]:
    """Suppress cohorts below k-anonymity floor to prevent individual surveillance; surface friction drivers."""
    published = []
    suppressed = []
    for c in cohorts:
        if c.headcount < min_cohort_size:
            suppressed.append(c.team_id)
            continue
        rate = round(c.active_gateway_users / c.headcount, 4)
        diagnosis = "FRICTION_BLOCKED" if (rate < 0.4 and c.friction_tickets_open >= 3) else ("HEALTHY_ADOPTION" if rate >= 0.6 else "INVESTIGATE_FIT")
        published.append({
            "team_id": c.team_id,
            "active_rate": rate,
            "outcome_delta_pct": c.verified_outcome_delta_pct,
            "diagnosis": diagnosis,
        })
    return {"published_teams": published, "suppressed_small_cohorts": suppressed}


def run_reference_scenario() -> dict[str, object]:
    cohorts = [
        TeamAdoptionCohort("team-payments", 12, 9, 11.5, 1),
        TeamAdoptionCohort("team-cobol", 10, 2, -1.0, 5),
        TeamAdoptionCohort("team-exec-arch", 3, 2, 4.0, 0),
    ]
    return publish_safe_adoption_view(cohorts)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
