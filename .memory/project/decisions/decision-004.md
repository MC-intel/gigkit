# Decision 004: identical rows count once in totals

Date: 2026-12-08
Status: Active
Review by: 2027-01-08, or at the first order where identical rows can be real (e.g. sales lines
with no ID)
Owner: repository owner (decided by the owner)

## Decision
Totals are taken over the rows written, after duplicate removal. The README and the report say
so.

## Why
The total matches merged.csv, so the buyer can check it against that file. (Agent's reading.)

## Rejected
(Reasons are the agent's.)
- Total the rows before removal: disagrees with merged.csv, and doubles overlapping exports.
- Keep identical rows: removing exact duplicates is promised in gigkit/packages.json (Basic).

## Cost
Two real but identical entries are counted once, and the total is then too low.

## Next action
At order time, ask whether identical rows can be real. If so, take it to the owner before
delivering.
