# gigkit
Turn a freelance order into a tested, checked, packaged delivery.

Why: gigs are listed on Fiverr, Upwork and Contra, but nothing covers the step after an order
arrives. gigkit drafts the scope and price reply, scaffolds the work, checks it for leaks and
failures, and builds the zip the buyer gets. It never sends anything: the owner approves and sends.

## Agent workflow quick start (under 15 minutes)
A report of one template defect goes through five scoped Claude Code subagents (triage, implement,
test, review, buyer note) in a sandbox, with the owner approving the plan and reading the diff.

**Prerequisites:** Linux or macOS, Docker (daemon running, about 8 GB free), git, and a Claude
subscription or API login. No Python packages on the host. `scripts/check-prereqs.sh` checks these.

    git clone https://github.com/MC-intel/gigkit.git && cd gigkit
    scripts/check-prereqs.sh
    docker build -t agent-sandbox:gigkit .                        # about 3.5 minutes for both images
    docker build -t agent-sandbox:gigkit-m3 -f docker/Dockerfile.m3 docker
    OPEN_NETWORK=1 scripts/run-agent.sh orchestrator claude        # once: /login, wait 10 s, exit
    scripts/demo.sh                                                # boundaries, one defect run, checks

The first run of `scripts/run-agent.sh` needs a terminal login because the model credential is kept
in the Docker volume `claude-auth`, never in the repository. Environment variables: `AGENT_IMAGE`,
`MEMORY_VOLUME`, `OPEN_NETWORK`, `RUN_TIMEOUT`, `MAX_BUDGET_USD`, `RETRIES`.

Measured cold start on 2027-01-01 (fresh clone, both images with no cache, login already done):
5 minutes 12 seconds to a passing demo.

`demo.sh` should end with `10/10 deterministic checks passed` (about 2 minutes, about $0.35 at list price). With no argument it works on a scratch
copy that still has a known, since-fixed defect (it prints the folder). Run your own defect in your
checkout with `scripts/demo.sh "Template: <id>\nDefect: ... The plan is pre-approved by the owner."`.

**Day to day**, a fault in one template needs only one agent and code checks (about 20 seconds and
$0.09, [why](docs/adr/ADR-011-one-agent-for-small-fixes.md)):

    scripts/fix.sh desktop-gui "what is wrong, and what should happen"
    git diff                                                       # read it before you commit

Parallel sessions: use one clone or `git worktree` per session; containers share nothing but the
login and, for write roles, the memory volume.

### Troubleshooting

| Symptom | Fix |
|---|---|
| `permission denied ... docker.sock` | add yourself to the `docker` group, then log in again |
| Login error inside the container | repeat the `OPEN_NETWORK=1 ... claude` step and `/login` |
| `401` or "No usable login" | `/login` again as above, then `docker rm -f gigkit-broker` |
| `CONNECT tunnel failed, 403` for a host you need | only the model API is allowed (scripts/egress-proxy.py) |
| MCP server did not start | read `/tmp/storage.out` or `/tmp/retrieval.out`; rebuild the second image |
| `run_abandoned` in run-audit.jsonl | budget or timeout: see MAX_BUDGET_USD and RUN_TIMEOUT |
| Fewer than 10/10 checks | read the FAIL line; do not use the change until you understand it |

More: [runbook](docs/capstone/runbook.md). Design: [architecture](docs/capstone/architecture.md).
Requirements: [PRD](docs/capstone/prd.md). Results: [holdout](docs/capstone/holdout-results.md),
[impact](docs/capstone/impact-report.md), [study](docs/capstone/pass2-results.md),
[quality spec and baseline](docs/capstone/quality-spec.md). Audit examples: [docs/evidence/capstone](docs/evidence/capstone).

## Usage
Run from the repo root with `python3 -m gigkit`, or from anywhere with `bin/gigkit`.

    bin/gigkit quote script              # draft a scope and price reply
    bin/gigkit templates                 # id and title of each template
    bin/gigkit new blank my-first-order  # create a workspace, print its path
    bin/gigkit list                      # name, template, status, created (tab separated)
    bin/gigkit check my-first-order      # pre-delivery gate
    bin/gigkit deliver my-first-order    # check, then build the buyer zip
    bin/gigkit demo --out demo-report    # whole flow on made-up data, HTML report

Workspaces live in `$GIGKIT_HOME` (default `~/Documents/gigs`):

    my-first-order/
      order.json   # template, name, created (UTC), status (starts as "new")
      work/        # what you build for the buyer
      samples/     # reference material, such as the buyer's input files
      dist/        # made by "deliver": versioned zips and draft messages

