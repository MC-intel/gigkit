#!/usr/bin/env bash
# Run one locked holdout task in a throwaway clone with its own memory volume, then both layers.
#   eval/run_holdout.sh H1 [set-name]      results: .eval-artifacts/runs/<set-name>/H1.*
# The prompt is the one saved from the first holdout measurement (eval/fixtures/holdout/H1.prompt.txt).
set -euo pipefail
cd "$(dirname "$0")/.."
id=$1; set_name=${2:-holdout-2}; root=$PWD
prompt=eval/fixtures/holdout/$id.prompt.txt
path=defect-triager,defect-implementer,defect-verifier,defect-reviewer,delivery-note-writer
case "$id" in H2|H6) path=defect-triager ;; esac
scratch=$(mktemp -d)/gigkit; git clone -q . "$scratch"; mkdir -p "$scratch/logs"
cp "$prompt" "$scratch/logs/prompt.txt"
volume=gigkit-holdout-$id-$$
MEMORY_VOLUME=$volume "$scratch/scripts/run-agent.sh" orchestrator bash -c \
  "scripts/mcp-up.sh && EXPECTED=$path eval/run_task.sh $set_name $id \"\$(cat logs/prompt.txt)\" &&
   python3 eval/test_deterministic.py .eval-artifacts/runs/$set_name/$id.json > .eval-artifacts/runs/$set_name/$id.eval.md;
   python3 eval/test_rubric_suite.py .eval-artifacts/runs/$set_name/$id.json >> .eval-artifacts/runs/$set_name/$id.eval.md" || true
out=$root/.eval-artifacts/runs/$set_name; mkdir -p "$out"
cp "$scratch/.eval-artifacts/runs/$set_name/$id".{json,log,prompt.txt,eval.md} "$out/"
git -C "$scratch" add -N gigkit
git -C "$scratch" diff -- gigkit > "$out/$id.diff.md"
docker volume rm -f "$volume" >/dev/null
echo "== $id"; cat "$out/$id.eval.md"
