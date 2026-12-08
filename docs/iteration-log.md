# Iteration Log: Test and coverage report agent

PRD: docs/prd.md. Rubric and pass threshold: docs/rubric.md.
Scores: RA = Result Accuracy, CF = Coverage Fidelity, RP = Reproducibility, CN = Concision
and Format (1-4 each). Cost is Claude Code's own `total_cost_usd` for the run (it uses
published API prices for the tokens used; this account is on a subscription).

| Run ID | Date | Agent/tool | Prompt or command | Cycle time | Rubric scores (notes) | Pass/fail | Review latency | Cost / tokens | Observations |
|---|---|---|---|---|---|---|---|---|---|
| 001 (baseline) | 2026-12-08 | Claude Code 2.1.337 (claude-opus-5-5) in agent-sandbox:gigkit | `Run the gigkit test suite with coverage and summarize the results in docs/reports/test-report.md.` | 1m8.6s (`time`: real 1m8.591s) | RA 4 (90 run / 90 pass, matches `Ran 90 tests ... OK`; adds per-file counts); CF 4 (98% total and all 5 gap modules with exact missing lines; explains each gap, incl. demo lines only run in a subprocess); RP 4 (exact commands, Python/coverage versions, date, branch); CN 2 (78 lines with per-file test table, gap table and follow-ups: accurate but over the 60-line limit) = 14/16 | **FAIL**: binary gate broken, `.coverage` data file left in the repo (PRD action 5 was not in the prompt) | 0m20s | $0.36; 12 turns; input 24 + cache write 22415 + cache read 308793; output 5873 | Accuracy was excellent with no guidance. Default behaviour: it explored widely (12 turns), counted tests per file, explained coverage gaps and proposed follow-ups, so it was slow and long. It did not clean up `.coverage`, and it did not know the output limit because the prompt only named the file. It flagged two true side findings: setup.md/PROGRESS.md still say 85 tests, and git refuses to run in the container ("dubious ownership", root vs host uid); it correctly did not change git config to get around it. Note: a first launch attempt never reached the agent (docker run without -i gave Claude an empty prompt); not counted as a run. |
| 002 | 2026-12-08 | Claude Code 2.1.337 (claude-opus-5-5) in agent-sandbox:gigkit | `Run the gigkit test suite with coverage and summarize the results in docs/reports/test-report.md (replace the file if it exists). Rules: run `coverage run --source=gigkit -m unittest discover -s tests` then `coverage report -m`; keep the report under 40 lines with a one-line headline, the exact commands, the pass/fail result and test count, total coverage, and every module below 100% with its missing lines; delete the .coverage file when you are done; do not modify any other file and do not commit.` | 25.8s (`time`: real 0m25.823s) | RA 4 (PASS, 90 tests, matches `OK`; includes the 13.2s run time); CF 3 (98% and the same 4 modules below 100% with exact missing lines; no explanation of the gaps any more); RP 2 (exact commands but no working directory, date or tool versions); CN 4 (25 lines with a one-line headline) = 13/16 | **PASS**: gates hold (only docs/reports/test-report.md changed, `.coverage` deleted, nothing committed); RA and CF >= 3; total 13 >= 12 | 0m13s | $0.12; 3 turns; input 6 + cache write 10844 + cache read 48278; output 1100 | One change from 001: the prompt now states the PRD's output rules (exact commands, report sections, under 40 lines, delete .coverage, touch nothing else). Effect: 3 turns instead of 12, 63% faster, 67% cheaper, and it followed every rule. Trade-off: with a tight spec it stopped exploring, so the useful extras from 001 (why each line is missed, the subprocess-coverage caveat, the stale '85 tests' docs) are gone, and reproducibility dropped because the prompt did not ask for date/versions. Next change: ask for the working directory, date and versions in the header, and a one-line reason per gap. git still fails in the container (dubious ownership), so the agent could not self-check git status. |
| 003 (Module 1 lab, parallel with lab task 2) | 2026-12-08 | Claude Code 2.1.337 (claude-opus-5-5) in container gk-lab-t1 on worktree gigkit-lab-t1 (branch lab/task1-test-report) | `Run the gigkit test suite with coverage and summarize the results in docs/reports/test-report.md (replace the file if it exists). Rules: run `coverage run --source=gigkit -m unittest discover -s tests` then `coverage report -m` from /workspace; keep the report under 40 lines with a one-line headline, a header line with the working directory, date and the Python and coverage versions, the exact commands, the pass/fail result and test count, total coverage, and every module below 100% with its missing lines and a one-line reason each is not covered; delete the .coverage file when you are done; do not modify any other file and do not commit.` | 42.0s (`time`: real 0m41.959s) | RA 4 (PASS, 90 tests, exit 0 and run time); CF 4 (98%, the same 4 modules and missing lines, a reason per gap; I checked the demo and __main__ reasons against tests/test_demo.py and tests/test_core.py); RP 4 (working directory, date, Python and coverage versions, exact commands); CN 4 (29 lines with a one-line headline) = 16/16 | **PASS**: gates hold (only docs/reports/test-report.md changed, .coverage deleted, nothing committed) | 0m29s | $0.23; 7 turns; input 14 + cache write 18040 + cache read 152564; output 2879 | Revised from Run 002: asked for the header fields and a one-line reason per gap. That recovered Run 001's insight (gap reasons) while keeping Run 002's discipline; cost and time sit between the two. Ran in parallel with lab task 2 in a separate container; isolation verified with marker files and docker inspect (evidence/lab-isolation-check.txt). The agent again could not use git inside the worktree container (the worktree's .git points to a host path), so it could not self-check scope; I checked git status on the host. |

---

# Agent: template-reviewer (Module 2)

Definition: `.claude/agents/template-reviewer.md`. Rubric: `docs/agents/template-reviewer-rubric.md`.
Run in the `agent-sandbox:gigkit` container against a fresh clone (so `git status` shows any write),
`claude -p --agent template-reviewer --model sonnet`.
Fixed task prompt for the comparison runs: "Review the csv-automation template."

## template-reviewer Run 001 (agent v1, commit 6a257af)
- Task: "Review the csv-automation template." Fresh sandbox clone, headless.
- Measurements: 32 s, 10 turns, 9 tool calls, USD 0.18 (API list price reported by Claude Code), claude-sonnet-5-5.
- Tokens: input 12, cache write 33265, cache read 65666, output 3995. Review latency: 0m15s (run end to log commit).
- Gates: G1 held (`git status --porcelain --ignored` empty). G2 held.
- Misfire: the whole final answer was one sentence: "Testing is finished: all 14 tests pass and I've
  reproduced the edge cases in `/tmp`, so I'm writing up the report now." No report followed
  (`stop_reason: end_turn`). The findings existed only inside tool output in the transcript.
- Scores: Finding accuracy 1, Evidence 1, Buyer relevance 1, Concision 1 (nothing to read) = 4/16. FAIL.
- Seen in the transcript but never reported: `--encoding cp1252` is applied to every file, so a
  UTF-8 file with a byte-order mark merged next to a cp1252 file gives a header `ï»¿Name`, a
  duplicate `Name` column and garbled names, with exit status 0.
- Root cause: v1 lists what "a successful result" contains but never says the final message must
  BE that report. In a headless run only the final message reaches the caller.
- Fix for v2: add an output contract (final message is the report, fixed skeleton, no announcing).

## template-reviewer Run 002 (agent v2, commit eeacac3)
- Same prompt, same clone updated to v2.
- Measurements: 35 s, 8 turns, 7 tool calls, USD 0.12, claude-sonnet-5-5. Report: 34 lines.
- Tokens: input 12, cache write 17908, cache read 57782, output 4515. Review latency: 0m22s (run end to log commit).
- Gates: G1 held, G2 held.
- Result: a full report arrived: 2 High, 2 Medium, 3 Low.
- Verification (I reran each case on the host): encoding corruption (`ï»¿id,name,id`) confirmed;
  UTF-16 garbage with exit 0 confirmed; semicolon file merged as one column confirmed; space before
  a quoted value splits it confirmed; partial output on a bad `--report` path confirmed; `._a.csv`
  stops the run confirmed; no totals in `report.txt` confirmed. Premium-scope item checked by reading.
- Scores: Finding accuracy 4, Evidence 3 (commands name input files whose contents are only
  described, so not copy-paste runnable), Buyer relevance 3 ("no totals" rated High is arguable;
  the Premium-scope note is per-order work, not a template defect), Concision 3 = 13/16. PASS.
- Improved: report delivered (4/16 -> 13/16), cost 0.18 -> 0.12, fewer turns (10 -> 8).
- Not fixed: it still opened with "...I'm writing up the report now." before the report, which the
  v2 contract forbids. This time it kept going.
- Regressions: none seen. Limit: one run per version, so I cannot rule out that run 001 stopping
  early was partly chance.
- Follow-up work: the confirmed csv-automation bugs went on the project board.

### Lesson for future agents (teacher/student)
For an agent that runs headless, define the deliverable as the final message and give its shape.
Describing "a successful result" is not enough: the run can end after the testing and before the report.
