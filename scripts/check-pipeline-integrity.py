#!/usr/bin/env python3
"""Fail if the workflow file has been weakened (docs/ci-step-design.md).

    check-pipeline-integrity.py [WORKFLOW]
Each guardrail is its own check, so the report says which one was broken.
With GUARDRAIL=<check name> in the environment only that check runs and no report is written
(ci.yml uses this for one named step per guardrail, then runs all four once for the report).
"""

import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import ci_report
except ImportError:  # run from a copy of the base branch's checker
    sys.path.insert(0, "scripts")
    import ci_report

GATES = ("policy-gate", "eval-gate")
AUDITED = ("change-type-check", "policy-gate", "eval-gate", "agent-review", "pipeline-integrity")


def disabled(job):
    """True if the job, or any of its steps, may fail without failing the run."""
    parts = [job] + list(job.get("steps") or [])
    return any(p.get("continue-on-error") not in (None, False) for p in parts)


def gates_are_blocking(jobs):
    bad = [f"{n} is missing" if n not in jobs else f"{n} has continue-on-error"
           for n in GATES if n not in jobs or disabled(jobs[n])]
    return not bad, "; ".join(bad) or "policy-gate and eval-gate block on failure"


def audit_always_runs(jobs):
    condition = str(jobs.get("audit-trail", {}).get("if", "")).replace(" ", "")
    ok = condition in ("always()", "${{always()}}")
    return ok, f"audit-trail if: {condition or 'missing'}"


def classifier_exists(jobs):
    job = jobs.get("change-type-check")
    ok = bool(job and job.get("outputs", {}).get("agent-affecting"))
    return ok, "change-type-check with its agent-affecting output " + ("exists" if ok else "is missing")


def audit_collects_every_job(jobs):
    needs = jobs.get("audit-trail", {}).get("needs") or []
    missing = [n for n in AUDITED if n not in needs]
    return not missing, f"missing from audit-trail needs: {missing}" if missing else "all jobs listed"


CHECKS = (gates_are_blocking, audit_always_runs, classifier_exists, audit_collects_every_job)


def run(path):
    with open(path, encoding="utf-8") as handle:
        jobs = (yaml.safe_load(handle) or {}).get("jobs") or {}
    return [{"name": c.__name__, "passed": ok, "detail": detail}
            for c in CHECKS for ok, detail in [c(jobs)]]


if __name__ == "__main__":
    checks = run(sys.argv[1] if len(sys.argv) > 1 else ".github/workflows/ci.yml")
    only = os.getenv("GUARDRAIL")
    if only:
        checks = [c for c in checks if c["name"] == only]
        if not checks:
            sys.exit(f"unknown guardrail {only!r}")
    for c in checks:
        print(f"[{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['detail']}")
    failed = [c["name"] for c in checks if not c["passed"]]
    if only:
        sys.exit(1 if failed else 0)
    ci_report.write("pipeline-integrity", "fail" if failed else "pass",
                    ", ".join(failed), checks)
    sys.exit(1 if failed else 0)
