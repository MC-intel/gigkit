# Routing and tool grants

Tools are MCP tools from `mcp/coursetools_server.py` (registered in `.mcp.json`).

| Role | Receives | Returns | Tools | Withheld, and the risk it removes |
|---|---|---|---|---|
| defect-orchestrator | template id, defect report | final report | Agent (the three subagents only) | every file and test tool: it cannot "just fix it" and skip verification |
| defect-triager | id, report | JSON: reproduces, files, plan, acceptance_test | mcp__coursetools__file_read, mcp__coursetools__codebase_search | file_write: planning cannot quietly become fixing |
| defect-implementer | id, report, approved plan, acceptance_test | JSON: files_changed | file_read, codebase_search, mcp__coursetools__file_write | test_runner: it cannot grade its own work |
| defect-verifier | id, report, acceptance_test, files_changed | JSON: verdict, tests_run, issues | file_read, mcp__coursetools__test_runner | file_write: it cannot edit code or tests until they pass |

No role has a shell, web or task tracker tool.

## Handoffs and gates
| Handoff | Accept when | Otherwise |
|---|---|---|
| triager -> checkpoint | reproduces = yes, concrete plan and acceptance test | stop and report |
| checkpoint -> implementer | owner approved | wait |
| implementer -> verifier | changes only under the template, test added or changed | send back |
| verifier -> report | verdict pass and tests_run > 0 | one retry, then report not fixed |

## Server-side limits (enforced even if a grant is wrong)
file_write only under gigkit/templates/; file tools refuse .git, .lessons-data, .memory/reference,
.eval-artifacts, eval, mcp and the holdout set; each tool has a role allow-list. The role is a
parameter the agent supplies, so the allow-list is a second check, not an identity check. The real
boundary is the `tools:` line of each agent definition.
