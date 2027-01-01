# Audit evidence, 2026-12-31 (five-role workflow)

| File | What it shows |
|---|---|
| run-audit.jsonl | approval recorded on run_started; a run with a $0.01 budget: attempt_failed, retry, run_abandoned ("escalate to owner"); an approved full run with every agent action; the implementer rollback |
| retrieval-audit.jsonl | classification_withheld: the confidential pricing file withheld from triager, verifier and change-reviewer |
| storage-audit.jsonl | the implementer's classified lesson write |
| sandbox-boundaries.txt | non-root user, credential folder unreadable, read-only mounts, no capabilities, other hosts refused |
| ../capstone-policy-audit.jsonl | authorization_denied entries (2026-12-10) |

The rollback line was added by hand, as the runbook requires. Everything else was written by the
scripts and servers during the runs. Names, operations and times only; no file contents.
