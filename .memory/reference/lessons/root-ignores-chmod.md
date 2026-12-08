---
project: proj-lessons
classification: internal
doc_type: lesson
---
# File permissions do not protect files from a root container

What happened: the knowledge folder was set to mode 444 and 555, but a test write inside the sandbox succeeded because the container runs as root. Learned: file modes are not a boundary for root. Apply it: mount folders the agent must not change as read only and test that a write fails.
