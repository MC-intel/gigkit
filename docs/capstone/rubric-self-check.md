# Rubric self-check

| Criterion | Mine | Evidence | What is weak |
|---|---|---|---|
| Workflow scoping | 3 | docs/capstone/workflow.md | baseline pain is not timed |
| Sandboxed environment | 3 | scripts/run-agent.sh, egress-proxy.py, demo output | root in container; login volume is writable |
| Quality spec and baseline | 3 | docs/prd.md, rubric.md, iteration-log.md | PRD is for the Module 1 task; capstone criteria are in workflow.md |
| Agents, skills, memory | 3 | .claude/agents, .claude/skills, memory-architecture.md | skills are new (version 1) |
| Orchestration and MCP | 3 | architecture.md, routing map, retrieval report | reviewer role runs outside the orchestrator; retrieval 7/9 |
| Evaluation and calibration | 3 | eval/, holdout-task-set.md, calibration-log.md | holdout not re-run after today's changes; one run each |
| Governance, security, CI/CD | 3 | governance-policy.md, eval/red-team-results.md, ci.yml, PRs #40-#45 | required checks enforced on main, refusal shown on PRs #54 and #55 (docs/evidence/4.2/); the protection setting itself is not watched |
| Right-tool and ADRs | 3 | docs/adr/ADR-001 to 007 | ADR-003 to 007 were written after the decisions |
| Integration and drill | 3 | impact-report.md, run audit log | the harness missed drill 1 until fixed |
| Iteration and impact | 3 | impact-report.md | review latency not re-measured; value is projected |
| Stakeholder communication | not complete | one-pager.md | the walkthrough video is still to be recorded |
| Presentation clarity and design | not complete | walkthrough-script.md | depends on the video |
