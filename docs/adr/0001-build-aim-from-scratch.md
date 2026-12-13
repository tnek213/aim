# Build aim from scratch

aim's core (Workflow, Run, Task, Gate, Placement and the plug-in traits for
Agent, Plan, Sandbox, Host and Forge) is written fresh, not built by forking or
extending an existing orchestrator. None of the nine projects in the
[orchestrator
survey](https://github.com/tnek213/aim/blob/research/orchestrator-survey/docs/research/orchestrator-survey.md)
fits release 1 well enough to extend: none keeps Workflows as text files in the
User's repo, chooses a Model by quota floor or anchors Threads to code lines.
The closest are team or company platforms with database-defined workflows, and
the rest are tied to one Agent, TUI-first, built on the Claude Agent SDK, AGPL
or unlicensed.

## Consequences

- Ordinary libraries are allowed and are chosen with the stack.
- The surveyed projects are a source of ideas only. No code is copied from any
  of them, whatever its license.

Decided in [Build aim or extend an existing
orchestrator?](https://github.com/tnek213/aim/issues/12).
