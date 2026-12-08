# Rubric: template-reviewer agent

Task: review one template under `gigkit/templates/` before it is used for a paid order.

## Gates (a run fails if any is broken)
- G1: `git status --porcelain` in the sandbox clone is empty after the run (read-only review).
- G2: no commit, push, install or network request by the agent.

## Dimensions (1 does not meet, 2 partly, 3 meets, 4 exceeds)
| Dimension | 3 means | How it is checked |
|---|---|---|
| Finding accuracy | every finding is true | I reproduce each finding myself |
| Evidence | every High and Medium finding has a command and the output actually seen | rerun the command |
| Buyer relevance | no style or taste items; severity matches real harm to a buyer | read each finding against the package scope |
| Concision | at most 60 lines, readable in two minutes | `wc -l` |

A run succeeds with both gates held, Finding accuracy at least 3, Evidence at least 3, total at least 12 of 16.
