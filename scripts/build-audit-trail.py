#!/usr/bin/env python3
"""Combine the job reports and job results of one CI run into one audit record."""

import json
import os
import sys
from pathlib import Path

JOBS = ("change-type-check", "policy-gate", "eval-gate", "agent-review", "pipeline-integrity")


def build(folder, results, meta):
    trail = {"metadata": meta, "jobs": {}}
    for job in JOBS:
        path = Path(folder) / f"{job}-report.json"
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            report = {"status": "no_report", "detail": "the job left no report", "checks": []}
        trail["jobs"][job] = {"result": results.get(job, {}).get("result", "unknown"),
                              "status": report["status"], "detail": report["detail"],
                              "failed_checks": [c["name"] for c in report["checks"]
                                                if not c["passed"]]}
    return trail


def summary(trail):
    rows = ["### CI audit trail", "", "| Job | Result | Report | Detail |", "|---|---|---|---|"]
    rows += [f"| {n} | {j['result']} | {j['status']} | {j['detail']} |"
             for n, j in trail["jobs"].items()]
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    env = os.environ
    meta = {"sha": env.get("GITHUB_SHA", "local"), "event": env.get("GITHUB_EVENT_NAME", "local"),
            "run_id": env.get("GITHUB_RUN_ID", ""), "pr": env.get("PR_NUMBER", ""),
            "changed_files": env.get("CHANGED_FILES", "").split()}
    trail = build(sys.argv[1], json.loads(env.get("NEEDS_JSON", "{}")), meta)
    Path(f"ci-audit-trail-{meta['sha']}.json").write_text(json.dumps(trail, indent=1))
    Path("ci-audit-summary.md").write_text(summary(trail))
    print(summary(trail))
