# CI step design

Workflow: .github/workflows/ci.yml (six jobs). Each job leaves `<job>-report.json` (fields: job,
status = pass | fail | not_triggered | not_run, detail, checks[name, passed, detail], sha,
timestamp); audit-trail collects them through `needs:` into `ci-audit-trail-<sha>.json`.

**Branch protection is configured and enforced** (gigkit is public since 2026-12-14; the earlier
403 "Upgrade to GitHub Pro" no longer applies). Real output of
`gh api repos/MC-intel/gigkit/branches/main/protection` (full copy:
docs/evidence/4.2/branch-protection.json):

```
required_status_checks.strict: false
required_status_checks.contexts: ["Change Classifier", "Policy Test Suite", "Evaluation Harness",
                                  "Pipeline Integrity Check", "Audit Trail"]
enforce_admins.enabled: true   (set to true on 2026-12-14 for the enforcement test, kept ON)
allow_force_pushes: false, allow_deletions: false
```

Agent Code Review is not in the list: it is advisory (`continue-on-error`) and must never block.
Because `enforce_admins` is on, the owner cannot bypass these checks either (`gh pr merge --admin`
is refused as well). Before the test it was false; I turned it on with
`gh api -X POST repos/MC-intel/gigkit/branches/main/protection/enforce_admins`.

## Step: Change classifier (change-type-check)
- Does: lists changed files and sets `agent-affecting` for agent, MCP, eval, script, template,
  memory, workflow and policy files.
- Classification: required input to the other steps. Credentials: none. Time limit: 5 minutes.

## Step: Policy test suite (policy-gate)
- Does: eval/test_policy.py: policy document, allow-lists, skill scopes and run-agent.sh agree.
- Classification: gating, permanent. Credentials: none. Time limit: 5 minutes.

## Step: Evaluation harness (eval-gate)
- Does: repository tests, template tests, deterministic checks on seven saved runs.
- Classification: gating, conditional (`agent-affecting`); reports not_triggered otherwise.
- Limit: CI has no model, so saved runs check the harness and old behaviour. A prompt change that
  makes new runs worse is not caught here; that needs `eval/run_task.sh` by hand.
- Credentials: none. Time limit: 10 minutes.

## Step: Agent code review (agent-review)
- Does: a model reviews the diff; output is an artifact.
- Classification: advisory (`continue-on-error: true`), never required.
- Credentials: `REVIEWER_ANTHROPIC_API_KEY`, used by this job only. Not configured today, so the
  job reports not_run. Time limit: 15 minutes.

## Step: Audit trail (audit-trail)
- Does: one JSON record of every job's result and failed checks; PR comment and run summary.
- Classification: required evidence, `if: always()`. Credentials: GitHub token (PR comment).

## Step: Pipeline integrity (pipeline-integrity, "Pipeline Integrity Check")
- Does: scripts/check-pipeline-integrity.py reads the workflow file. Four separate checks, each
  also its own named step in ci.yml ("Guardrail 1: gates_are_blocking ..." to "Guardrail 4: ..."),
  all with `if: always()` so one failure does not hide the others; a last step runs all four once
  and writes the report. A failed run therefore names the broken guardrail in the Actions step list:
  - `gates_are_blocking`: policy-gate and eval-gate exist and have no continue-on-error on the job
    or on any step. Otherwise a PR could break the policy and turn its gate advisory in one go.
  - `audit_always_runs`: audit-trail keeps `if: always()`. Without it, a failing run leaves no record.
  - `classifier_exists`: change-type-check and its `agent-affecting` output exist. Without them
    eval-gate silently stops triggering.
  - `audit_collects_every_job`: every job is in audit-trail's `needs:`. A job left out vanishes
    from the record while still looking fine in the checks list.
- Runs with no `needs:`, so no other job can skip it. On a pull request it runs the base branch's
  copy of the script, so the same PR cannot soften the checker (it can still edit this job).
- Classification: gating, permanent. It protects invariants that must always hold, so it is never a
  candidate for advisory. Required check: yes, "Pipeline Integrity Check" is in the required contexts above.
- Wired into audit-trail `needs:`: yes. Artifact: `pipeline-integrity-report.json`
  (artifact name pipeline-integrity-report), fields as above, one entry per check.
- Not applicable states: the job always runs, so it is only pass or fail. A job that left no report
  shows as `no_report` in the audit trail, never as a pass.
- Verified (2026-12-10, real GitHub Actions runs on closed throwaway PRs #42-#44, local tests in
  eval/test_pipeline_integrity.py):
  - continue-on-error on policy-gate: run 48590962011 failed, `gates_are_blocking`; the audit trail
    recorded pipeline-integrity "failure / fail / gates_are_blocking".
  - `if: always()` removed from audit-trail: run 48590963876 failed, `audit_always_runs`. Audit
    Trail was skipped, so that run has only the integrity artifact, no combined record.
  - classifier job deleted, references left: GitHub rejected the workflow (run 48590954224, 0 s) and
    the PR showed **no checks at all**. The integrity job cannot catch this; only a required check
    would block the merge.
  - classifier deleted along with its references: run 48591349234 failed, `classifier_exists` and `audit_collects_every_job`.
  - the unweakened PR (#41): all six jobs passed.
- Enforcement verified (2026-12-14, throwaway PRs #54 and #55, both closed unmerged, branches
  deleted; raw output in docs/evidence/4.2/):
  - **A failing integrity check blocks the merge.** PR #54 put `continue-on-error: true` on
    policy-gate. `gh pr checks 54` showed Pipeline Integrity Check **fail** (and Policy Test Suite
    fail); the log said `[FAIL] gates_are_blocking: policy-gate has continue-on-error`. Then:
    `gh pr merge 54 --squash` -> `X Pull request MC-intel/gigkit#54 is not mergeable: the base
    branch policy prohibits the merge.` (exit 1). docs/evidence/4.2/pr54-integrity-fails.txt.
  - **An absent required check blocks the merge.** PR #55 deleted ci.yml, so no workflow ran:
    `gh pr checks 55` -> `no checks reported on the 'throwaway-42b' branch`, mergeStateStatus
    BLOCKED, and `gh pr merge 55 --squash` -> the same "base branch policy prohibits the merge"
    message. This is the gap the integrity job cannot see itself (it was not there to run); only
    the required-check setting closes it. docs/evidence/4.2/pr55-checks-absent.txt.
  - In both cases `gh` offered `--admin`; with enforce_admins on that bypass is not allowed.

## Known gaps
- Deleting the pipeline-integrity job itself, or the whole workflow, is not caught by any job, but
  it is now caught by branch protection: the required check never reports, so the merge is blocked
  (PR #55 above). Remaining gap: someone with admin rights can edit the protection setting itself
  (a settings change, not a PR, so no check sees it); a periodic `gh api .../protection` comparison
  would catch it.
- Advisory review promotion would need: a measured false positive rate over at least 20 runs, a
  non-zero exit on a real finding, and removing continue-on-error.
