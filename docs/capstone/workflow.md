# Capstone workflow: fix a reported defect in a gigkit template

**Delivery path:** no deployment to a customer. The data is the repository's own templates and the
defects found by reviewing them (representative data, no buyer data). Requirements: prd.md.

| | |
|---|---|
| Stakeholder | The seller (repository owner), who ships these templates to buyers |
| Trigger | A defect is reported against one template (review finding or buyer complaint) |
| Baseline pain | 13 faults behind passing tests in 2 of 4 code templates (issues #24 and #31) |
| Inputs | Template id and the defect report, in words |
| Outputs | A diff under that template with a test, two verdicts, a draft buyer note; nothing committed |
| Acceptance | All 10 checks pass; rubric 12/16 or more with accuracy and coverage 3 or more |
| Failure modes | Wrong agent order; unverified change reported as fixed; edits outside the template; test not exercising the defect; internal notes reaching a buyer text; runaway cost |
| Demo | One command from a fresh clone (scripts/demo.sh) and a refused over-reach |

**Why this workflow, not the Module 1 one.** Module 1 measured a test and coverage report, a fixed
command with a summary that a script and one prompt handle well. Defect fixing needs judgment
(does it reproduce, what is the smallest fix, does the test prove it) and a wrong answer reaches a
paying buyer, so separate roles and checks are worth their cost.

## Inventory from Modules 1 to 4 and gaps found

| Already there | Gap found | Closed by |
|---|---|---|
| Container, PRD, rubric, baseline | no network boundary, ran as root | egress proxy, ADR-009 |
| Agents, skills, memory | no independent review or release role | ADR-008 |
| Orchestrator, MCP, retrieval, evals | no run budget, retry or run log | eval/run_task.sh |
| Policy, CI, ADR-001 | ADRs only for conversions; no runbook | ADR-003 to 007, runbook.md |
| | no tool-evolution drill | impact-report.md |
