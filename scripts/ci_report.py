#!/usr/bin/env python3
"""Write one job's report in the shape build-audit-trail.py reads.

    ci_report.py JOB STATUS [detail]      STATUS: pass | fail | not_triggered | not_run
"""

import json
import os
import sys
from datetime import datetime, timezone

STATUSES = ("pass", "fail", "not_triggered", "not_run")


def write(job, status, detail="", checks=None, folder="ci-artifacts"):
    if status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")
    os.makedirs(folder, exist_ok=True)
    report = {"job": job, "status": status, "detail": detail, "checks": checks or [],
              "sha": os.getenv("GITHUB_SHA", "local"),
              "timestamp": datetime.now(timezone.utc).isoformat()}
    path = os.path.join(folder, f"{job}-report.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=1)
    return report


if __name__ == "__main__":
    write(*sys.argv[1:4])
