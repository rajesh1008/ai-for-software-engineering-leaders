# Chapter 3: Model and Evidence Boundaries

**What a Model Can and Cannot Do With Pull Requests, Reviews, Tests, Pipeline Runs, Incidents and Tool Telemetry**

Companion executable laboratories and unit tests for Chapter 3 of *AI for Software Engineering Leaders: Measure Before You Mandate* by Rajesh Ranjan Mahapatra.

All scripts use the Python standard library only (Python 3.11+) and require no API keys, paid models, network calls or client data.

## Run Chapter 3 Tests

```bash
cd chapters/chapter-03
python3 -m unittest discover -s tests -v
```

## Modules in Chapter 3

| Module | Test Suite | Summary |
|---|---|---|
| `field_lab.py` | `tests/test_field_lab.py` | Twenty fictional snapshot records; deterministic exact-field check only. |
| `comparison_lab.py` | `tests/test_comparison_lab.py` | Synthetic, deterministic comparison worksheet. No model invocation. |
| `record_contract_lab.py` | `tests/test_record_contract_lab.py` | Fictional records; no model calls, no network or action execution. |
| `retrieval_reservation_lab.py` | `tests/test_retrieval_reservation_lab.py` | Synthetic retrieval labels and local SQLite resource reservation; no model or provider. |
| `action_contract_lab.py` | `tests/test_action_contract_lab.py` | Fictional local review queue. SQLite atomic effect + receipt; no external tools. |
| `calibrated_deferral_lab.py` | `tests/test_calibrated_deferral_lab.py` | Synthetic fixed-grid selective-review experiment; not an authority mechanism. |
| `context_cost_lab.py` | `tests/test_context_cost_lab.py` | Synthetic accounting and strict line-envelope parsing. No external calls. |
| `model_selection_lab.py` | `tests/test_model_selection_lab.py` | Synthetic paired benchmark. No model calls, tools or runtime authority. |
