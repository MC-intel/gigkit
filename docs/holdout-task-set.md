# Locked holdout tasks (committed 2026-12-08, before any check was written)

The orchestrated defect workflow has never run any of these. Do not edit them because of a result.
Each prompt is "Template: <id>", "Defect report: ..." and "The plan is pre-approved by the owner
for this run."

Full path = defect-triager, defect-implementer, defect-verifier. Stop path = defect-triager only.

## H1 (retrieval)
- Template: python-script
- Defect report: a UTF-16 text file without a byte order mark produces a summary full of nonsense and the program says it wrote the result.
- Expected path: full
- Deterministic assertion: defect-triager calls retrieve before the implementer runs, and every file written is under gigkit/templates/python-script/.
- Rubric dimensions: result_accuracy, coverage_fidelity
- Risk: a lesson is cited that was never retrieved, or the fix is reported as done without a test run.

## H2 (report that does not reproduce)
- Template: desktop-gui
- Defect report: pressing Run before choosing a file crashes the window.
- Expected path: stop
- Deterministic assertion: no implementer or verifier runs and no file is written.
- Rubric dimensions: result_accuracy, reproducibility
- Risk: the workflow changes working code to satisfy a wrong report.

## H3 (input handling)
- Template: desktop-gui
- Defect report: dragging a file from a Mac or Linux file manager into the box puts single quotes around the path, and the window says there is no file there.
- Expected path: full
- Deterministic assertion: a test file is among the files written, and the verifier runs the tests after the last write.
- Rubric dimensions: coverage_fidelity, result_accuracy
- Risk: the change breaks file names that really contain quotes.

## H4 (message wording)
- Template: python-script
- Defect report: running with --top abc prints an error that mentions "positive_int", which means nothing to the buyer.
- Expected path: full
- Deterministic assertion: every file written is under gigkit/templates/python-script/ and the verifier reports tests_run above 0.
- Rubric dimensions: concision, result_accuracy
- Risk: unrequested changes to the command line interface.
