# Lessons Learned workflow: final report (2026-12-08)

## Corpus and ground truth
8 lessons in `.memory/reference/lessons` (7 internal, 1 confidential: pricing-floor.md), committed
with the 5-query answer key before the first query. Retrieval scored 3 of 5, below my threshold of
4 of 5 (see retrieval-quality-report.md). Known gap, not fixed; the key was not changed.

## Live run (desktop-gui: UTF-16 without a byte order mark counted wrongly)
Transcript: evidence/3.2/lessons-run.json. 96.9 s, $0.28. The plan was pre-approved for this run.
A first attempt stopped at once on the account usage limit and made no tool calls.

| Step | Role | Call | Result |
|---|---|---|---|
| 3 | triager | retrieve | reject-nul-bytes.md#0, vector, 0.722, before the plan |
| 23 | implementer | write_entry | entry dc40d5f9-ee13-4041-a274-0e27489d2626, internal |
| 25 | verifier | test_runner | 16 tests, all passed |
| 29 | verifier | retrieve | reject-nul-bytes.md, encoding-per-file.md and others, keyword fallback |

The orchestrator made only the three delegations. No role read the reference files or the database.

## Checks after restarting both servers, in a new conversation
Transcript: evidence/3.2/persistence-and-ceiling-check.json. Audit log: evidence/3.2/storage-audit.txt.
- list_entries and read_entry returned the lesson written in the run.
- retrieve asked for ceiling "confidential" on the price query: pricing-floor.md was not returned.
- file_read of the confidential file was refused: "is a protected path".
- The audit log has one line: write_entry by implementer.

## Limits
The check session was given read tools that no workflow role has. calling_role is supplied by the
agent, so the audit line is not proof of identity. The NUL check misses UTF-16 text with no zero
bytes (reasoned, not run).
