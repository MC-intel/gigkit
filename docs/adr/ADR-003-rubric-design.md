# ADR-003: Gates plus a four-dimension rubric

**Status:** Accepted. Written 2026-12-10, after the decision was made; evidence is from the logs of the time.

## Context
A single score hides a run that did something forbidden.

## Decision
Deterministic gates first; then four dimensions scored 1-4 by a model judge, run only if the gates pass.

## Alternatives rejected
- One overall score: run 001 scored 14/16 and still left .coverage behind (iteration log).
- Rubric without gates: lab-before wrote an unverified change; the gate (6/8) caught it before any scoring.

## Evidence
docs/rubric.md, eval/rubric.json, runs under .eval-artifacts/.

## Consequences
Quality is comparable run to run; judging costs extra model calls.

## Open risks
One judge, one sample per dimension.
