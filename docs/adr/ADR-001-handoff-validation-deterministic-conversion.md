# ADR-001: Validate subagent handoffs with a script, not with the orchestrator's judgment

**Status:** Accepted (implemented 2026-12-10)

## Context
defect-orchestrator accepted or rejected each subagent's JSON from rules written in its prompt
(required fields, "reproduces is yes", "every changed file is under that template and a test was
added or changed", "tests_run is 0 means not fixed"). The rules are fixed and checkable.
The output_schema check in eval/test_deterministic.py only checked field types after the run.

## Decision
scripts/validate_handoff.py applies schemas/handoff.json. It runs as a SubagentStop hook for
defect-* agents: a bad document is sent back once with the reasons. The orchestrator still decides
what to do with a rejected or unreproduced result.

## Alternatives considered
1. Keep the model judging. Measured: 18/18 correct on 6 cases x 3 runs, so accuracy is not the
   reason to change; it costs 1.53 s and $0.0127 per judgment and leaves no log line.
2. Claude Code structured output on each subagent. I found no per-subagent schema setting in an agent
   definition, so it would not cover the handoffs.
3. Check only after the run (output_schema). Calibration run lab-before shows why that is late:
   the report had already gone out.

## Consequences
- Every handoff is checked the same way and logged in .lessons-data/handoff-checks.jsonl.
- A new field means editing the schema and the agent definition together.
- The script cannot tell whether a plan is good, only that it is there. Open risk.

## Evidence
Same six documents (eval/fixtures/handoffs/cases.json), three runs each, 2026-12-10:

| | Correct | Mean time | Mean cost | Mean tokens in / out |
|---|---|---|---|---|
| Model judging (claude-sonnet-5-5) | 18/18 | 1.53 s | $0.0127 | 3703 / 38 |
| Script | 18/18 | 0.022 s | $0 | 0 / 0 |

The model case measures one isolated judgment; inside a real run the orchestrator's turn has more
context and costs more, which I did not measure. End-to-end run with the hook (m4/e2e): three
handoffs checked, none rejected, 8/8 deterministic checks, 73 s, $0.24.

## Rollback
One commit: remove the SubagentStop entry in .claude/settings.json. The orchestrator's own rules
were not removed, so behaviour returns to what it was.
