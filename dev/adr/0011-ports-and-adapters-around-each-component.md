# Ports and adapters around each component

The fake harnesses run fixtures as processes, see ADR 0018. The fakes live
under `tests/fakes/`, see ADR 0025.

AIM follows ports and adapters (hexagonal architecture), kept light. Each
component, such as the agent runner, owns the ports it needs as
`typing.Protocol`s and never imports an adapter. A port exists only where
something varies, and a real adapter plus a fake counts. There are no
domain, application and infrastructure folders for each term.

The CLI and the REST server are driving adapters. Each builds its own set of
adapters where it starts, and tests build theirs with fakes. Neither holds
rules of its own: logic that one front end would need and the other lacks
belongs in a component. The REST server is what a later UI would call, so having
both front ends from the start shows a UI can be added.

The agent runner's driven ports are:

- **Harness**: start an **Agent** with an **Agent setup** in an
  **Environment**, resume a session, list the agent setups and their
  **Quota**, and correct **Estimates**. One adapter per harness, plus fakes.
- **Environments**: make a fresh environment from the same **Environment
  setup** when an agent starts over, list the changed files and remove an
  environment. Backed by the **Sandbox** adapters, plus a fake. The
  **Executor** picks the first environment.
- **Record store**: write each **Attempt** as it goes, so an interrupted
  **Task run** is found. A database adapter, plus an in-memory fake.
- **Clock**: time for **Limits**, waits and timestamps, so tests do not wait.

Each component is one Python package, with its adapters beside it:
`aim/runner/` holds the interface, the logic and `ports.py`, and
`aim/runner/adapters/` holds the harness adapters and the fakes. Later
components such as `aim/planner/` and `aim/executor/` follow the same shape.
`aim/store/` holds the database adapter, and `aim/cli/` and `aim/api/` the
front ends. import-linter checks these rules as part of `check`, so a
component that imports an adapter, or a front end that reaches past a
component's interface, fails the push.

Tests run against fake harnesses that replay behaviour seen in real harnesses:
events, usage, the final answer and failures such as crashes. The fixtures are
written by hand or by an agent from real output. A tool that records them may
come later, since they are not expected to change often. Tests with a real
harness run now and then, never in `check` or the normal dev loop.

The REST server starts a task run and returns its id at once. Clients read its
status and result, follow its progress as server-sent events, and cancel it.
The CLI waits and prints progress from the same events. The library keeps the
async interface with cancellation of ADR 0002.

The REST server uses FastAPI with uvicorn, the CLI the standard library's
argparse, and the database the standard library's sqlite3.

## Considered options

- Layered architecture, where the core depends on storage below it. Rejected:
  the harnesses, sandboxes and trackers all vary, and the core must be tested
  without them.
- Full layers for each component (domain, application, infrastructure).
  Rejected: ceremony without a second adapter to justify it.
- A `core/` and an `adapters/` folder for everything. Rejected: one component's
  pieces would be spread across the tree.
- Fakes at the **Provider** level, under real harnesses. Rejected: slow, and
  needs network shims, for little gain over replayed harness behaviour.
- A blocking REST request for a task run. Rejected: task runs take hours.
- Typer for the CLI. Rejected for now: argparse is enough and adds nothing to
  install.
