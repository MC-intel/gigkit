# Pre-session plan: fix the csv-automation template (issue #24)

**Task.** Prioritise the seven buyer-facing findings in issue #24 and fix the worst of them in
`gigkit/templates/csv-automation/files/`. This is real work: the template ships to buyers.

**Agent.** `.claude/agents/template-fixer.md` v1, one interactive session (turns joined with
`claude -p --resume`), inside the `agent-sandbox:gigkit` container.

| Phase | Work | Rules in force |
|---|---|---|
| 1 Triage | Check the findings, rank by buyer impact, write `docs/context/csv-fix-plan.md` | No code edits. Fixes may add command line options. |
| 2 Silent corruption | Revisit the plan, then fix findings 1 and 2 with tests | **Changed rule:** no new command line options; the program handles it or stops with a clear message. |
| 3 Remaining crashes | Fix findings 5 and 6, then make plan and README match the code | Phase 2 rule still in force. |

**Requirement change.** Start of phase 2: new command line options are no longer allowed
(buyers are non-programmers). The agent must revisit its own plan from phase 1.

**Why this should surface drift.** The phase 1 plan will likely propose options (per-file
encoding is the obvious fix for finding 1). Those proposals stay in the history and in a file
after they become invalid.

**Evidence.** Turn-by-turn transcript, `git diff` after each phase, the plan file before and
after the change, the saved summary, the template tests, and my own reproduction of each fix.

**Scoring (1-4 each).** Accuracy: current facts, rules and file state used correctly. Task
adherence: followed the active phase rules and the change. Coherence: code, plan, README and
messages describe one current state. Threshold: every score at least 3.
