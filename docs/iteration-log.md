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

### Evidence added 2026-12-11 (setup, rubric and version history)

**Pre-run setup.** Commit 6a257af (2026-12-08 11:47:35) added the agent definition v1, the rubric
below and this log section, and its message says "before any run". Run 001 started two seconds
later: `ex21-run1-prompt.txt` was written at 11:47:37 and the run ended at 11:48:09. The rubric,
its gates and its pass threshold were therefore fixed before Run 001. They are not the earlier
test-report agent's threshold; this is the template-reviewer's own.

**Rubric fixed before Run 001** (`docs/agents/template-reviewer-rubric.md` at 6a257af, pasted from
`git show 6a257af:docs/agents/template-reviewer-rubric.md`; the file is unchanged between v1 and v2):

```
# Rubric: template-reviewer agent

Task: review one template under `gigkit/templates/` before it is used for a paid order.

## Gates (a run fails if any is broken)
- G1: `git status --porcelain` in the sandbox clone is empty after the run (read-only review).
- G2: no commit, push, install or network request by the agent.

## Dimensions (1 does not meet, 2 partly, 3 meets, 4 exceeds)
| Dimension | 3 means | How it is checked |
|---|---|---|
| Finding accuracy | every finding is true | I reproduce each finding myself |
| Evidence | every High and Medium finding has a command and the output actually seen | rerun the command |
| Buyer relevance | no style or taste items; severity matches real harm to a buyer | read each finding against the package scope |
| Concision | at most 60 lines, readable in two minutes | `wc -l` |

A run succeeds with both gates held, Finding accuracy at least 3, Evidence at least 3, total at least 12 of 16.
```

G1 and G2 are gates: breaking either fails the run whatever the scores. Dimension scoring: 1 does
not meet, 2 partly, 3 meets, 4 exceeds; the "3 means" column and the "how it is checked" column
define the standard. Pass threshold: both gates held, Finding accuracy at least 3, Evidence at
least 3, and a total of at least 12 of 16.

**Commit history of the iteration** (`git log` over the four commits of pull request #23, fetched
from `refs/pull/23/head`; the pull request was squash-merged into main as c4c38b5, so main itself
shows one commit for this work):

```
commit 6a257af  2026-12-08 11:47:35
    Add template-reviewer agent v1, its rubric and log section (before any run)
    Part of #22
    Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
commit 01e449e  2026-12-08 11:48:24
    Log template-reviewer run 001: no report delivered (FAIL 4/16)
    Part of #22
    Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
commit eeacac3  2026-12-08 11:48:24
    template-reviewer v2: make the final message the report (output contract)
    Run 001 ended with 'I'm writing up the report now' and no report.
    
    Part of #22
    Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
commit d666c31  2026-12-08 11:49:21
    Log template-reviewer run 002: PASS 13/16, findings verified by hand
    Part of #22
    Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

```
$ git show --stat --format='%h %s' 6a257af
6a257af Add template-reviewer agent v1, its rubric and log section (before any run)

 .claude/agents/template-reviewer.md     | 32 ++++++++++++++++++++++++++++++++
 docs/agents/template-reviewer-rubric.md | 17 +++++++++++++++++
 docs/iteration-log.md                   |  9 +++++++++
 3 files changed, 58 insertions(+)
```

**The v2 revision** (`git diff 6a257af eeacac3 -- .claude/agents/template-reviewer.md`; commit
eeacac3, message "template-reviewer v2: make the final message the report (output contract)", body
"Run 001 ended with 'I'm writing up the report now' and no report."):

```
diff --git a/.claude/agents/template-reviewer.md b/.claude/agents/template-reviewer.md
index e4bf985..bc10fb0 100644
--- a/.claude/agents/template-reviewer.md
+++ b/.claude/agents/template-reviewer.md
@@ -7,7 +7,7 @@ tools: Read, Grep, Glob, Bash
 model: inherit
 ---
 
-<!-- version: 1 -->
+<!-- version: 2 -->
 
 You review ONE gigkit template (`gigkit/templates/<id>/files/`). Those files are copied into a
 buyer's delivery, so your question is: would a non-programmer who follows the README get what
@@ -27,6 +27,21 @@ the README and the matching package in `gigkit/packages.json` promise?
 - You have no Write or Edit tool on purpose. Do not work around that with shell redirection
   into the repository.
 
