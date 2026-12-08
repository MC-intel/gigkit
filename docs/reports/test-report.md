# gigkit test report: 90/90 tests pass, 98% total coverage

Working directory: `/workspace` · Date: 2026-12-08 · Python 3.12.16 · Coverage.py 7.6.10

## Commands

```
coverage run --source=gigkit -m unittest discover -s tests
coverage report -m
```

## Result

- **Status:** PASS (`OK`), exit code 0
- **Tests run:** 90 (in 13.5s)
- **Total coverage:** 98% (657 statements, 11 missed)

## Modules below 100%

| Module | Cover | Missing | Why not covered |
|---|---|---|---|
| gigkit/__main__.py | 0% | 1-5 | Only run as `python -m gigkit` in subprocesses (test_core), which coverage does not measure. |
| gigkit/cli.py | 99% | 50 | `_demo` returns 0 only after a successful demo, which runs only in a subprocess (test_demo.test_demo); the in-process demo tests all fail. |
| gigkit/deliver.py | 99% | 72 | The `os.walk` `onerror` callback; no test makes `work/` unreadable during a walk. |
| gigkit/demo.py | 96% | 98 | `Sample.ok` is reached only when every order succeeds; in-process, `all(r.ok ...)` is False, so it is never evaluated. |
| | | 131-132 | The `TimeoutExpired` handler; no test makes a demo step exceed its time limit. |
| | | 148-150 | `_add_content` loop body; the only in-process demo run patches blank's added files to `{}`. |

All other modules (`__init__`, `check`, `errors`, `names`, `quote`, `templates`, `workspace`) are at 100%.
