# Orchestration: fixing one reported template defect

    owner: template id + defect report
      |
      v
    defect-orchestrator  (delegates only)
      |  template id, report
      v
    defect-triager  --> plan + acceptance test --- not reproducible ---> stop, report
      |
      v
    HUMAN CHECKPOINT 1: owner approves the plan
      |  template id, report, approved plan, acceptance test
      v
    defect-implementer  --> files changed
      |  template id, report, acceptance test, files changed
      v
    defect-verifier  --> verdict
      |  fail (once): issues go back to the implementer, verify again
      |  fail twice: stop, report as not fixed
      v
    defect-reviewer  --> approve or changes
      |  changes (once): implement, verify, review again
      |  changes twice: stop, report the findings
      v
    delivery-note-writer  --> draft buyer note (sent nowhere)
      |
      v
    orchestrator report
      |
      v
    HUMAN CHECKPOINT 2: owner reviews the diff, commits, updates the board

Roles as the course names them: triager = planner, implementer, verifier = tester, change reviewer =
reviewer, buyer-note writer = release manager (ADR-008). Full picture: docs/capstone/architecture.md.
