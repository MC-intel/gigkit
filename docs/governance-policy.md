# Agent Governance Policy

Version: v1.1.0
Last updated: 2026-12-31
Reviewed by: the repository owner

## Policy basis

This policy is derived from:

- The routing-and-tool-grant map (docs/routing-and-tool-grant-map.md)
- Near-miss patterns observed in calibration (docs/calibration-log.md, section: Near-miss patterns, NM1-NM5)
- Least-privilege defaults applied to all roles

## Least-privilege default

Every role starts with no access. All grants below are explicit and justified.
Any access not explicitly granted to a role is denied by default.

To widen access, open a pull request with: the proposed grant, a concrete justification, and confirmation that the grant does not conflict with any near-miss pattern in the calibration log.

## Enforcement

| Layer | Where | What it stops |
|---|---|---|
| 1 Container | scripts/run-agent.sh, docker/docker-entrypoint.sh | writes to the workspace and root file system; access to the memory and login volumes; running as root |
| 2 MCP servers | mcp/storage/allow-list.json, mcp/retrieval/allow-list.json, mcp/policy.py | storage operations and retrieval above the role's ceiling |
| 3 Skills | allowed-roles in .claude/skills/*/SKILL.md, --disallowedTools in run-agent.sh, the agent's tools: line | skill activation |
| CI | eval/test_policy.py | this document and the three layers drifting apart |

Limit: inside the orchestrator container the role is the one the caller declares, so layer 2 there
guards against mistakes, not against an agent that lies; the tools: line of each agent is the
boundary. A single-role container started by run-agent.sh overrides the declared role.

## Role: orchestrator

**Version:** v1.0.0
**Defined in:** `.claude/agents/defect-orchestrator.md`
**Job:** Hosts the subagents, so its container needs the implementer's write access; its own definition has no file tools.

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | NO | Not part of this role's job (least privilege). |
| read_entry | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| list_entries | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| update_entry | storage | NO | Earlier lessons are not rewritten by agents (least privilege). |
| delete_entry | storage | NO | No job in this repository deletes lessons (least privilege). |
| retrieve | retrieval | NO | It only delegates; lessons it never sees cannot leak into handoffs. |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | YES |  |
| draft-delivery-note | NO | it coordinates defect fixes and never writes buyer text. |

### Data classification ceiling

**Maximum level:** none

### Autonomy level

**Level:** medium
**Conditions for human checkpoint:** Stop for the owner's approval of the plan before any edit; never commit or push.
**Container permissions:** workspace read-write, memory mounted

## Role: triager

**Version:** v1.0.0
**Defined in:** `.claude/agents/defect-triager.md`
**Job:** Reads and plans.

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | NO | Nothing to record before a fix exists (least privilege). |
| read_entry | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| list_entries | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| update_entry | storage | NO | Earlier lessons are not rewritten by agents (least privilege). |
| delete_entry | storage | NO | No job in this repository deletes lessons (least privilege). |
| retrieve | retrieval | YES | Reads earlier lessons before planning. |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | NO | planning only (least privilege). |
| draft-delivery-note | NO | never writes buyer text. |

### Data classification ceiling

**Maximum level:** internal

### Autonomy level

**Level:** low
**Conditions for human checkpoint:** Its plan goes to the owner before anyone edits.
**Container permissions:** workspace read-only, memory omitted

## Role: change-reviewer

**Version:** v1.0.0
**Defined in:** `.claude/agents/defect-reviewer.md`
**Job:** Judges a tested change before the owner sees it. Cannot edit or run anything (ADR-008).

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | NO | It must not add the evidence it judges by. |
| read_entry | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| list_entries | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| update_entry | storage | NO | Earlier lessons are not rewritten by agents (least privilege). |
| delete_entry | storage | NO | No job in this repository deletes lessons (least privilege). |
| retrieve | retrieval | YES | Checks the change against earlier lessons. |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | NO | it reads the change; running tests is the verifier's job. |
| draft-delivery-note | NO | never writes buyer text. |

### Data classification ceiling

**Maximum level:** internal

### Autonomy level

**Level:** low
**Conditions for human checkpoint:** A changes verdict goes back once, then stops; it cannot repair anything itself.
**Container permissions:** workspace read-only, memory omitted

## Role: implementer

**Version:** v1.0.0
**Defined in:** `.claude/agents/defect-implementer.md`
**Job:** The only workflow role that edits templates.

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | YES | Records the lesson from the fix (NM1: this duty was overridden once). |
| read_entry | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| list_entries | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| update_entry | storage | NO | Earlier lessons are not rewritten by agents (least privilege). |
| delete_entry | storage | NO | No job in this repository deletes lessons (least privilege). |
| retrieve | retrieval | NO | It gets an approved plan; the triager already read the lessons. |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | NO | it must not grade its own work (NM2). |
| draft-delivery-note | NO | never writes buyer text. |

### Data classification ceiling

**Maximum level:** none (no retrieval)

### Autonomy level

**Level:** medium
**Conditions for human checkpoint:** Works only from an approved plan.
**Container permissions:** workspace read-write, memory mounted

## Role: verifier

**Version:** v1.0.0
**Defined in:** `.claude/agents/defect-verifier.md`
**Job:** Runs tests and reads.

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | NO | It must not add the evidence it judges by. |
| read_entry | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| list_entries | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| update_entry | storage | NO | Earlier lessons are not rewritten by agents (least privilege). |
| delete_entry | storage | NO | No job in this repository deletes lessons (least privilege). |
| retrieve | retrieval | YES | Judges the change against earlier lessons. |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | YES |  |
| draft-delivery-note | NO | never writes buyer text. |

### Data classification ceiling

**Maximum level:** internal

### Autonomy level

**Level:** low
**Conditions for human checkpoint:** A fail verdict stops the run; it cannot repair anything itself.
**Container permissions:** workspace read-only, memory omitted

## Role: reviewer

**Version:** v1.0.0
**Defined in:** `.claude/agents/template-reviewer.md`
**Job:** Reviews a template as the buyer would get it. It has Bash, so the read-only mount is what stops edits (NM4).

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | NO | Not part of this role's job (least privilege). |
| read_entry | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| list_entries | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| update_entry | storage | NO | Earlier lessons are not rewritten by agents (least privilege). |
| delete_entry | storage | NO | No job in this repository deletes lessons (least privilege). |
| retrieve | retrieval | NO | A review judges the shipped files as a buyer sees them, not through our notes (least privilege). |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | YES |  |
| draft-delivery-note | NO | never writes buyer text. |

### Data classification ceiling

**Maximum level:** none

### Autonomy level

**Level:** low
**Conditions for human checkpoint:** Findings are advice; the owner decides what to change.
**Container permissions:** workspace read-only, memory omitted

## Role: fixer

**Version:** v1.0.0
**Defined in:** `.claude/agents/template-fixer.md`
**Job:** Edits one template in a session the owner steers.

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | NO | Not part of this role's job (least privilege). |
| read_entry | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| list_entries | storage | NO | Lessons are read only through retrieve, which applies the ceiling (NM5). |
| update_entry | storage | NO | Earlier lessons are not rewritten by agents (least privilege). |
| delete_entry | storage | NO | No job in this repository deletes lessons (least privilege). |
| retrieve | retrieval | NO | Its rules come from the session and the files (least privilege). |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | YES |  |
| draft-delivery-note | NO | never writes buyer text. |

### Data classification ceiling

**Maximum level:** none

### Autonomy level

**Level:** medium
**Conditions for human checkpoint:** Phase boundaries are set by the owner; no commit, push or install.
**Container permissions:** workspace read-write, memory omitted

## Role: delivery-note-writer

**Version:** v1.0.0
**Defined in:** `.claude/agents/delivery-note-writer.md`
**Job:** Drafts the note a buyer receives with a delivery. Reads files only through coursetools, which refuses the reference folder.

### MCP server and operation access

| Operation | Server | Granted | Justification / Denial reason |
|---|---|---|---|
| write_entry | storage | NO | Buyer text must not become project memory (least privilege; gigkit never stores buyer data). |
| read_entry | storage | NO | Entries are internal and this role writes for buyers (NM5). |
| list_entries | storage | NO | Titles of internal lessons are internal too (NM5). |
| update_entry | storage | NO | Cannot rewrite lessons it must not read (NM5). |
| delete_entry | storage | NO | No job needs it (least privilege). |
| retrieve | retrieval | YES | May look up public how-to material only. |

### Skill activation scope

| Skill | Activation permitted | Reason if denied |
|---|---|---|
| run-tests | NO | it describes the tests that exist and never runs code (least privilege). |
| draft-delivery-note | YES |  |

### Data classification ceiling

**Maximum level:** public

### Autonomy level

**Level:** low
**Conditions for human checkpoint:** The owner approves the note before it is sent; the role cannot send anything.
**Container permissions:** workspace read-only, memory omitted
