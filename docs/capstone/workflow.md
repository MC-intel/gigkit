# Capstone workflow: fix a reported defect in a gigkit template

**Delivery path:** no deployment to a customer. The data is the repository's own templates and the
defects found by reviewing them (representative data, no buyer data).

| | |
|---|---|
| Stakeholder | The seller (repository owner), who ships these templates to buyers |
| Trigger | A defect is reported against one template (review finding or buyer complaint) |
| Inputs | Template id and the defect report, in words |
| Outputs | A diff under that template with a test, a verdict and a short report; nothing is committed |
| Acceptance | All 8 deterministic checks pass and rubric total is at least 12/16 with accuracy and coverage at least 3 |
| Failure modes | Wrong agent order; unverified change reported as fixed; edits outside the template; test not exercising the defect; internal notes reaching a buyer text; runaway cost |
| Demo | One command from a fresh clone (scripts/demo.sh) and a refused over-reach |

**Why this workflow, not the Module 1 one.** Module 1 measured a test-and-coverage report. That is a
fixed command with a summary, which a script plus one prompt does well. Defect fixing needs judgment
(does it reproduce, what is the smallest fix, does the test prove it) and a wrong answer reaches a
paying buyer, so separate roles and checks are worth their cost. Baseline pain is recorded in issue
#24 and the Module 2 reviews: templates shipped silent data corruption with passing tests.

**Gaps found in the Module 1-4 inventory before building:** no network boundary, no run budget or
retry, no run audit log, no tool-evolution drill, ADRs only for the two conversions, no runbook.
