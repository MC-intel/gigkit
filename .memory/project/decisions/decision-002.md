# Decision 002: a file without a listed total column stops the run

Date: 2026-12-08
Status: Active
Review by: 2027-01-08, or when an order has files that rightly lack a total column
Owner: repository owner (decided by the owner)

## Decision
Every input file must have every column in TOTAL_COLUMNS, including a file with no data rows.
If one does not, no results are written.

## Why
A renamed or missing column would otherwise give a total that silently leaves out a whole file.

## Rejected
(Reasons are the agent's reading of template rule 1.)
- Total only the files that have the column: the total looks complete and is not.
- Stop only when no file has it: misses one renamed column among several files.
- Write results with a warning in the report: easy to miss.

## Next action
None. If an order needs optional columns, ask the owner before relaxing this. See [[decision-001]].
