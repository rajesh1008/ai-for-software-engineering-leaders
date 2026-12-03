# Chapter 5: Evaluating Evidence and Experimental Design

**Evidence Grades, Competing Research and the Claim-Status Ledger**

Companion executable laboratories and unit tests for Chapter 5 of *AI for Software Engineering Leaders: Measure Before You Mandate* by Rajesh Ranjan Mahapatra.

All scripts use the Python standard library only (Python 3.11+) and require no API keys, paid models, network calls or client data.

## Run Chapter 5 Tests

```bash
cd chapters/chapter-05
python3 -m unittest discover -s tests -v
```

## Modules in Chapter 5

| Module | Test Suite | Summary |
|---|---|---|
| `board_paper_lab.py` | `tests/test_board_paper_lab.py` | Deterministic acceptance checks for a fictional decision paper, not real approvals. |
| `claim_cost_lab.py` | `tests/test_claim_cost_lab.py` | Synthetic Chapter 5 cost allocation worksheet; no external services. |
| `claim_revision_lab.py` | `tests/test_claim_revision_lab.py` | Synthetic revision-bound ledger and workload reweighting. No model calls. |
| `cluster_time_lab.py` | `tests/test_cluster_time_lab.py` | Synthetic design exercises; not a production experiment allocator. |
| `cohort_missingness_lab.py` | `tests/test_cohort_missingness_lab.py` | Synthetic companion: a fixed roster, informative missingness and lifecycle invalidation. |
| `comparison_contract_lab.py` | `tests/test_comparison_contract_lab.py` | Exact arithmetic under stipulated assumptions; no real study estimates. |
| `evidence_grade_lab.py` | `tests/test_evidence_grade_lab.py` | Synthetic claim inventory; no real consultancy or model outputs. |
| `experiment_design_lab.py` | `tests/test_experiment_design_lab.py` | Synthetic planning and finite-cohort ITT; not production causal inference. |
| `heterogeneity_lab.py` | `tests/test_heterogeneity_lab.py` | Synthetic fixed-cohort binary outcome bounds and target standardisation. |
| `longitudinal_inference_lab.py` | `tests/test_longitudinal_inference_lab.py` | Synthetic, bounded teaching calculations; no production causal certification. |
| `quarter_claim_lab.py` | `tests/test_quarter_claim_lab.py` | Fictional teaching fixtures only; no model calls or enterprise observations. |
| `stratified_inference_lab.py` | `tests/test_stratified_inference_lab.py` | Design-based parallel cluster experiment, synthetic fixed cohorts. |
| `value_clock_lab.py` | `tests/test_value_clock_lab.py` | Fictional portfolio cohort; no empirical inference or model calls. |
