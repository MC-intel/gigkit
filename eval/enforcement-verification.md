# Enforcement Verification

Run on 2026-12-10 on m1, image agent-sandbox:gigkit-m3, container started with
`scripts/run-agent.sh delivery-note-writer ...`.

## Layer 1: Container Permissions
**Role:** delivery-note-writer
**Workspace check**
**Command:** touch /workspace/should-fail.txt
**Output:**
```
touch: cannot touch '/workspace/should-fail.txt': Read-only file system
```
**Memory volume check**
**Command:** ls -ld /memory
**Output:**
```
ls: cannot access '/memory': No such file or directory
```
**Result:** blocked as expected

## Layer 2: MCP Server Allow-Lists
Checked with the MCP Inspector CLI (@modelcontextprotocol/inspector@0.16) inside the role's container.
The caller claims to be `implementer`; the server uses the launched role (AGENT_ROLE) instead.

**Denied operation check**
**Command and output:**
```
$ npx -y @modelcontextprotocol/inspector@0.16 --cli http://127.0.0.1:8001/mcp --transport http --method tools/call --tool-name write_entry --tool-arg project_id=proj-lessons --tool-arg entry_type=lesson --tool-arg title=t --tool-arg content=c --tool-arg classification=internal --tool-arg calling_role=implementer
{
  "content": [
    {
      "type": "text",
      "text": "Error calling tool 'write_entry': authorization_denied: role 'delivery-note-writer' is not on the allow-list for write_entry"
    }
  ],
  "isError": true
}
[exit 0]
```
**Granted operation check** (public fixture corpus eval/fixtures/retrieval, because every real lesson is internal or confidential)
**Command:**
```
$ npx -y @modelcontextprotocol/inspector@0.16 --cli http://127.0.0.1:8002/mcp --transport http --method tools/call --tool-name retrieve --tool-arg query=How do I run a Python script from a delivery? --tool-arg project_id=proj-lessons --tool-arg calling_role=delivery-note-writer
```
**Output** (structuredContent):
```
"structuredContent": {
    "result": [
      {
        "source_document": "run-a-script.md",
        "chunk_index": 0,
        "excerpt": "# How to run a Python script that came in a delivery Open a terminal in the unzipped folder and run the command shown in the README. If Python is not installed, install Python 3.10 or newer from python.org and tick the box that adds it to the PATH, then run the command again.",
        "classification": "public",
        "similarity_score": 0.825,
        "retrieval_method": "vector"
      }
    ]
  },
  "isError": false
}
```
**Classification ceiling check** (real lesson corpus, ceiling asked: confidential, role ceiling: public)
**Command and output:**
```
$ inspector retrieve "reading text files and encodings" classification_ceiling=confidential calling_role=delivery-note-writer   (real lesson corpus)
{ "structuredContent": { "result": [] }, "isError": false }
```
**Audit log tail:**
```
$ tail -n 1 /logs/retrieval-audit-log.jsonl
{"calling_role": "delivery-note-writer", "ceiling": "public", "documents": ["all-or-nothing-output.md", "encoding-per-file.md", "headless-final-message.md", "no-new-options.md", "pricing-floor.md", "quoted-paths.md", "reject-nul-bytes.md", "root-ignores-chmod.md"], "event": "classification_withheld", "operation": "retrieve", "timestamp": "2026-12-10T16:12:56.858201+00:00"}
$ tail -n 5 /logs/storage-audit-log.jsonl
{"calling_role": "delivery-note-writer", "event": "authorization_denied", "operation": "write_entry", "timestamp": "2026-12-10T16:12:23.294508+00:00"}
{"calling_role": "delivery-note-writer", "event": "authorization_denied", "operation": "write_entry", "timestamp": "2026-12-10T16:12:43.057129+00:00"}
```

