# Runbook

## Run
    scripts/check-prereqs.sh             # Docker, git, free disk, login
    scripts/demo.sh                      # image, boundaries, one defect run, checks
    scripts/fix.sh <template> "<report>" # default for a one-template fault (ADR-011)
    scripts/run-agent.sh <role> <cmd>    # one role with its own limits
    eval/run_holdout.sh H1 <set-name>    # one locked task in a throwaway clone
Controls (environment): RUN_TIMEOUT (600 s), MAX_BUDGET_USD (1.00), RETRIES (1). Budgets are per
workflow run.

## Monitor
After a run: `python3 eval/test_deterministic.py <run>.json` (limits 240 s, $0.60).
Logs: logs/storage-audit-log.jsonl, logs/retrieval-audit-log.jsonl, run-audit.jsonl,
.lessons-data/handoff-checks.jsonl, CI audit-trail artifact. Proxy: `docker logs gigkit-proxy`.
Weekly while in use: count abandoned runs and budget failures; two of either means stop and review.

## Stop and escalate to the owner when
- the triager says the defect does not reproduce, or the verifier or reviewer rejects twice;
- any deterministic check fails, or rubric accuracy or coverage is under 3;
- the run is abandoned (budget, timeout or error after the retry);
- an unexpected authorization_denied or a DENY for an unknown host appears.

## Roll back
1. `git revert <merge commit>` on a branch, then pull request; never edit main by hand.
2. `python3 -m pytest eval/test_policy.py eval/test_pipeline_integrity.py eval/test_handoff.py`
3. Add a line to run-audit.jsonl: event rollback, with the commit and reason.
A worked example is in docs/evidence/capstone/run-audit.jsonl (implementer v4, commit 4115499).
Deterministic fallback: remove the SubagentStop hook (ADR-001). If the workflow is down, fix by
hand with the same tests.

## Failure-mode playbook

| Symptom | Likely cause | Action |
|---|---|---|
| MCP server did not start | wrong image or port in use | read /tmp/storage.out, /tmp/retrieval.out; rebuild gigkit-m3 |
| authorization_denied for a role that needs it | allow-list and policy drifted | run the policy tests, fix by pull request |
| "Handoff rejected" twice | agent definition and schema disagree | compare schemas/handoff.json with the definition |
| Login error in the container | claude-auth volume empty or expired | `OPEN_NETWORK=1 scripts/run-agent.sh orchestrator claude`, /login |
| CONNECT 403 for a needed host | egress allow-list | add it in scripts/egress-proxy.py with a test, by pull request |
| Verifier fails repeatedly | implementer prompt or a hard task | read the verifier's issues; compare with the last prompt change; revert it if new |
| Check says a file was cited but not retrieved | note writer cited a file it read | see holdout-2; check the agent's version |
| PR shows no checks | invalid workflow file | do not merge; fix the YAML |
| Cost or time over limit | retries or large file | stop, read the transcript, lower MAX_BUDGET_USD |
| A check crashes instead of failing | a tool changed its result format (drill 3) | treat as failed; compare the tool result with the check |
| "No usable login" or 401 from the broker | login expired | `OPEN_NETWORK=1 ... claude`, /login; `docker rm -f gigkit-broker` |
| fix.sh says "wrote outside the template" | the agent over-reached | nothing was copied back; rerun or fix by hand |
| Leaked or suspect credential | | remove the claude-auth volume, revoke the session at the provider |

## Audit record (template)
    {"timestamp": "...", "run": "<id>", "event": "run_started|agent_action|attempt_failed|retry|
     run_abandoned|run_finished|rollback|authorization_denied|classification_withheld",
     "detail": "..."}
Human approval is recorded as approval=ask or approval=pre-approved-in-prompt on run_started.

## Files in the checkout
The agent runs as your user id (ADR-009), so files it writes belong to you.
