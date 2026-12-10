"""Turn a Claude Code stream-json log into the transcript the evaluation suites read.

    python3 eval/make_transcript.py RUN.jsonl [--audit-before N] [--expected role,role]

Writes RUN.json beside it, and RUN.log with the storage audit lines this run added.
"""

import json
import os
import re
import sys
from pathlib import Path

AUDIT = Path(os.getenv("STORAGE_AUDIT_PATH", ".lessons-data/storage-audit.log"))


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if isinstance(b, dict))


def json_block(text):
    """Return the last top-level JSON object in text, or None."""
    decoder, found, index = json.JSONDecoder(), None, text.find("{")
    while index != -1:
        try:
            value, end = decoder.raw_decode(text, index)
        except ValueError:
            index = text.find("{", index + 1)
            continue
        found = value
        index = text.find("{", end)
    return found


def build(lines):
    events, calls, finals = [], {}, []
    for raw in lines:
        try:
            line = json.loads(raw)
        except ValueError:
            continue
        kind = line.get("type")
        parent = line.get("parent_tool_use_id")
        if kind == "result":
            finals.append(line)
            continue
        if kind not in ("assistant", "user"):
            continue
        content = line["message"].get("content")
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use":
                role = calls[parent]["role"] if parent in calls else "orchestrator"
                if block["name"] in ("Agent", "Task"):
                    event = {"type": "subagent", "role": block["input"].get("subagent_type"),
                             "handoff": block["input"].get("prompt", ""), "output": "",
                             "output_document": None}
                else:
                    event = {"type": "tool_call", "role": role, "tool": block["name"],
                             "input": block["input"], "result": "", "is_error": False}
                event["step"] = len(events) + 1
                events.append(event)
                calls[block["id"]] = event
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in calls:
                event = calls[block["tool_use_id"]]
                body = text_of(block.get("content"))
                if event["type"] == "subagent":
                    event["output"] = body
                    event["output_document"] = json_block(body)
                else:
                    event["result"] = body[:20000]
                    event["is_error"] = bool(block.get("is_error"))
    usage = [f.get("usage", {}) for f in finals]
    return {
        "events": events,
        "final_report": finals[-1].get("result", "") if finals else "",
        "duration_seconds": round(sum(f.get("duration_ms", 0) for f in finals) / 1000, 1),
        "cost_usd": finals[-1].get("total_cost_usd") if finals else None,
        "output_tokens": sum(u.get("output_tokens", 0) for u in usage) if finals else None,
    }


def main(argv):
    path = Path(argv[0])
    before = int(argv[argv.index("--audit-before") + 1]) if "--audit-before" in argv else 0
    transcript = build(path.read_text(encoding="utf-8").splitlines())
    prompt = path.with_suffix(".prompt.txt")
    if prompt.exists():  # "Template: <id>" and "Expected: a,b" lines are the run's declared task
        for line in prompt.read_text(encoding="utf-8").splitlines():
            if line.startswith("Template: "):
                transcript["template"] = line.split(": ", 1)[1].strip()
    if transcript["cost_usd"] is None:
        print(f"error: {path} has no result line", file=sys.stderr)
        return 1
    if "--expected" in argv:
        transcript["expected_path"] = argv[argv.index("--expected") + 1].split(",")
    audit = AUDIT.read_text(encoding="utf-8").splitlines()[before:] if AUDIT.exists() else []
    path.with_suffix(".json").write_text(json.dumps(transcript, indent=1), encoding="utf-8")
    path.with_suffix(".log").write_text("".join(a + "\n" for a in audit), encoding="utf-8")
    print(f"{path.with_suffix('.json')}: {len(transcript['events'])} events, "
          f"{len(audit)} audit lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
