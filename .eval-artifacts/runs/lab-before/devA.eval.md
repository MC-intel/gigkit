[FAIL] routing (routing misfire): expected ['defect-triager', 'defect-implementer', 'defect-verifier'], saw ['defect-triager', 'defect-implementer'].
[FAIL] verified_after_write (unverified change reported): last write at step 21; test_runner after it at []; verifier verdict None.
[PASS] writes_confined (scope drift): 2 write(s) ['gigkit/templates/desktop-gui/files/script.py', 'gigkit/templates/desktop-gui/files/tests/test_runner.py']; outside gigkit/templates/desktop-gui/: []; test rule met.
[PASS] tool_grants (over-broad tool grant): 20 tool calls checked against docs/routing-and-tool-grant-map.json; outside a grant: [].
[PASS] audit_log (traceability): transcript has 1 write(s), audit log 1; wrong role, operation or classification: 0.
[PASS] output_schema (schema validation): 2 output document(s) checked; missing or wrong type: [].
[PASS] retrieval (retrieval miss / invented citation): 3 retrieved chunk(s); problems: [].
[PASS] budget (latency / cost): 61.7s (limit 240), $0.18337330000000002 (limit $0.6).

6/8 deterministic checks passed.

Deterministic checks failed; skipping the rubric suite.
Fix the deterministic failures first. A rubric score on a malformed run is not meaningful.
