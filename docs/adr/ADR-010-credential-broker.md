# ADR-010: the model credential stays outside the agent container

Written 2026-12-31/2027-01-01, **before** the change was built.

## Context
ADR-009 made the agent non-root and hid the login volume, but the entrypoint still copied the
token into the agent's home, so a shell-capable role could read it.

## Decision
A broker container holds the login volume read-only. The agent gets a placeholder token and an
internal base URL. The broker accepts only model message calls, swaps in the real token and
forwards them over TLS to api.anthropic.com. Agent containers do not mount `claude-auth`.

## Rejected alternatives
- Keep the copy, rely on file modes: the Module 2 check showed modes alone did not stop a write
  in the root container (`touch SUCCEEDED`), and a process can always read its own credential.
- Per-run API key with a spend cap: the account is a subscription; no such key exists here.
- TLS interception in the egress proxy: needs a private CA trusted in the image; more to get wrong.

## Evidence
`scripts/check-boundaries.sh` output in docs/evidence/pass2/.

## Consequences and open risks
- A compromised agent can still spend quota through the broker while it runs; it cannot take the
  token away. The per-run budget and timeout limit the spend.
- The broker does not refresh the token. `run-agent.sh` refreshes it in a trusted one-off
  container when it is close to expiry.
