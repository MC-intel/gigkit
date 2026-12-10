---
name: run-tests
description: Run the gigkit repository tests or one template's tests and report the counts. Use when asked to test or verify a change.
metadata:
  version: 1
  allowed-roles: [orchestrator, verifier, reviewer, fixer]
---

# run-tests

Repository tests: `python3 -B -m unittest discover -s tests` from the repository root.
Template tests: the same command from `gigkit/templates/<id>/files/`.
A role without a shell uses coursetools `test_runner` with the template id or "repo".

Report the command, the number of tests run, and failures with their messages. A run that finds
0 tests is a failure, not a pass.

Denied: implementer (it must not grade its own work), triager (plans only) and
delivery-note-writer (drafts text only).
