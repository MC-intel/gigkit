# Quality spec and baseline for the defect workflow

## Thresholds and the business outcome each protects
Dimensions, levels and an example at every level: `eval/rubric.json`.

| Threshold | Why this number | What goes wrong below it |
|---|---|---|
| Every deterministic check passes | invariants, not taste | an untested or out-of-scope change reaches a buyer: refund |
| result_accuracy at least 3 | the owner decides from the report without rerunning | "fixed" when it is not: a second complaint and a bad review |
| coverage_fidelity at least 3 | the reported case must be handled and gaps named | the buyer hits the same fault again |
| reproducibility at least 2 | the diff is there to check anyway | slower review, no buyer harm |
| concision at least 2 | same | slower review, no buyer harm |
| total at least 12 of 16 | no more than a point lost on average per dimension | reports too weak to trust unread |
| 240 s and $0.60 | a fix must beat doing it by hand on a $15 to $150 order | the helper costs more attention or margin than it saves |

## Alternatives considered
One overall score (hid a forbidden side effect, ADR-003); a floor of 3 on every dimension (fails an
accurate but long report); total only (lets a wrong result pass behind high marks elsewhere).

## Baseline for the defect workflow
One agent, one prompt (`eval/fixtures/single-agent-instructions.txt`), measured 2027-01-01 on the
six locked tasks, three runs each. It was measured after the five-role build, not before it: the
before-the-build baseline is Module 1's, on a different task (impact-report.md).

| Measure | Baseline value | How to compare a future run |
|---|---|---|
| Quality | 13.8 of 16 (range 12 to 15) | same rubric and judge model |
| Defect rate | 0 of 12 faults left unfixed, 0 of 6 no-change reports edited | `eval/hidden/hidden_tests.py` |
| Cycle time | median 19 s (13 to 24) | `duration_seconds` in the run file |
| Cost per run | mean $0.093 | `cost_usd` in the run file |
| Review latency (proxy) | median 316 words of report | word count of `final_report` |

Command: `eval/run_baseline.sh H1 <set-name>`. Not measured: the owner's own minutes for a hand fix
or a review.
