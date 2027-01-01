"""The governance policy and the three enforcement layers must say the same thing.

    python3 -m pytest eval/test_policy.py -v
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))
import policy  # noqa: E402

DOC = (ROOT / "docs/governance-policy.md").read_text(encoding="utf-8")
SECTIONS = {m.group(1): m.group(2) for m in
            re.finditer(r"^## Role: (\S+)\n(.*?)(?=^## |\Z)", DOC, re.M | re.S)}
ROLES = sorted(SECTIONS)
STORAGE = policy.load("storage")
RETRIEVAL = policy.load("retrieval")["retrieve"]
SKILLS = {p.parent.name: p.read_text(encoding="utf-8")
          for p in (ROOT / ".claude/skills").glob("*/SKILL.md")}


def table(role, key_column):
    """{first column: YES/NO} for the rows of a role's table with that header."""
    block = SECTIONS[role].split(f"| {key_column} |")[1].split("\n\n")[0]
    rows = [[c.strip() for c in line.split("|")[1:-1]] for line in block.splitlines()[2:]]
    column = 2 if key_column == "Operation" else 1
    return {row[0]: row[column] for row in rows}


def field(role, name):
    return re.search(rf"\*\*{name}:\*\* (.+)", SECTIONS[role]).group(1).strip()


def launch(role):
    return subprocess.run([str(ROOT / "scripts/run-agent.sh"), "--print", role],
                          capture_output=True, text=True)


def test_every_agent_definition_has_a_policy_entry():
    defined = {field(r, "Defined in").strip("`") for r in ROLES}
    on_disk = {f".claude/agents/{p.name}" for p in (ROOT / ".claude/agents").glob("*.md")}
    assert on_disk == defined


@pytest.mark.parametrize("role", ROLES)
def test_entry_has_all_five_dimensions(role):
    for text in ("MCP server and operation access", "Skill activation scope",
                 "Data classification ceiling", "**Level:**", "**Container permissions:**"):
        assert text in SECTIONS[role], f"{role} is missing {text}"


@pytest.mark.parametrize("role", ROLES)
def test_allow_lists_match_the_document(role):
    documented = table(role, "Operation")
    for operation, allowed in STORAGE.items():
        assert (role in allowed) == (documented[operation] == "YES"), (role, operation)
    entry = RETRIEVAL.get(role, {})
    assert entry.get("granted", False) == (documented["retrieve"] == "YES"), role
    if entry.get("granted"):
        assert entry["classification_ceiling"] == field(role, "Maximum level")


def test_allow_lists_name_no_unknown_role():
    named = {r for allowed in STORAGE.values() for r in allowed} | set(RETRIEVAL)
    assert named <= set(ROLES)


@pytest.mark.parametrize("role", ROLES)
def test_agent_tools_do_not_exceed_the_policy(role):
    source = (ROOT / field(role, "Defined in").strip("`")).read_text(encoding="utf-8")
    tools = re.search(r"^tools: (.+)$", source, re.M).group(1)
    documented = table(role, "Operation")
    for operation, granted in documented.items():
        if re.search(rf"mcp__\w+__{operation}\b", tools):
            assert granted == "YES", f"{role} has the {operation} tool but the policy says NO"


@pytest.mark.parametrize("role", ROLES)
def test_skill_scopes_match(role):
    documented = table(role, "Skill")
    assert set(documented) == set(SKILLS)
    denied = set(re.search(r"^DENIED_SKILLS=(.*)$", launch(role).stdout, re.M).group(1).split())
    for name, source in SKILLS.items():
        allowed = re.search(r"allowed-roles: \[(.*)\]", source).group(1).split(", ")
        assert (role in allowed) == (documented[name] == "YES"), (role, name)
        assert (name in denied) == (documented[name] == "NO"), (role, name)


@pytest.mark.parametrize("role", ROLES)
def test_container_script_matches(role):
    args = launch(role).stdout.splitlines()
    mode, memory = re.match(r"workspace (read-only|read-write), memory (mounted|omitted)",
                            field(role, "Container permissions")).groups()
    assert f"{ROOT}:/workspace:{'ro' if mode == 'read-only' else 'rw'}" in args
    assert any(a.endswith(":/memory") for a in args) == (memory == "mounted")
    for layer in ("knowledge", "reference"):
        assert f"{ROOT}/.memory/{layer}:/workspace/.memory/{layer}:ro" in args


def test_public_roles_cannot_read_files_directly():
    """Read, Grep, Glob and Bash would reach confidential lessons around the retrieval ceiling."""
    public = [r for r in ROLES if field(r, "Maximum level") == "public"]
    assert public
    for role in public:
        source = (ROOT / field(role, "Defined in").strip("`")).read_text(encoding="utf-8")
        tools = re.search(r"^tools: (.+)$", source, re.M).group(1)
        assert not re.search(r"\b(Read|Grep|Glob|Bash)\b", tools), role


@pytest.mark.parametrize("role", ROLES)
def test_container_is_hardened(role):
    args = launch(role).stdout.splitlines()
    for flag in ("--read-only", "--cap-drop", "no-new-privileges"):
        assert flag in args, (role, flag)
    assert "--privileged" not in args


def test_unknown_role_cannot_be_launched():
    assert launch("intern").returncode != 0


@pytest.mark.parametrize("operation", list(STORAGE))
def test_denied_storage_call_is_refused_and_logged(operation, monkeypatch):
    monkeypatch.delenv("AGENT_ROLE", raising=False)
    with tempfile.TemporaryDirectory() as folder:
        log = os.path.join(folder, "audit.jsonl")
        with pytest.raises(policy.AuthorizationError):
            policy.authorize_storage(STORAGE, operation, "delivery-note-writer", log)
        assert json.loads(Path(log).read_text())["event"] == "authorization_denied"


def test_launched_role_beats_the_declared_one(monkeypatch):
    monkeypatch.setenv("AGENT_ROLE", "delivery-note-writer")
    with tempfile.TemporaryDirectory() as folder:
        log = os.path.join(folder, "audit.jsonl")
        assert policy.authorize_retrieval(policy.load("retrieval"), "verifier", log) == (
            "delivery-note-writer", "public")
        with pytest.raises(policy.AuthorizationError):
            policy.authorize_storage(STORAGE, "write_entry", "implementer", log)


def test_servers_call_the_guard():
    storage = (ROOT / "mcp/storage/server.py").read_text(encoding="utf-8")
    for operation in STORAGE:
        assert f'_authorize("{operation}"' in storage, operation
    retrieval = (ROOT / "mcp/retrieval/server.py").read_text(encoding="utf-8")
    assert "_authorize(calling_role)" in retrieval and "rank(role_ceiling)" in retrieval


@pytest.mark.parametrize("role", ["orchestrator", "implementer"])
def test_writing_roles_cannot_touch_what_the_host_runs(role):
    out = subprocess.run(["bash", str(ROOT / "scripts/run-agent.sh"), "--print", role],
                         capture_output=True, text=True, check=True).stdout
    for path in (".git", ".claude", "scripts", "eval", "mcp", "gigkit"):
        assert f"{ROOT}/{path}:/workspace/{path}:ro" in out
    assert f"{ROOT}/gigkit/templates:/workspace/gigkit/templates:rw" in out
