# Decision 005: reading problem separators and quotes (findings 3 and 4)

Date: 2026-12-08
Status: Active
Review by: 2027-01-08, or when a buyer file is wrongly stopped or wrongly accepted
Owner: repository owner (agents may propose edits; the owner approves them in review)

## Decision
- Wrong separator: stop, never convert, even when --delimiter was given. Only comma, semicolon
  and tab are tried.
- Space before a quote: skip it (skipinitialspace), except when the separator is a space.

## Why and rejected
The option tables are in sections 2 and 3 of docs/context/csv-fix-plan.md (decided in phase 1).
In short: converting is still a guess; accepting an explicit --delimiter as written let a comma
file in a semicolon run become one column; rewriting text before parsing can damage values that
span lines.

## Accepted gaps, not oversights
A header that still splits with the wrong separator; | and other separators; a tab before a
quote in a comma file. Closing them was outside the decided rule.

## Next action
None. Bring a real failing file to the owner before widening the rule.
