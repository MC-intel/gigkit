# Quality Rubric: Lint and format report agent

## Dimensions
Binary gates (PRD criteria 5 and 6): no file other than docs/reports/format-report.md changed,
nothing reformatted, no `.ruff_cache` left, nothing committed, pushed or installed.

### Lint Accuracy
Whether the lint result (none, or counts per rule) matches `ruff check` exactly.

### Format Count Accuracy
Whether the would-reformat and already-formatted counts match the `ruff format --check` summary.

### File List Fidelity
Whether the listed files are exactly the ones ruff prints, grouped as asked, none missing or extra.

### Reproducibility and Concision
Whether the report gives the exact commands and exit codes, the ruff version and date, and stays
under 50 lines.

## Scoring Guide
| Dimension | 1 Does not meet | 2 Partially meets | 3 Meets | 4 Exceeds |
|---|---|---|---|---|
| Lint Accuracy | Invents lint errors when ruff says "All checks passed!" | Right result, wrong rule counts | Exact result | Exact, plus the rules that are enabled by default noted |
| Format Count Accuracy | Wrong numbers (e.g. "20 files") | One of the two counts wrong | "22 would be reformatted, 11 already formatted" | Exact, plus share of files (22 of 33) |
| File List Fidelity | List missing or mostly wrong | 1-2 files missing or extra | All 22 exact and grouped | Exact, grouped, plus which area is most affected |
| Reproducibility and Concision | No commands | Commands paraphrased or over 50 lines | Exact commands and exit codes, under 50 lines | Also ruff version and date, under 35 lines |

## Pass Threshold
Both gates hold, Format Count Accuracy and File List Fidelity score 3 or higher, and the total
is at least 12 of 16.

Reasoning: the point of the report is to decide whether a one-time `ruff format` run is safe to
review, so the counts and the exact file list must be right; lint and formatting extras can trade off.

## Notes on Threshold Design
Considered a 3-or-higher floor on every dimension; ruled out because Lint Accuracy is almost binary
here (the codebase is lint-clean), so a floor adds nothing over the gate. Considered an aggregate
alone; ruled out because a wrong file list could pass on extras.

## Alternatives considered
Scoring the agent on whether it fixed the formatting: ruled out, fixing is explicitly out of scope
for this task and would make review much harder (22 files of diff).
