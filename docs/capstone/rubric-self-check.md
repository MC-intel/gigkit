# Rubric self-check

Scored strictly against the Canvas rubric on 2027-01-01. A 3 means the level is met and the note
says what stops a 4 or keeps a 4 from being certain.

| Criterion | Mine | Evidence | What is weak |
|---|---|---|---|
| Workflow scoping | 4 | prd.md, workflow.md: 13 faults behind passing tests, alternatives, pass/fail thresholds | hand-fix time was never recorded |
| Sandboxed environment | 4 | non-root, read-only, no credential in the container (ADR-010), one-host egress, prerequisites and troubleshooting, docs/evidence/pass2/ | no outside person has timed a fork |
| Quality spec and baseline | 4 | quality-spec.md: threshold to business outcome, alternatives, 18-run baseline with commands | that baseline was measured after the build; owner minutes not timed |
| Agents, skills, memory | 4 | reflection-log.md: before and after, rerun on 20 runs, pruned entries | the older changes' "before" figures are check counts, not rubric scores |
| Orchestration and MCP | 4 | architecture.md, routing map, retrieval report | retrieval 7 of 9 by vector search; roles are declared by the caller inside one run |
| Evaluation and calibration | 4 | 48 runs with a pre-written protocol and hidden tests (pass2-results.md), calibration-log.md | same model family works and judges |
| Governance, security, CI/CD | 4 | policy tests, red-team results, refused over-reach in the video, revert 4115499 | the branch protection setting itself is not watched |
| Right-tool and ADRs | 3 | ADR-001 to 011; 010 and 011 written before or at the decision | ADR-003 to 007 were written afterwards, and say so |
| Integration and drill | 4 | drill 3: prediction written first, harness stopped on a change the run report hid, fix, rescore, revert | the harness crashed rather than reporting until fixed; the change was deliberate |
| Iteration and impact | 4 | impact-report.md: six-step story, measured against projected, the study changed the design | owner time is still projected |
| Stakeholder communication | 4 | one-pager.md, walkthrough video | money figure rests on an example hourly rate |
| Presentation clarity and flow | 4 | video: problem, architecture, live run, governance, evaluation, choices, impact, operations | |
| Design | 4 | diagrams, charts, one idea per screen in the video | replayed terminal output is still text |
