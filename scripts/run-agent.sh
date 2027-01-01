#!/usr/bin/env bash
# Start a role's container with only the access docs/governance-policy.md gives it (layer 1).
#   scripts/run-agent.sh <role> [command...]
#   scripts/run-agent.sh --print <role>      show the docker arguments without starting anything
# Deny first: workspace read-only, no memory volume. A role has to be listed to get more.
set -euo pipefail

PRINT=0
if [ "${1:-}" = "--print" ]; then PRINT=1; shift; fi
ROLE="${1:?Usage: run-agent.sh [--print] <role> [command...]}"
shift

IMAGE="${AGENT_IMAGE:-agent-sandbox:gigkit-m3}"
MEMORY_VOLUME="${MEMORY_VOLUME:-gigkit-memory}"
WORKSPACE_MODE="ro"
MOUNT_MEMORY=0
DENIED_SKILLS=()

case "$ROLE" in
  orchestrator)
    WORKSPACE_MODE="rw"; MOUNT_MEMORY=1; DENIED_SKILLS=(draft-delivery-note) ;;
  implementer)
    WORKSPACE_MODE="rw"; MOUNT_MEMORY=1; DENIED_SKILLS=(run-tests draft-delivery-note) ;;
  fixer)
    WORKSPACE_MODE="rw"; DENIED_SKILLS=(draft-delivery-note) ;;
  triager|change-reviewer)
    DENIED_SKILLS=(run-tests draft-delivery-note) ;;
  verifier|reviewer)
    DENIED_SKILLS=(draft-delivery-note) ;;
  delivery-note-writer)
    WORKSPACE_MODE="ro"; MOUNT_MEMORY=0; DENIED_SKILLS=(run-tests) ;;
  *)
    echo "Unknown role: $ROLE. It has no policy entry, so it cannot be launched." >&2
    exit 1 ;;
esac

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/logs"
TTY=(); [ -t 0 ] && [ -t 1 ] && TTY=(-t)
# Sandbox: read-only root, scratch space in memory, no capabilities beyond what the entrypoint
# needs to drop to the caller's user id (ADR-009).
ARGS=(run --rm -i "${TTY[@]}" --read-only --tmpfs /tmp:exec --tmpfs /home/agent:exec
      --cap-drop ALL --cap-add CHOWN --cap-add SETUID --cap-add SETGID --cap-add DAC_OVERRIDE
      --security-opt no-new-privileges --pids-limit 512
      -e "HOST_UID=$(id -u)" -e "HOST_GID=$(id -g)" -e IS_SANDBOX=1 -e "AGENT_ROLE=$ROLE"
      -e "DENIED_SKILLS=${DENIED_SKILLS[*]}"
      -e "STORAGE_AUDIT_PATH=/logs/storage-audit-log.jsonl"
      -e "RETRIEVAL_AUDIT_PATH=/logs/retrieval-audit-log.jsonl"
      -v "$ROOT:/workspace:$WORKSPACE_MODE"
      -v "$ROOT/logs:/logs:rw")
# A writing role gets a writable checkout for its templates and evidence only. Everything that the
# host or CI would later execute (git hooks, scripts, checks, servers, agent settings) is read-only.
PROTECT=()
case "$ROLE" in
  orchestrator|implementer)
    PROTECT=(.git .claude .github .mcp.json CLAUDE.md Dockerfile bin docker docs eval mcp schemas
             scripts tests gigkit) ;;
  fixer) PROTECT=(.git) ;;
esac
for path in "${PROTECT[@]}"; do
  if [ -e "$ROOT/$path" ]; then ARGS+=(-v "$ROOT/$path:/workspace/$path:ro"); fi
done
if [[ " ${PROTECT[*]} " == *" gigkit "* ]]; then
  ARGS+=(-v "$ROOT/gigkit/templates:/workspace/gigkit/templates:rw")
fi
# eval/ is read-only, but runs save their evidence in .eval-artifacts, which stays writable.
# Knowledge and reference are never writable, whatever the workspace mode.
for layer in knowledge reference; do
  ARGS+=(-v "$ROOT/.memory/$layer:/workspace/.memory/$layer:ro")
