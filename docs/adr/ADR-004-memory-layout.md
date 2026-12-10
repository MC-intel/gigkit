# ADR-004: Three memory layers with expiry

**Status:** Accepted. Written 2026-12-10, after the decision was made; evidence is from the logs of the time.

## Context
Sessions lost why a decision was made.

## Decision
.memory/project (decisions with a review date), knowledge (rules, read-only), reference (lessons, through retrieval).

## Alternatives rejected
- Everything in CLAUDE.md: loads every time and agents could edit their own rules.
- File permissions for read-only: a root container wrote anyway (touch SUCCEEDED, iteration log).
- No expiry: the agent quoted an expired $50 price in the Module 2 failure test.

## Evidence
docs/memory-architecture.md, iteration-log.md.

## Consequences
Stale entries are refused; the owner must renew them.

## Open risks
A wrong entry with a future date passes.
