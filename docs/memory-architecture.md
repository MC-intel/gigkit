# gigkit memory architecture

## Workflow it serves
Work on a template usually spans several sessions: findings are triaged, rules are decided in
conversation, one part is built, and the session ends. The code keeps what was built. It does not
keep why, what was rejected, or what is next. On 2026-12-08 a fresh session found the new
parse_amount() accepting `$` while the older fix plan said to reject it, and could only guess.

## Layers
| Layer | Belongs | Does not belong | Who writes | Review or removal trigger |
|---|---|---|---|---|
| .memory/project/ | Decisions with reasons, rejected options, current state, next action, open questions. Example: decision-001 (column totals) | How-to steps, anything readable from code or git, session chatter | Agent proposes, owner approves in the pull request | The entry's Review by date; the related issue closing; a newer decision replacing it (mark Superseded, drop from Active) |
| .memory/knowledge/ | Stable rules that constrain every task. Example: template-rules.md | Current status, anything that changes with a feature | Owner only | A marketplace rule, supported Python version or package promise changes |
| .memory/reference/ | Long, rarely needed material found by keyword | Anything needed every session | Owner only | The source document changes or is no longer used |

The reference layer is empty on purpose: gigkit has no long outside document yet. The first
candidate is a marketplace's delivery rules.

## A placement that could have gone either way
"Do not add command line options for buyers" began as a mid-session rule change in one task. It is
in knowledge because it applies to every template. The cost: if one template ever needs an option,
the owner has to change the rule first; an agent cannot.

## Not memory
- Procedures belong in agent or skill files (.claude/agents/).
- Temporary details stay in the session.
- Facts the repository preserves (test counts, file layout, what is implemented) are not copied.
- Credentials, tokens, personal data and buyer data are never stored.

## Write protection
Knowledge and reference are mounted read only in the sandbox (setup.md). File modes alone were
not enough: the container runs as root, so a write succeeded despite mode 444/555. Allowing agent
writes there would let an agent relax a rule that is blocking its own task.

## Stale entries
An Active entry past its Review by date, or without a calendar date, is not applied (CLAUDE.md,
"Expired memory"). `bin/memory-check` runs at session start (.claude/settings.json) and names such
entries. It informs; it does not block, because the harm here (a wrong price in a drafted reply)
is text, not a tool call a hook could deny.
