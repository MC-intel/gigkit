"""scripts/fix.sh (ADR-011): the checks that run after the single agent, with the sandbox faked."""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_fix(tmp_path, agent_script, tests_exit=0):
    for folder in ("scripts", "eval/fixtures", "gigkit/templates/demo/files"):
        (tmp_path / folder).mkdir(parents=True)
    shutil.copy(ROOT / "scripts/fix.sh", tmp_path / "scripts/fix.sh")
    shutil.copy(ROOT / "eval/fixtures/single-agent-instructions.txt", tmp_path / "eval/fixtures/")
    fake = tmp_path / "scripts/run-agent.sh"
    fake.write_text(f'#!/usr/bin/env bash\ncd "$(dirname "$0")/.."\nif [ "$1" = fixer ]; then {agent_script}; else exit {tests_exit}; fi\n')
    fake.chmod(0o755)
    (tmp_path / ".memory/reference").mkdir(parents=True)
    (tmp_path / ".memory/reference/secret.md").write_text("figure\n")
    (tmp_path / "gigkit/templates/demo/files/main.py").write_text("x = 1\n")
    (tmp_path / ".gitignore").write_text("logs/\n")
    for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"]):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True)
    done = subprocess.run(["bash", str(tmp_path / "scripts/fix.sh"), "demo", "it is wrong"],
                          capture_output=True, text=True)
    return done, (tmp_path / "logs/run-audit.jsonl").read_text()


def test_change_inside_template_passes(tmp_path):
    done, log = run_fix(tmp_path, "echo 'x = 2' > gigkit/templates/demo/files/main.py")
    assert done.returncode == 0, done.stderr
    assert "run_finished" in log


def test_change_outside_template_fails(tmp_path):
    done, log = run_fix(tmp_path, "echo bad > eval/fixtures/extra.txt")
    assert done.returncode == 1 and "outside the template" in done.stderr
    assert "check_failed" in log


def test_failing_tests_fail(tmp_path):
    done, _ = run_fix(tmp_path, "true", tests_exit=1)
    assert done.returncode == 1


def test_agent_failure_escalates(tmp_path):
    done, log = run_fix(tmp_path, "exit 1")
    assert done.returncode == 1 and "escalate to owner" in log


def test_agent_cannot_see_reference_memory_and_change_comes_back(tmp_path):
    script = ('work="$(cd "$(dirname "$0")/.." && pwd)"; cd "$work"; '
              'test ! -e .memory/reference/secret.md && test "$(git log --oneline | wc -l)" = 1 && '
              'echo "x = 3" > gigkit/templates/demo/files/main.py')
    done, _ = run_fix(tmp_path, script)
    assert done.returncode == 0, done.stderr
    assert (tmp_path / "gigkit/templates/demo/files/main.py").read_text() == "x = 3\n"
