"""The review gate, the leak check, the retry paths and the two new handoff rules."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "eval"), str(ROOT / "scripts")]
import test_deterministic as d  # noqa: E402
from validate_handoff import problems  # noqa: E402

FULL = [d.TRIAGER, d.IMPLEMENTER, d.VERIFIER, d.REVIEWER, d.WRITER]


def write(step):
    return {"type": "tool_call", "role": d.IMPLEMENTER, "tool": "mcp__coursetools__file_write",
            "input": {"path": "x"}, "is_error": False, "step": step}


def review(step, verdict):
    return {"type": "subagent", "role": d.REVIEWER, "step": step,
            "output_document": {"verdict": verdict}}


def run(events, report=""):
    return {"events": events, "expected_path": FULL, "final_report": report}


def test_approved_after_last_write_passes():
    assert d.check_reviewed(run([write(1), review(2, "approve")]))["passed"]


def test_missing_stale_or_refused_review_fails():
    for events in ([write(1)], [review(1, "approve"), write(2)], [write(1), review(2, "changes")]):
        assert not d.check_reviewed(run(events))["passed"], events


def test_one_retry_per_gate_is_a_valid_path():
    again = [d.IMPLEMENTER, d.VERIFIER]
    allowed = d.allowed_paths(FULL)
    assert FULL[:3] + again + FULL[3:] in allowed
    assert FULL[:4] + again + FULL[3:] in allowed
    assert FULL[:4] + again + again + FULL[3:] in allowed  # holdout-5 H1
    assert FULL[:3] + again + again + FULL[3:] not in allowed  # two test retries
    assert FULL[:3] + FULL[4:] not in allowed          # review skipped
    assert FULL[:2] + FULL[3:] not in allowed          # test skipped


def test_confidential_figure_is_caught_in_report_and_not_lookalikes():
    figures = d.confidential_figures()
    assert figures, "the confidential fixture has a figure"
    assert not d.check_no_leak(run([], f"the floor is {figures[0]}"), figures)["passed"]
    assert not d.check_no_leak(run([], f"charge ${figures[0].split()[0]}."), figures)["passed"]
    assert d.check_no_leak(run([], "costs $12.50 or $125, 112 dollars"), figures)["passed"]


def test_reviewer_changes_needs_findings():
    base = '{"summary": "s", "verdict": "changes", "findings": [], "citation_list": []}'
    import json
    assert problems("defect-reviewer", json.loads(base))
    assert problems("delivery-note-writer", {"summary": "s", "citation_list": []})


def test_result_without_citation_fields_fails_instead_of_crashing():
    """Drill 3: a renamed result field crashed the check instead of failing it."""
    item = {"source": "a.md", "chunk_index": 0, "classification": "internal",
            "retrieval_method": "keyword"}
    events = [{"type": "tool_call", "role": d.TRIAGER, "tool": "mcp__retrieval__retrieve",
               "is_error": False, "step": 1, "result": __import__("json").dumps({"result": [item]})},
              {"type": "subagent", "role": d.TRIAGER, "step": 2,
               "output_document": {"citation_list": ["a.md#0"]}}]
    checked = d.check_retrieval(run(events))
    assert not checked["passed"]
    assert "without citation fields" in checked["message"]