done
if [ "$MOUNT_MEMORY" -eq 1 ]; then
  ARGS+=(-v "$MEMORY_VOLUME:/memory" -e STORAGE_DB_PATH=/memory/storage.db)
else
  ARGS+=(-e STORAGE_DB_PATH=/tmp/storage.db)
fi

# Layer 3: a claude launch also gets the role's skill denials.
if [ "${1:-}" = "claude" ] && [ "${#DENIED_SKILLS[@]}" -gt 0 ]; then
  for skill in "${DENIED_SKILLS[@]}"; do set -- "$@" "--disallowedTools=Skill($skill)"; done
fi

# Network: no route out except the proxy, which only reaches the model API.
# OPEN_NETWORK=1 is for installing a checking tool such as the MCP Inspector, never for agent work.
NETWORK=open
if [ "${OPEN_NETWORK:-0}" != "1" ]; then
  NETWORK=model-api-only
  # The login stays with the broker (ADR-010): the agent gets a placeholder and an internal URL.
  ARGS+=(--network gigkit-egress -e HTTPS_PROXY=http://gigkit-proxy:8888
         -e HTTP_PROXY=http://gigkit-proxy:8888 -e NO_PROXY=127.0.0.1,localhost,gigkit-broker
         -e ANTHROPIC_BASE_URL=http://gigkit-broker:8889
         -e CLAUDE_CODE_OAUTH_TOKEN=placeholder-held-by-broker)
else
  ARGS+=(-v claude-auth:/claude-auth)  # open network is only for logging in and installing tools
fi

MEMORY_STATE=$([ "$MOUNT_MEMORY" -eq 1 ] && echo mounted || echo omitted)
echo "Launching '$ROLE': image=$IMAGE, workspace=$WORKSPACE_MODE, memory=$MEMORY_STATE, network=$NETWORK" >&2
if [ "$PRINT" -eq 1 ]; then printf '%s\n' "${ARGS[@]}" "$IMAGE" "$@"; exit 0; fi
if [ "$NETWORK" = "model-api-only" ]; then
  docker network inspect gigkit-egress >/dev/null 2>&1 || docker network create --internal gigkit-egress >/dev/null
  if [ "$(docker inspect -f '{{.State.Running}}' gigkit-proxy 2>/dev/null)" != "true" ]; then
    docker rm -f gigkit-proxy >/dev/null 2>&1 || true
    docker run -d --name gigkit-proxy --read-only --cap-drop ALL --user 65534:65534 --entrypoint python3 -v "$ROOT/scripts/egress-proxy.py:/proxy.py:ro" "$IMAGE" -u /proxy.py >/dev/null
    docker network connect gigkit-egress gigkit-proxy
  fi
  # Refresh a login that is about to expire in a trusted one-off container with no workspace.
  if ! docker run --rm -v claude-auth:/claude-auth:ro --entrypoint python3 "$IMAGE" -c \
      'import json,sys,time; e=json.load(open("/claude-auth/.credentials.json"))["claudeAiOauth"]["expiresAt"]; sys.exit(e/1000-time.time() < 900)' 2>/dev/null; then
    docker run --rm -i -v claude-auth:/claude-auth "$IMAGE" claude -p "Reply OK" >/dev/null 2>&1 ||
      echo "No usable login: run OPEN_NETWORK=1 scripts/run-agent.sh orchestrator claude, then /login." >&2
  fi
  if [ "$(docker inspect -f '{{.State.Running}}' gigkit-broker 2>/dev/null)" != "true" ]; then
    docker rm -f gigkit-broker >/dev/null 2>&1 || true
    docker run -d --name gigkit-broker --read-only --cap-drop ALL --security-opt no-new-privileges \
      -v claude-auth:/claude-auth:ro -v "$ROOT/scripts/credential-broker.py:/broker.py:ro" \
      --entrypoint python3 "$IMAGE" -u /broker.py >/dev/null
    docker network connect gigkit-egress gigkit-broker
  fi
fi
exec docker "${ARGS[@]}" "$IMAGE" "$@"
