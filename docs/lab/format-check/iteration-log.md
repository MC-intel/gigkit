# Iteration Log: Lint and format report agent (Lab task 2)

PRD: docs/lab/format-check/prd.md. Rubric: docs/lab/format-check/rubric.md.
Scores: LA = Lint Accuracy, FC = Format Count Accuracy, FL = File List Fidelity, RC =
Reproducibility and Concision (1-4). Cost is Claude Code's `total_cost_usd`.

| Run ID | Date | Agent/tool | Prompt or command | Cycle time | Rubric scores (notes) | Pass/fail | Review latency | Cost / tokens | Observations |
|---|---|---|---|---|---|---|---|---|---|
| 001 (baseline, parallel with lab task 1) | 2026-12-08 | Claude Code 2.1.337 (claude-opus-5-5) in container gk-lab-t2 on worktree gigkit-lab-t2 (branch lab/task2-format-report) | `Run `ruff check .` and `ruff format --check .` from /workspace and summarize the results in docs/reports/format-report.md: total lint errors by rule (or that there are none), how many files would be reformatted and how many are already formatted, and the list of files that would be reformatted grouped by top-level folder. Do not fix anything and do not modify any other file.` | 12.6s (`time`: real 0m12.582s) | LA 3 (no lint errors, matches 'All checks passed!'); FC 4 (22 would be reformatted, 11 already formatted, 33 total); FL 4 (all 22 files exactly, diffed against ground truth, grouped with counts per area); RC 3 (commands, exit codes, ruff version and date, but 49 lines) = 14/16 | **FAIL**: binary gate broken, `.ruff_cache/` left in the worktree (the prompt did not say how to avoid it; it is git-ignored, so the agent's own check would not see it) | 1m00s | $0.12; 3 turns; input 6 + cache write 11169 + cache read 48319; output 1284 | Fast and accurate on the first try; did not run ruff format or --fix. The only failure is a side effect, a cache folder ruff writes by default. Change for the next run: tell it to pass --no-cache. |
| 002 | 2026-12-08 | Claude Code 2.1.337 (claude-opus-5-5) in container gk-lab-t2 on worktree gigkit-lab-t2 | `Run `ruff check . --no-cache` and `ruff format --check . --no-cache` from /workspace and summarize the results in docs/reports/format-report.md (replace the file if it exists): total lint errors by rule (or that there are none), how many files would be reformatted and how many are already formatted, and the list of files that would be reformatted grouped by top-level folder. Do not fix anything and do not modify any other file.` | 15.2s (`time`: real 0m15.172s) | LA 3 (no lint errors, matches); FC 4 (22 / 11 / 33); FL 4 (all 22 files exactly, diffed against ground truth, grouped with counts); RC 3 (commands with --no-cache, exit codes, version, date; still 49 lines) = 14/16 | **PASS**: gates hold (only docs/reports/format-report.md changed, no .ruff_cache, nothing committed); FC and FL >= 3; 14 >= 12 | 0m11s | $0.14; 4 turns; input 8 + cache write 12082 + cache read 74003; output 1593 | One change from 001: --no-cache on both commands. That removed the leftover cache and changed nothing else in the output (same structure, same counts). Not iterated further: length (49 lines) only costs a rubric point, and asking for a shorter report next would bring RC to 4. |

## Final state: both workflows integrated into main (git log --oneline captured from main)

Both lab branches were first merged with --no-ff into `course/m1-lab` (no conflicts: task 1 wrote
only docs/iteration-log.md and docs/reports/test-report.md, task 2 only docs/lab/format-check/ and
docs/reports/format-report.md), and `course/m1-lab` was then merged into `main` by pull request #21
(merge commit 3b6272f). The output below was captured on 2026-12-11 from `main` (HEAD 978d3dd),
so it also lists later course work above the lab commits. The first 25 lines and the lab lines:

```
$ git branch --show-current  (in a clean checkout of main: git -C <main worktree>)
978d3dd
$ git log --oneline main | head -25
978d3dd Capstone: governed pipeline package (#48)
d6a4c90 Course 4.3: deterministic handoff validation, step classification, two ADRs (#45)
3c73e54 Course 4.2: six-job CI with a pipeline integrity check (#41)
78bbbc6 Course 4.1: governed delivery-note-writer role, policy and enforcement (#40)
a231506 Course Module 3 lab: calibration cycle (routing fault, fix, holdout) (#36)
6715819 Course 3.3: two-layer evaluation harness (#35)
c76925b Course 3.2: lessons-learned knowledge workflow (#34)
fd4cd54 Course 3.1: orchestrated defect workflow; fix two desktop-gui bugs (#33)
3ef97d6 Course Module 2 lab: calibrate template-reviewer (v3, v4) and narrow memory expiry (#32)
1b6369b Course 2.4: never apply expired memory (stale-memory test and fix) (#30)
b46027c csv-automation: column totals, wrong-separator stop, quoted values; record decisions 002-005 (#29)
f745713 Course 2.3: persistent memory (+ parse_amount for totals) (#28)
6f2b224 Course 2.2: context session, csv-automation fixes 1, 2, 5, 6 (#27)
40e07da docs: add token breakdown and review latency to template-reviewer runs 001-002 (#26)
c4c38b5 Course 2.1: template-reviewer agent, rubric and two runs (#23)
3b6272f Merge pull request #21 from MC-intel/course/m1-lab
cc77a1e Lab task 2 log: final git log after merging both parallel branches
d50e221 Merge lab task 2: lint/format report agent, Runs 001-002
52f4dff Merge lab task 1: test/coverage report agent, Run 003
96f9fea Lab task 2, Run 002: --no-cache, PASS 14/16
61c13c7 Lab task 2, Run 001 (baseline): lint/format report, FAIL (left .ruff_cache)
98ccd61 Lab task 1, Run 003: test/coverage report with header and gap reasons, PASS 16/16
ca34672 docs: PRD, rubric and iteration log for Lab task 2 (lint/format report agent)
825d84f Merge pull request #20 from MC-intel/course/m1-quality
cac79e9 setup.md: test count is 90 now (found by the Run 001 agent)

$ git log --oneline main | grep -E "Lab task|lab task|Merge pull request #2[01]|Run 00"
c4c38b5 Course 2.1: template-reviewer agent, rubric and two runs (#23)
3b6272f Merge pull request #21 from MC-intel/course/m1-lab
cc77a1e Lab task 2 log: final git log after merging both parallel branches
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
8a4378a docs: add scoring guide, example cases, and pass threshold to rubric
0229181 docs: add rubric dimensions and definitions
f3dcece docs: add PRD for single-agent test/coverage report workflow

$ for c in 98ccd61 61c13c7 96f9fea 52f4dff d50e221 ca34672 3b6272f; do git merge-base --is-ancestor $c main && echo "$c is in main"; done
98ccd61 is in main
61c13c7 is in main
96f9fea is in main
52f4dff is in main
d50e221 is in main
ca34672 is in main
3b6272f is in main

$ git ls-tree -r --name-only main | grep -E "docs/(prd|rubric|iteration-log)|docs/lab/|docs/reports/"
docs/iteration-log.md
docs/lab/format-check/iteration-log.md
docs/lab/format-check/prd.md
docs/lab/format-check/rubric.md
docs/prd.md
docs/reports/format-report.md
docs/reports/test-report.md
docs/rubric.md

$ git branch --merged main | grep -E "lab/|course/m1"
  course/m1-lab
  course/m1-parallel
  course/m1-quality
  course/m1-sandbox
  lab/task1-test-report
  lab/task2-format-report
```

What it shows: every commit of both workflows is in `main`: Task 1 (`f3dcece` PRD through `98ccd61`
Run 003) and Task 2 (`ca34672` PRD, rubric and log, `61c13c7` Run 001, `96f9fea` Run 002), both
merge commits (`52f4dff`, `d50e221`) and the pull request merge `3b6272f`. `main` contains both
sets of artifacts (PRDs, rubrics, iteration logs and both reports under docs/reports/).
