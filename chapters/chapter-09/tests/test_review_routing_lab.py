import unittest
from review_routing_lab import (
    PullRequest, Reviewer, AgentFinding, classify_risk_tier, route_pull_requests, score_agent_findings, run_reference_scenario
)


class TestReviewRoutingLab(unittest.TestCase):
    def test_small_diff_on_protected_path_is_critical(self):
        pr = PullRequest("PR-TINY", 4, ("payments/settlement.py",), False, "alice")
        self.assertEqual(classify_risk_tier(pr), "CRITICAL")

    def test_author_never_assigned_own_pr(self):
        pr = PullRequest("PR-1", 40, ("ui/a.ts",), False, "Josh")
        revs = [Reviewer("Josh", frozenset({"ui"}), 10.0)]
        res = route_pull_requests([pr], revs)
        self.assertEqual(res["assignments"], [])
        self.assertEqual(res["overflow_queue"], ["PR-1"])

    def test_load_ceiling_enforced(self):
        prs = [
            PullRequest("P1", 10, ("payments/a.py",), False, "a"),
            PullRequest("P2", 10, ("payments/b.py",), False, "a"),
        ]
        revs = [Reviewer("Bob", frozenset({"payments"}), 4.0)]
        res = route_pull_requests(prs, revs)
        self.assertEqual(len(res["assignments"]), 1)
        self.assertEqual(res["overflow_queue"], ["P2"])

    def test_findings_distinguish_actioned_from_prevented(self):
        stats = score_agent_findings([
            AgentFinding("1", "P1", "HIGH", True, True),
            AgentFinding("2", "P1", "LOW", True, False),
            AgentFinding("3", "P1", "LOW", False, False),
            AgentFinding("4", "P1", "LOW", False, False),
        ])
        self.assertEqual(stats["actioned_rate"], 0.5)
        self.assertEqual(stats["defect_precision"], 0.25)

    def test_reference_scenario(self):
        out = run_reference_scenario()
        self.assertEqual(out["agent_findings"]["total"], 4)


if __name__ == "__main__":
    unittest.main()
