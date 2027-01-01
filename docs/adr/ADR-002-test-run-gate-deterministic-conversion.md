# ADR-002: Run the template tests and read the counts in a script instead of the verifier

**Status:** Rejected 2026-12-31 (the verifier keeps running the tests). Proposed 2026-12-10.

## Context
defect-verifier does two things: it runs test_runner and reports verdict and tests_run (fixed
work), and it reads the change to judge whether a test really exercises the acceptance_test
(judgment). The first part is paid for with model tokens on every fix.

## Decision (proposed)
A SubagentStop or pre-verifier script runs the template's tests, parses "Ran N tests" and the exit
code, and hands the result to the verifier, which keeps only the judgment. The verifier agent is
not retired.

## Alternatives considered
1. Keep the agent running the tests. Today it works: test_runner ran after the last write in all
   passing runs, and the verified_after_write check already catches a skipped run (lab-before).
2. Replace the whole verifier with the script. Rejected: in the 2026-12-10 e2e run the report noted
   the new test was never run against the old code; judging what a test proves is not a count.
3. Make the script only a CI check. Too late: the owner reads the report before CI runs.

## Consequences
- Expected: fewer verifier turns and a test count that cannot be misreported.
- Risk: a script reports "pass" for a test that does not exercise the defect, and a green number
  looks like proof.
- Two places would know how template tests are run (coursetools test_runner and the script).

## Evidence
- Measured today: whole workflow 73 s, $0.24 (m4/e2e). The verifier's share of that was not
  separated.
- Not measured: anything about the replacement.
- To gather before accepting: verifier tokens and seconds for the test call over 10 runs; how often
  its reported tests_run differs from the real count (0 differences expected).

## Outcome (2026-12-31)
Compared the verifier's reported tests_run with the count the test runner returned in 35 saved
runs that have both. 34 were equal. The other (drill2-haiku.json) reported 18 and 94 separately
where the total was 112, which adds up. The risk the script would remove, a misreported count, did
not occur, so it is not worth a second place that knows how template tests run. Not measured: the
tokens the test call costs. Revisit if one report ever disagrees with the runner.

## Open risks
Nothing compares the two counts automatically.
