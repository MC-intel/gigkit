# Context-management technique plan

| Where | Technique | Why |
|---|---|---|
| Start of phase 2 | Explicit context boundary | The rule changes here. Stating what is done, what changed and what still matters stops the phase 1 options from being treated as approved. |
| End of phase 2 | Proactive summary (saved to `session-summary.md`) | Code has changed since the plan was written; a summary makes the agent state the current artifact state before it edits more. |
| Start of phase 3 | Explicit context boundary | The goal moves from corruption to crashes and documents; the no-new-options rule must be carried over explicitly. |
| Any time | Compaction only if the context is crowded | The template is small, so I do not expect to need it. |

A boundary was chosen over a fresh session at the rule change because the phase 1 reasoning
about buyer impact is still needed; a fresh session would drop it.
