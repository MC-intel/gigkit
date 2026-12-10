# CI step design

Workflow: .github/workflows/ci.yml (six jobs). Each job leaves `<job>-report.json` (fields: job,
status = pass | fail | not_triggered | not_run, detail, checks[name, passed, detail], sha,
timestamp); audit-trail collects them through `needs:` into `ci-audit-trail-<sha>.json`.

**Branch protection is not available.** gigkit is a private repository on a free GitHub plan and the
API answers 403 "Upgrade to GitHub Pro or make this repository public". So no job here is a
*required* check that GitHub enforces. "Gating" below means the job fails the run; the owner's rule
is not to merge a red or check-less PR. Making the checks required needs GitHub Pro or a public repo.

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
- Does: scripts/check-pipeline-integrity.py reads the workflow file. Four separate checks:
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
  candidate for advisory. Required check: not possible today (see the top of this file).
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

## Known gaps
- Deleting the pipeline-integrity job itself, or the whole workflow, is caught by nothing here.
- Advisory review promotion would need: a measured false positive rate over at least 20 runs, a
  non-zero exit on a real finding, and removing continue-on-error.
