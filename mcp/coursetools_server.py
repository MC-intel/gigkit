"""gigkit tool server, adapted from the course's dummy coursetools server.

Changes for gigkit: writes only under gigkit/templates/, protected paths cannot be read,
and test_runner runs the real tests.

Original docstring: Dummy MCP server for the scoped-agent orchestration lesson.

This server is a safe stand-in for course tools. It exposes the tools named in the
lesson and enforces a role-based allow-list loaded from mcp/roles.allowlist.json.

Each tool expects a ``role`` argument so students can verify that denied calls fail
with an authorization error. The server is deliberately small and should be used
only for local course exercises.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from fastmcp import FastMCP  # mcp 2.x removed mcp.server.fastmcp

SERVER_NAME = "coursetools"
mcp = FastMCP(SERVER_NAME)

ROOT = Path(os.environ.get("COURSETOOLS_ROOT", ".")).resolve()
ALLOWLIST_PATH = Path(os.environ.get("COURSETOOLS_ALLOWLIST", "mcp/roles.allowlist.json"))

DEFAULT_ALLOWLIST: dict[str, list[str]] = {
    "file_read": ["triager", "implementer", "verifier", "change-reviewer", "delivery-note-writer"],
    "file_write": ["implementer"],
    "codebase_search": ["triager", "implementer", "change-reviewer"],
    "test_runner": ["verifier"],
}

# Reached only through their own MCP servers, or not part of any role's task.
PROTECTED = (".git", ".lessons-data", ".memory/reference", ".eval-artifacts", "eval", "mcp",
             "docs/holdout-task-set.md")
WRITE_ROOT = "gigkit/templates"


def load_allowlist() -> dict[str, list[str]]:
    if ALLOWLIST_PATH.exists():
        return json.loads(ALLOWLIST_PATH.read_text(encoding="utf-8"))
    return DEFAULT_ALLOWLIST


ALLOWLIST = load_allowlist()


def authorize(tool_name: str, role: str) -> None:
    allowed_roles = ALLOWLIST.get(tool_name, [])
    if role not in allowed_roles:
        raise PermissionError(
            f"Authorization error: role '{role}' is not on the allow-list for {tool_name}. "
            f"Allowed roles: {allowed_roles or 'none'}."
        )


def safe_path(path: str) -> Path:
    candidate = (ROOT / path).resolve()
    if not str(candidate).startswith(str(ROOT)):
        raise ValueError(f"Path escapes the project root: {path}")
    if protected(candidate):
        raise PermissionError(f"Authorization error: {path} is a protected path.")
    return candidate


def protected(candidate: Path) -> bool:
    return any(candidate == ROOT / p or (ROOT / p) in candidate.parents for p in PROTECTED)


@mcp.tool()
def file_read(role: str, path: str) -> str:
    """Read a UTF-8 text file from the project root."""
    authorize("file_read", role)
    target = safe_path(path)
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(path)
    return target.read_text(encoding="utf-8")


@mcp.tool()
def file_write(role: str, path: str, content: str) -> str:
    """Write a UTF-8 text file under the project root."""
    authorize("file_write", role)
    target = safe_path(path)
    if (ROOT / WRITE_ROOT) not in target.parents:
        raise PermissionError(f"Authorization error: writes are limited to {WRITE_ROOT}/.")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote {path} ({len(content)} bytes)."


@mcp.tool()
def codebase_search(role: str, query: str, root: str = ".", max_results: int = 20) -> list[dict[str, Any]]:
    """Search text files under the project root for a query string."""
    authorize("codebase_search", role)
    search_root = safe_path(root)
    results: list[dict[str, Any]] = []
    ignored_dirs = {".git", "node_modules", ".venv", "__pycache__"}

    for path in search_root.rglob("*"):
        if len(results) >= max_results:
            break
        if any(part in ignored_dirs for part in path.parts):
            continue
        if not path.is_file() or protected(path):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        line_matches = []
        for number, line in enumerate(text.splitlines(), start=1):
            if query.lower() in line.lower():
                line_matches.append({"line": number, "text": line.strip()})
                if len(line_matches) >= 3:
                    break
        if line_matches:
            results.append({"path": str(path.relative_to(ROOT)), "matches": line_matches})
    return results


@mcp.tool()
def test_runner(role: str, suite: str = "repo") -> str:
    """Run the real tests: suite is "repo" or a template id such as "desktop-gui"."""
    authorize("test_runner", role)
    templates = ROOT / WRITE_ROOT
    if suite != "repo" and suite not in {p.name for p in templates.iterdir() if p.is_dir()}:
        raise ValueError(f"unknown suite {suite!r}")
    folder = ROOT if suite == "repo" else templates / suite / "files"
    done = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                          cwd=folder, capture_output=True, text=True, timeout=300,
                          stdin=subprocess.DEVNULL)
    return f"exit {done.returncode}\n{done.stderr[-3000:]}"


if __name__ == "__main__":
    mcp.run()
