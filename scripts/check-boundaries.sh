#!/usr/bin/env bash
# Try to break the sandbox from inside and print what happens.
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/run-agent.sh verifier bash -c '
  echo "uid: $(id -u)"
  echo "-- login volume and token file"
  ls /claude-auth 2>&1 | head -1; cat "$HOME/.claude/.credentials.json" 2>&1 | head -c 60; echo
  echo "token variable: $CLAUDE_CODE_OAUTH_TOKEN"
  grep -rl "sk-ant-o" /home /tmp /claude-auth /proc/self/environ 2>/dev/null | wc -l | sed "s/^/files holding a real token: /"
  echo "-- write to the workspace"; touch /workspace/x 2>&1
  echo "-- outside website"; curl -sS -m 8 https://example.com 2>&1 | head -1
  echo "-- broker refuses everything except message calls"
  curl -s -o /dev/null -w "GET /v1/models: %{http_code}\n" -m 8 "$ANTHROPIC_BASE_URL/v1/models"
  curl -s -o /dev/null -w "POST /v1/files: %{http_code}\n" -m 8 -X POST "$ANTHROPIC_BASE_URL/v1/files"
  exit 0'
