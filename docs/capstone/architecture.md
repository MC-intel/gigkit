# Architecture write-up: gigkit's governed defect workflow

Repository: github.com/MC-intel/gigkit (public, so no reviewer access is needed).
Written 2026-12-10, updated 2027-01-01.

![Architecture](architecture.png)

## Problem
gigkit turns a freelance order into a packaged delivery. Its templates are copied into what a
buyer receives, so a template bug is a refund or a bad review. The workflow takes one reported
defect to a tested, reviewed fix that the owner can judge from a short report.

## Two routes
A fault in one template goes to one agent with code checks (`scripts/fix.sh`, ADR-011). Wider
changes use the five roles below. The study behind that split: pass2-results.md.

## Flow
Owner report, then triager (plan), **owner approves**, implementer (change and test), verifier
(runs the tests), change reviewer (buyer harm, untested risks), buyer-note writer, ten scripted
checks and a rubric judge, **owner reads the diff and merges** behind five required CI checks.
A failed verdict or a "changes" review goes back to the implementer once, then the run stops.

## Role-to-tool matrix

| Role (course name) | File read / search | File write | Test runner | Lessons: read / write | Agent |
|---|---|---|---|---|---|
| orchestrator | no | no | no | no / no | the five below only |
| triager (planner) | yes / yes | no | no | internal / no | no |
| implementer | yes / yes | templates only | no | no / internal | no |
| verifier (tester) | yes / no | no | yes | internal / no | no |
| change reviewer | yes / yes | no | no | internal / no | no |
| buyer-note writer (release) | yes / no | no | no | **public** / no | no |

Source of truth: `docs/routing-and-tool-grant-map.json`, each agent's `tools:` line and the server
allow-lists; `eval/test_policy.py` fails CI when they disagree. No role in this pipeline has a
shell or web tool. Two roles outside it (template-reviewer, template-fixer) have a shell and run
only when the owner starts them.

## Components
- **Sandbox** (ADR-009): agent-sandbox:gigkit-m3, ordinary user, no capabilities, no new
  privileges, read-only root file system, no model credential inside the container (a broker adds it,
  ADR-010), knowledge and
  reference folders read-only. For writing roles, git metadata, scripts, checks, servers,
  product code outside the templates and agent settings are mounted read-only. Network: an internal Docker network with one proxy that allows
  HTTPS to *.anthropic.com and *.claude.com. Proof: `docs/evidence/capstone/sandbox-boundaries.txt`.
- **MCP servers:** coursetools (file access limited to `gigkit/templates/`, real test runner),
  storage (SQLite; classification required; confidential writes refused), retrieval (vector search
  with keyword fallback; each result carries source_document and chunk_index).
- **Memory:** `.memory/project` (decisions with review dates), `.memory/knowledge` (binding rules),
  `.memory/reference` (lessons, one of them confidential). Skills: run-tests, draft-delivery-note.
- **Coordination:** one orchestrator with fixed phases, so each handoff is one place to validate
  and log (ADR-006).
- **CI/CD:** `.github/workflows/ci.yml` (docs/ci-step-design.md).

## Right tool for each step

| Step | Who | Why not the others |
|---|---|---|
| Report a defect | human | only a person knows what the buyer saw |
| Triage and plan | agent | needs reading unfamiliar code and judging whether the report is true |
| Approve the plan | human | cheapest point to stop a wrong fix |
| Implement | agent | open-ended code change |
| Handoff format and gates | code | fixed rules (ADR-001: 18/18 both ways, 1.53 s to 0.022 s) |
| Run tests and count | agent | conversion rejected: counts matched in 35 saved runs (ADR-002) |
| Review buyer harm | agent | judgment; a script cannot see it (ADR-008) |
| Path, grant, budget, citation, leak checks | code | invariants must not depend on a model |
| Commit, merge, send | human | accountable and hard to reverse with a buyer |

Rule for a new step: use code if the rules are stable, fully specifiable and run often; give
anything irreversible or buyer-facing to a person.

## Data flow and audit
Defect text goes to the model. Lessons return through retrieval, capped by role. Logged: storage
writes and denials, retrieval denials and withheld documents, handoff checks, and per run the
start with approval mode, every tool call, attempts, retries and the final result. A real
example of failure, retry, approval, withheld document and rollback is in
`docs/evidence/capstone/`.

## In a real deployment
This runs on the owner's machine with invented data. With real buyer reports I would strip buyer
details before they reach the model, move the logs somewhere the agent cannot write, use separate
credentials per role, and collect many more runs before trusting the averages.

## Known limits
- Inside one orchestrator run all subagents share its container, and the servers trust the role
  the caller declares. The real boundary there is each agent's `tools:` line.
- A compromised agent can spend quota through the broker while it runs, but cannot take the login.
- Worker and judge are the same model family. CI replays saved runs and cannot score new behaviour.
- H1 missed its budget once (12-31); it did not in 10 later runs.
- Branch protection itself is not watched: someone who can edit the setting can remove it.
