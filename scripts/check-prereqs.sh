#!/usr/bin/env bash
# Check what a fresh clone needs before the demo. Prints one line per item; exit 1 if any is missing.
cd "$(dirname "$0")/.."
bad=0
ok() { echo "ok       $1"; }
no() { echo "MISSING  $1  ->  $2"; bad=1; }
command -v git >/dev/null && ok git || no git "install git"
command -v docker >/dev/null && ok "docker command" || no "docker" "install Docker Engine or Docker Desktop"
docker info >/dev/null 2>&1 && ok "docker daemon reachable" || no "docker daemon" "start Docker; on Linux add yourself to the docker group"
free=$(df -Pk . | awk 'NR==2 {print int($4/1048576)}')
[ "$free" -ge 8 ] || docker image inspect agent-sandbox:gigkit-m3 >/dev/null 2>&1 && ok "disk space (${free} GB free)" || no "disk space (${free} GB free)" "the images need about 8 GB"
docker image inspect agent-sandbox:gigkit-m3 >/dev/null 2>&1 && ok "sandbox image" || echo "note     sandbox image not built yet (demo.sh builds it, a few minutes)"
docker volume inspect claude-auth >/dev/null 2>&1 && ok "claude-auth volume" || echo "note     no claude-auth volume: log in once (README, quick start)"
exit $bad
