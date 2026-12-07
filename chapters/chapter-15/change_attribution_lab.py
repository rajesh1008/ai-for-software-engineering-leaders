"""Chapter 15 Lab: Honest per-change AI attribution spine, IP/licence clearance and confidentiality-safe client assurance packs."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ReleaseChangeRecord:
    commit_sha: str
    pr_id: str
    gateway_session_id: str | None
    model_touched: bool
    human_reviewer: str
    ip_licence_cleared: bool
    internal_prompt_text: str


def build_client_assurance_statement(release_id: str, changes: list[ReleaseChangeRecord]) -> dict[str, object]:
    """Produce a client-safe assurance ledger without leaking internal prompts or session secrets."""
    total = len(changes)
    touched = [c for c in changes if c.model_touched]
    unattributed = [c.commit_sha for c in touched if not c.gateway_session_id]
    unreviewed = [c.commit_sha for c in changes if not c.human_reviewer.strip()]
    ip_blocked = [c.commit_sha for c in changes if not c.ip_licence_cleared]

    # Strip all internal prompt text from external rows
    safe_rows = [
        {
            "commit_sha": c.commit_sha[:12],
            "pr_id": c.pr_id,
            "ai_assisted": c.model_touched,
            "human_verified": bool(c.human_reviewer.strip()),
            "ip_cleared": c.ip_licence_cleared,
        }
        for c in changes
    ]
    return {
        "release_id": release_id,
        "total_changes": total,
        "ai_assisted_changes": len(touched),
        "unattributed_ai_changes": unattributed,
        "unreviewed_changes": unreviewed,
        "ip_blocked_changes": ip_blocked,
        "assurance_ready": (len(unattributed) == 0 and len(unreviewed) == 0 and len(ip_blocked) == 0 and total > 0),
        "client_rows": safe_rows,
    }


def run_reference_scenario() -> dict[str, object]:
    changes = [
        ReleaseChangeRecord("a1b2c3d4e5f601", "PR-801", "GW-991", True, "Josh Treadwell", True, "INTERNAL: client_secret_hint"),
        ReleaseChangeRecord("b2c3d4e5f60702", "PR-802", None, False, "Grace Oyinlola", True, ""),
        ReleaseChangeRecord("c3d4e5f6070803", "PR-803", None, True, "Josh Treadwell", True, "Shadow pasted snippet"),
    ]
    return build_client_assurance_statement("REL-2026-09", changes)


if __name__ == "__main__":
    import json
    print(json.dumps(run_reference_scenario(), indent=2))
