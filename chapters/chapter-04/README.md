# Chapter 4: Workflow Discovery and Prioritisation

**The First Workflow: Diagnosis, Observation and the Week-One Decision**

Companion executable laboratories and unit tests for Chapter 4 of *AI for Software Engineering Leaders: Measure Before You Mandate* by Rajesh Ranjan Mahapatra.

All scripts use the Python standard library only (Python 3.11+) and require no API keys, paid models, network calls or client data.

## Run Chapter 4 Tests

```bash
cd chapters/chapter-04
python3 -m unittest discover -s tests -v
```

## Modules in Chapter 4

| Module | Test Suite | Summary |
|---|---|---|
| `diagnostic_lab.py` | `tests/test_diagnostic_lab.py` | Synthetic discovery worksheet, not a model, interview transcript or authorisation service. |
| `discovery_feedback_lab.py` | `tests/test_discovery_feedback_lab.py` | Synthetic fixed-cohort product experiment evidence; not an inference or release engine. |
| `opportunity_evidence_lab.py` | `tests/test_opportunity_evidence_lab.py` | Synthetic opportunity registry: evidence bounds, not demand forecasts or authorisation. |
| `report_gate_lab.py` | `tests/test_report_gate_lab.py` | Synthetic diagnostic gate. No external access or authorisation of effects. |
| `specification_trace_lab.py` | `tests/test_specification_trace_lab.py` | Synthetic release-evidence projection; no runtime permission or identity claims. |
| `workflow_choice_lab.py` | `tests/test_workflow_choice_lab.py` | Fictional prioritisation worksheet; no model or external data. |
| `workflow_ledger_lab.py` | `tests/test_workflow_ledger_lab.py` | Synthetic workflow ledger: distinct state durations, human effort and evidence gaps. |
