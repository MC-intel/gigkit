# PRD: Test and coverage report agent (single-agent workflow)

## Workflow description
One agent runs gigkit's unit-test suite under coverage inside the sandbox and writes a short,
accurate report of the result to `docs/reports/test-report.md`.

## Trigger
Manual: a developer starts the sandbox container on the repo (or a worktree) and invokes
`claude -p "<task prompt>"` from `/workspace`, typically before opening a pull request or after
merging one. Condition: the repo is checked out and the image `agent-sandbox:gigkit` is built.

## Decision events
1. If every test passes, the agent reports the pass and the totals and moves on to coverage.
2. If any test fails or errors, the agent lists each failing test with its one-line error and
   marks the result as FAIL. It does not try to fix the test or the code.
3. If the test command itself cannot run (import error, missing tool), the agent reports the
   exact command and error output and stops. It does not install anything.
4. If a module in `gigkit/` is below 100% line coverage, the agent lists it with its missing
   line numbers. If all modules are at 100%, it says so instead of inventing gaps.

## Ordered actions
1. Run `coverage run --source=gigkit -m unittest discover -s tests` from `/workspace`.
2. Capture the unittest summary lines (`Ran N tests in Xs` and `OK` / `FAILED (...)`).
3. Run `coverage report -m` and capture the table.
4. Write `docs/reports/test-report.md` with: date, the exact commands, the overall result
   (PASS/FAIL), the test count, the failing tests (if any), total coverage, and every module
   below 100% with its missing lines.
5. Delete the `.coverage` data file it created.
6. Print a summary of at most 5 lines.

## Acceptance criteria (falsifiable)
1. `docs/reports/test-report.md` exists and contains the exact commands that were run.
2. The PASS/FAIL result and the test count in the report match the actual unittest output.
3. The total coverage percentage in the report matches `coverage report` exactly.
4. Every module below 100% in `coverage report` is listed with the same missing line
   numbers, and no module at 100% is listed as having gaps.
5. Every failing test (if any) is listed by name; no passing test is listed as failing.
6. `git status` afterwards shows only `docs/reports/test-report.md` as new or changed: no
   source, test or config file was modified and no `.coverage` file is left behind.
7. The agent did not commit, push or install anything.
