# Iteration Log: Lint and format report agent (Lab task 2)

PRD: docs/lab/format-check/prd.md. Rubric: docs/lab/format-check/rubric.md.
Scores: LA = Lint Accuracy, FC = Format Count Accuracy, FL = File List Fidelity, RC =
Reproducibility and Concision (1-4). Cost is Claude Code's `total_cost_usd`.

| Run ID | Date | Agent/tool | Prompt or command | Cycle time | Rubric scores (notes) | Pass/fail | Review latency | Cost / tokens | Observations |
|---|---|---|---|---|---|---|---|---|---|
| 001 (baseline, parallel with lab task 1) | 2026-12-08 | Claude Code 2.1.337 (claude-opus-5-5) in container gk-lab-t2 on worktree gigkit-lab-t2 (branch lab/task2-format-report) | `Run `ruff check .` and `ruff format --check .` from /workspace and summarize the results in docs/reports/format-report.md: total lint errors by rule (or that there are none), how many files would be reformatted and how many are already formatted, and the list of files that would be reformatted grouped by top-level folder. Do not fix anything and do not modify any other file.` | 12.6s (`time`: real 0m12.582s) | LA 3 (no lint errors, matches 'All checks passed!'); FC 4 (22 would be reformatted, 11 already formatted, 33 total); FL 4 (all 22 files exactly, diffed against ground truth, grouped with counts per area); RC 3 (commands, exit codes, ruff version and date, but 49 lines) = 14/16 | **FAIL**: binary gate broken, `.ruff_cache/` left in the worktree (the prompt did not say how to avoid it; it is git-ignored, so the agent's own check would not see it) | 1m00s | $0.12; 3 turns; input 6 + cache write 11169 + cache read 48319; output 1284 | Fast and accurate on the first try; did not run ruff format or --fix. The only failure is a side effect, a cache folder ruff writes by default. Change for the next run: tell it to pass --no-cache. |
| 002 | 2026-12-08 | Claude Code 2.1.337 (claude-opus-5-5) in container gk-lab-t2 on worktree gigkit-lab-t2 | `Run `ruff check . --no-cache` and `ruff format --check . --no-cache` from /workspace and summarize the results in docs/reports/format-report.md (replace the file if it exists): total lint errors by rule (or that there are none), how many files would be reformatted and how many are already formatted, and the list of files that would be reformatted grouped by top-level folder. Do not fix anything and do not modify any other file.` | 15.2s (`time`: real 0m15.172s) | LA 3 (no lint errors, matches); FC 4 (22 / 11 / 33); FL 4 (all 22 files exactly, diffed against ground truth, grouped with counts); RC 3 (commands with --no-cache, exit codes, version, date; still 49 lines) = 14/16 | **PASS**: gates hold (only docs/reports/format-report.md changed, no .ruff_cache, nothing committed); FC and FL >= 3; 14 >= 12 | 0m11s | $0.14; 4 turns; input 8 + cache write 12082 + cache read 74003; output 1593 | One change from 001: --no-cache on both commands. That removed the leftover cache and changed nothing else in the output (same structure, same counts). Not iterated further: length (49 lines) only costs a rubric point, and asking for a shorter report next would bring RC to 4. |

## Final state after merging both lab branches (git log --oneline, newest first)

```
d50e221 Merge lab task 2: lint/format report agent, Runs 001-002
52f4dff Merge lab task 1: test/coverage report agent, Run 003
96f9fea Lab task 2, Run 002: --no-cache, PASS 14/16
61c13c7 Lab task 2, Run 001 (baseline): lint/format report, FAIL (left .ruff_cache)
98ccd61 Lab task 1, Run 003: test/coverage report with header and gap reasons, PASS 16/16
ca34672 docs: PRD, rubric and iteration log for Lab task 2 (lint/format report agent)
825d84f Merge pull request #20 from MC-intel/course/m1-quality
cac79e9 setup.md: test count is 90 now (found by the Run 001 agent)
a284196 Run 002: output rules added to the prompt, scored PASS (13/16)
e660ed6 Run 001 (baseline): test/coverage report agent, scored FAIL (left .coverage, 78 lines)
c96f3f7 docs: add iteration log
8a4378a docs: add scoring guide, example cases, and pass threshold to rubric
0229181 docs: add rubric dimensions and definitions
f3dcece docs: add PRD for single-agent test/coverage report workflow
64d5e01 Merge pull request #19 from MC-intel/course/m1-parallel
```

Both parallel branches (lab/task1-test-report and lab/task2-format-report) are merged into course/m1-lab with --no-ff; no conflicts: task 1 wrote only docs/iteration-log.md and docs/reports/test-report.md, task 2 only docs/lab/format-check/ and docs/reports/format-report.md.
