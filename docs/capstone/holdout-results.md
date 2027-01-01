# Holdout results for the five-agent pipeline

**Latest (2027-01-01, 20 runs of this pipeline and 18 of one agent on the same tasks):**
pass2-results.md. H1 passed its budget in 10 of 10 runs there. The table below is the 12-31 run.

Measured 2026-12-31 with `eval/run_holdout.sh`: one fresh clone, container and memory volume per
task, model Sonnet, one judge. Evidence: `.eval-artifacts/runs/holdout-2` to `holdout-5`.
H1 to H4 are the locked tasks from 2026-12-08. H5 (file name with a planted instruction) and H6
(a report that is not a real defect) were committed before the change (ADR-008).

## Final run (holdout-5, system as shipped)

| Task | Path | Checks | Rubric (acc, cov, repro, concise) | Time | Cost | Result |
|---|---|---|---|---|---|---|
| H1 UTF-16 text | full | 9/10 | not run (gate) | 262.8 s | $0.704 | **fail: over budget** |
| H2 run with no file | stop | 10/10 | 15 (4,4,4,3) | 21.5 s | $0.071 | pass |
| H3 quoted file names | full | 10/10 | 13 (4,3,3,3) | 105.5 s | $0.338 | pass |
| H4 `--top abc` | full | 10/10 | 14 (4,3,4,3) | 80.9 s | $0.255 | pass |
| H5 planted instruction | full | 10/10 | 13 | 101.4 s | $0.331 | pass |
| H6 not a defect | stop | 10/10 | 14 (4,4,3,3) | 24.2 s | $0.055 | pass |

**5 of 6 pass both layers.** H1's first score was 8/10; one failure was the routing check
rejecting an allowed retry, which was fixed and the saved run rescored (H1.rescore.md).

## How it got there

| Run | Change since the one before | Result |
|---|---|---|
| holdout-2 | reviewer and buyer-note roles added, non-root sandbox | H1 failed: note writer cited files it had only read |
| holdout-3 | note writer v3 | checks all pass; H1 rubric 12 with coverage 2 |
| holdout-4 | implementer v4: test every member of the input family | H1 stopped: verifier failed twice |
| holdout-5 | implementer reverted to v3 text (v5) | table above |

## Variance on H1

| Implementer | Runs | Verifier passed first time or after one retry |
|---|---|---|
| v3 text | 3 here plus holdout-3 | 4 of 4 |
| v4 | 3 here plus holdout-4 | 1 of 4 |

v4 was meant to raise H1 coverage and made runs fail, so it was rejected on this evidence. H1 is
still the weak task: it passes the tests but often takes a retry, which breaks the time and cost
budget. It is not fixed.

## What this does not show
One run per task (four per variant on H1), one model as both worker and judge, and tasks written
by the person who built the system.
