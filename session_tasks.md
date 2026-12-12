# Parallel Agent Session Tasks

## Session A

Branch name: feature/agent-a-architecture-doc
Worktree directory: ../gigkit-agent-a
Task: Write a developer note, docs/architecture.md, that explains how an order flows through gigkit (quote -> new -> check -> deliver, plus demo): which module owns each step, what each one reads and writes (order.json, work/, samples/, dist/, GIGKIT_HOME), how templates and packages.json plug in, and where a new command or template would be added. Base every statement on the code; no invented behaviour.
Files or folders the agent may write to: docs/architecture.md (new file; docs/ may be created)
Files or folders the agent may read but not write to: everything else in the repo (gigkit/, tests/, README.md, bin/, skill/)
Commands the agent may run: read-only shell (ls, cat, grep, find), python3 -m gigkit / bin/gigkit with GIGKIT_HOME under /tmp, python3 -m unittest discover -s tests
Definition of done: docs/architecture.md exists, is under 150 lines, names every module in gigkit/, matches the code (spot-checked by me), and git status shows no other changed file.

### Results

Merge decision: Merged
Reason: The note is accurate: I spot-checked the module table, TEST_TIMEOUT (600 s), the price cap and validation in quote.load_packages, the package ids in packages.json, the demo's _ADDED_FILES/_REPLACED_TEXT and the TEMPLATE_IDS check in tests/test_templates.py against the code, and all matched. 142 lines (under the 150 limit), every gigkit/ module named, only docs/architecture.md created. It also surfaced two real gaps (order status never changes; quotes are not linked to orders) that are now on my improvement list. Run: 65 s wall, 9 turns, $0.48, 5,794 output tokens. No intervention needed.
Commits on this branch:
dcab537 docs: architecture note (Session A agent output, reviewed)

## Session B

Branch name: feature/agent-b-check-tests
Worktree directory: ../gigkit-agent-b
Task: Add unit tests that cover the three lines of gigkit/check.py that the suite never runs today (coverage report: lines 122, 182, 197). Test behaviour through the public check function, the way tests/test_check.py does; do not change gigkit/ code.
Files or folders the agent may write to: tests/test_check_gaps.py (new file)
Files or folders the agent may read but not write to: everything else, including gigkit/check.py and tests/test_check.py
Commands the agent may run: python3 -m unittest discover -s tests, coverage run --source=gigkit -m unittest discover -s tests, coverage report -m, read-only shell
Definition of done: the new tests pass, the whole suite passes, coverage report shows lines 122, 182 and 197 of gigkit/check.py covered, and git status shows only tests/test_check_gaps.py added.

### Results

Merge decision: Merged
Reason: 5 new tests in tests/test_check_gaps.py, the only file created. Full suite passes (85 -> 90 tests) and coverage of gigkit/check.py went from 98% (lines 122, 182, 197 missed) to 100%. The tests use the existing CheckCase helpers from tests/test_check.py, as asked. One judgment call I reviewed: because the container runs as root, chmod cannot make a folder unreadable, so the agent simulated the permission error by patching os.scandir; that tests the right behaviour (an unreadable folder is an error, never "clean") and is commented in the test. Run: 40 s wall, 5 turns, $0.25, 2,488 output tokens. No intervention needed.
Commits on this branch:
529c2a7 tests: cover the untested check.py paths (Session B agent output, reviewed)

## Isolation setup record (worktrees from main, one mount each)

How each session is isolated: every session gets its own git worktree, created from `main`
(Session A: `feature/agent-a-architecture-doc` in `../gigkit-agent-a`; Session B:
`feature/agent-b-check-tests` in `../gigkit-agent-b`), and its container mounts only that
worktree at `/workspace` (`-v "$PWD/../gigkit-agent-a:/workspace"`), plus the shared
`claude-auth` volume for the login. The two containers never share a working directory.

Honest note: I did not save the terminal output of the original setup in December 8. The record
below is a real re-creation I ran on 2026-12-11 with the same method and throwaway branch names
(`verify/agent-a-isolation`, `verify/agent-b-isolation`, removed afterwards), network off, no
agent started. It shows the checks to run before a session starts: `git worktree list`, the
branch and commit of each worktree against `main`, each container's mount, `ls /workspace`, and
a marker file written in one container that must not appear in the other.

