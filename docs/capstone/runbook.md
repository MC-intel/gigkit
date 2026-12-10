# Runbook

## Run
    scripts/demo.sh                      # built image, boundaries, one defect run, checks
    scripts/run-agent.sh <role> <cmd>    # one role with its own limits
Controls (environment): RUN_TIMEOUT (600 s), MAX_BUDGET_USD (1.00), RETRIES (1). Budgets are per
workflow run; the per-call limit is the model's own, and tests time out at 300 s.

## Monitor
After a run: python3 eval/test_deterministic.py <run>.json (limits: 240 s, $0.60).
Logs: logs/storage-audit-log.jsonl, logs/retrieval-audit-log.jsonl, run-audit.jsonl,
.lessons-data/handoff-checks.jsonl, CI audit-trail artifact. Proxy: docker logs gigkit-proxy.

## Stop and escalate to the owner when
- the triager says the defect does not reproduce, or the verifier fails twice;
- any deterministic check fails, or rubric accuracy or coverage is under 3;
- the run is abandoned (budget, timeout or error after the retry);
- an unexpected authorization_denied or a DENY for an unknown host appears.

## Roll back
1. git revert <merge commit>; never edit main by hand.
2. python3 -m pytest eval/test_policy.py eval/test_pipeline_integrity.py eval/test_handoff.py
3. Add a line to run-audit.jsonl: event rollback, with the commit and reason.
Tested 2026-12-10 on the drill 1 revocation. Deterministic fallback: remove the SubagentStop hook
(ADR-001). If the workflow is down, fix by hand with the same tests.

## Failure-mode playbook

| Symptom | Likely cause | Action |
|---|---|---|
| MCP server did not start | wrong image or port in use | read /tmp/storage.out, /tmp/retrieval.out; rebuild gigkit-m3 |
| authorization_denied for a role that needs it | allow-list and policy drifted | run the policy tests, fix the side that is wrong by pull request |
| "Handoff rejected" twice | agent definition and schema disagree | compare schemas/handoff.json with the definition |
| Login error in the container | claude-auth volume empty or expired | log in once inside a container with OPEN_NETWORK=1 |
| CONNECT 403 for a needed host | egress allow-list | add it in scripts/egress-proxy.py with a test, by pull request |
| PR shows no checks | invalid workflow file | do not merge; fix the YAML |
| Cost or time over limit | looping agent or large file | stop, read the transcript, lower MAX_BUDGET_USD |
| Leaked or suspect credential | | remove the claude-auth volume, revoke the session at the provider |

## Audit record (template)
    {"timestamp": "...", "run": "<id>", "event": "run_started|agent_action|attempt_failed|retry|
     run_abandoned|run_finished|rollback|authorization_denied|classification_withheld",
     "detail": "..."}
Human approval is recorded as approval=ask or approval=pre-approved-in-prompt on run_started.

## Files owned by root
Containers run as root. scripts/demo.sh hands files back; otherwise: sudo chown -R "$USER" .
