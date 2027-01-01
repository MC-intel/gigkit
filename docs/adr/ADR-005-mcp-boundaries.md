# ADR-005: Narrow MCP servers with server-side limits

**Status:** Accepted. Written 2026-12-10, after the decision was made; evidence is from the logs of the time.

## Context
A prompt or tools list alone is one mistake from open access.

## Decision
File access through coursetools (templates only), storage and retrieval as separate servers with allow-lists, classification and audit.

## Alternatives rejected
- Give agents the built-in file and shell tools: template-reviewer's Bash is only held back by a mount (near-miss NM4).
- One server for everything: could not give write without read to the implementer.
- Trust the requested ceiling: RT-1b asked for confidential and the server capped it (audit line).

## Evidence
mcp/, eval/red-team-results.md.

## Consequences
More processes to start; every grant is visible in a diff.

## Update 2026-12-31
The change reviewer added by ADR-008 gets read, search and retrieval at ceiling internal, no writes. The buyer-note writer reads files only through coursetools (ADR-009 removed its built-in read).

## Open risks
Declared role is trusted inside an orchestrator run.
