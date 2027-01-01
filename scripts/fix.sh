#!/usr/bin/env bash
# The default route for a fault in one template (ADR-011): one agent, then checks done by code.
#   scripts/fix.sh <template-id> "what is wrong, and what should happen instead"
# Use eval/run_task.sh (five roles, plan approval) for anything wider. Nothing is committed.
set -euo pipefail
cd "$(dirname "$0")/.."
id=${1:?usage: scripts/fix.sh <template-id> "<report>"}; report=${2:?give the fault report}
[ -d "gigkit/templates/$id/files" ] || { echo "no template called $id" >&2; exit 2; }
[ -z "$(git status --porcelain -- gigkit/templates)" ] || { echo "commit or stash your changes first" >&2; exit 2; }
mkdir -p logs; log=$PWD/logs/run-audit.jsonl; root=$PWD
note() { printf '{"timestamp":"%s","run":"fix-%s","event":"%s","detail":"%s"}\n' "$(date -u +%FT%TZ)" "$id" "$1" "$2" >> "$log"; }
# The agent has a shell, so it gets a copy with no history and no reference memory (the confidential
# lesson lives there). Only the template change is brought back.
scratch=$(mktemp -d); trap 'rm -rf "$scratch"' EXIT; work=$scratch/gigkit; mkdir -p "$work"
git archive HEAD | tar -x -C "$work"; rm -rf "$work/.memory/reference"; mkdir -p "$work/.memory/reference" "$work/logs"
git -C "$work" init -q; git -C "$work" add -A; git -C "$work" -c user.name=fix -c user.email=fix@localhost commit -qm base
{ printf 'Template: %s\nDefect: %s\n\n' "$id" "$report"; cat eval/fixtures/single-agent-instructions.txt; } > "$work/logs/prompt.txt"
note run_started "single agent"
"$work/scripts/run-agent.sh" fixer bash -c 'cd /workspace && timeout "${RUN_TIMEOUT:-240}" claude -p --model sonnet \
    --max-budget-usd "${MAX_BUDGET_USD:-0.60}" --strict-mcp-config --permission-mode bypassPermissions \
    < logs/prompt.txt' || { note run_abandoned "agent failed or hit a limit: escalate to owner"; exit 1; }
outside=$(git -C "$work" status --porcelain --untracked-files=all -- . ':!logs' ':!.eval-artifacts' | cut -c4- | grep -v "^gigkit/templates/$id/files/" || true)
if [ -n "$outside" ]; then note check_failed "wrote outside the template"; printf 'FAIL: changed outside the template:\n%s\n' "$outside" >&2; exit 1; fi
"$work/scripts/run-agent.sh" verifier bash -c "cd /workspace/gigkit/templates/$id/files && python3 -B -m unittest discover -s tests" \
  || { note check_failed "template tests"; echo "FAIL: the template's tests do not pass" >&2; exit 1; }
git -C "$work" add -A "gigkit/templates/$id/files"
git -C "$work" diff --cached --binary | git -C "$root" apply --allow-empty
note run_finished "checks passed; waiting for the owner to read the diff"
echo "Checks passed. Read the change with: git diff -- gigkit/templates/$id"
