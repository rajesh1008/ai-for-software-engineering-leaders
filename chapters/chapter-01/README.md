# Chapter 1: Measuring Engineering Outcomes

**Twelve Hundred Seats, One Promised Percentage and an Incident Chart Going the Wrong Way**

Companion executable laboratories and unit tests for Chapter 1 of *AI for Software Engineering Leaders: Measure Before You Mandate* by Rajesh Ranjan Mahapatra.

All scripts use the Python standard library only (Python 3.11+) and require no API keys, paid models, network calls or client data.

## Run Chapter 1 Tests

```bash
cd chapters/chapter-01
python3 -m unittest discover -s tests -v
```

## Modules in Chapter 1

| Module | Test Suite | Summary |
|---|---|---|
| `outcome_lab.py` | `tests/test_outcome_lab.py` | Synthetic Chapter 1 fixture; deterministic Python 3.11+; no network. |
| `retention_lab.py` | `tests/test_retention_lab.py` | Independent synthetic first-removal fixture. No model or external data. |
| `scoreboard_lab.py` | `tests/test_scoreboard_lab.py` | Join the original synthetic deployment fixture with illustrative review records. |
| `acceptance_challenge.py` | `tests/test_acceptance_challenge.py` | A synthetic counterfactual variant, not an empirical result or causal estimate. |
| `approval_lab.py` | `tests/test_approval_lab.py` | Synthetic reconciliation exercise. Not an authorization service. |
| `assignment_lab.py` | `tests/test_assignment_lab.py` | Synthetic assignment-policy estimands, not a causal estimator for field data. |
| `capability_maturity_lab.py` | `tests/test_capability_maturity_lab.py` | Deterministic fictional capability assessment, not an accreditation or authorisation service. |
| `capability_portfolio_lab.py` | `tests/test_capability_portfolio_lab.py` | Synthetic readiness inventory, paired assessment and remediation scheduling. |
| `cohort_lab.py` | `tests/test_cohort_lab.py` | Synthetic comparison; Python 3.11+, standard library, no model or network. |
| `decision_lab.py` | `tests/test_decision_lab.py` | Synthetic, risk-specific expansion screen. No causal or production authority. |
| `flow_lab.py` | `tests/test_flow_lab.py` | Synthetic deterministic single-reviewer and capacity accounting exercises. |
| `portfolio_lab.py` | `tests/test_portfolio_lab.py` | Synthetic portfolio measurement; no model, network, or company data. |
| `snapshot_lab.py` | `tests/test_snapshot_lab.py` | Synthetic revision binding. A digest is not an authentication mechanism. |
