# Decision 001: column totals in the csv-automation report

Date: 2026-12-08
Status: Active
Review by: 2027-01-08, or when finding 7 of issue #24 is closed, whichever comes first
Owner: repository owner (agents may propose edits; the owner approves them in review)

## Decision
- The columns to total are a TOTAL_COLUMNS list at the top of merge_csv.py, filled in by the
  seller for each order.
- A leading $ and comma thousands separators are accepted ($1,234.50). Decimal commas (1,50)
  stop the run with no results written. Empty values are skipped and counted.

## Why
Buyers are not programmers and their exports contain formatted amounts. A wrong total is worse
than a stopped run.

## Rejected
Totalling every numeric column (adds up order numbers and postcodes); a new command line option
or settings file.

## Supersedes
Section 4 of docs/context/csv-fix-plan.md where it says to reject $ and thousands separators.

## State and next action
parse_amount() and its tests exist; nothing calls it. Next: sum in merge() with
TOTAL_COLUMNS = ["Quantity"], add the report section, then README and tests.

## Open question
In semicolon or tab files, 1,234 or 1.234 may be European notation. Not decided.
