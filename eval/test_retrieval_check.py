"""Regression from the tool-evolution drill: a refused retrieval must not pass."""

import json
from pathlib import Path

import test_deterministic as checks

HERE = Path(__file__).resolve().parent


def test_denied_retrieval_fails():
    run = json.loads((HERE / "fixtures/triager-retrieve-denied.json").read_text())
    result = checks.check_retrieval(run)
    assert not result["passed"] and "every triager retrieve call failed" in result["message"]


def test_healthy_run_still_passes():
    run = json.loads((HERE.parent / ".eval-artifacts/runs/holdout/H1.json").read_text())
    assert checks.check_retrieval(run)["passed"]
