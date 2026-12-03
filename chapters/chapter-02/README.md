# Chapter 2: Engineering Investment Economics

**Where the Money Is in AI-Assisted Development: Cycle Time, Rework, Incidents and the Estate Nobody Can Change**

Companion executable laboratories and unit tests for Chapter 2 of *AI for Software Engineering Leaders: Measure Before You Mandate* by Rajesh Ranjan Mahapatra.

All scripts use the Python standard library only (Python 3.11+) and require no API keys, paid models, network calls or client data.

## Run Chapter 2 Tests

```bash
cd chapters/chapter-02
python3 -m unittest discover -s tests -v
```

## Modules in Chapter 2

| Module | Test Suite | Summary |
|---|---|---|
| `attribution_lab.py` | `tests/test_attribution_lab.py` | Synthetic Chapter 2 preparation: separate joint change from component contrasts. |
| `capacity_portfolio_lab.py` | `tests/test_capacity_portfolio_lab.py` | Synthetic, single-period investment selection. Integer hours and monetary units. |
| `committee_lab.py` | `tests/test_committee_lab.py` | Synthetic pack completeness and status checks, not financial or release approval. |
| `comprehension_lab.py` | `tests/test_comprehension_lab.py` | Synthetic change-level demonstration counts; not a scoring or approval service. |
| `debt_lifecycle_lab.py` | `tests/test_debt_lifecycle_lab.py` | Deterministic teaching fixture, not empirical AI productivity estimates. |
| `economics_lab.py` | `tests/test_economics_lab.py` | Synthetic Chapter 2 preparation: prevent overlapping valuations and false attribution. |
| `horizon_lab.py` | `tests/test_horizon_lab.py` | Synthetic, end-of-year incremental cash flows; no model or field data. |
| `lineage_renewal_lab.py` | `tests/test_lineage_renewal_lab.py` | Synthetic Chapter 2: manifest reconciliation and comparable renewal bounds. |
| `observation_lab.py` | `tests/test_observation_lab.py` | Fictional five-minute person-slot ledger; no employee data or model calls. |
| `renewal_lab.py` | `tests/test_renewal_lab.py` | Synthetic capacity valuation only; not cash ROI or a causal estimate. |
| `resource_observation_lab.py` | `tests/test_resource_observation_lab.py` | Synthetic resource observation ledger; no external calls or production evidence. |
| `shared_period_lab.py` | `tests/test_shared_period_lab.py` | C026 synthetic portfolio: arithmetic and rejection paths, not causal or field evidence. |
| `value_map_lab.py` | `tests/test_value_map_lab.py` | Independent fictional quarterly fixture; exact arithmetic, not causal estimates. |
