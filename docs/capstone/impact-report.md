# Impact report and tool-evolution drill

All numbers were measured on 2026-12-08 and 2026-12-10 unless marked **projected**. Costs are
Claude Code's list-price estimate; the account is a subscription. One run per row unless stated.

## Against the Module 1 baseline (same task: test and coverage report)

| Metric | Module 1 baseline (run 001) | Module 1 final prompt (run 003) | Today, same prompt, 3 runs |
|---|---|---|---|
| Cycle time | 68.6 s | 42.0 s | 42.5 / 40.3 / 39.9 s |
| Cost per run | $0.36 | $0.23 | $0.29 / $0.22 / $0.15 |
| Quality | 14/16, failed a gate (left .coverage) | 16/16, gates held | gates held 3/3; 94 tests and 98% reported; rubric not re-scored |
| Review burden (proxy: report lines) | 78 | 29 | 29 / 29 / 29 |
| Defects in output | 1 gate failure | 0 | 0 gate failures |

Review latency was measured in Module 1 (20 s, 29 s) and not re-timed today, so report length is the
proxy. This task shows the earlier prompt improvement held; the capstone work did not target it.

## The capstone workflow: first runs against today

| Metric | First runs (2026-12-08) | Today (2026-12-10, Sonnet) |
|---|---|---|
| Quality (rubric /16) | 10 (devA baseline), 14 (devB), holdout 14, 15, 13, 14 | 12 before orchestrator v4, 16 after |
| Cycle time, full path | 75 to 90 s | 63 to 76 s |
| Cost per full run | $0.19 to $0.26 | $0.20 to $0.24 |
| Defect rate (failed deterministic checks) | 2 of 8 in the faulted run, 0 of 8 otherwise | 0 of 8 in five Sonnet runs; 1 of 8 only in the drill rescore and the already-fixed case |
| Review latency | not recorded | not recorded; proxy: report fits one screen |

Different defects were used, so the time and cost ranges are not a controlled comparison.

Real defects fixed with the workflow today: a form feed counted as a new line, and a UTF-16 file
refused without advice (issue #31 items 6 and 4). Both have tests.

## Improvement cycles

| Evidence | Change | Rerun |
|---|---|---|
| Refused retrieval still passed 8/8 | retrieval check fails when every triager call errored | same run: 7/8; seven earlier runs: 8/8 |
| Report called the expected lesson write unrequested (3 of 3 runs) | orchestrator v4 | same defect: not flagged; rubric 12 to 16 |
| Every ground-truth query fell back to keywords | similarity floor 0.65 to 0.45 | 3/9 to 7/9, confidential still withheld; workflow 8/8 |

The workflow's own queries in that last rerun still scored under 0.45 and used keyword fallback.

## Deterministic conversion (ADR-001)

| | Model judging | Script |
|---|---|---|
| Correct (6 cases x 3) | 18/18 | 18/18 |
| Time per check | 1.53 s | 0.022 s |
| Cost per check | $0.0127 | $0 |
| Same answer every time | observed, not guaranteed | by construction |
| Audit record | none | one log line per handoff |

## Tool-evolution drill

**Drill 1: revoke the triager's retrieval permission.**
- Tried: allow-list and policy table set to NO, real run from a fresh clone.
- Broke: the triager's retrieve call returned authorization_denied.
- Detected: the policy test failed (the agent still listed the tool). The eval harness did **not**:
  8/8, because the verifier's results satisfied the retrieval check.
- Fixed: the check now fails if every triager retrieval errored.
- Result: the saved drill run scores 7/8; the revocation was reverted with git revert, policy tests
  45/45, rollback logged.

**Drill 2: swap the model (all roles) to claude-haiku.**
- Result: same path, 8/8, rubric 13/16 (coverage 3: no CR/CRLF test), 87.6 s, $0.016.
- Nothing broke in one run. About 1/14 the cost and 25% slower than Sonnet runs on this defect.
  Default stays Sonnet until at least five runs per model.

**Reliability test:** with a $0.01 budget the run failed, retried once, then stopped with
"escalate to owner" in the run audit log and changed no files.

## Value (**projected**, not measured)
Assumption: fixing a small template defect by hand with a test takes 30 minutes, and reviewing the
workflow's diff takes 5. Then each defect saves about 25 minutes for about $0.22 of model use. At
four defects a month that is about 1.7 hours. I have not timed myself on either figure.
