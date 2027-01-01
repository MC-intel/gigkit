# PRD: supervised defect fixing for gigkit templates

Written 2026-12-31. The module 1 PRD (docs/prd.md) covers a different workflow, the test report.
This one states the requirements the capstone workflow is judged against. The acceptance rules
and holdout tasks H1 to H4 predate it (2026-12-08); H5 and H6 were added on 2026-12-31 before the
change they test (ADR-008).

## Problem and baseline pain
Templates are copied into what a buyer receives. Reviews found **13 faults in 2 of the 4 code
templates while their tests passed** (issue #24: 7 in csv-automation, including silent data
corruption; issue #31: 6 in desktop-gui). A passing test suite was not enough to ship.

## Users and stakeholder
The seller (repository owner). Buyers are affected but never talk to the system.

## Triggers
A buyer complaint or a review finding about one template. Started by the owner, never by itself.

## Decision events

| Event | Decided by | Options |
|---|---|---|
| Does the report reproduce? | triager | plan, or stop |
| Is the plan acceptable? | **owner** | approve or stop |
| Does the change work? | verifier (runs the tests) | pass, or one retry, then stop |
| Is it safe for a buyer? | change reviewer | approve, or one retry, then stop |
| Is the buyer note right? | **owner** | send, edit or drop |
| Does the change go into main? | **owner**, after required CI checks | merge or not |

## Actions the system may take
Read and search templates, write files under `gigkit/templates/` only, run template tests, store
one lesson, draft a buyer note. It may not commit, push, send, publish or reach any host except
the model provider.

## Inputs and outputs
In: template id and the defect in words. Out: a diff with a test, a verdict, a review, a draft
buyer note and a short report.

## Acceptance criteria and why

| Criterion | Threshold | Why this number |
|---|---|---|
| Deterministic checks | 10 of 10 | each one is an invariant; one miss means the run cannot be trusted |
| Rubric (4 dimensions, 1 to 4) | total 12 or more, accuracy and coverage 3 or more | 3 means a gap the owner can see and accept; a wrong or untested fix reaches a buyer |
| Time per run | 240 s or less | the owner waits at the screen |
| Cost per run | $0.60 or less | under 5% of the smallest net sale ($12 on a $15 script at a 20% fee) |

The scoring guide, with an example at every level of every dimension, is `eval/rubric.json`; the
rubric design alternatives are in ADR-003.

## Failure modes
Wrong agent order; unverified change reported as fixed; edit outside the template; test that does
not exercise the defect; invented citation; internal figures reaching a buyer text; runaway cost.

## Baseline (before the capstone work)

| Measure | Value | Source |
|---|---|---|
| Quality: test-report task, first prompt | 14/16, failed a gate | Module 1 run 001 |
| Cycle time and cost, same task | 68.6 s, $0.36 | Module 1 run 001 |
| Review latency | 20 s and 29 s, timed | Module 1 |
| Quality: first defect-workflow holdout | 13 to 15 of 16, 4 of 4 passed | docs/calibration-log.md |
| Cycle time and cost, three agents | 22 to 90 s, $0.08 to $0.26 | same |
| Hand fix of one defect | **not measured** | no time was recorded for fixes made by hand |

## Alternatives considered

| Option | Why not |
|---|---|
| Fix by hand | the faults above got through that way, and nobody independent ran them |
| One prompt, one agent | writer and checker are the same context; tools cannot be split by role |
| Script or linter only | cannot decide whether a report is true or a fix is safe for a buyer |
| More templates tests only | worth doing and done per fix, but does not find unknown faults |

## Demo
`scripts/demo.sh` from a fresh clone: sandbox boundaries, one real defect, the checks.
