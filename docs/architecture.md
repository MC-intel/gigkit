# gigkit architecture

How an order moves through gigkit, which module owns each step, and what each step reads
and writes. Everything here is taken from the code in `gigkit/`; function names refer
to that code.

## Modules

| Module | Role |
|---|---|
| `__init__.py` | Package docstring only. |
| `__main__.py` | `python3 -m gigkit`: calls `cli.main()` and exits with its return code. |
| `bin/gigkit` | Not in the package: puts the repo root on `sys.path`, then calls `cli.main()`. |
| `cli.py` | argparse parser (`build_parser`), one `_<command>` handler per subcommand, all printing. |
| `errors.py` | `GigkitError`: an error shown as `gigkit: error: ...` with exit 1, no traceback. |
| `names.py` | `is_safe_name`: 1-64 chars of `[A-Za-z0-9._-]`, first char a letter or digit. |
| `workspace.py` | `gigs_home()`, `create()` (the `new` step) and `list_orders()` (`list`). |
| `templates.py` | `discover()` / `load_template()`: reads `gigkit/templates/<id>/template.json`. |
| `quote.py` | `quote()`: validates `packages.json`, builds the buyer reply and the owner's net. |
| `check.py` | `check()`: the pre-delivery gate (tests, README, content scan). |
| `deliver.py` | `deliver()`: runs `check`, then writes a versioned zip and draft message to `dist/`. |
| `demo.py` | `demo()`: runs the whole flow via `bin/gigkit` in a temporary `GIGKIT_HOME`. |
| `packages.json` | Data for `quote`: packages with `title`, `questions` and three `tiers`. |
| `templates/` | One folder per template: `template.json` plus an optional `files/` folder. |

`cli.main` catches `GigkitError` and `OSError` (message to stderr, exit 1). Core modules
return values and never print; `cli.py` does all output.

## GIGKIT_HOME and the workspace layout

`workspace.gigs_home()` returns `$GIGKIT_HOME`, or `~/Documents/gigs` when it is unset or
empty. `check`, `deliver` and `list` all resolve a workspace as `gigs_home() / name`.

    <GIGKIT_HOME>/<name>/
      order.json   # {"template", "name", "created" (UTC ISO, seconds), "status": "new"}
      work/        # template files/ copied in; the only folder check scans and deliver zips
      samples/     # created empty by new; no command reads or writes it afterwards
      dist/        # created by deliver: <name>-vN.zip and <name>-vN-message.md

`status` is written as `"new"` by `create()` and only read back by `list`; no command
changes it. `samples/` is outside `work/`, so it is never checked or zipped.

## The flow

### 1. quote (`quote.py`) - before any workspace exists
- Reads `packages.json` (or `--packages FILE`) with `load_packages()`, parsing floats as
  `Decimal` and validating every package and all three tiers (`basic`, `standard`,
  `premium`): price > 0, at most 1,000,000, whole cents; `days` >= 1; `revisions` >= 0;
  `scope`/`questions` non-empty lists of printable one-line strings.
- `parse_fee()` takes `--fee` as a fraction in [0, 1) with at most 4 decimals (default
  `0.20`); `net_after_fee()` rounds half-up to the cent.
- Returns a `Quote(reply, price, fee, net)`. `cli._quote` prints the reply to stdout and
  the owner-only price/fee/net lines to stderr. Writes no files, touches no workspace.
- Package ids are independent of template ids: `packages.json` has `script`,
  `csv-automation`, `desktop-gui`, `landing-page`; there is no `python-script` or `blank`
  package. Nothing links a quote to a later `new`.

### 2. new (`workspace.create`)
- Rejects unsafe names (`names.is_safe_name`) and unknown template ids
  (`templates.discover`).
- Creates `GIGKIT_HOME` if needed, then `mkdir`s `<name>/` without `exist_ok`, so an
  existing path (even a dead symlink) is an error and nothing is overwritten.
- Makes `work/` and `samples/`, copies the template's `files/` into `work/` (ignoring
  `__pycache__` and `*.pyc`), writes `order.json`, prints the workspace path.
- On any failure after the `mkdir`, it removes only the folder it just created.

### 3. check (`check.check`)
- `_open_workspace` reads `order.json["template"]`, looks it up with `templates.discover`,
  and requires `work/` to be a real folder (not a symlink).
- `_run_tests` runs the template's `test` argv in `work/` (new session,
  `PYTHONDONTWRITEBYTECODE=1`, output to a temp file, `TEST_TIMEOUT` = 600 s, process group
  killed afterwards). It parses unittest's `Ran N tests` and `skipped=` lines: a non-zero
  exit, zero tests run, or no `Ran` line is a finding.
