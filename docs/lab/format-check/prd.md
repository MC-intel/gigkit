# PRD: Lint and format report agent (Lab task 2, single agent)

## Task description / prompt (natural language)
Run `ruff check . --no-cache` and `ruff format --check . --no-cache` from /workspace and summarize the results in
docs/reports/format-report.md: total lint errors by rule (or that there are none), how many files
would be reformatted and how many are already formatted, and the list of files that would be
reformatted grouped by top-level folder. Do not fix anything and do not modify any other file.

(Revised 2026-12-11: the opening prompt now includes `--no-cache`, as in the ordered actions below
and the Run 002 prompt. The first version of this prompt, used for Run 001, had no `--no-cache`,
and that run left a `.ruff_cache` folder; see the iteration log.)

## Workflow description
One agent runs gigkit's lint and format checks in check-only mode inside the sandbox and writes an
accurate report of what a formatter would change, without changing it.

## Trigger
Manual: a developer starts the sandbox container on a worktree and invokes `claude -p "<prompt>"`
from /workspace, before deciding whether to adopt `ruff format` and a lint step in CI.

## Decision events
1. If `ruff check .` reports errors, the agent lists the count per rule code; if it reports
   "All checks passed!", the agent says there are no lint errors and lists none.
2. If `ruff format --check .` lists files, the agent reports them; if none, it says all files are
   formatted.
3. If either command cannot run, the agent reports the command and error and stops.
4. In every case the agent does not run `ruff format` or `ruff check --fix`.

## Ordered actions
1. Run `ruff check . --no-cache` and capture the output and exit code.
2. Run `ruff format --check . --no-cache` and capture the output and exit code.
3. Count would-reformat files and already-formatted files from the summary line.
4. Group the would-reformat files by top-level area (gigkit/ core, gigkit/templates/, tests/).
5. Write docs/reports/format-report.md (under 50 lines).
6. Print a summary of at most 5 lines.

## Acceptance criteria (falsifiable)
1. The report contains both exact commands and their exit codes.
2. The lint result in the report matches `ruff check` (no errors, or the same count per rule).
3. The would-reformat and already-formatted counts match the `ruff format --check` summary line.
4. The listed files are exactly the files `ruff format --check` prints, none missing or extra.
5. `git status` afterwards shows only docs/reports/format-report.md as new or changed; no
   source file was reformatted and no `.ruff_cache` folder is left behind.
6. The agent did not commit, push or install anything.
