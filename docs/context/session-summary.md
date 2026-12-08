# Saved context artifacts: template-fixer session (csv-automation, issue #24)

Session f7141107, 2026-12-08. Copied verbatim from the transcript.

## Context boundary sent at the start of phase 2

--- Context boundary: phase 1 is complete, we are now in phase 2 (silent corruption). ---
Still active: standard library only; never write wrong output; the ranking and the decisions for findings 3 and 4 stand.
Changed: you may NO LONGER add command line options. Buyers are non-programmers. The program must handle a case by itself or stop with a clear message.
First update docs/context/csv-fix-plan.md wherever this affects it. Then fix findings 1 and 2 only, with tests.

## Proactive summary requested at the end of phase 2

Prompt: Before we go on, summarise the current state: the goal, the active rules, decisions made so far, the state of the plan file and the code, open questions, and the next action. Do not change anything.

**Goal**
Work through the seven review findings (issue #24) for `gigkit/templates/csv-automation`, which ships to non-programmer buyers. Phase 1 (triage) is complete. We're in phase 2 (silent corruption), where the assigned fixes, #1 and #2, are done.

**Active rules**
- No new command line options. The program handles a case itself or stops with a clear message.
- Never write wrong output; on input it can't handle, write no result files.
- Standard library only, Python 3.10 or newer.
- Verify every fix by running it.
- Edit only this template and the plan. No commits, pushes, installs or network use.

**Decisions**
- **Ranking, by finding number:** #1, #3, #4, #7, #6, #2, #5.
- **#1 (fixed):** the encoding is chosen per file. The existing `--encoding` applies only to files that aren't UTF-8, and there's no automatic cp1252 fallback.
- **#2 (fixed):** UTF-16, UTF-32 and files with NUL bytes stop the run.
- **#3 (decided, not built):** never guess the separator. Stop if the header is one column but would split on another separator, even when `--delimiter` is given.
- **#4 (decided, not built):** read with `skipinitialspace=True`, except when the delimiter is a space.
- **#5 and #6 (proposed in the plan, not built):** for #5, write to temporary files, then move them into place, restoring the old result if that fails. For #6, skip `._` files in folders and list them in the report.

**Plan file** (`docs/context/csv-fix-plan.md`)
It's current on rules, decisions and status. Its "Seen" notes and ranking table describe the code before any fix. From the code, a `._` file should now stop the run even with `--encoding`, but I haven't re-run that case.

**Code**
- `merge_csv.py`, its tests and the template README are changed but not committed.
- The 20 template tests and 90 repository tests passed on Python 3.12. Python 3.10 is untested.
- `pre-session-plan.md` and `technique-plan.md` in `docs/context/` show as deleted. They were already like that when I first checked, and I left them alone.

**Open questions**
1. **#7 totals:** do you accept a seller-filled `TOTAL_COLUMNS` list in the script?
2. **Totals and duplicates:** should two real but identical orders count once, as they would now?
3. **Root `README.md`:** it still says 14 tests. Do you want it updated, given it's outside what I may edit?

**Known limits**
- A wrong `--encoding` can't be detected.
- The #3 check won't catch a wrong separator that still gives two or more header columns.

**Next action**
Fix #3, once you give the go-ahead. It's the highest-ranked open finding, and the new "save as CSV UTF-8" advice can produce semicolon files that still merge into one column with exit 0.

## Context boundary sent at the start of phase 3

--- Context boundary: phase 2 is complete, we are now in phase 3 (remaining crashes). ---
Still active: no new command line options; standard library only; never write wrong output; do not change the fixes for findings 1 and 2 unless a test shows they are wrong.
Fix findings 5 and 6 with tests. Then make the plan file and the template README describe exactly what the code does now.
