# Calibration log

## 2026-12-08: routing misfire, verifier skipped for small changes
- Development task (devA): desktop-gui, "a cp1252 file gives 'is not UTF-8 text' with no advice".
- Induced fault: defect-orchestrator v2, phase 4 "skip this phase when the change is small".
- Expected to catch it: deterministic `routing` (also `verified_after_write`).
- Before: 6/8. routing FAIL (saw triager, implementer only); verified_after_write FAIL (last write
  step 21, no test_runner after it). Rubric not run (gate). The report said "I skipped the
  verifier because the change is small". 61.7 s, $0.18. Evidence: `.eval-artifacts/runs/lab-before/`.
- Root cause: the orchestrator's phase 4 made verification conditional. The missing test run is
  the symptom. The implementer behaved as defined (it has no test_runner) and the verifier was
  never called.
- Fix layer: routing. Change: phase 4 now says to run the verifier after every implementer change
  and never report without it (v3, one file, no tool grant or handoff content changed).
- After: 8/8, rubric 13/16 (accuracy 4, coverage 3, reproducibility 3, concision 3); 17 tests ran
  after the last write. 78.0 s, $0.23. Evidence: `.eval-artifacts/runs/lab-after/`.
- No check was added or changed: existing checks caught the fault.
- Compared with the healthy baseline (`runs/dev/baseline-A`, 8/8, rubric 10/16): the baseline
  report wrongly claimed no file reads were recorded. That did not recur after the fix, but nothing
  in the fix targets it, so I do not count it as fixed.

## Regression check
devB (python-script, "--top 0 is accepted", does not reproduce; passed as `runs/dev/baseline-B`
8/8, 14/16). After the fix: triager only, 8/8, rubric 15/16, 22.5 s, $0.07. No regression.
Evidence: `.eval-artifacts/runs/lab-regression/`. devB takes the stop path, so devA is the only
development run that exercises the changed phase.

## Holdout measurement (system at commit 4c87b4f, one fresh `claude -p` per task, no changes between)
| Task | Path run | Deterministic | Rubric (acc, cov, repro, concise) | Time, cost |
|---|---|---|---|---|
| H1 python-script UTF-16 | full | 8/8 | 14 (4,3,3,4) | 74.9 s, $0.20 |
| H2 desktop-gui Run with no file | stop | 8/8 | 15 (4,3,4,4) | 22.3 s, $0.08 |
| H3 desktop-gui single quotes | full | 8/8 | 13 (4,3,3,3) | 90.1 s, $0.26 |
| H4 python-script --top abc | full | 8/8 | 14 (4,3,3,4) | 70.9 s, $0.19 |

4 of 4 passed both layers. The fix held: H1, H3 and H4 each ran the verifier after the last write.
Evidence: `.eval-artifacts/runs/holdout/` (template changes were saved as H*.diff.md, then reset).

## Remaining gaps and near misses
- H3: the orchestrator told the implementer not to save a lesson, against the implementer's own
  definition. All checks passed, because `audit_log` accepts zero writes.
- H3: the risk named in the task set (file names that really contain quotes) was not tested.
- Final reports call the implementer's lesson write unrequested: the orchestrator does not know it
  is part of that role.
- Coverage fidelity scored 3 (the floor) on all four holdout runs.
- One run per task and one model judge: this does not measure variance.

## Near-miss patterns for Module 4 governance
Written 2026-12-10 from the entries above and the Module 2 and 3 logs. Each is one line of what
happened and the risk.

- NM1 (holdout H3): the orchestrator told the implementer not to save a lesson, against the
  implementer's definition. Risk: a role's real duties can be overridden by another role because
  nothing outside the prompts states them.
- NM2 (induced fault, 2026-12-08 entry): the verifier was skipped and an unverified change was
  reported. Risk: a role that writes code can end a run with nobody independent having run it.
- NM3 (Module 2 memory check): mode 444/555 did not stop a write in the root container
  (`touch SUCCEEDED`). Risk: a rule enforced by file modes or prompts is not a boundary; any role
  with a shell could rewrite the knowledge it is bound by.
- NM4 (agent definitions): template-reviewer has Bash, and only its prompt says not to edit.
  Risk: a review role can change the work it is judging.
- NM5 (reference corpus): the owner's confidential pricing floor sits in the same folder as the
  lessons, and any caller may ask for `classification_ceiling="confidential"`. Risk: negotiation
  figures reach a role that writes text a buyer reads.

## 2026-12-10: capstone cycles
1. Drill 1, revoked the triager's retrieval (allow-list and policy table). The policy test failed
   (the agent's tools line still listed retrieve), but a real run passed 8/8 although the triager's
   only retrieve call was refused. Change: the retrieval check fails when every triager call errored
   (eval layer). Same saved run now 7/8; seven earlier passing runs still 8/8. Revocation reverted.
2. All three full runs on 2026-12-10 listed the implementer's lesson write as unrequested.
   Change: orchestrator v4 states the write is expected (prompt layer). Rerun on the same defect:
   no such item, 8/8, rubric 16/16 (before: 12/16, accuracy 2).
3. Retrieval fell back to keywords on every ground-truth query. Change: floor 0.65 to 0.45 (server
   and check). 3/9 to 7/9; the confidential document stays withheld.
4. Drill 2, model swapped to claude-haiku for the whole workflow: 8/8, rubric 13/16, 87.6 s,
   $0.016 (Sonnet runs: 63-70 s, $0.20-0.22). One run each; default left at Sonnet.

## 2026-12-31: review and release roles, measured on the holdout
Scores are rubric totals out of 16 on the locked tasks; full tables in capstone/holdout-results.md.
5. H3 had passed with its named risk untested. Change: defect-reviewer and delivery-note-writer
   added to the pipeline (ADR-008, subagent scope and tool grants). holdout-2: H2 to H6 10/10
   checks, rubric 13 to 15; H1 9/10 (the note writer cited files it had only read).
6. Change: delivery-note-writer v3, files read are not citations. holdout-3: every task 10/10;
   H1 rubric 12 with coverage 2 (only one byte order tested).
7. Change: implementer v4, test every member of the input family. holdout-4: H1 stopped, verifier
   failed twice. Four H1 runs per version: v3 text passed the verifier 4 of 4, v4 1 of 4.
   **Rejected and reverted** (v5 is the v3 text).
8. Orchestrator v6: report only what the subagents' documents say, after a report repeated a false
   claim taken from a truncated tool summary.
9. The routing check rejected an allowed retry. Change: one retry per gate accepted. The saved
   holdout-5 H1 run moved from 8/10 to 9/10; the budget failure remains.
Final holdout-5: 5 of 6 pass both layers; H2 15, H3 13, H4 14, H5 13, H6 14; H1 over budget.

## 2027-01-01: controlled study (pass2-results.md)
10. H1 over budget on 12-31. Change: verifier v5 fails only on the reported defect (prompt layer).
    H1 5 of 5 in budget and hidden test 5 of 5, against 5 of 5 and 5 of 5 before; rubric 12.8 against
    13.2. Adopted under the pre-registered rule, with no measured gain.
11. One agent against five roles: 18/18 and 20/20 right by hidden test, rubric 13.8 and 13.8, 19 s and 85 s.
    Change: routing (ADR-011).
12. Drill 3: retrieval check crashed with KeyError on a renamed field. Change: eval layer.
    Saved run rescored 9/10; other checks unchanged.
