"""The integrity check must pass on the real workflow and fail on each weakened one."""

import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("integrity", ROOT / "scripts/check-pipeline-integrity.py")
integrity = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integrity)
WORKFLOW = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")


def failed(workflow, tmp_path):
    path = tmp_path / "ci.yml"
    path.write_text(yaml.safe_dump(workflow), encoding="utf-8")
    return [c["name"] for c in integrity.run(path) if not c["passed"]]


def weakened(change):
    workflow = yaml.safe_load(WORKFLOW)
    change(workflow["jobs"])
    return workflow


def test_real_workflow_passes(tmp_path):
    assert failed(yaml.safe_load(WORKFLOW), tmp_path) == []


@pytest.mark.parametrize("change, check", [
    (lambda j: j["policy-gate"].update({"continue-on-error": True}), "gates_are_blocking"),
    (lambda j: j["eval-gate"]["steps"][2].update({"continue-on-error": True}), "gates_are_blocking"),
    (lambda j: j.pop("policy-gate"), "gates_are_blocking"),
    (lambda j: j["audit-trail"].pop("if"), "audit_always_runs"),
    (lambda j: j.pop("change-type-check"), "classifier_exists"),
    (lambda j: j["audit-trail"]["needs"].remove("pipeline-integrity"), "audit_collects_every_job"),
])
def test_weakened_workflow_fails(change, check, tmp_path):
    assert failed(weakened(change), tmp_path) == [check]


def test_single_guardrail_runs_only_that_check(tmp_path):
    import subprocess, sys
    env = {"GUARDRAIL": "audit_always_runs", "PATH": "/usr/bin:/bin"}
    out = subprocess.run([sys.executable, str(ROOT / "scripts/check-pipeline-integrity.py"),
                          str(ROOT / ".github/workflows/ci.yml")], capture_output=True, text=True,
                         env=env, cwd=tmp_path)
    assert out.returncode == 0
    assert out.stdout.count("[PASS]") == 1 and "audit_always_runs" in out.stdout
    assert not (tmp_path / "ci-artifacts").exists()  # single-guardrail runs write no report
