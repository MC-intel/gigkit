# ADR-009: The agent runs as an ordinary user and cannot reach the login volume

**Status:** Accepted. Written 2026-12-31, before the change was built or run (this file is committed first).

## Context
The container ran as root with the claude-auth volume mounted read-write, so any agent with a shell
could read or overwrite the stored login, and it left root-owned files in the checkout.

## Decision
The entrypoint starts as root only to copy the login into a tmpfs home, then drops to the caller's
user id with setpriv. The volume is mode 700 root, so the agent cannot open it. A small root loop
copies a refreshed token back. The root file system is read-only, all capabilities are dropped
except the four the entrypoint needs, and no-new-privileges is set.

## Alternatives rejected
- Mount the volume read-only. A token refreshed during a run would be lost and the stored login
  would stop working (refresh tokens rotate).
- Pass a long-lived token as an environment variable. It is readable by every process and needs a
  new token from the owner.
- Rootless Docker or a user namespace. Changes the host daemon for everything else on it.
- Leave root and rely on mounts. NM3: a root container wrote through mode 444 (touch SUCCEEDED).

## Evidence
docs/calibration-log.md (NM3). Proof after building: docs/evidence/capstone/sandbox-boundaries.txt.

## Consequences
Files in the checkout belong to the caller; the chown step goes away.

## Open risks
The agent process must hold its own copy of the token to call the model; only the egress proxy
limits where it can send it.
