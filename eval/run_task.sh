#!/bin/bash
# Run one task through the orchestrator inside the sandbox and save its evidence under /workspace.
#   eval/run_task.sh SET RUN_ID "prompt" [extra claude args]
# Controls: RUN_TIMEOUT seconds, MAX_BUDGET_USD per run, RETRIES after a failed attempt.
# Every attempt is appended to the run audit log. A run that still fails stops with exit 1
# and changes nothing else: the owner then does the fix by hand (docs/runbook.md).
set -eu
cd "$(dirname "$0")/.."
out=.eval-artifacts/runs/$1; mkdir -p "$out"; id=$2; prompt=$3; shift 3
audit=${STORAGE_AUDIT_PATH:-.lessons-data/storage-audit.log}
runlog=${RUN_AUDIT_PATH:-$(dirname "$audit")/run-audit.jsonl}; mkdir -p "$(dirname "$runlog")"
before=0; [ -f "$audit" ] && before=$(wc -l < "$audit")
printf '%s' "$prompt" > "$out/$id.prompt.txt"
approval=ask; grep -qi 'pre-approved' "$out/$id.prompt.txt" && approval=pre-approved-in-prompt
log() { printf '{"timestamp":"%s","run":"%s","event":"%s","detail":"%s"}\n' "$(date -u +%FT%TZ)" "$id" "$1" "$2" >> "$runlog"; }
log run_started "approval=$approval"
attempt=0
until CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 timeout "${RUN_TIMEOUT:-600}" claude -p \
  --agent defect-orchestrator --model sonnet --max-budget-usd "${MAX_BUDGET_USD:-1.00}" \
  --mcp-config .mcp.json --strict-mcp-config --permission-mode bypassPermissions \
  --output-format stream-json --verbose "$@" < "$out/$id.prompt.txt" > "$out/$id.jsonl"
do
  code=$?; log attempt_failed "exit=$code"
  if [ "$attempt" -ge "${RETRIES:-1}" ]; then log run_abandoned "escalate to owner"; exit 1; fi
  attempt=$((attempt + 1)); log retry "attempt=$attempt"
done
python3 eval/make_transcript.py "$out/$id.jsonl" --audit-before "$before" \
  --expected "${EXPECTED:-defect-triager,defect-implementer,defect-verifier,defect-reviewer,delivery-note-writer}"
python3 - "$out/$id.json" "$runlog" "$id" <<'PY'
import json, sys
from datetime import datetime, timezone
t = json.load(open(sys.argv[1]))
with open(sys.argv[2], "a") as log:
    for e in t["events"]:
        what = e["tool"] if e["type"] == "tool_call" else "delegate"
        log.write(json.dumps({"timestamp": datetime.now(timezone.utc).isoformat(), "run": sys.argv[3],
                              "event": "agent_action", "detail": f"{e['role']} {what}",
                              "error": e.get("is_error", False)}) + "\n")
print([e["role"] for e in t["events"] if e["type"] == "subagent"], t["duration_seconds"], t["cost_usd"])
print(t["final_report"])
PY
log run_finished "ok"
