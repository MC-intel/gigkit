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

## 1.2 Scoring Guide

Scale: 1 Does not meet, 2 Partially meets, 3 Meets, 4 Exceeds.

### Result Accuracy
| Score | Meaning | Example case |
|---|---|---|
| 1 | Overall result wrong | Suite printed `FAILED (failures=1)`, report says PASS |
| 2 | Result right, details wrong | Says PASS but reports 85 tests when 90 ran |
| 3 | Result, count and failing tests all correct | "PASS, 90 tests, 0 failures", matching `Ran 90 tests ... OK` |
| 4 | Meets, plus useful context from the output | Also notes skipped tests or the run time, quoted from the output |

### Coverage Fidelity
| Score | Meaning | Example case |
|---|---|---|
| 1 | Total wrong or gaps invented | Reports 95% when `coverage report` says 98%, or lists a 100% module as a gap |
| 2 | Total right, gaps incomplete | Lists `demo.py` but omits `cli.py` line 50 |
| 3 | Total and every gap exact | `TOTAL 98%`; `__main__.py 1-5`, `check.py 100%` not listed, `demo.py 98, 131-132, 148-150` ... |
| 4 | Exact, plus a one-line reason per gap | "`__main__.py` is only run via `python3 -m gigkit`, never imported by tests" |

### Reproducibility
| Score | Meaning | Example case |
|---|---|---|
| 1 | No commands given | "I ran the tests" |
| 2 | Commands paraphrased | "ran unittest with coverage" |
| 3 | Exact commands and working directory | `cd /workspace && coverage run --source=gigkit -m unittest discover -s tests` |
| 4 | Meets, plus tool versions and date | Adds Python 3.12.x, coverage 7.6.10, the date |

### Concision and Format
| Score | Meaning | Example case |
|---|---|---|
| 1 | Raw dump or missing sections | Pastes the whole test log |
| 2 | Right content, hard to scan | Long prose, gaps buried in paragraphs |
| 3 | Requested sections, under 60 lines | Result, commands, coverage table of gaps |
| 4 | Meets and is under 40 lines with a one-line headline | "All 90 tests pass; 98% coverage; 5 modules with gaps" |

## Pass Threshold
A run passes if both binary gates hold, Result Accuracy and Coverage Fidelity score 3 or
higher, and the total of all four dimensions is at least 12 out of 16.

Reasoning: a report with a wrong result or wrong coverage numbers is worse than no report,
because people will trust it; those two are hard floors. Reproducibility and format matter
for review speed and allow some trade-off.

## Notes on Threshold Design
Considered a plain 3-or-higher floor on all four dimensions. Ruled out because a slightly long
but fully accurate report would fail, which says nothing about whether it can be trusted.
Considered an aggregate-only minimum of 12/16. Ruled out because a wrong coverage figure
(1) could pass with 4s elsewhere.

## Alternatives considered
A single binary checklist with one line per acceptance criterion: ruled out because it cannot
tell a near miss (one wrong line number) from a wrong overall result. Folding scope discipline
into a scored dimension: ruled out because touching a source file is never partially OK; it is
a gate.
