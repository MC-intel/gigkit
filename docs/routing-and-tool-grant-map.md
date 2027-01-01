# Routing and tool grants

Tools are MCP tools from `mcp/coursetools_server.py` (registered in `.mcp.json`).

| Role | Receives | Returns | Tools | Withheld, and the risk it removes |
|---|---|---|---|---|
| defect-orchestrator | template id, defect report | final report | Agent (the five subagents only) | every file and test tool: it cannot "just fix it" and skip verification |
| defect-triager | id, report | JSON: reproduces, files, plan, acceptance_test | mcp__coursetools__file_read, mcp__coursetools__codebase_search | file_write: planning cannot quietly become fixing |
| defect-implementer | id, report, approved plan, acceptance_test | JSON: files_changed | file_read, codebase_search, mcp__coursetools__file_write, mcp__storage__write_entry | test_runner: it cannot grade its own work |
| defect-verifier | id, report, acceptance_test, files_changed | JSON: verdict, tests_run, issues | file_read, mcp__coursetools__test_runner | file_write: it cannot edit code or tests until they pass |
| defect-reviewer | id, report, acceptance_test, files_changed | JSON: verdict (approve, changes), findings | file_read, codebase_search, mcp__retrieval__retrieve | file_write, test_runner: it judges, it cannot change or re-run |
| delivery-note-writer | id, one sentence on the fix | JSON: note (a draft) | file_read, mcp__retrieval__retrieve (public), Skill | file_write, storage: nothing internal reaches a buyer and nothing is sent |

No role has a shell, web or task tracker tool.

## Handoffs and gates
| Handoff | Accept when | Otherwise |
|---|---|---|
| triager -> checkpoint | reproduces = yes, concrete plan and acceptance test | stop and report |
| checkpoint -> implementer | owner approved | wait |
| implementer -> verifier | changes only under the template, test added or changed | send back |
| verifier -> reviewer | verdict pass and tests_run > 0 | one retry, then report not fixed |
| reviewer -> note writer | verdict approve | one retry of implement, verify, review; then report the findings |
| note writer -> report | draft quoted in the report | owner edits or drops it |

## Server-side limits (enforced even if a grant is wrong)
file_write only under gigkit/templates/; file tools refuse .git, .lessons-data, .memory/reference,
.eval-artifacts, eval, mcp and the holdout set; each tool has a role allow-list. The role is a
parameter the agent supplies, so the allow-list is a second check, not an identity check. The real
boundary is the `tools:` line of each agent definition.

## Storage and retrieval access (Module 3.2)

| Role | Retrieval | Storage | Ceiling | Why |
|---|---|---|---|---|
| defect-orchestrator | none | none | n/a | it only delegates; lessons it never sees cannot leak into handoffs |
| defect-triager | retrieve | none | internal | needs prior lessons before choosing an approach; nothing to record yet |
| defect-implementer | none | write_entry only | writes: public or internal | records what it learned; no read, update or delete, so it cannot rewrite earlier lessons |
| defect-verifier | retrieve | none | internal | judges the change against prior lessons; must not add the evidence it judges by |
| defect-reviewer | retrieve | none | internal | checks the change against prior lessons; writes nothing |
| delivery-note-writer | retrieve | none | public | its text goes to a buyer |

Enforcement: the `tools:` line of each agent; the retrieval server caps every caller at
RETRIEVAL_MAX_CEILING=internal whatever ceiling it asks for; the storage server rejects
confidential or secret writes and logs each write; coursetools refuses to read .memory/reference
and .lessons-data, so no role can go around the servers.

## Governance (Module 4)
Per-role limits are in docs/governance-policy.md. The machine-readable grants are in
docs/routing-and-tool-grant-map.json, which the tool_grants check reads.

## Deterministic steps
Handoffs from all five subagents are checked by scripts/validate_handoff.py
(SubagentStop hook, schemas/handoff.json). See docs/adr/ADR-001 and docs/step-classification.md.
