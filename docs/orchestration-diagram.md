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
    orchestrator report
      |
      v
    HUMAN CHECKPOINT 2: owner reviews the diff, commits, updates the board
