"""Pre-delivery gate: decide whether a workspace's work/ is fit to send.

Findings never quote file contents or test output, so a secret cannot leak
through the report.
"""

import json
import os
import re
import signal
import stat
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from gigkit import templates, workspace
from gigkit.errors import GigkitError
from gigkit.names import is_safe_name

TEST_TIMEOUT = 600  # seconds

_TODO = [re.compile(r"\bTODO\b|(?i:\btodo:|\bfixme\b)")]

_PLACEHOLDER = [re.compile(pattern, re.IGNORECASE) for pattern in (
    # The word itself, but not the HTML attribute, CSS selector or a property.
    r"(?<![-:.\w])placeholders?(?![-\w]|\s*[=(]|\s*:\s*[\"'])",
    r"\blorem\s+ipsum\b",
    r"\breplace_?me\b|\bchange_?me\b|\byour_\w{1,40}_here\b",
    r"\[(?:your|insert)\b[^\]\n]{0,40}\]",
    # Sample copy shipped in the landing-page template.
    r"\bexample studio\b|\bhello@example\.com\b|\bsay what you offer\b",
    r"\bwhat the customer gets and how long\b",
    r"\ba few sentences about the people\b",
)]

_TOKENS = [re.compile(pattern) for pattern in (
    r"-----BEGIN [A-Z0-9 ]{0,40}PRIVATE KEY(?: BLOCK)?-----",
    r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",                  # AWS access key id
    r"\bgh[pousr]_[A-Za-z0-9]{30,}",                    # GitHub
    r"\bgithub_pat_\w{22,}",
    r"\bsk-[A-Za-z0-9_-]{20,}",                         # OpenAI, Anthropic
    r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}",      # Stripe
    r"\bxox[abprs]-[A-Za-z0-9-]{10,}",                  # Slack
    r"\bAIza[0-9A-Za-z_-]{35}",                         # Google
    r"\b\d{8,10}:AA[A-Za-z0-9_-]{32,}",                 # Telegram bot
    r"\beyJ[\w-]{8,}\.eyJ[\w-]{8,}\.[\w-]{8,}",         # JSON web token
    r"(?i:\bbearer)\s+(?=[A-Za-z._~+/=-]{0,200}\d)[A-Za-z0-9._~+/=-]{20,}",
    r"://[^/\s:@\"'{}$<>]{1,100}:[^/\s@\"'{}$<>]{1,200}@",  # password in a URL
)]

_SECRET_NAME = (r"(?:password|passwd|pwd|passphrase|secret|token|api[_-]?key"
                r"|access[_-]?key|private[_-]?key|auth[_-]?key)")
# Values that point somewhere else ($VAR, %VAR%, <fill in>, {field}) are not secrets.
_NOT_REFERENCE = r"(?!\$|%\w+%|<|\{)"
# name = "literal", "name": "literal", name: str = "literal", env["NAME"] = "literal"
_QUOTED_ASSIGNMENT = re.compile(
    _SECRET_NAME + r"s?(?:[_-][\w-]{0,40})?[\"']?\]?"
    r"(?:\s*:\s*[A-Za-z][\w\[\] |]{0,30}(?==))?"
    r"\s*(?::=|=>|=|:)\s*[rRbBuU]{0,2}"
    r"([\"'])" + _NOT_REFERENCE + r"(?:(?!\1).){3,}\1",
    re.IGNORECASE)
# NAME=value without quotes; only meaningful outside program source.
_BARE_ASSIGNMENT = re.compile(
    r"^\s*(?:export\s+|set\s+|-\s+)?[\w.-]{0,60}?" + _SECRET_NAME
    + r"s?(?:[_-][\w-]{0,40})?\s*[=:]\s*" + _NOT_REFERENCE
    + r"(?![\"'\[(])\S{3,}\s*$",
    re.IGNORECASE)
_BARE_SUFFIXES = {"", ".bat", ".cfg", ".cmd", ".conf", ".env", ".ini", ".md",
                  ".properties", ".ps1", ".sh", ".toml", ".txt", ".yaml", ".yml"}

_HOME_PATH = [
    # Not preceded by a name, so "site.example/home/page" is left alone.
    re.compile(r"(?<![\w.-])/(?:home|Users)/[A-Za-z0-9_][\w.-]*"),
    re.compile(r"(?i)\b[a-z]:(?:\\{1,2}|/)users(?:\\{1,2}|/)[^\\/\s\"'<>:*?|%${}]+"),
]

_ENV_EXAMPLES = (".example", ".sample", ".template")


@dataclass(frozen=True)
class Finding:
    message: str
    file: str = ""
    line: int = 0

    def __str__(self):
        if not self.file:
            return self.message
        name = self.file if self.file.isprintable() else ascii(self.file)
        where = f"{name}:{self.line}" if self.line else name
        return f"{where}: {self.message}"


def check(name, templates_dir=templates.TEMPLATES_DIR, timeout=TEST_TIMEOUT):
    """Return (findings, tests_run) for a workspace; no findings means clean."""
    work, template = _open_workspace(name, templates_dir)
    findings, tests_run = _run_tests(template.test, work, timeout)
    # Scan after the tests, so files they leave behind are checked too.
    findings += _check_readme(work)
    findings += _scan(work)
    return findings, tests_run


