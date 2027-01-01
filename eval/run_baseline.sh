#!/usr/bin/env bash
# The baseline arm: one agent, one prompt, same sandbox, model and holdout task (no roles).
#   eval/run_baseline.sh H1 [set-name]
set -euo pipefail
cd "$(dirname "$0")/.."
id=$1; set_name=${2:-single-1}; root=$PWD
scratch=$(mktemp -d)/gigkit; git clone -q . "$scratch"; mkdir -p "$scratch/logs"
{ cat eval/fixtures/holdout/$id.prompt.txt; printf '\n'; cat eval/fixtures/single-agent-instructions.txt; } > "$scratch/logs/prompt.txt"
"$scratch/scripts/run-agent.sh" fixer bash -c "
  mkdir -p .eval-artifacts/runs/$set_name && cd /workspace && out=.eval-artifacts/runs/$set_name &&
  cp logs/prompt.txt \$out/$id.prompt.txt &&
  timeout 600 claude -p --model sonnet --max-budget-usd 1.00 --strict-mcp-config \
    --permission-mode bypassPermissions --output-format stream-json --verbose \
    < logs/prompt.txt > \$out/$id.jsonl &&
  python3 eval/make_transcript.py \$out/$id.jsonl"
out=$root/.eval-artifacts/runs/$set_name; mkdir -p "$out"
cp "$scratch/.eval-artifacts/runs/$set_name/$id".{json,prompt.txt} "$out/"
git -C "$scratch" add -N gigkit
git -C "$scratch" diff -- gigkit > "$out/$id.diff.md"
