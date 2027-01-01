# Impact report and tool-evolution drill

Numbers are measured (2026-12-08, 12-10 and 12-31) unless marked **projected**. Cost is Claude
Code's list-price estimate; the account is a subscription. One run per row unless stated.

![Holdout score, cost and time](impact.png)

## Bottom line
The fuller pipeline adds two things a buyer cares about, an independent review and a checked
buyer note. It did **not** raise holdout scores, costs more, takes longer, writes longer reports,
and H1 now misses its budget. I keep it because the owner's risk is a bad delivery, and say so.

## Same holdout tasks: three agents (12-08) against five (12-31)

| Measure | Three agents | Five agents |
|---|---|---|
| Quality, rubric /16 (H2, H3, H4) | 15, 13, 14 | 15, 13, 14 |
| H1 | 14, passed | failed budget, not scored |
| Passing both layers | 4 of 4 | 5 of 6 (H1 fails) |
| Cycle time, full fix (H3, H4) | 90 s, 71 s | 106 s, 81 s |
| Cost, full fix (H3, H4) | $0.26, $0.19 | $0.34, $0.26 |
| Report length, lines (H1 to H4) | 13, 20, 12, 16 | 27, 22, 22, 21 |

Review latency was not timed for the defect workflow. Report length is the proxy, and it got
worse. Detail: holdout-results.md.

## Against the Module 1 baseline (same test-report task)

| Measure | Baseline run 001 | Final prompt run 003 | 12-10, 3 runs |
|---|---|---|---|
| Cycle time | 68.6 s | 42.0 s | 42.5, 40.3, 39.9 s |
| Cost per run | $0.36 | $0.23 | $0.29, $0.22, $0.15 |
| Quality | 14/16, failed a gate | 16/16 | gates held 3 of 3 |
| Review latency | 20 s | 29 s | not re-timed |
| Report lines | 78 | 29 | 29, 29, 29 |

This task shows the Module 1 gains held. The capstone did not target it.

## Defects
Faults in this system caught by its own evaluation before merge: a skipped verifier, a refused
retrieval that still passed, invented citations (holdout-2), untested byte order (holdout-3) and an
implementer change that made H1 fail (holdout-4). Product faults fixed with the workflow: a form
feed counted as a new line and a UTF-16 file refused without advice (issue #31 items 6 and 4).

## A change the evaluation rejected
Implementer v4 asked for a test per member of the input family, to lift H1 coverage. On H1 the
verifier then passed 1 of 4 runs against 4 of 4 before. Reverted (commit 4115499).

## Deterministic conversion (ADR-001)

| | Model judging | Script |
|---|---|---|
| Correct (6 cases x 3) | 18/18 | 18/18 |
| Time per check | 1.53 s | 0.022 s |
| Cost per check | $0.0127 | $0 |
| Same answer every time | observed, not guaranteed | by construction |
| Audit record | none | one log line per handoff |

## Tool-evolution drill
**Drill 1: revoke the triager's retrieval.** The real run's retrieve call was denied. The policy
test caught it; the eval harness did **not** (8/8, the verifier's results satisfied the check).
Fixed the check: the saved run then scored 7/8 and seven earlier runs stayed 8/8. Grant
revocation reverted, policy tests passing, rollback logged.

**Drill 2: all roles on claude-haiku.** Same path, 8/8, rubric 13/16, 87.6 s, $0.016 against
$0.20 to $0.22 on Sonnet. One run each, so the default stays Sonnet.

**Reliability:** with a $0.01 budget a run failed, retried once, then stopped with "escalate to
owner" and changed no files (docs/evidence/capstone/run-audit.jsonl).

## Value (**projected**, not measured)
If a hand fix with a test takes 30 minutes and reviewing the workflow's diff takes 5, each defect
saves about 23 minutes (30, less 5 of review and 1.6 of run) for about $0.35. At four defects a
month that is about 1.6 hours. Neither time has been measured, so treat the saving as a guess to be tested.

## Next
Time five hand fixes and five reviews; get H1 inside budget or route it differently; repeat each
task five times; try Haiku for the stop-path tasks.
