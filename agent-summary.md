# gigkit repository summary

gigkit is a Python CLI that turns a freelance order into a tested, checked, packaged delivery
(quote -> scaffold workspace -> pre-delivery check -> buyer zip). It never sends anything.

## Top-level
- `gigkit/` - the Python package (CLI and logic, plus templates and package price data)
- `tests/` - unittest suite for the package (test_core, check, deliver, quote, templates, demo)
- `bin/gigkit` - launcher that runs the CLI from a checkout, from any directory
- `skill/SKILL.md` - Claude skill describing how to use gigkit
- `docker/` - container entrypoint, Claude settings and statusline script; `Dockerfile` at root
- `README.md` (usage and docs), `setup.md` (environment setup), `PROGRESS.md` (status notes)

## Modules in gigkit/
- `__main__.py` - entry point for `python3 -m gigkit`
- `cli.py` - argparse CLI: quote, templates, new, list, check, deliver, demo
- `workspace.py` - create/list order workspaces under `$GIGKIT_HOME` (default ~/Documents/gigs)
- `templates.py` - discovers templates in `gigkit/templates/<id>/template.json` (+ `files/`)
- `templates/` - blank, csv-automation, desktop-gui, landing-page, python-script
- `check.py` - pre-delivery gate: runs template tests, flags missing README, TODOs,
  credentials, home paths, .env files; never quotes file contents
- `deliver.py` - runs check, then builds a versioned zip and draft message in `dist/`
- `quote.py` - drafts a scope/price reply from `packages.json` (basic/standard/premium tiers)
- `demo.py` - runs the full flow on synthetic data in a temp home, writes an HTML report
- `names.py` - safe workspace/template name rule (1-64 chars, no path tricks)
- `errors.py` - `GigkitError`, reported to the user without a traceback

## Tests
- Run from the repo root: `python3 -m unittest discover -s tests` (standard library only)
- Each template has its own tests, run from inside a workspace's `work/`:
  `python3 -m unittest discover -s tests -v`

## Test result
Ran 85 tests in 12.918s — OK
