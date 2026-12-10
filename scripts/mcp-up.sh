#!/usr/bin/env bash
# Start the storage and retrieval servers inside a container (waits until both answer).
set -eu
cd /workspace
export RETRIEVAL_REFERENCE_DIR="${RETRIEVAL_REFERENCE_DIR:-/workspace/.memory/reference/lessons}"
python3 -B mcp/storage/server.py --port 8001 >/tmp/storage.out 2>&1 &
python3 -B mcp/retrieval/server.py --port 8002 >/tmp/retrieval.out 2>&1 &
for _ in $(seq 90); do
  curl -s -o /dev/null http://127.0.0.1:8001/mcp && curl -s -o /dev/null http://127.0.0.1:8002/mcp && exit 0
  sleep 1
done
cat /tmp/storage.out /tmp/retrieval.out; exit 1
