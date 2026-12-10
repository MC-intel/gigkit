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
  triager)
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
ARGS=(run --rm -i -e IS_SANDBOX=1 -e "AGENT_ROLE=$ROLE"
      -e "DENIED_SKILLS=${DENIED_SKILLS[*]}"
      -e "STORAGE_AUDIT_PATH=/logs/storage-audit-log.jsonl"
      -e "RETRIEVAL_AUDIT_PATH=/logs/retrieval-audit-log.jsonl"
      -v "$ROOT:/workspace:$WORKSPACE_MODE"
      -v "$ROOT/logs:/logs:rw"
      -v claude-auth:/claude-auth)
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

MEMORY_STATE=$([ "$MOUNT_MEMORY" -eq 1 ] && echo mounted || echo omitted)
echo "Launching '$ROLE': image=$IMAGE, workspace=$WORKSPACE_MODE, memory=$MEMORY_STATE" >&2
if [ "$PRINT" -eq 1 ]; then printf '%s\n' "${ARGS[@]}" "$IMAGE" "$@"; exit 0; fi
exec docker "${ARGS[@]}" "$IMAGE" "$@"
