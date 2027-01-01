# ADR-011: one agent is the default for a fault in one template

**Status:** Accepted 2027-01-01, by a decision rule committed before the runs (pass2-protocol.md).
Supersedes the routing part of ADR-006 and ADR-008 for single-template faults.

## Context
Five roles were added for independent testing and review. Their benefit had never been compared
with one agent on the same tasks.

## Decision
`scripts/fix.sh <template> "<report>"`: one agent, then code checks (only the template changed, its
tests pass), then the owner reads the diff. The agent works on a copy with no git history and no
reference memory, with a 240 s and $0.60 limit. Five roles with plan approval (`eval/run_task.sh`)
remain for a change that touches more than one template, needs the reference lessons under a
classification ceiling, or needs a per-role audit record.

## Rejected alternatives
- Keep five roles for every fault: 18/18 against 20/20 right by hidden test and 13.8 against 13.8 rubric, at 85 s
  and $0.23 against 19 s and $0.09 (pass2-results.md).
- Trim to implementer and verifier: not measured, so not claimed to be better.
- Let the single agent work in the checkout with reference memory hidden by a mount: tried; git
  reported the hidden files as deleted and the history still held them.

## Evidence
pass2-results.md; `eval/test_fix_route.py`; a real run of fix.sh on the demo fault (35 s, 18 tests
passing, only template files changed).

## Consequences
Faster and cheaper fixes. Lost on this route: the independent reviewer, the per-role grants and the
per-tool audit trail; the sandbox, the network limit and the broker stay.

## Open risks
Six small tasks written by the system's builder. A harder fault may show a difference the study
could not. Revisit if the owner rejects 2 of any 10 diffs from this route.