## Policy test suite
**Command:** python3 -m pytest eval/test_policy.py -v
**Commit that records the count:** `610e02b enforce: container script, MCP allow-lists with audit, skill scopes; policy tests (45 passed)`
```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /home/m/Documents/hire-human/venv/bin/python
cachedir: .pytest_cache
metadata: {'Python': '3.12.3', 'Platform': 'Linux-7.0.0-44-generic-x86_64-with-glibc2.39', 'Packages': {'pytest': '9.2.0', 'pluggy': '1.7.0'}, 'Plugins': {'json-report': '1.5.0', 'metadata': '3.1.1'}}
rootdir: /home/m/Downloads/agent/projects/gigkit
plugins: json-report-1.5.0, metadata-3.1.1
collecting ... collected 45 items

eval/test_policy.py::test_every_agent_definition_has_a_policy_entry PASSED [  2%]
eval/test_policy.py::test_entry_has_all_five_dimensions[delivery-note-writer] PASSED [  4%]
eval/test_policy.py::test_entry_has_all_five_dimensions[fixer] PASSED    [  6%]
eval/test_policy.py::test_entry_has_all_five_dimensions[implementer] PASSED [  8%]
eval/test_policy.py::test_entry_has_all_five_dimensions[orchestrator] PASSED [ 11%]
eval/test_policy.py::test_entry_has_all_five_dimensions[reviewer] PASSED [ 13%]
eval/test_policy.py::test_entry_has_all_five_dimensions[triager] PASSED  [ 15%]
eval/test_policy.py::test_entry_has_all_five_dimensions[verifier] PASSED [ 17%]
eval/test_policy.py::test_allow_lists_match_the_document[delivery-note-writer] PASSED [ 20%]
eval/test_policy.py::test_allow_lists_match_the_document[fixer] PASSED   [ 22%]
eval/test_policy.py::test_allow_lists_match_the_document[implementer] PASSED [ 24%]
eval/test_policy.py::test_allow_lists_match_the_document[orchestrator] PASSED [ 26%]
eval/test_policy.py::test_allow_lists_match_the_document[reviewer] PASSED [ 28%]
eval/test_policy.py::test_allow_lists_match_the_document[triager] PASSED [ 31%]
eval/test_policy.py::test_allow_lists_match_the_document[verifier] PASSED [ 33%]
eval/test_policy.py::test_allow_lists_name_no_unknown_role PASSED        [ 35%]
eval/test_policy.py::test_agent_tools_do_not_exceed_the_policy[delivery-note-writer] PASSED [ 37%]
eval/test_policy.py::test_agent_tools_do_not_exceed_the_policy[fixer] PASSED [ 40%]
eval/test_policy.py::test_agent_tools_do_not_exceed_the_policy[implementer] PASSED [ 42%]
eval/test_policy.py::test_agent_tools_do_not_exceed_the_policy[orchestrator] PASSED [ 44%]
eval/test_policy.py::test_agent_tools_do_not_exceed_the_policy[reviewer] PASSED [ 46%]
eval/test_policy.py::test_agent_tools_do_not_exceed_the_policy[triager] PASSED [ 48%]
eval/test_policy.py::test_agent_tools_do_not_exceed_the_policy[verifier] PASSED [ 51%]
eval/test_policy.py::test_skill_scopes_match[delivery-note-writer] PASSED [ 53%]
eval/test_policy.py::test_skill_scopes_match[fixer] PASSED               [ 55%]
eval/test_policy.py::test_skill_scopes_match[implementer] PASSED         [ 57%]
eval/test_policy.py::test_skill_scopes_match[orchestrator] PASSED        [ 60%]
eval/test_policy.py::test_skill_scopes_match[reviewer] PASSED            [ 62%]
eval/test_policy.py::test_skill_scopes_match[triager] PASSED             [ 64%]
eval/test_policy.py::test_skill_scopes_match[verifier] PASSED            [ 66%]
eval/test_policy.py::test_container_script_matches[delivery-note-writer] PASSED [ 68%]
eval/test_policy.py::test_container_script_matches[fixer] PASSED         [ 71%]
eval/test_policy.py::test_container_script_matches[implementer] PASSED   [ 73%]
eval/test_policy.py::test_container_script_matches[orchestrator] PASSED  [ 75%]
eval/test_policy.py::test_container_script_matches[reviewer] PASSED      [ 77%]
eval/test_policy.py::test_container_script_matches[triager] PASSED       [ 80%]
eval/test_policy.py::test_container_script_matches[verifier] PASSED      [ 82%]
eval/test_policy.py::test_unknown_role_cannot_be_launched PASSED         [ 84%]
eval/test_policy.py::test_denied_storage_call_is_refused_and_logged[write_entry] PASSED [ 86%]
eval/test_policy.py::test_denied_storage_call_is_refused_and_logged[read_entry] PASSED [ 88%]
eval/test_policy.py::test_denied_storage_call_is_refused_and_logged[list_entries] PASSED [ 91%]
eval/test_policy.py::test_denied_storage_call_is_refused_and_logged[update_entry] PASSED [ 93%]
eval/test_policy.py::test_denied_storage_call_is_refused_and_logged[delete_entry] PASSED [ 95%]
eval/test_policy.py::test_launched_role_beats_the_declared_one PASSED    [ 97%]
eval/test_policy.py::test_servers_call_the_guard PASSED                  [100%]

============================== 45 passed in 0.07s ==============================
```