Names are 1-64 characters from letters, digits, `.`, `_` and `-`, starting with a letter or
digit. `new` never overwrites anything that already exists. Errors exit non-zero.

## Example session
Real output from `gigkit demo` (paths shortened to `$GIGKIT_HOME`).

    $ bin/gigkit templates
    blank	Blank workspace
    csv-automation	CSV merge, cleanup and summary report
    desktop-gui	Desktop window (tkinter) for a script
    landing-page	Static landing page (HTML and CSS)
    python-script	Python command line script

    $ bin/gigkit quote script
    Hello,

    Thank you for your message. Here is a proposal for: Python command line script (basic package).

    Scope:
    - One script for a single, clearly defined task
    - A README with run instructions

    Price: $15
    Delivery: 2 days, counted from when I have your answers and files
    Revisions: 1

    Before we start, could you answer these questions?
    1. What should the script do, step by step?
    2. Can you share an example input and the output you expect from it? Please remove any private data.
    3. Which operating system and Python version will you run it on?
    4. How often will you run it, and how large is the input?

    Anything outside the scope above would be agreed and priced separately.

    Thank you

    --- Owner only, do not send ---
    Price $15, platform fee 20%, your net $12.00
    Nothing was sent. Prices are placeholders: check them before you reply.

    $ bin/gigkit new blank demo-blank
    $GIGKIT_HOME/demo-blank

    $ bin/gigkit check demo-blank
    tests failed (exit status 1); run them in work/ to see why
    work/README.md: missing
    demo-blank: not ready, 2 problem(s)

    $ bin/gigkit new csv-automation demo-csv-automation
    $GIGKIT_HOME/demo-csv-automation

    $ bin/gigkit check demo-csv-automation
    demo-csv-automation: clean, 14 test(s) passed

    $ bin/gigkit deliver demo-csv-automation
    $GIGKIT_HOME/demo-csv-automation/dist/demo-csv-automation-v1.zip
    $GIGKIT_HOME/demo-csv-automation/dist/demo-csv-automation-v1-message.md
    Nothing was sent. Review the zip and the message before you send them.

    $ bin/gigkit list
    demo-blank	blank	new	2026-11-29T01:03:31+00:00
    demo-csv-automation	csv-automation	new	2026-11-29T01:03:31+00:00

## Demo
    bin/gigkit demo --out DIR

Runs the whole flow on made-up data in a temporary `GIGKIT_HOME` (your real orders are never
touched, nothing is sent): `templates`, `quote script`, then `new`, `check` and `deliver` for every
template, the csv-automation sample, and `list`. `blank` and `landing-page` are checked once as
generated (they fail, as they should), then filled with made-up content and checked again.

It writes two files to `DIR` (created if needed; existing files are never overwritten):

- `index.html`: a self-contained report (no scripts or external requests) with each template's
  check result, zip contents and draft delivery note, and the sample CSV report;
- `transcript.txt`: every command and its output.

It prints both paths and exits 0, or exits 1 if any step failed (the report shows which).

## Assistant skill
`skill/SKILL.md` (name `gigkit`) tells an AI assistant how to handle an order with gigkit: quote,
scaffold, build, check, package, then hand over. The owner approves anything sent to a buyer.
To install it for Claude Code, copy or link the `skill` folder to `~/.claude/skills/gigkit`.

## Quote
    bin/gigkit quote <package-id> [--tier basic|standard|premium] [--fee 0.20] [--packages FILE]

Prints a reply draft to a buyer: scope, price, delivery days, revisions and questions to ask.
The tier defaults to `basic`. Review and edit the draft before you send it yourself.

After the draft it shows your net after the platform fee, marked "Owner only". That part goes to
stderr, so `bin/gigkit quote script > reply.txt` saves only the buyer text. `--fee` is a fraction
from 0 up to (not including) 1, with at most 4 decimals; check your platform's current fee. The
net is `price x (1 - fee)`, rounded half up to the cent.

Package ids and starting prices in USD (basic / standard / premium):

| id | prices |
|---|---|
| `script` | 15 / 45 / 100 |
| `csv-automation` | 30 / 75 / 150 |
| `desktop-gui` | 25 / 60 / 125 |
| `landing-page` | 80 / 150 / 200 |

