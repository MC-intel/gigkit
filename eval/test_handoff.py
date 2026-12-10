"""The deterministic handoff check (ADR-001)."""

import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate_handoff as v  # noqa: E402

CASES = json.loads((ROOT / "eval/fixtures/handoffs/cases.json").read_text())


@pytest.mark.parametrize("case", CASES, ids=[c["case"] for c in CASES])
def test_case(case):
    found = v.problems(case["role"], case["document"])
    assert ("reject" if found else "accept") == case["expect"], found


def test_missing_field_and_no_json():
    assert v.problems("defect-verifier", {"summary": "s"})
    assert v.problems("defect-triager", v.last_json_object("I finished the plan."))


def test_hook_blocks_once(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(v, "ROOT", tmp_path)
    event = {"agent_type": "defect-verifier", "last_assistant_message": "done"}
    for retry, expected in ((False, True), (True, False)):
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({**event, "stop_hook_active": retry})))
        assert v.hook() == 0
        assert ('"block"' in capsys.readouterr().out) is expected