def _open_workspace(name, templates_dir):
    if not is_safe_name(name):
        raise GigkitError(f"unsafe name {name!r}")
    path = workspace.gigs_home() / name
    manifest = path / "order.json"
    if not manifest.is_file():
        raise GigkitError(f"no workspace {name!r}: {manifest} not found")
    try:
        order = json.loads(manifest.read_text(encoding="utf-8"))
        template_id = order["template"]
    except (ValueError, KeyError, TypeError) as exc:
        raise GigkitError(f"cannot read the template from {manifest}") from exc
    available = templates.discover(templates_dir)
    if not isinstance(template_id, str) or template_id not in available:
        raise GigkitError(f"{manifest}: unknown template {template_id!r}")
    work = path / "work"
    if work.is_symlink() or not work.is_dir():
        raise GigkitError(f"{work} is not a folder")
    return work, available[template_id]


def _run_tests(command, work, timeout):
    """Run the template's test command in work/. Return (findings, tests_run)."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    # A file, not a pipe: a stray child process cannot keep us waiting.
    with tempfile.TemporaryFile() as output:
        try:
            process = subprocess.Popen(
                command, cwd=work, env=env, stdin=subprocess.DEVNULL,
                stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
        except OSError as exc:
            return [Finding(f"tests could not start: {exc}")], 0
        try:
            code = process.wait(timeout)
        except subprocess.TimeoutExpired:
            return [Finding(f"tests did not finish within {timeout} seconds")], 0
        finally:
            _kill_group(process)
        output.seek(0)
        text = output.read().decode("utf-8", errors="replace")

    counts = re.findall(r"^Ran (\d+) tests? in ", text, re.MULTILINE)
    ran = int(counts[-1]) if counts else 0
    skips = re.findall(r"^(?:OK|FAILED) \(.*?\bskipped=(\d+)", text, re.MULTILINE)
    ran = max(ran - (int(skips[-1]) if skips else 0), 0)

    rerun = "run them in work/ to see why"
    if counts and ran == 0:
        return [Finding("tests: zero tests ran (none found, or all skipped)")], 0
    if code != 0:
        return [Finding(f"tests failed (exit status {code}); {rerun}")], ran
    if not counts:
        return [Finding(f"tests: cannot tell whether any test ran; {rerun}")], 0
    return [], ran


def _kill_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    process.wait()


def _check_readme(work):
    readme = work / "README.md"
    if readme.is_symlink() or not readme.is_file():
        return [Finding("missing", "work/README.md")]
    if not _decode(readme.read_bytes())[0].strip():
        return [Finding("empty", "work/README.md")]
    return []


def _scan(work):
    findings = []

    def fail(error):
        raise error  # an unreadable folder must not pass as clean

    for root, folders, files in os.walk(work, onerror=fail):
        folders.sort()
        for entry in sorted(folders + files):
            path = Path(root) / entry
            shown = path.relative_to(work.parent).as_posix()
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                findings.append(Finding("symbolic link; deliver a real file", shown))
            elif entry == ".git":
                findings.append(Finding("git data would expose its history", shown))
            elif stat.S_ISDIR(mode):
                continue
            elif not stat.S_ISREG(mode):
                findings.append(Finding("not a regular file", shown))
            elif not entry.endswith(".pyc"):  # compiled caches are not delivered
                if _is_env_file(entry):
                    findings.append(Finding(".env file must not be delivered", shown))
                findings += _scan_file(path, shown)
        folders[:] = [f for f in folders if f != ".git"]  # already reported
    return findings


def _is_env_file(name):
    name = name.lower()
    if name.endswith(_ENV_EXAMPLES):
        return False
    return name.startswith(".env.") or name.endswith(".env")


def _decode(data):
    """Return (text, is_binary)."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace"), False
    return data.decode("utf-8-sig", errors="replace"), b"\0" in data


def _scan_file(path, shown):
    text, binary = _decode(path.read_bytes())
    name = path.name.lower()
    bare = (path.suffix.lower() in _BARE_SUFFIXES or name.startswith(".env"))
    findings = []
    for number, line in enumerate(text.split("\n"), 1):
        line = line.rstrip("\r")
        kinds = []
        # Words in binary data are noise; leaked strings there are not.
        if not binary:
            if any(pattern.search(line) for pattern in _TODO):
                kinds.append("TODO/FIXME left in")
            if any(pattern.search(line) for pattern in _PLACEHOLDER):
                kinds.append("placeholder text left in")
        if (any(pattern.search(line) for pattern in _TOKENS)
                or _QUOTED_ASSIGNMENT.search(line)
                or (bare and not binary and _BARE_ASSIGNMENT.search(line))):
            kinds.append("possible secret")
        if any(pattern.search(line) for pattern in _HOME_PATH):
            kinds.append("local home path")
        findings += [Finding(kind, shown, number) for kind in kinds]
    return findings
