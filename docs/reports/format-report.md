# Format & Lint Report

Generated: 2026-12-08 · Tool: ruff 0.8.4 · Run from repository root (`/workspace`) with `--no-cache`

## Lint (`ruff check . --no-cache`)

**No lint errors.** `ruff check . --no-cache` reported "All checks passed!" (exit code 0), so there are no errors to break down by rule.

## Formatting (`ruff format --check . --no-cache`)

`ruff format --check . --no-cache` exited with code 1.

| Status | Files |
|---|---|
| Would be reformatted | 22 |
| Already formatted | 11 |
| **Total checked** | **33** |

### Files that would be reformatted

#### `gigkit/` (16 files)

- `gigkit/check.py`
- `gigkit/cli.py`
- `gigkit/deliver.py`
- `gigkit/demo.py`
- `gigkit/quote.py`
- `gigkit/templates.py`
- `gigkit/workspace.py`
- `gigkit/templates/csv-automation/files/merge_csv.py`
- `gigkit/templates/csv-automation/files/tests/test_merge_csv.py`
- `gigkit/templates/desktop-gui/files/app.py`
- `gigkit/templates/desktop-gui/files/runner.py`
- `gigkit/templates/desktop-gui/files/script.py`
- `gigkit/templates/desktop-gui/files/tests/test_runner.py`
- `gigkit/templates/landing-page/files/tests/test_site.py`
- `gigkit/templates/python-script/files/main.py`
- `gigkit/templates/python-script/files/tests/test_main.py`

#### `tests/` (6 files)

- `tests/test_check.py`
- `tests/test_core.py`
- `tests/test_deliver.py`
- `tests/test_demo.py`
- `tests/test_quote.py`
- `tests/test_templates.py`

No fixes were applied; this report only records the check results.
