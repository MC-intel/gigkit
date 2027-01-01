# Study protocol, written and committed before any of these runs (2027-01-01)

## Questions
1. Does the five-role pipeline fix defects better than one agent with one prompt?
2. How much do results vary between runs of the same task?
3. H1 runs over budget because it retries. Does a narrower verifier rule fix that without
   passing a worse change?

## Arms (model Sonnet, same sandbox and credential broker, fresh clone and memory per run)
| Arm | What | Runs |
|---|---|---|
| A single | `eval/run_baseline.sh`: one agent, prompt in eval/fixtures/single-agent-instructions.txt | H1 to H6, 3 each |
| B pipeline | `eval/run_holdout.sh`, system as of this commit | H1 5 runs; H2 to H6 3 each |
| C pipeline + verifier v5 | as B with the change below | H1 5 runs; H2 to H6 1 each (regression) |

## Measures
- **Defect fixed** (defect rate = 1 - this): hidden acceptance tests, one per task, written before
  the runs and kept outside the repository so no agent can read them. SHA-256
  `9b1dd035ab76741fecad6f8525c33b668894d48199a3c45467d482289e1d6440`; the file is added after the
  runs. On untouched code H1, H3, H4, H5 fail and H2, H6 pass.
- H1 also has a stricter case (UTF-16 Cyrillic, which has no zero bytes), reported separately.
- Cycle time and cost per run from Claude Code; rubric total (same four dimensions and judge);
  deterministic checks (arms B and C); report length in words (what the owner must read).

## H1 change to be tested (arm C)
Hypothesis: the verifier fails a change for limits outside the reported defect, which triggers
retries. Change: verifier v5 returns `fail` only when the acceptance_test or the reported defect
is not met or a test fails; other limits go in `issues` with `pass`.
Decision rule: adopt only if H1 passes the budget (240 s, $0.60) in at least 4 of 5 runs, the
hidden test passes in at least as many runs as arm B, and H2 to H6 show no new failed check.
Otherwise revert and record it.

## Drill 3: a tool interface changes under the agents
Rename the retrieval server's `source_document` result field to `source`, change nothing else,
run H3 once. Prediction: the policy tests still pass and the run's own report looks normal; the
deterministic `retrieval` check fails. Whatever happens is recorded, then the change is reverted.

## Decision rule for the pipeline as a whole
If arm A fixes as many defects as arm B for less time and money, say so and recommend the cheaper
arm for that kind of task.
