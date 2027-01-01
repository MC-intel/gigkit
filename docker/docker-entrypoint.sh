#!/bin/bash
# Starts as root only to hand the login to an unprivileged copy of it, then drops to the caller's
# user id (ADR-009). The login volume is mode 700 root, so the agent cannot open it.
set -eu

AUTH_DIR=/claude-auth
AGENT_HOME=/home/agent
uid=${HOST_UID:-1000}
gid=${HOST_GID:-1000}
if [ "$uid" = 0 ]; then uid=1000; gid=1000; fi   # the agent is never root

mkdir -p "$AGENT_HOME/.claude"
if [ -d "$AUTH_DIR" ]; then chmod 700 "$AUTH_DIR"; fi   # mounted only for logging in (ADR-010)
cp /root/.claude/settings.json /root/.claude/statusline.sh "$AGENT_HOME/.claude/"

# A persisted credential means this is NOT the first run: restore it and mark onboarding
# complete so Claude skips the first-run flow (theme, login, trust).
if [ -f "$AUTH_DIR/.credentials.json" ] || [ -n "${ANTHROPIC_BASE_URL:-}" ]; then
  if [ -f "$AUTH_DIR/.credentials.json" ]; then
    cp "$AUTH_DIR/.credentials.json" "$AGENT_HOME/.claude/.credentials.json"
    chmod 600 "$AGENT_HOME/.claude/.credentials.json"
  fi
  echo '{ "hasCompletedOnboarding": true, "projects": { "/workspace": { "hasTrustDialogAccepted": true } } }' > "$AGENT_HOME/.claude.json"
fi
chown -R "$uid:$gid" "$AGENT_HOME"
if [ -d /memory ]; then chown -R "$uid:$gid" /memory; fi

# Root loop: save a new or refreshed login back to the volume (temp file, then atomic move).
[ -d "$AUTH_DIR" ] && ( set +e
  live="$AGENT_HOME/.claude/.credentials.json"
  while true; do
    if [ -f "$live" ] && [ ! -L "$live" ] && \
       { [ ! -f "$AUTH_DIR/.credentials.json" ] || [ "$live" -nt "$AUTH_DIR/.credentials.json" ]; }; then
      tmp=$(mktemp "$AUTH_DIR/.credentials.json.tmp.XXXXXX")
      cp "$live" "$tmp"
      chmod 600 "$tmp"
      mv -f "$tmp" "$AUTH_DIR/.credentials.json"
    fi
    sleep 5
  done ) &

# exec so the command runs as PID 1 (correct signal handling / reaping).
exec setpriv --reuid="$uid" --regid="$gid" --clear-groups env HOME="$AGENT_HOME" "$@"
