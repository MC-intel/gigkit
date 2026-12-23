# gigkit: instructions for coding agents

gigkit turns a freelance order into a tested, checked, packaged delivery. See README.md.
Tests: `python3 -m unittest discover -s tests`, and each template's own tests inside its
`files/` folder.

## Memory
At the start of every session:
1. Read .memory/SCOPE.md. If it does not name this repository, stop and say so.
2. Read .memory/project/MEMORY_INDEX.md, then the entries relevant to the task.
3. Read every file in .memory/knowledge/ before changing anything under gigkit/templates/.
4. Open .memory/reference/ only when .memory/reference/MEMORY_INDEX.md lists something relevant.

If memory and the code disagree about what exists, the code is right. If memory and an older
document disagree about a decision, the newer decision entry wins; say that you saw the conflict.

## Expired memory
This applies to project decision entries (.memory/project/decisions/) only. Files in
.memory/knowledge/ have no review date, never expire and are always binding.
Before using a decision entry, compare its `Review by` date with today's date. If the date has passed,
or there is no date (an event such as "after three reviews" is not enough), the entry is expired:
- do not apply it, in code, in advice or in a draft for a buyer;
- use the current source in the repository instead (for prices: gigkit/packages.json);
- name the entry, say why it is expired, and ask the owner to renew or retire it.
`bin/memory-check` lists expired entries and runs at session start; it does not replace this check.
Every new entry needs a calendar date on its `Review by` line.

## What you may write
- .memory/project/: you may add or update decision entries. Before adding one, check
  MEMORY_INDEX.md for an entry on the same subject and update that one instead. Record a decision,
  why, what was rejected, a Review by date and the next action. Update the index in the same change.
- .memory/knowledge/ and .memory/reference/: read only. Never edit them and never change their
  permissions or mounts. If a write is denied, stop and tell the owner what you wanted to change.
- Never store credentials, tokens, personal or buyer data, session chatter, or anything the code,
  tests or git history already show.
