"""Role allow-lists for the storage and retrieval servers (docs/governance-policy.md, layer 2).

Deny by default: a role or operation that is not listed is refused, and the refusal is
appended to the server's audit log.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent


class AuthorizationError(PermissionError):
    pass


def load(server: str) -> dict:
    return json.loads((HERE / server / "allow-list.json").read_text(encoding="utf-8"))


def effective_role(declared: str | None) -> str:
    """AGENT_ROLE set by scripts/run-agent.sh wins over what the caller claims.

    The orchestrator container also hosts the subagents, so there the declared role is used.
    """
    launched = os.getenv("AGENT_ROLE", "")
    if launched and launched != "orchestrator":
        return launched
    return declared or "unknown"


def log_event(audit_path: str, event: str, operation: str, role: str, **extra) -> None:
    Path(audit_path).parent.mkdir(parents=True, exist_ok=True)
    record = {"timestamp": datetime.now(timezone.utc).isoformat(), "event": event,
              "operation": operation, "calling_role": role, **extra}
    with open(audit_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")


def deny(audit_path: str, operation: str, role: str):
    log_event(audit_path, "authorization_denied", operation, role)
    raise AuthorizationError(
        f"authorization_denied: role '{role}' is not on the allow-list for {operation}")


def authorize_storage(allow: dict, operation: str, declared: str | None, audit_path: str) -> str:
    role = effective_role(declared)
    if role not in allow.get(operation, []):
        deny(audit_path, operation, role)
    return role


def authorize_retrieval(allow: dict, declared: str | None, audit_path: str) -> tuple[str, str]:
    """Return (role, classification ceiling) or refuse."""
    role = effective_role(declared)
    entry = allow.get("retrieve", {}).get(role, {})
    if entry.get("granted") is not True:
        deny(audit_path, "retrieve", role)
    return role, entry["classification_ceiling"]