These prices, days, revisions and scopes are editable placeholders, not published listings. Edit
`gigkit/packages.json`, or pass `--packages FILE`, which replaces the built-in file (it is not
merged). The file maps each id to its data. Every package needs all three tiers, and each text is
one line:

    {"my-package": {"title": "...", "questions": ["..."], "tiers": {
      "basic":    {"price": 10, "days": 2, "revisions": 1, "scope": ["..."]},
      "standard": {"price": 20, "days": 3, "revisions": 2, "scope": ["..."]},
      "premium":  {"price": 30, "days": 5, "revisions": 3, "scope": ["..."]}}}}

Package ids are not template ids: for a `script` order, use the `python-script` template.

## Check before delivery
`gigkit check <name>` exits 0 only when `work/` is clean. Otherwise it exits 1 and lists every
problem, with `file:line` where there is one:

- the template's test command fails, runs longer than 10 minutes, or runs no tests (none found
  or all skipped; the command must print unittest's `Ran N tests` line);
- `work/README.md` is missing or empty;
- `TODO`, `FIXME` or placeholder text remains, including the `landing-page` sample copy;
- something looks like a credential, such as private keys, common API keys and tokens, passwords in URLs,
  or a password, secret, token or key assigned a literal value;
- a home folder path (`/home/...`, `/Users/...`, `C:\Users\...`) or a `.env` file is present
  (`.env.example`, `.env.sample` and `.env.template` are allowed, and their contents checked);
- `work/` holds a symbolic link, `.git` data or a special file.

The report never quotes file contents or test output. The tests run your workspace's code, so
only check work you trust. Only `work/` is checked (not `samples/`); `.pyc` files are ignored.
The checks are patterns: they can miss things, do not look inside archives or compressed
documents (zip, xlsx, docx, PDF) and do not replace reading the delivery. A new `blank`
workspace fails until you add a README and tests; a new `landing-page` fails until you replace
its sample text.

## Deliver
`gigkit deliver <name>` runs `check` first. If check finds anything, it prints the same report,
exits 1 and builds nothing. Otherwise it writes two files to the workspace's `dist/`:

- `<name>-vN.zip`: the files in `work/`, plus a `MANIFEST` of their SHA-256 sums (after unzipping,
  `sha256sum -c MANIFEST` verifies them on Linux);
- `<name>-vN-message.md`: a short delivery note draft. Review and edit it, and delete the comment
  on its first line, before you send it.

The zip never holds the workspace's `samples/` or anything outside `work/`. From inside `work/` it
also leaves out folders named `samples` or `__pycache__`, `.pyc` and `.pyo` files, and hidden files
and folders (including `.env.example`). Each one is printed as `left out: ...`; if the buyer needs
it, rename it. Symbolic links are refused by `check` and never followed. A file or folder called
`MANIFEST` (any case) at the top of `work/`, or a file name with a backslash or unprintable
characters, stops the delivery.

N is one more than the highest version already in `dist/`, so an earlier version is never
overwritten. gigkit never sends anything.

## Templates
- `blank`: empty workspace.
- `python-script`: command line script (`main.py`, argparse) that summarizes a text file.
- `csv-automation`: `merge_csv.py` merges and cleans CSV files and writes a summary report.

- `desktop-gui`: tkinter window (`app.py`) that runs the buyer's script (`script.py`) on a chosen
  file. The run logic is in `runner.py`, so tests need neither tkinter nor a display.
- `landing-page`: responsive, accessible static page (HTML and CSS) with no external requests. Its
  test checks structure, local links and assets, and that nothing is loaded from elsewhere.

Every template except `blank` works as generated and puts its code, unittest tests and a
buyer-facing `README.md` (Windows, Mac and Linux) in `work/`; the script templates also include
synthetic sample input. Adapt them to the order, including that README. Run their tests from
inside `work/`:

    python3 -m unittest discover -s tests -v

The `desktop-gui` tests use stand-in widgets, so open the window on a machine with tkinter and
look at it before delivering. Likewise view a landing page in a browser: its tests do not judge
looks or colour contrast.

## Adding a template
Create `gigkit/templates/<id>/template.json` (the id follows the same rules as names):

    {"title": "Blank workspace", "test": ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"]}

`test` is the test command as a list of arguments. Anything in `gigkit/templates/<id>/files/`
is copied into a new workspace's `work/`.

## Rules for contributors
- Python 3.12, standard library only. Tests: `python3 -m unittest discover -s tests -v`.
- No network calls. No real personal data, buyer names or account details in the repo.
