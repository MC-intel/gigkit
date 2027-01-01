# Rubric self-check

Scored strictly against the Canvas rubric on 2026-12-31. A 3 means the level is met and the note
says what stops a 4.

| Criterion | Mine | Evidence | What is weak |
|---|---|---|---|
| Workflow scoping | 4 | prd.md, workflow.md: 13 faults behind passing tests, alternatives, pass/fail thresholds | hand-fix time was never recorded |
| Sandboxed environment | 3 | scripts/run-agent.sh, egress-proxy.py, sandbox-boundaries.txt, README prerequisites and troubleshooting | the agent process holds a copy of the model token; no outside person has timed a fork |
| Quality spec and baseline | 3 | prd.md, eval/rubric.json (example at every level) | no hand-fix or review-time baseline for the defect workflow |
| Agents, skills, memory | 3 | .claude/, reflection-log.md with before/after and pruned entries | several before/after results are check counts from one run, not rubric scores |
| Orchestration and MCP | 4 | architecture.md, routing map, retrieval report | retrieval 7 of 9 by vector search; roles are declared by the caller inside one run |
| Evaluation and calibration | 4 | holdout-results.md (normal, edge, adversarial), calibration-log.md | one run per task; H1 fails its budget |
| Governance, security, CI/CD | 4 | policy tests, red-team results, refused over-reach in the video, revert 4115499, PRs #54 and #55 | the branch protection setting itself is not watched |
| Right-tool and ADRs | 3 | docs/adr/ADR-001 to 009 | ADR-003 to 007 were written after the decisions, and say so |
| Integration and drill | 3 | impact-report.md, docs/evidence/capstone | in the revocation drill the harness missed the fault until the check was fixed |
| Iteration and impact | 3 | impact-report.md | added roles did not raise scores; capstone review time not measured; value is projected |
| Stakeholder communication | 4 | one-pager.md, walkthrough video | money figure rests on an example hourly rate |
| Presentation clarity and flow | 4 | video: problem, architecture, live run, governance, evaluation, choices, impact, operations | |
| Design | 3 | diagram, tables and charts in the video | terminal replays are text-heavy |
