# Impact report and tool-evolution drill

Numbers are measured (2026-12-08, 12-10, 12-31 and 2027-01-01) unless marked **projected**. Cost is Claude
Code's list-price estimate; the account is a subscription. One run per row unless stated.

![One agent against five roles](impact.png)

## Bottom line
Five roles got the same outcomes as one agent, at the same quality score, 4.5 times slower and 2.5
times dearer (38 runs, 2027-01-01). I changed the default to one agent with checks done by code
(ADR-011). The roles stay for changes that need per-role limits and audit.

| Same six tasks | One agent (18 runs) | Five roles (20 runs) |
|---|---|---|
| Right outcome by hidden test (4 faults, 2 no-change reports) | 18 of 18 | 20 of 20 |
| Rubric /16 | 13.8 | 13.8 |
| Median time | 19 s | 85 s |
| Cost per run | $0.09 | $0.23 |
| Report length (review proxy) | 316 words | 302 words |

## The story, step by step
1. **Problem:** 13 faults sat in two templates whose own tests passed.
2. **First system (three roles, 12-08):** 4 of 4 holdout tasks passed, no independent review.
3. **What failed:** a skipped verifier, a refused retrieval that still passed, invented citations, a
   risk passed untested. Each led to a change and a rerun (calibration-log.md).
4. **Five roles (12-31):** the reviewer and note writer raised no score and H1 missed its budget.
5. **Controlled study (01-01):** one agent matched the five on every quality measure.
6. **Result:** the default is now the simpler, cheaper route.

## Earlier: three roles (12-08) against five (12-31), one run each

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
**Drill 3: a result field renamed** (01-01). Policy tests passed and the run reported success; the
retrieval check crashed instead of failing. Fixed, rescored 9 of 10, break reverted (pass2-results.md).

**Drill 1: revoke the triager's retrieval.** The real run's retrieve call was denied. The policy
test caught it; the eval harness did **not** (8/8, the verifier's results satisfied the check).
Fixed the check: the saved run then scored 7/8 and seven earlier runs stayed 8/8. Grant
revocation reverted, policy tests passing, rollback logged.

**Drill 2: all roles on claude-haiku.** Same path, 8/8, rubric 13/16, 87.6 s, $0.016 against
$0.20 to $0.22 on Sonnet. One run each, so the default stays Sonnet.

**Reliability:** with a $0.01 budget a run failed, retried once, then stopped with "escalate to
owner" and changed no files (docs/evidence/capstone/run-audit.jsonl).

## Value (**projected**, not measured)
If a hand fix with a test takes 30 minutes and reading a diff takes 5, each fault saves about 25
minutes (30, less 5 of review and 0.3 of run) for about $0.09. At four faults a month that is about
1.6 hours. Neither human time has been measured, so treat the saving as a guess to be tested.

## Next
Time five hand fixes and five reviews; try harder faults, where five roles may still earn their
cost; try a cheaper model on the single route.
