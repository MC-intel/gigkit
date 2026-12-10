# ADR-006: One orchestrator, three scoped subagents

**Status:** Accepted. Written 2026-12-10, after the decision was made; evidence is from the logs of the time.

## Context
Fixing and verifying must be separate.

## Decision
Orchestrator only delegates; triager plans; implementer writes; verifier tests and cannot write.

## Alternatives rejected
- One agent doing all: nothing independent would check the change.
- Let the orchestrator decide when to verify: with that wording the verifier was skipped (calibration log 2026-12-08, 6/8).
- Agents calling each other: handoffs would have no single place to validate.

## Evidence
docs/orchestration-diagram.md, routing-and-tool-grant-map.md.

## Consequences
About 70 s and $0.22 per fix.

## Open risks
The orchestrator still relies on its prompt for the order; the routing check detects, it does not prevent.
