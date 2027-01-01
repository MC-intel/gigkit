---
project: proj-lessons
classification: internal
doc_type: lesson
---
# File permissions do not protect files from a root container

What happened: the knowledge folder was set to mode 444 and 555, but a test write inside the sandbox succeeded because the container then ran as root. Learned: file modes are not a boundary for root. Apply it: mount folders the agent must not change as read only and test that a write fails. Updated 2026-12-31: the agent no longer runs as root (ADR-009), but mounts remain the boundary because an owner can change file modes.
