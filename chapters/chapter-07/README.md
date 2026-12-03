# Chapter 7: Repository Context, Task Contracts and Bounded Coding Agents

**Repository Context, Task Contracts and Bounded Coding Agents**

Companion executable laboratories and unit tests for Chapter 7 of *AI for Software Engineering Leaders: Measure Before You Mandate* by Rajesh Ranjan Mahapatra.

All scripts use the Python standard library only (Python 3.11+) and require no API keys, paid models, network calls or client data.

## Run Chapter 7 Tests

```bash
cd chapters/chapter-07
python3 -m unittest discover -s tests -v
```

## Modules in Chapter 7

| Module | Test Suite | Summary |
|---|---|---|
| `candidate_worker_c069.py` | fixture | Trusted, fixed teaching fixture. Never use this script to execute untrusted code. |
| `cross_repo_lab.py` | `tests/test_cross_repo_lab.py` | Synthetic, trusted local Git repositories. No candidate code execution or sandbox claim. |
| `git_scope_lab.py` | `tests/test_git_scope_lab.py` | Synthetic, local Git scope oracle. Not an OS sandbox or an authentication service. |
| `repo_intelligence_lab.py` | `tests/test_repo_intelligence_lab.py` | Harrowgate Lab L03: Hybrid Repository Intelligence, AST Symbol Graphs & Governed Memory. |
| `repository_context_lab.py` | `tests/test_repository_context_lab.py` | Synthetic context admission and independently specified patch acceptance. |
| `runtime_acceptance_lab.py` | `tests/test_runtime_acceptance_lab.py` | Synthetic action admission, fixed-fixture independent execution and local settlement. |
