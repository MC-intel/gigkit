"""The credential broker forwards message calls only, and never passes a caller's credential on."""

import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("broker", ROOT / "scripts/credential-broker.py")
broker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(broker)


def test_only_message_calls():
    assert broker.allowed("POST", "/v1/messages?beta=true")
    assert broker.allowed("POST", "/v1/messages/count_tokens")
    for method, path in (("GET", "/v1/messages"), ("POST", "/v1/files"),
                         ("POST", "/api/oauth/claude_cli/create_api_key"),
                         ("POST", "/v1/messages/batches"), ("POST", "http://evil/v1/messages")):
        assert not broker.allowed(method, path), path


def test_caller_credentials_are_replaced():
    sent = broker.outgoing_headers({"Authorization": "Bearer placeholder", "x-api-key": "k",
                                    "Host": "evil", "Anthropic-Beta": "a,b"}, "real")
    assert sent["Authorization"] == "Bearer real"
    assert sent["anthropic-beta"] == "a,b,oauth-2025-04-20"
    assert not {"x-api-key", "Host"} & set(sent)


def test_agent_containers_do_not_mount_the_login():
    for role in ("orchestrator", "implementer", "fixer", "verifier", "delivery-note-writer"):
        args = subprocess.run([str(ROOT / "scripts/run-agent.sh"), "--print", role],
                              capture_output=True, text=True, check=True).stdout
        assert "claude-auth" not in args, role
        assert "ANTHROPIC_BASE_URL=http://gigkit-broker:8889" in args, role
