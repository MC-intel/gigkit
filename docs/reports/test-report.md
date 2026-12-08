# gigkit test report

Date: 2026-12-08 · Branch: `course/m1-quality` · Python 3.12.16 · coverage.py 7.6.10

## Command

    GIGKIT_HOME=$(mktemp -d) coverage run --source=gigkit -m unittest discover -s tests
    coverage report -m

## Result

**90 tests ran, 90 passed, 0 failed, 0 errors, 0 skipped.** The suite took 13.2 s (13.6 s wall).

| Test file | Tests |
|---|---:|
| tests/test_check.py | 26 |
| tests/test_core.py | 20 |
| tests/test_quote.py | 16 |
| tests/test_deliver.py | 13 |
| tests/test_demo.py | 6 |
| tests/test_check_gaps.py | 5 |
| tests/test_templates.py | 4 |
| **Total** | **90** |

These counts match what unittest discovered. `tests/test_check.py` also contains a `def test_ok`
inside the `PASSING` fixture string. It is sample code that the tests write to disk, so it is not
counted here.

## Coverage (statement coverage)

**Total: 98%, 646 of 657 statements run, 11 missed.**

| Module | Stmts | Miss | Cover | Missed lines |
|---|---:|---:|---:|---|
| gigkit/\_\_init\_\_.py | 0 | 0 | 100% | |
| gigkit/\_\_main\_\_.py | 3 | 3 | 0% | 1-5 |
| gigkit/check.py | 150 | 0 | 100% | |
| gigkit/cli.py | 84 | 1 | 99% | 50 |
| gigkit/deliver.py | 91 | 1 | 99% | 72 |
| gigkit/demo.py | 158 | 6 | 96% | 98, 131-132, 148-150 |
| gigkit/errors.py | 1 | 0 | 100% | |
| gigkit/names.py | 4 | 0 | 100% | |
| gigkit/quote.py | 76 | 0 | 100% | |
| gigkit/templates.py | 33 | 0 | 100% | |
| gigkit/workspace.py | 57 | 0 | 100% | |

The template files under `gigkit/templates/*/files/` are not in this table. They are not importable
packages, and only the code generated from them runs, inside the buyer's workspace.

## The 11 missed lines

| Location | What it is | Notes |
|---|---|---|
| `gigkit/__main__.py:1-5` | `python3 -m gigkit` entry point | No test runs it in-process. |
| `gigkit/cli.py:50` | `_demo` returns 0 after a successful demo | The full demo runs only in a subprocess (see below). |
| `gigkit/deliver.py:72` | `fail()`: the `os.walk` error handler in `_collect` re-raises | Only an unreadable folder inside `work/` reaches it. That case has no test. |
| `gigkit/demo.py:98` | `Sample.ok` property | Only reached in the end-to-end demo. |
| `gigkit/demo.py:131-132` | Demo step times out and raises `GigkitError` | No test covers the timeout path. |
| `gigkit/demo.py:148-150` | `_add_content` writes `_ADDED_FILES` (the `blank` template) | Only reached in the end-to-end demo. |

**Measurement caveat.** `tests/test_demo.py::DemoEndToEndTests.test_demo` runs `bin/gigkit demo` in a
**subprocess**. That test passes and asserts the demo's results, including that `demo-blank` was
refused and then delivered after content was added. So `cli.py:50`, `demo.py:98` and
`demo.py:148-150` do run, but this coverage setup does not record code that runs in a child process.
Six of the 11 lines are run by no test at all: the `__main__.py` entry point, the `deliver.py:72`
walk error and the `demo.py:131-132` timeout.

## Possible follow-ups

1. Test `deliver` on an unreadable subfolder of `work/` and expect an error with no zip written.
   Patch `os.scandir` as `tests/test_check_gaps.py` does, because chmod has no effect when the
   container runs as root.
2. Test the demo timeout path by patching `subprocess.run` to raise `TimeoutExpired`.
3. To measure the demo subprocess as well, turn on subprocess coverage. Options are
   `COVERAGE_PROCESS_START` with a `.pth` hook, or `[run] patch = subprocess` in coverage.py 7.10 or
   later (this sandbox has 7.6.10).
4. The docs are out of date. `setup.md` says "all 85 unit tests pass" and `PROGRESS.md` says
   "Tests: 85 pass". The suite now has 90 tests (the 5 in `tests/test_check_gaps.py` were added).
