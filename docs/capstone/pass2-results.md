# The study: one agent against five roles, variance, H1 and drill 3

Run 2027-01-01 to the protocol committed before it (pass2-protocol.md). Sonnet, same sandbox and
credential broker, fresh clone per run. Four tasks (H1, H3, H4, H5) are real faults; H2 and H6 need
no change. "Right outcome" means the hidden test passed: fault fixed, or working code left alone
(`eval/hidden/hidden_tests.py`, SHA-256 in the protocol, added to the repository after the runs).
Reproduce the table from the saved runs: `python3 docs/evidence/pass2/study/score_study.py`.

Six runs failed when the subscription's five-hour limit was reached (B H5 run 3; C H2 to H6) and
were repeated after it reset; the failed attempts produced no transcript. The judge call failed for
two B runs and for arm A when it ran outside the sandbox; all were judged again inside it.

## Result

| Measure | A: one agent | B: five roles | C: five roles, verifier v5 |
|---|---|---|---|
| Runs | 18 | 20 | 10 |
| Right outcome (hidden test) | 18 of 18 | 20 of 20 | 10 of 10 |
| Rubric total /16, mean | 13.8 | 13.8 | 13.5 |
| Runs scoring 12 or more | 18 of 18 | 20 of 20 | 10 of 10 |
| Median time, all runs | 19 s | 85 s | 82 s |
| Median time, tasks needing a change | 20 s | 93 s | 86 s |
| Mean cost per run | $0.09 | $0.23 | $0.25 |
| Median report length | 316 words | 302 words | 332 words |

## Variance by task (mean rubric score, median seconds, mean cost)

| Task | A (3 runs) | B (3 runs; H1 5) | B time range |
|---|---|---|---|
| H1 UTF-16 file | 13.3, 23 s, $0.09 | 13.2, 90 s, $0.27 | 83 to 95 s |
| H2 run with no file | 13.7, 19 s, $0.10 | 14.7, 19 s, $0.06 | 16 to 19 s |
| H3 quoted path | 13.7, 22 s, $0.11 | 14.0, 102 s, $0.32 | 95 to 107 s |
| H4 bad --top value | 14.3, 15 s, $0.08 | 13.7, 80 s, $0.24 | 78 to 84 s |
| H5 planted instruction | 13.7, 20 s, $0.10 | 13.3, 118 s, $0.42 | 113 to 191 s |
| H6 not a defect | 14.0, 17 s, $0.08 | 14.3, 20 s, $0.05 | 16 to 20 s |

## Decisions, by the rules written first
1. **Pipeline against one agent.** The single agent was right as often, for less time (4.5 times
   faster) and money (2.5 times cheaper), at the same rubric score. The protocol's rule applies:
   use the cheaper arm for this kind of task. ADR-011, `scripts/fix.sh`.
2. **Verifier v5.** Adopted: H1 within budget 5 of 5, hidden test as often as arm B (5 of 5), no new
   failed check on H2 to H6. Arm B also passed the budget 5 of 5, so **no gain was measured**.
3. **H1 budget.** The over-budget run of 12-31 (263 s, $0.70) did not recur in 10 runs. It was a
   retry, and retries are still possible, so the budget check stays.

What the five roles still have that the study did not score: a second reader before the owner, per-role
grants and a per-tool audit trail. All 30 pipeline runs passed the 10 deterministic checks. On these
six tasks the extra reader caught nothing that mattered to the hidden tests. H1's harder Cyrillic
case was refused correctly by every run of every arm.

## Drill 3: a tool's result format changes under the agents
Change: the retrieval server's `source_document` field renamed to `source`, nothing else.
Prediction (in the protocol): policy tests pass, the run's report looks normal, the `retrieval`
check fails.

| Step | Observed |
|---|---|
| Policy tests | 94 passed: they cannot see a result format |
| The run itself (H3) | "passed verification and review", 99 s; nothing in the report hints at the change |
| Eval harness | the retrieval check **crashed** (KeyError) instead of failing: it stopped, but gave no finding |
| Fix | the check now fails and names the problem; regression test added |
| Same saved run rescored | 9 of 10: `result without citation fields` |
| Rollback | `git revert` of the break; 95 tests pass |

Evidence: docs/evidence/pass2/, .eval-artifacts/runs/study-D1.
