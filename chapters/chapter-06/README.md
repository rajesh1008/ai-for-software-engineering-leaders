# Chapter 6: Engineering Intelligence and Data Readiness

**Engineering Intelligence: Telemetry, Outcome Joins and Data Readiness**

Companion executable laboratories and unit tests for Chapter 6 of *AI for Software Engineering Leaders: Measure Before You Mandate* by Rajesh Ranjan Mahapatra.

All scripts use the Python standard library only (Python 3.11+) and require no API keys, paid models, network calls or client data.

## Run Chapter 6 Tests

```bash
cd chapters/chapter-06
python3 -m unittest discover -s tests -v
```

## Modules in Chapter 6

| Module | Test Suite | Summary |
|---|---|---|
| `assurance_projection_lab.py` | `tests/test_assurance_projection_lab.py` | Synthetic readiness report: fail closed, exact scope, no raw values in export. |
| `balanced_health_lab.py` | `tests/test_balanced_health_lab.py` | Synthetic team-period health; no individual identifiers or composite rankings. |
| `comparative_release_lab.py` | `tests/test_comparative_release_lab.py` | Synthetic teaching fixtures: common-period comparison and transactional promotion. |
| `delivery_reconciliation_lab.py` | `tests/test_delivery_reconciliation_lab.py` | Synthetic coverage and delivery reconciliation, not a production sender. |
| `engineering_event_store.py` | `tests/test_engineering_event_store.py` | Synthetic local ingestion slice: immutable revisions, atomic offsets, as-of replay. |
| `flow_constraint_lab.py` | `tests/test_flow_constraint_lab.py` | Deterministic, discrete-day teaching model. No provider calls or personal telemetry. |
| `integrated_assurance_lab.py` | `tests/test_integrated_assurance_lab.py` | Local synthetic assurance-chain exercise. Identities and source authenticity are assumed. |
| `material_change_gateway_lab.py` | `tests/test_material_change_gateway.py` | Synthetic policy oracle; no actual model, network or repository operation. |
| `outcome_join_lab.py` | `tests/test_outcome_join_lab.py` | Fictional 14-team delivery evidence join; no model calls or personal data. |
| `quarter_reconciliation_lab.py` | `tests/test_quarter_reconciliation_lab.py` | Reconstructed synthetic C051-style quarterly illustration; not recovered historical bytes. |
| `readiness_lineage_lab.py` | `tests/test_readiness_lineage_lab.py` | Fictional, deterministic readiness/lineage/disclosure exercise; no release authority. |
| `readiness_revision_lab.py` | `tests/test_readiness_revision_lab.py` | Fictional local transaction lab. Trusted caller identities; no live release or model calls. |
| `release_portfolio_lab.py` | `tests/test_release_portfolio_lab.py` | Synthetic exact additive query portfolio audit; no DP or release authorisation. |
| `report_release_lab.py` | `tests/test_report_release_lab.py` | Fictional report release lab. Local SQLite only; no real identities or model calls. |
| `sensitivity_remediation_lab.py` | `tests/test_sensitivity_remediation_lab.py` | Independent fictional sensitivity fixture; no workforce records or model calls. |
| `team_coverage_lab.py` | `tests/test_team_coverage_lab.py` | Synthetic one-day, disjoint-cohort release checker. Not a privacy guarantee. |
| `team_uncertainty_lifecycle_lab.py` | `tests/test_team_uncertainty_lifecycle_lab.py` | Synthetic teaching oracle, not real workforce telemetry or a privacy guarantee. |
| `telemetry_identity_lab.py` | `tests/test_telemetry_identity_lab.py` | Synthetic, metadata-only inline suggestion lifecycle; no employee records. |
