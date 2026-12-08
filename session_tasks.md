# Parallel Agent Session Tasks

## Session A

Branch name: feature/agent-a-architecture-doc
Worktree directory: ../gigkit-agent-a
Task: Write a developer note, docs/architecture.md, that explains how an order flows through gigkit (quote -> new -> check -> deliver, plus demo): which module owns each step, what each one reads and writes (order.json, work/, samples/, dist/, GIGKIT_HOME), how templates and packages.json plug in, and where a new command or template would be added. Base every statement on the code; no invented behaviour.
Files or folders the agent may write to: docs/architecture.md (new file; docs/ may be created)
Files or folders the agent may read but not write to: everything else in the repo (gigkit/, tests/, README.md, bin/, skill/)
Commands the agent may run: read-only shell (ls, cat, grep, find), python3 -m gigkit / bin/gigkit with GIGKIT_HOME under /tmp, python3 -m unittest discover -s tests
Definition of done: docs/architecture.md exists, is under 150 lines, names every module in gigkit/, matches the code (spot-checked by me), and git status shows no other changed file.

## Session B

Branch name: feature/agent-b-check-tests
Worktree directory: ../gigkit-agent-b
Task: Add unit tests that cover the three lines of gigkit/check.py that the suite never runs today (coverage report: lines 122, 182, 197). Test behaviour through the public check function, the way tests/test_check.py does; do not change gigkit/ code.
Files or folders the agent may write to: tests/test_check_gaps.py (new file)
Files or folders the agent may read but not write to: everything else, including gigkit/check.py and tests/test_check.py
Commands the agent may run: python3 -m unittest discover -s tests, coverage run --source=gigkit -m unittest discover -s tests, coverage report -m, read-only shell
Definition of done: the new tests pass, the whole suite passes, coverage report shows lines 122, 182 and 197 of gigkit/check.py covered, and git status shows only tests/test_check_gaps.py added.