- `_check_readme`: `work/README.md` must exist, not be a symlink and not be blank.
- `_scan` walks `work/` after the tests (so files they leave behind are scanned) and
  reports symlinks, `.git`, non-regular files, `.env` files (except `.example`, `.sample`,
  `.template`), and per line: TODO/FIXME, placeholder text (including the landing-page
  sample copy), possible secrets (token patterns, quoted assignments, bare `NAME=value` in
  config-like files) and local home paths. `.pyc` files are skipped.
- Returns `(findings, tests_run)`. Findings name file and line but never quote content.
  Reads only; writes nothing in the workspace except what the tests themselves write.

### 4. deliver (`deliver.deliver`)
- Calls `check.check` first; any finding means `Delivery(findings)` and nothing is built.
- `_collect(work/)` takes regular files only, never follows links, and leaves out
  dot-files and dot-folders, folders named `__pycache__` or `samples` (case-insensitive,
  at any depth in `work/`), `*.pyc`/`*.pyo`, and symlinks; these are reported as
  `left out:`. Non-printable names, names with `\` and a top-level `MANIFEST` are errors.
- Writes into `dist/` (refuses a symlinked `dist/`), version N = 1 + highest existing
  `<name>-vN.zip` / `<name>-vN-message.md`. Files are opened with mode `x`, so nothing is
  overwritten; partial output is deleted on failure.
- The zip holds the files plus `MANIFEST` (SHA-256 sums in `sha256sum` format). The
  message is a Markdown draft listing top-level entries. Nothing is sent.

### 5. demo (`demo.demo`)
- Refuses if `--out/index.html` or `--out/transcript.txt` already exists.
- In a `tempfile.TemporaryDirectory`, sets `GIGKIT_HOME=<tmp>/gigs` and runs
  `bin/gigkit` as subprocesses: `templates`, `quote script`, then for every discovered
  template `new demo-<id>`, `check`, `deliver`; then the `csv-automation` sample
  (`merge_csv.py sample` in `work/`, after delivery so its output is not zipped); then
  `list`.
- Templates that cannot pass as generated (`blank` via `_ADDED_FILES`, `landing-page` via
  `_REPLACED_TEXT`) are checked once as generated, then given made-up content and
  checked again.
- Writes `index.html` and `transcript.txt` (local paths replaced by `$GIGKIT_HOME`,
  `<gigkit>`, `~`). Exit 1 if any template failed or the sample did not run.
- Never touches the real `GIGKIT_HOME`.

## Templates

A template is `gigkit/templates/<id>/` where `<id>` passes `is_safe_name` and the folder
contains `template.json`:

    {"title": "<non-empty string>", "test": ["argv", "run", "in", "work/"]}

`load_template` raises `GigkitError` if `title` is not a non-empty string or `test` is not
a non-empty list of non-empty strings. An optional `files/` folder becomes the new
workspace's `work/`. The `test` argv is what `check` runs; all current templates use
`python3 -m unittest discover -s tests -v`, and `check` relies on unittest's output format
to count tests. Current ids: `blank`, `csv-automation`, `desktop-gui`, `landing-page`,
`python-script`.

## Where to add things

**A new template**: create `gigkit/templates/<id>/template.json` and `files/` (with a
`README.md` and tests that pass). `templates.discover()` picks it up for `templates`,
`new`, `check` and `demo` with no code change. Also:
- add it to `TEMPLATE_IDS` (and `SCRIPTS` if it has a runnable script) in
  `tests/test_templates.py`, whose test asserts every template but `blank` is listed;
- if its files cannot pass `check` as shipped, add made-up content to `_ADDED_FILES` or
  `_REPLACED_TEXT` in `demo.py`, or the demo will report it as failed;
- if it should be quotable, add a package to `packages.json` (ids are not shared).

**A new quote package**: add an entry to `packages.json` with `title`, `questions` and all
three tiers; `load_packages` validates it on every `quote`.

**A new command**: put the logic in a new or existing module that returns data and raises
`GigkitError` for user errors; in `cli.py` add a `_<command>(args)` handler that prints and
returns an exit code, and register it in `build_parser()` with `set_defaults(run=...)`.
Resolve workspaces with `workspace.gigs_home() / name` after `is_safe_name(name)`, as
`check` does. Consider adding a `session.gigkit(...)` step to `demo.demo` so the report
covers it.