```
$ git worktree add -b verify/agent-a-isolation ../gigkit-verify-a main
Preparing worktree (new branch 'verify/agent-a-isolation')
HEAD is now at 978d3dd Capstone: governed pipeline package (#48)
$ git worktree add -b verify/agent-b-isolation ../gigkit-verify-b main
Preparing worktree (new branch 'verify/agent-b-isolation')
HEAD is now at 978d3dd Capstone: governed pipeline package (#48)

$ git worktree list
/home/m/Downloads/agent/projects/gigkit           29b4bf4 [issue-50-course-resubmits]
/home/m/.local/state/gigkit-build/wt-15           a2d914e [issue-15]
/home/m/Downloads/agent/projects/gigkit-verify-a  978d3dd [verify/agent-a-isolation]
/home/m/Downloads/agent/projects/gigkit-verify-b  978d3dd [verify/agent-b-isolation]

$ for w in a b; do git -C ../gigkit-verify-$w branch --show-current; git -C ../gigkit-verify-$w rev-parse --short HEAD; done
worktree a: branch verify/agent-a-isolation at 978d3dd  (main is 978d3dd)
worktree b: branch verify/agent-b-isolation at 978d3dd  (main is 978d3dd)

$ docker run -d --name gigkit-verify-a -v "$PWD/../gigkit-verify-a:/workspace" -v claude-auth:/claude-auth agent-sandbox:gigkit sleep 600   (same for b)
started a
started b

$ docker inspect -f "{{.Name}} {{range .Mounts}}{{.Source}} -> {{.Destination}}; {{end}}" gigkit-verify-a gigkit-verify-b
/gigkit-verify-a /var/lib/docker/volumes/claude-auth/_data -> /claude-auth; /home/m/Downloads/agent/projects/gigkit-verify-a -> /workspace; 
/gigkit-verify-b /var/lib/docker/volumes/claude-auth/_data -> /claude-auth; /home/m/Downloads/agent/projects/gigkit-verify-b -> /workspace; 

$ docker exec gigkit-verify-a ls /workspace   (and b)
-- a
CLAUDE.md Dockerfile README.md agent-summary.md bin docker docs eval gigkit mcp schemas scripts session_tasks.md setup.md skill tests 
-- b
CLAUDE.md Dockerfile README.md agent-summary.md bin docker docs eval gigkit mcp schemas scripts session_tasks.md setup.md skill tests 

$ docker exec gigkit-verify-a git status   (and b)
-- a
fatal: not a git repository: /home/m/Downloads/agent/projects/gigkit/.git/worktrees/gigkit-verify-a
-- b
fatal: not a git repository: /home/m/Downloads/agent/projects/gigkit/.git/worktrees/gigkit-verify-b

== marker test: write in a, look in b and in the host worktrees
container b sees MARKER-A?
ls: cannot access '/workspace/MARKER-A': No such file or directory
host worktree a:
../gigkit-verify-a/MARKER-A
host worktree b:
ls: cannot access '../gigkit-verify-b/MARKER-A': No such file or directory
main worktree:
ls: cannot access 'MARKER-A': No such file or directory
container a sees MARKER-B?
ls: cannot access '/workspace/MARKER-B': No such file or directory
host worktree b:
../gigkit-verify-b/MARKER-B
host worktree a:
ls: cannot access '../gigkit-verify-a/MARKER-B': No such file or directory
main worktree:
ls: cannot access 'MARKER-B': No such file or directory

$ git -C ../gigkit-verify-a status --porcelain   (and b, after markers)
-- a
?? MARKER-A
-- b
?? MARKER-B
```

```
$ cleanup: docker rm -f gigkit-verify-a gigkit-verify-b; git worktree remove --force ../gigkit-verify-a; git worktree remove --force ../gigkit-verify-b; git branch -D verify/agent-a-isolation verify/agent-b-isolation
gigkit-verify-a
gigkit-verify-b
Deleted branch verify/agent-a-isolation (was 978d3dd).
Deleted branch verify/agent-b-isolation (was 978d3dd).
/home/m/Downloads/agent/projects/gigkit  29b4bf4 [issue-50-course-resubmits]
/home/m/.local/state/gigkit-build/wt-15  a2d914e [issue-15]
```

What the output shows: both worktrees start at the same commit as `main` (978d3dd) on their own
branch; `docker inspect` lists a different host directory behind `/workspace` for each container
(only `claude-auth` is shared); `ls /workspace` shows the repository files in both; MARKER-A
written in container a exists only in worktree a on the host, never in b or in the main
worktree, and the same for MARKER-B. `git status` fails inside the containers ("not a git
repository", the worktree's `.git` file points to a path that is not mounted), which is why scope
is checked from the host with `git -C <worktree> status`. That output is the pre-session proof
that the mounts are correct.

Which collision this prevents: if both containers mounted the same directory, both agents would
write into one working tree and one index. A would see B's half-written test file while running
the suite, `git status` would mix both changes so I could not tell whose file was whose or check
either scope, and a second agent could overwrite the first one's file. With separate worktrees
each branch contains only its own agent's change and the two merge cleanly.

Mid-session correction: no drift happened in either run. What would trigger a corrective prompt
(not a scope change) is behaviour such as an agent starting to edit a file outside its write
list, or reaching for network or package installs; the scope list in this file is the file-level
boundary and the prompt is where I state how to behave (for example "chmod does not work as
root, mock the permission error and say so").
