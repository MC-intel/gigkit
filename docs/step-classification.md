# Step classification

Run rate in this repository is low: the defect workflow has run about 13 times (see
.eval-artifacts/runs/). Scores are judged against that.

## Step: handoff validation
- Status: converted (docs/adr/ADR-001-handoff-validation-deterministic-conversion.md).
- Stability: pass (rules unchanged through orchestrator v1-v3 except the verifier-always fix).
- Repeatability: pass (18/18 same answers over three runs).
- Specifiability: pass (schemas/handoff.json states every rule).
- Run rate: pass (three times in every full run).
- Preserved edge case: a required field present but empty, e.g. plan "   " with reproduces "yes".
- Recommendation: strong candidate, converted.

## Step: verifier's test run and verdict gate
Input: template id and files_changed. Output: verdict, tests_run, issues. It sits after the
implementer and before the final report (.claude/agents/defect-verifier.md).

| Signal | Score | Evidence |
|---|---|---|
| Stability | partial | Verifier prompt changed v1 to v4; the v2 change was needed because it could not find the rules file (iteration log, run 2). |
| Repeatability | pass for the run, not the judgment | Same tests give the same count; run 2 called the verifier twice with different outcomes. |
| Specifiability | partial | "Run the tests, count them" is specifiable; "does a test exercise the acceptance_test" is not. |
| Run rate | weak | About 13 workflow runs so far. |

- Known agent judgment / edge-case input: tests pass and tests_run is above 0, but no test
  actually exercises the acceptance_test.
- Recommendation: weak candidate. Only the run-and-count half is ready; run rate is low and the
  half that protects the buyer is judgment. Convert the count later if at all, never the verdict.

### Test plan (for the run-and-count script)
| Test | Input | Expected | Protects against |
|---|---|---|---|
| normal | desktop-gui with all tests passing | pass, tests_run equals the printed count | a miscounted result reaching the report |
| failure | one assertion broken | fail with the failing test's name | a red run reported as green |
| edge: no test covers the defect | change to script.py, tests unchanged and green | not "pass": status needs_judgment, sent to the verifier | a green number standing in for proof |
| edge: nothing found | empty tests folder, exit 0 | fail, tests_run 0 | "0 tests, OK" counted as success |

### Measurement plan (before and after, same 5 defects)
- Latency: seconds for the verifier phase. Token cost: verifier input and output tokens.
- Predictability: same input three times gives the same status and count.
- Audit clarity: is the command, exit code and count in a log without reading a transcript.
- Quality: 8 deterministic checks and the rubric on the same tasks. "Concision" does not apply to
  the script's own JSON, so it is scored only on the final report, not counted as a drop.

### Rollback note
One conversion commit adds the script and its hook entry and edits the verifier's phase text and the
orchestrator's phase 4. Reverting it restores: .claude/settings.json, .claude/agents/defect-verifier.md
(and v4 tools line), defect-orchestrator.md, the routing map row, the verifier entry in
docs/governance-policy.md, and the eval-gate step in .github/workflows/ci.yml if one was added.
Nothing is retired, so there is no agent file to bring back.

### Strongest argument against
"The count is already checked by verified_after_write, so the script adds a second path for the same
fact." Settling evidence: ten runs comparing reported tests_run with the real count; if they never
differ, keep the agent.
