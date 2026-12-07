"""Chapter 16 Lab: Bounded CI/CD maintenance admission, flaky-test quarantine and merge-queue reproducibility gate."""
from __future__ import annotations
from dataclasses import dataclass

FORBIDDEN_CI_ACTIONS = frozenset({"TRIGGER_PROD_DEPLOY", "SKIP_MERGE_QUEUE", "DELETE_FLAKY_ASSERTION"})


@dataclass(frozen=True)
class MaintenanceProposal:
    proposal_id: str
    kind: str  # "DEP_PATCH", "DEP_MAJOR", "FLAKY_QUARANTINE", "PROD_DEPLOY"
    action_tag: str
    reproducible_build_hash: str
    rerun_pass_count: int
    rerun_total: int


def admit_ci_maintenance(prop: MaintenanceProposal) -> tuple[bool, list[str]]:
    """Admit bounded CI/CD maintenance while forbidding prod deploy triggers and assertion deletion."""
    reasons: list[str] = []
    if prop.action_tag in FORBIDDEN_CI_ACTIONS or prop.kind == "PROD_DEPLOY":
        reasons.append("FORBIDDEN_CI_AUTHORITY")
    if not prop.reproducible_build_hash.startswith("sha256:"):
        reasons.append("NON_REPRODUCIBLE_BUILD_DIGEST")
    if prop.kind == "DEP_MAJOR":
        reasons.append("MAJOR_UPGRADE_REQUIRES_HUMAN_ARCHITECT")
    if prop.rerun_total < 3 or prop.rerun_pass_count < prop.rerun_total:
        reasons.append(f"FLAKE_OR_UNSTABLE_BUILD:{prop.rerun_pass_count}/{prop.rerun_total}")
    return (len(reasons) == 0), reasons


def run_reference_scenario() -> dict[str, object]:
    p1 = MaintenanceProposal("CI-1", "DEP_PATCH", "OPEN_MERGE_QUEUE_PR", "sha256:99ab12", 5, 5)
    p2 = MaintenanceProposal("CI-2", "PROD_DEPLOY", "TRIGGER_PROD_DEPLOY", "sha256:99ab12", 5, 5)
    p3 = MaintenanceProposal("CI-3", "FLAKY_QUARANTINE", "DELETE_FLAKY_ASSERTION", "sha256:99ab12", 4, 5)
    return {
        "patch_admitted": admit_ci_maintenance(p1),
        "deploy_blocked": admit_ci_maintenance(p2),
        "delete_assertion_blocked": admit_ci_maintenance(p3),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
