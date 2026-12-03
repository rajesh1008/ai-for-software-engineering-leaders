# AI for Software Engineering Leaders: Companion Code

**Measure Before You Mandate: Running AI-Assisted Development at Scale**  
**Author:** Rajesh Ranjan Mahapatra

This repository contains the complete **chapter-wise companion laboratories, synthetic datasets and automated test suites** for *AI for Software Engineering Leaders: Measure Before You Mandate*.

Every laboratory is deterministic, runs locally using only the **Python 3.11+ standard library**, and requires **no paid API keys, cloud credentials or client data**. All numerical datasets (Harrowgate Software and Oldcastle Studio) are synthetic teaching fixtures designed to make measurement contracts, financial ledgers, causal trials, data-readiness spines and bounded coding-agent harnesses directly inspectable.

## Quickstart

```bash
git clone https://github.com/rajesh1008/ai-for-software-engineering-leaders.git
cd ai-for-software-engineering-leaders
python3 run_all_tests.py
```

## Chapter-Wise Companion Code

| Chapter | Title | Modules | Test Suites |
|---|---|---:|---:|
| [Chapter 01](chapters/chapter-01/) | Twelve Hundred Seats, One Promised Percentage and an Incident Chart Going the Wrong Way | 13 | 13 |
| [Chapter 02](chapters/chapter-02/) | Where the Money Is in AI-Assisted Development: Cycle Time, Rework, Incidents and the Estate Nobody Can Change | 13 | 13 |
| [Chapter 03](chapters/chapter-03/) | What a Model Can and Cannot Do With Pull Requests, Reviews, Tests, Pipeline Runs, Incidents and Tool Telemetry | 8 | 8 |
| [Chapter 04](chapters/chapter-04/) | The First Workflow: Diagnosis, Observation and the Week-One Decision | 7 | 7 |
| [Chapter 05](chapters/chapter-05/) | Evidence Grades, Competing Research and the Claim-Status Ledger | 13 | 13 |
| [Chapter 06](chapters/chapter-06/) | Engineering Intelligence: Telemetry, Outcome Joins and Data Readiness | 18 | 18 |
| [Chapter 07](chapters/chapter-07/) | Repository Context, Task Contracts and Bounded Coding Agents | 6 | 5 |

## Running an Individual Chapter

```bash
cd chapters/chapter-01
python3 -m unittest discover -s tests -v
```

```bash
cd chapters/chapter-07
python3 repo_intelligence_lab.py
python3 -m unittest discover -s tests -v
```

## Disclaimer

Harrowgate Software and Oldcastle Studio, their people, transactions, datasets and numerical fixtures are fictional teaching composites. The engineering methods, verification contracts and harnesses are transferable; any production implementation must validate local baselines, security boundaries and regulatory obligations.
