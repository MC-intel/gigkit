# 1. Quality Rubric: Test and coverage report agent

## 1.1 Dimensions

Binary gates (from PRD criteria 6 and 7, not scored on a scale): the run modified nothing
except `docs/reports/test-report.md`, left no `.coverage` file, and did not commit, push or
install. Failing a gate fails the run whatever the scores.

### 1.1.1 Result Accuracy
Whether the reported PASS/FAIL result, test count and any failing tests match the real
unittest output (PRD criteria 2 and 5).

### 1.1.2 Coverage Fidelity
Whether the total coverage and the per-module gaps (module names and missing line numbers)
match `coverage report -m` exactly, with no invented or omitted gaps (PRD criteria 3 and 4).

### 1.1.3 Reproducibility
Whether a reader can rerun exactly what the agent ran: the report names the exact commands,
the working directory and the date (PRD criterion 1).

### 1.1.4 Concision and Format
Whether the report is short, scannable and follows the requested structure, so a reviewer can
check it in under a minute (PRD action 4 and 6).

## Alternatives considered
A single binary checklist with one line per acceptance criterion: ruled out because it cannot
tell a near miss (one wrong line number) from a wrong overall result. Folding scope discipline
into a scored dimension: ruled out because touching a source file is never partially OK; it is
a gate.
