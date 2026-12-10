#!/usr/bin/env python3
"""Deterministic check of what a defect subagent hands back (ADR-001).

    validate_handoff.py ROLE FILE        check one document, exit 1 if it is rejected
    validate_handoff.py --hook           Claude Code SubagentStop hook (reads the event on stdin)
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schemas/handoff.json").read_text(encoding="utf-8"))
TYPES = {"string": str, "list": list, "integer": int}
TEMPLATE_PATH = re.compile(r"^(?:/workspace/)?gigkit/templates/([a-z0-9-]+)/files/(?!.*\.\.)")


def last_json_object(text):
    decoder, found, index = json.JSONDecoder(), None, text.find("{")
    while index != -1:
        try:
            value, end = decoder.raw_decode(text, index)
        except ValueError:
            index = text.find("{", index + 1)
            continue
        found, index = value, text.find("{", end)
    return found


def blank(value):
    return value is None or (isinstance(value, (str, list)) and not value) or (
        isinstance(value, str) and not value.strip())


def problems(role, document):
    """Return the reasons to reject this document; an empty list means accept."""
    rules = SCHEMA[role]
    if not isinstance(document, dict):
        return ["no JSON object in the final message"]
    found = []
    for field, kind in rules["required"].items():
        value = document.get(field)
        if field not in document:
            found.append(f"{field} is missing")
        elif not isinstance(value, TYPES[kind]) or isinstance(value, bool):
            found.append(f"{field} must be a {kind}")
        elif kind == "string" and not value.strip():
            found.append(f"{field} is empty")
    if found:
        return found
    for field, allowed in rules.get("enum", {}).items():
        if document[field] not in allowed:
            found.append(f"{field} must be one of {allowed}")
    when = rules.get("nonempty_when")
    if when and document[when["field"]] == when["equals"]:
        found += [f"{f} is empty" for f in when["then"] if blank(document[f])]
    found += [f"{f} is empty" for f in rules.get("nonempty", []) if blank(document[f])]
    when = rules.get("positive_when")
    if when and document[when["field"]] == when["equals"] and document[when["then"]] < 1:
        found.append(f"{when['then']} must be above 0 for a {when['equals']} verdict")
    paths = document.get(rules.get("template_paths"), [])
    matches = [TEMPLATE_PATH.match(str(p)) for p in paths]
    if paths and (not all(matches) or len({m.group(1) for m in matches if m}) > 1):
        found.append("every changed file must be under one template's files/ folder")
    if rules.get("needs_test_path") and paths and not any("/tests/" in str(p) for p in paths):
        found.append("no test file was added or changed")
    return found


def hook():
    event = json.load(sys.stdin)
    role = event.get("agent_type")
    if role not in SCHEMA:
        return 0
    found = problems(role, last_json_object(event.get("last_assistant_message") or ""))
    record = {"role": role, "problems": found, "retry": bool(event.get("stop_hook_active"))}
    log = ROOT / ".lessons-data"
    try:
        log.mkdir(exist_ok=True)
        with open(log / "handoff-checks.jsonl", "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
    except OSError:
        pass  # a read-only workspace still gets the verdict below
    if found and not event.get("stop_hook_active"):  # one retry, then the orchestrator sees it
        print(json.dumps({"decision": "block", "reason": "Handoff rejected: " + "; ".join(found)
                          + ". Send your final JSON again, corrected."}))
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--hook"]:
        sys.exit(hook())
    result = problems(sys.argv[1], last_json_object(Path(sys.argv[2]).read_text(encoding="utf-8")))
    print("accept" if not result else "reject: " + "; ".join(result))
    sys.exit(1 if result else 0)
