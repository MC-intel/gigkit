# Decision 003: possible European notation in totals

Date: 2026-12-08
Status: Active
Review by: 2027-01-08, or at the first order with European number formats
Owner: repository owner (decided by the owner)

## Decision
In a run whose separator is not a comma, a total value that could be European notation
(1,234 or 1.234) stops the run. Comma-separated files keep the reading in [[decision-001]].
The agent's reading of "could be": one to three digits not starting with 0, one comma or point,
exactly three digits, with optional sign and $. So 0.500, 1234.567 and 1,234.50 are accepted,
and so is 1,234,567.

## Why
Semicolon and tab exports often come from European settings, where the two marks swap roles. A
guess could be wrong by a factor of 1000.

## Rejected
(Reasons are the agent's.)
- Read them the US way everywhere: silently wrong totals for European files.
- Stop on any comma or point in such files: refuses clear values such as 12.50.
- Detect the notation from other values in the file, or add a decimal option: guessing, and
  template rule 2.

## Known limits
European values in a comma-separated file (quoted "1,234") are read the US way. The README tells
the buyer to check. European decimals such as 1,50 still stop; there is no way to total them.

## Next action
If an order needs European totals, that is a new decision for the owner, not a quiet widening.