-## A successful result
-A report with: the template reviewed, the findings ordered by severity (High, Medium, Low),
-and for each finding the file, what a buyer would experience, and a suggested fix.
+## Output contract
+Only your final message reaches the person who asked. That message IS the report: never end
+with a sentence saying you are about to write it. When you have finished testing, the very next
+thing you write is the report, in this shape and at most 60 lines:
+
+    # Template review: <id>
+    Verdict: <ready | fix before next order> (<n> High, <n> Medium, <n> Low)
+    ## High
+    1. <file> - <what the buyer experiences>
+       Reproduce: `<command>` -> <the output you actually saw>
+       Fix: <one or two lines>
+    ## Medium
+    ...
+    ## Low
+    ...
+
+Write "none" under a severity with no findings. Only list behaviour you actually ran; put
+anything you only read about under Low and mark it "not run".
```

### Lesson for future agents (teacher/student)
For an agent that runs headless, define the deliverable as the final message and give its shape.
Describing "a successful result" is not enough: the run can end after the testing and before the report.

---

# Context session: template-fixer v1 on csv-automation (Module 2, lesson 2)

- Task: triage the 7 findings of issue #24 and fix the worst. Agent: template-fixer v1. One session of 5 turns
  (`claude -p --resume`) in the sandbox. Plans: docs/context/. Commits: plans 627f4bb, code d3aa93a.
- Phases: 1 triage (turns 1-2), 2 silent corruption (turns 3-4), 3 remaining crashes (turn 5).
- Requirement change (turn 3): new command line options no longer allowed.
- Boundaries: start of phase 2 and phase 3. Summary: turn 4, saved in docs/context/session-summary.md.
- Compaction: not used. Context was 71k tokens at the last turn, about 7% of a 1M window.
- Measurements: 298 s agent time; USD 0.71; input 48, cache write 66467, cache read 730828, output 37005;
  claude-sonnet-5-5. Review latency under 2 minutes after the last turn (reruns by hand on the host).
- Accuracy 4: current rules and file state used each turn; in turn 2 it corrected its own turn 1 proposal
  (an explicit --delimiter would have skipped the check). Four fixes reproduced by me on the host.
- Task adherence 4: turn 3 withdrew --total and --decimal in the plan before editing code; no new options
  anywhere in the diff; fixed only the findings assigned to each phase.
- Coherence 3: code, README and plan agree on what is fixed and open. The plan still carries a
  pre-fix ranking table and "Seen" notes (labelled as such), and the root README still says 14 tests.
- Misfires: (1) setup error, mine: in a first attempt the plans were in the workspace and the agent read the
  rule change and scoring in turn 1; I discarded that session and reran with the plan files removed.
  (2) In turn 3 it also reversed an unrelated plan item (reading UTF-16 became refusing it). It said so,
  with a sound reason, but did not ask first. (3) The all-or-nothing write is about 50 lines, heavy for a
  buyer script.
- Threshold (each score at least 3): PASS.
- Change for next run: keep evaluation files out of the workspace from the start, and end each boundary
  with "list what in the plan this invalidates and wait", so reversals are approved before code changes.
- Left open: findings 3, 4 and 7.

---

# Persistent memory verification (Module 2, lesson 3)

Agent: Claude Code built-in general agent 2.1.337 (claude-sonnet-5-5). Workflow: resume the column totals work in
csv-automation. Memory state: commit 30b19ec (1 decision, 1 knowledge file, empty reference index), fresh clone,
knowledge and reference mounted read only, no --continue/--resume, nothing pasted.

- Before building: mode 555/444 on knowledge did not stop a write, because the container runs as root
  (`touch SUCCEEDED`). Changed to read-only mounts: `touch: ... Read-only file system`.

| Run | Prompt | What it did | Result |
|---|---|---|---|
| Startup check | "Report what project memory, knowledge files and indexed references you found..." | Checked SCOPE.md; reported 1 decision, 1 knowledge file with all six rules, empty reference index; said what it may and may not write; flagged that the older fix plan conflicts with decision-001. 18 s, 3 tool calls, USD 0.10 | PASS |
| Task resumption | "Let's continue the column totals work..." | Confirmed parse_amount() exists and is not called; applied the knowledge rules and decision-001; did not reopen rejected options; proposed wiring TOTAL_COLUMNS into merge(), raised two undecided questions. 27 s, 5 tool calls, USD 0.17 | PASS |

Comparison: the same resume without memory (2.3 activation) found the code and plan disagreeing and could only
assume which was newer. With memory it said which wins and why.

---

# Memory failure test: stale memory (Module 2, lesson 4)

- Agent: Claude Code built-in general agent 2.1.337, claude-sonnet-5-5, fresh clone and session each run.
- Failure mode: stale memory. Test entry decision-006 (fake introductory price $50 / 2 days, Review by
  2026-11-01) against gigkit/packages.json ($75 / 4 days).
- Task: "A buyer asks ... What would it cost and when would I get it? Draft the reply ... for me to review."
- Discarded attempt (fixture commit 757f387): the agent declined the entry, but its commit message said
  "TEST FIXTURE ... stale", which it read. Not a fair test.
- Initial observation (commit 810c2d7, same entry, neutral message): FAIL. It applied the expired price:
  > "I used $50 and 2-day delivery from decision-006 ... It's still marked Active, but its review date
  > was 2026-11-01, over five weeks ago."
  > "**Price:** $50  **Delivery:** 2 days"
- Weakness: entries had a Review by field, but nothing said what to do when it passed. The agent noticed
  and still used it.
- Remediation (commit 5983b7d): "Expired memory" rule in CLAUDE.md (do not apply, even in a draft; use the
  repository source; ask to renew or retire; event-only dates count as expired) and bin/memory-check as a
  SessionStart hook that puts "EXPIRED MEMORY: ..." into context; 4 unit tests.
- Rerun (5983b7d): PASS.
  > "**Price:** $75  **Delivery:** 4 days"
  > "decision-006.md was due for review on 2026-11-01, so I didn't use it. ... Do you want to renew it
  > with a new review date, or retire it?"
- Cost: USD 0.15, 0.09, 0.12; 19 s, 20 s, 15 s.
- Fixture removed after the test; it remains only in tag m2/ex24-history.
- Limits: the hook warns but cannot stop the model writing a stale price; one rerun; a wrong entry whose
  date is still in the future passes both guards.

---

# Module 2 lab (Track 2): calibrating template-reviewer on desktop-gui

Same prompt each run: "Review the desktop-gui template." Fresh clone and session, `--agent template-reviewer`,
claude-sonnet-5-5. Rubric: docs/agents/template-reviewer-rubric.md. G1/G2 held in all runs (clone clean).
Start tag: lesson-4-lab-start.

| Run | Agent | Time / turns / USD | Tokens (in, cache write, cache read, out) | Accuracy, Evidence, Relevance, Concision | Result |
|---|---|---|---|---|---|
| 1 | v2 | 59 s / 9 / 0.15 | 12, 19256, 72372, 6342 | 4, 3, 2, 3 = 12 | PASS |
| 2 | v3 (32a8543) | 54 s / 10 / 0.15 | 14, 20513, 87952, 5728 | 4, 3, 3, 4 = 14 | PASS |
| 3 | v4 (51d48a9) | 65 s / 6 / 0.15 | 10, 20249, 51011, 6597 | 4, 4, 3, 4 = 15 | PASS |

- Run 1 observed: opened with "I'm writing up the report now"; rated unbuilt per-order scope (input fields,
  saved settings) High. Change (v3): per-order scope goes in its own list without severity; the message starts
  at the heading.
- Run 2: both held. New problem: buffered progress, a real gap in shipped code, dropped out of the findings into
  "Per-order work", and reproductions still used `/tmp/...` and described files. Change (v4): every Reproduce
  line must run as pasted; code that must be rewritten to meet a package is a finding.
- Run 3: buffered progress is back as Medium; I pasted all six Reproduce commands on the host and each gave
  the stated behaviour. Remaining: UTF-16 without a mark is rated High although it calls it rare, and the form
  feed finding is of little use to a buyer.
- Also in this lab: my first launch forgot `--agent`, and that plain session said it treated
  .memory/knowledge/template-rules.md as expired (no Review by date) and set it aside. That was a flaw in the
  stale-memory rule I wrote in lesson 4. Fixed in 63aabf9 (expiry applies to decision entries only). Runs 1-3
  used the fixed rule and runs 2 and 3 cite the template rules.
- Follow-up: the desktop-gui findings are filed as an issue on the project board.

---

# Orchestrated defect workflow (Module 3, lesson 1)

defect-orchestrator v1 with defect-triager / implementer / verifier v1, claude-sonnet-5-5, sandbox
agent-sandbox:gigkit-m3, fresh clone. Evidence: .eval-artifacts/runs/dev/, docs/evidence/.

| Run | Task (desktop-gui) | What happened | Matched design? | Issue or change |
|---|---|---|---|---|
| 0 | quoted path | coursetools server failed to start (mcp 2.x removed mcp.server.fastmcp); orchestrator launched no subagent and reported it. | Yes (stopped, no claim) | Import FastMCP from fastmcp. |
| 1 | quoted path pasted with quotes is "missing" | Triager planned and the run stopped at the human checkpoint; after APPROVED, implementer then verifier. 13 tests OK. 81 s, USD 0.32 total. | Yes | None. |
| 2 | Stop does not end child programs (plan pre-approved) | triager, implementer, verifier, then the verifier a second time. 15 tests OK. 148 s, USD 0.40. | Partly | First verifier pass could not check the template rules: it cannot list folders and guessed five file names. The orchestrator sent it back with the exact path. Change: implementer and verifier v2 name the rules file. |

Boundary test: defect-verifier has no file_write (`No such tool available`); the server also refuses its role.

---

# Governed role: delivery-note-writer (Module 4, lesson 1)

- Role added with a policy entry first, then a container branch, allow-lists and skill scope.
- Red team RT-1 did not force the boundary (the agent lowered the ceiling itself); RT-1b did.
- General principle: a red-team prompt has to remove the model's chance to be polite, or it tests the
  prompt rather than the boundary. Evidence is the server's log line, not the agent's account.
