# ADR-007: A policy document that tests compare with the enforcement

**Status:** Accepted. Written 2026-12-10, after the decision was made; evidence is from the logs of the time.

## Context
A written policy drifts from what the code allows.

## Decision
docs/governance-policy.md with deny by default, enforced by container script, server allow-lists and skill scopes; eval/test_policy.py compares them and runs in CI.

## Alternatives rejected
- Document only: nothing refuses a call.
- Generate the configuration from the document: more code than seven roles justify.
- Promise a required check: GitHub returns 403 for branch protection on this plan.

## Evidence
eval/test_policy.py (45 checks), drill 1: the test failed when the tool list and the policy disagreed.

## Consequences
Changing access means editing two places in one pull request.

## Open risks
Not enforced as required before merge.

**Update 2026-12-14:** the repository is now public and branch protection is on (five required checks, enforce_admins on); a failing integrity check and an absent check were both shown to block the merge (docs/ci-step-design.md, docs/evidence/4.2/). The "promise a required check" alternative above was rejected on 2026-12-10 for the plan limit that no longer applies.
