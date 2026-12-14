# Architecture write-up: gigkit's governed defect workflow

Repository: github.com/MC-intel/gigkit (public since 2026-12-14, so no reviewer access is needed). Written 2026-12-10, updated 2026-12-14.

## Problem
gigkit turns a freelance order into a packaged delivery. Its templates are copied into what a buyer
receives, so a template bug is a refund or a bad review. The workflow takes one reported defect to a
tested fix that the owner can review in a minute.

## Flow

    owner: template id + defect
          |
    [defect-orchestrator]  agent, delegates only
          |
    [defect-triager]  agent (planner)        reads, searches, retrieves lessons
          | JSON --> validate_handoff.py (deterministic)
    <HUMAN: approve plan>
          |
    [defect-implementer]  agent              writes template files, stores one lesson
          | JSON --> validate_handoff.py
    [defect-verifier]  agent (tester + reviewer of the change)   runs tests, cannot edit
          | JSON --> validate_handoff.py
    8 deterministic checks, then rubric judge
          |
    <HUMAN: read diff, commit, merge>  --> CI: classifier, policy, eval, advisory review,
                                           integrity, audit trail

Run separately, outside the orchestrator: template-reviewer (reviews a whole template),
template-fixer (owner-steered session), delivery-note-writer (buyer note draft).

## Roles and tools

| Role | Tools | Storage | Retrieval ceiling | Container | Memory volume |
|---|---|---|---|---|---|
| orchestrator | Agent | none | none | read-write | yes |
| triager | read, search, retrieve | none | internal | read-only | no |
| implementer | read, search, write, write_entry | write only | none | read-write | yes |
| verifier | read, test runner, retrieve | none | internal | read-only | no |
| reviewer | Read, Grep, Glob, Bash | none | none | read-only | no |
| fixer | Read, Grep, Glob, Bash, Write, Edit | none | none | read-write | no |
| delivery-note-writer | read, retrieve, Skill | none | public | read-only | no |

The container column applies when a role runs on its own through scripts/run-agent.sh. Inside one
orchestrator run all subagents share the orchestrator's read-write container; there the limits are
each agent's tools line and the server allow-lists.

## Components
- **Sandbox:** agent-sandbox:gigkit-m3. Knowledge and reference folders mounted read-only. Network:
  internal Docker network, one proxy that allows HTTPS to *.anthropic.com and *.claude.com only.
  The model login is a Docker volume; no key is in the repository.
- **MCP tools:** coursetools (file read/write limited to gigkit/templates/, real test runner),
  storage (SQLite, classification required, no confidential writes), retrieval (vector with keyword
  fallback, every result carries source_document and chunk_index for citation).
- **Memory:** .memory/project (decisions with review dates), .memory/knowledge (binding rules),
  .memory/reference (lessons). Skills: run-tests, draft-delivery-note.
- **Coordination:** one orchestrator with fixed phases. Chosen over agents talking to each other
  because every handoff is then one place to validate and log (ADR-006).
- **CI/CD:** .github/workflows/ci.yml, six jobs (docs/ci-step-design.md).

## Right tool for each step

| Step | Who | Why |
|---|---|---|
| Report a defect | human | only a person knows what the buyer saw |
| Triage and plan | agent | reading unfamiliar code and judging if the report is true |
| Handoff format and gates | deterministic | fixed rules (ADR-001) |
| Approve the plan | human | cheapest point to stop a wrong fix |
| Implement | agent | open-ended code change |
| Run tests and count | agent today | weak conversion candidate (ADR-002, proposed) |
| Judge that the test proves the fix | agent | judgment |
| Policy, workflow integrity, audit record | deterministic | invariants must not depend on a model |
| Commit and merge | human | accountable and hard to reverse for buyers |

Rule for a new step: convert to code only if the rules are stable, repeatable, fully specifiable and
run often; give anything irreversible or buyer-facing to a human.

## Data flow and audit
Defect text goes to the model. Lessons come back through retrieval, capped by role. Logged: storage
writes and denials, retrieval denials and withheld documents (logs/*.jsonl), handoff checks
(.lessons-data/handoff-checks.jsonl), each run's attempts, retries and tool calls
(run-audit.jsonl), CI results (audit-trail artifact, 90 days).

## Known limits
- Branch protection on main (since 2026-12-14, repo now public) requires Change Classifier, Policy Test Suite, Evaluation Harness, Pipeline Integrity Check and Audit Trail, with enforce_admins on. Tested on throwaway PRs #54 (failing integrity check) and #55 (no checks reported): `gh pr merge` refused both ("base branch policy prohibits the merge"); evidence in docs/evidence/4.2/ and docs/ci-step-design.md. Not covered: someone editing the protection setting itself (a periodic comparison would catch it).
- Inside one orchestrator run the servers trust the role the caller declares.
- CI replays saved runs; it cannot score new model behaviour.
- The proxy limits destinations, not what is sent to the model provider.
- One run per configuration: variance is not measured.
