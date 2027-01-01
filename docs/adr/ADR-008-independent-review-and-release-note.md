# ADR-008: Add a change reviewer and a release-note step to the pipeline

**Status:** Accepted. Written 2026-12-31, before the change was built or run (this file is committed first).

## Context
The orchestrator delegates to a planner (triager), implementer and tester (verifier). Review of the
change is folded into the tester, and nothing prepares the words the buyer will read.
On holdout H3 the verifier passed a change although the risk named in the task set (a file name
that really contains quotes) was never tested (docs/calibration-log.md, "Remaining gaps").

## Decision
After a passing verifier, a read-only defect-reviewer judges the changed files for scope, buyer
harm and untested risks, and answers approve or changes. "changes" goes back to the implementer
once, then verify and review again. After approve, delivery-note-writer (retrieval ceiling public)
drafts a short buyer note. Both are drafts and advice: the owner still reads the diff and sends.

## Alternatives rejected
- Ask the verifier to review as well. That is what ran on H3 and the named risk went untested;
  one role that both counts tests and judges them tends to stop at the green count.
- Reuse template-reviewer. It has a shell (near-miss NM4), reviews a whole template rather than a
  change, and its calibrated runs took 54 to 65 s and $0.15 each (docs/iteration-log.md).
- A script that diffs and lints. It cannot judge whether a buyer would be harmed.

## Evidence
docs/calibration-log.md (H3, NM2, NM4), docs/iteration-log.md (template-reviewer runs).

## Consequences
Two more model calls per fix: more cost and time, measured on the holdout re-run. The deterministic
budget (240 s, $0.60) still applies.

## Open risks
Reviewer and verifier use the same model, so they can share a blind spot.
