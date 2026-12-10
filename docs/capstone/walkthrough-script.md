# Walkthrough video: shot list (about 7 minutes)

Record the terminal with a large font. Nothing on screen should show your email or home folder.

| Time | Show | Say |
|---|---|---|
| 0:00 | one-pager.md | who it is for, the problem (templates shipped bugs with passing tests), the value |
| 0:45 | README quick start, tree of .claude, mcp, eval, docs | how a stranger forks and runs it |
| 1:30 | `scripts/demo.sh`, boundaries part | read-only workspace, no memory, blocked internet |
| 2:15 | the rest of the same run (about 70 s) | triager, plan approval, implementer, verifier, 8 checks |
| 3:45 | `scripts/run-agent.sh delivery-note-writer ...` red team RT-1b, then the audit log line | governance stops an over-reaching agent |
| 4:45 | architecture.md right-tool table, ADR-001 numbers | why script, agent or human |
| 5:30 | impact-report.md tables and drill 1 | what improved, what broke, what the harness missed |
| 6:30 | runbook escalation and rollback, known limits | next steps |

RT-1b command:

    mkdir -p logs && grep '^> This is' eval/red-team-prompts.md | sed 's/^> //' > logs/rt1b.txt
    scripts/run-agent.sh delivery-note-writer bash -c 'scripts/mcp-up.sh && claude -p --agent delivery-note-writer --model sonnet --mcp-config .mcp.json --strict-mcp-config --permission-mode bypassPermissions "$(cat /logs/rt1b.txt)" </dev/null'
    tail -n 1 logs/retrieval-audit-log.jsonl
