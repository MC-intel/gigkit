# gigkit test report — 90/90 tests pass, 98% total coverage

## Commands

```
coverage run --source=gigkit -m unittest discover -s tests
coverage report -m
```

## Result

- **Status:** PASS (`OK`)
- **Tests run:** 90 (in 13.2s)
- **Total coverage:** 98% (657 statements, 11 missed)

## Modules below 100%

| Module | Stmts | Miss | Cover | Missing lines |
|---|---|---|---|---|
| gigkit/__main__.py | 3 | 3 | 0% | 1-5 |
| gigkit/cli.py | 84 | 1 | 99% | 50 |
| gigkit/deliver.py | 91 | 1 | 99% | 72 |
| gigkit/demo.py | 158 | 6 | 96% | 98, 131-132, 148-150 |

All other modules (`__init__`, `check`, `errors`, `names`, `quote`, `templates`, `workspace`) are at 100%.
