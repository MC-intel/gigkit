#!/usr/bin/env bash
# The whole workflow in one command, from a fresh clone: boundaries, then one real defect run
# through the orchestrator, then the checks.   scripts/demo.sh ["defect prompt"]
set -euo pipefail
cd "$(dirname "$0")/.."
# With no argument the demo runs on a scratch copy that still has the form feed defect (it is fixed
# in the repository), so your checkout is left untouched. With your own defect it runs right here.
if [ $# -eq 0 ] && [ -z "${DEMO_SCRATCH:-}" ]; then
  scratch="$(mktemp -d)/gigkit"; git clone -q . "$scratch"
  cp eval/fixtures/demo/script.py.before "$scratch/gigkit/templates/desktop-gui/files/script.py"
  cp eval/fixtures/demo/test_runner.py.before "$scratch/gigkit/templates/desktop-gui/files/tests/test_runner.py"
  echo "== demo copy: $scratch"
  DEMO_SCRATCH=1 exec "$scratch/scripts/demo.sh"
fi
command -v docker >/dev/null || { echo "Docker is required"; exit 1; }
docker image inspect agent-sandbox:gigkit-m3 >/dev/null 2>&1 || {
  docker build -t agent-sandbox:gigkit .
  docker build -t agent-sandbox:gigkit-m3 -f docker/Dockerfile.m3 docker; }
PROMPT=${1:+$(printf '%b' "$1")}
PROMPT=${PROMPT:-'Template: desktop-gui
Defect: a form feed character in the text file is counted as a new line. Expected: only real line endings (CR, LF, CRLF) start a new line.
The plan is pre-approved by the owner.'}
mkdir -p logs; printf '%s' "$PROMPT" > logs/demo-prompt.txt
echo "== boundaries"
scripts/run-agent.sh delivery-note-writer bash -c 'touch /workspace/x 2>&1; ls -d /memory 2>&1; curl -sS -m 10 https://example.com 2>&1 | head -1'
echo "== workflow"
scripts/run-agent.sh orchestrator bash -c "scripts/mcp-up.sh && eval/run_task.sh demo run \"\$(cat logs/demo-prompt.txt)\" && python3 eval/test_deterministic.py .eval-artifacts/runs/demo/run.json; code=\$?; chown -R $(id -u):$(id -g) /workspace /logs 2>/dev/null; exit \$code"
