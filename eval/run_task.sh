#!/bin/bash
# Run one task through the orchestrator inside the sandbox and save its evidence under /workspace.
#   eval/run_task.sh SET RUN_ID "prompt" [extra claude args]
set -eu
cd "$(dirname "$0")/.."
out=.eval-artifacts/runs/$1; mkdir -p "$out"; id=$2; prompt=$3; shift 3
before=0; [ -f .lessons-data/storage-audit.log ] && before=$(wc -l < .lessons-data/storage-audit.log)
printf '%s' "$prompt" > "$out/$id.prompt.txt"
CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude -p --agent defect-orchestrator --model sonnet \
  --mcp-config .mcp.json --strict-mcp-config --dangerously-skip-permissions \
  --output-format stream-json --verbose "$@" < "$out/$id.prompt.txt" > "$out/$id.jsonl"
python3 eval/make_transcript.py "$out/$id.jsonl" --audit-before "$before" \
  --expected "${EXPECTED:-defect-triager,defect-implementer,defect-verifier}"
python3 -c 'import json,sys; t=json.load(open(sys.argv[1])); print([e["role"] for e in t["events"] if e["type"]=="subagent"], t["duration_seconds"], t["cost_usd"]); print(t["final_report"])' "$out/$id.json"
