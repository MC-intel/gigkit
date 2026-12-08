# Decision 001: column totals in the csv-automation report

Date: 2026-12-08
Status: Active
Review by: 2027-01-08, or at the first paid order that needs totals, whichever comes first
Owner: repository owner (agents may propose edits; the owner approves them in review)

## Decision
- The columns to total are a TOTAL_COLUMNS list at the top of merge_csv.py, filled in by the
  seller for each order.
- A leading $ and comma thousands separators are accepted ($1,234.50). Decimal commas (1,50)
  stop the run with no results written. Empty values are skipped and counted.
- Related: [[decision-002]] missing column, [[decision-003]] European notation,
  [[decision-004]] identical rows.

## Why
Buyers are not programmers and their exports contain formatted amounts. A wrong total is worse
than a stopped run.

## Rejected
Totalling every numeric column (adds up order numbers and postcodes); a new command line option
or settings file.

## Supersedes
The earlier proposal in section 4 of docs/context/csv-fix-plan.md to reject $ and thousands
separators.

## State and next action
Built (finding 7 of issue #24). Next, per order: the seller sets TOTAL_COLUMNS and replaces
sample/ with made-up data that has those columns. Otherwise the buyer's sample run stops. The
template README names Quantity and the sample test expects its total, so update both too.
