# Reflection log: observations that led to an update

Each row is something seen in a run or review, what was changed, and what happened next. Details
are in calibration-log.md and the commit history.

| Date | Observation | Update | Before to after |
|---|---|---|---|
| 12-08 | verifier skipped for a "small" change | orchestrator v3 | 6/8 to 8/8 |
| 12-10 | denied retrieval still passed | retrieval check | 8/8 to 7/8 on the same saved run |
| 12-10 | expected lesson write reported as unrequested | orchestrator v4 | rubric 12 to 16 |
| 12-10 | every lesson query fell back to keywords | similarity floor 0.45 | 3/9 to 7/9 |
| 12-31 | H3 passed with its named risk untested | change reviewer added (ADR-008) | reviewer asked for changes once on holdout-2 H5 (Windows trailing space) |
| 12-31 | report claimed facts taken from a truncated tool summary | orchestrator v6 | report uses only subagent documents |
| 12-31 | note writer cited files it never retrieved | delivery-note-writer v3 | holdout-2 H1 fail to all checks pass |
| 12-31 | H1 coverage 2/4, one byte order untested | implementer v4 | verifier failed 3 of 4 runs: **rejected**, reverted as v5 |
| 12-31 | routing check rejected an allowed retry | check allows one retry per gate | H1 8/10 to 9/10 (the other failure is real) |
| 01-01 | H1 sometimes failed for limits outside the report | verifier v5 | rubric on H1: 13.2 before, 12.8 after (5 runs each); budget 5/5 to 5/5: adopted, no gain |
| 01-01 | five roles never compared with one agent | ADR-011, scripts/fix.sh | rubric 13.8 to 13.8, 85 s to 19 s, $0.23 to $0.09 (38 runs) |
| 01-01 | retrieval check crashed on a renamed field | check fails with the reason | crash to 9/10 with a named finding |

## Earlier changes, confirmed on rerun (20 pipeline runs, 2027-01-01)
Mean rubric 13.8 of 16 and 10/10 checks on every run, so the earlier updates held: the verifier ran
in every full fix (orchestrator v3), no report failed accuracy (v4, v6), and no run cited a file it
had not retrieved (delivery-note-writer v3).

## Stale memory pruned or corrected

| Date | Entry | Why it was stale | What changed |
|---|---|---|---|
| 12-08 | expired project decisions | an expired decision was still applied | bin/memory-check and a test refuse it (commit 1b6369b) |
| 12-31 | reference/INDEX.md "No reference documents yet" | eight lessons had been added below it | sentence removed |
| 12-31 | lesson root-ignores-chmod | said the container runs as root; ADR-009 ended that | reworded to past tense with the current rule |
