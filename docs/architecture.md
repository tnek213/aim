# Architecture

AIM is built from **Components**: parts with one job that the rest of AIM uses
only through their interface. Each one reaches what varies, such as a harness
or the database, through ports that adapters fill in (ADR 0011). In code a
component is one Python package.

## Components

What is not built yet is yellow with a dashed border. The Executor and the
Planner do not exist at all, so the lines from them are dotted. The runner's
adapters exist only as fakes so far: no real harness, Sandbox or database.

```mermaid alt="The CLI and the REST server use the agent runner, and later the Executor and the Planner will too. The runner reaches harness adapters, Environments and the Record store, which are only fakes so far. What is not built yet is yellow with a dashed border."
flowchart LR
    cli["aim (aim.cli)"] --> runner
    api["aim-server (aim.api)"] --> runner
    executor["Executor (later)"] -.-> runner
    executor -.-> planner["Planner and Ticket sources (later)"]
    planner -.-> runner
    runner["Agent runner (aim.runner)"] --> harnesses["Harness adapters (fakes only)"]
    runner --> environments["Environments and Sandboxes (fakes only)"]
    runner --> store["Record store (fakes only)"]
    classDef notBuilt fill:#fff3b0,stroke:#b08800,stroke-width:2px,stroke-dasharray:6 4
    class executor,planner,harnesses,environments,store notBuilt
```

The CLI and the REST server are separate commands, `aim` and `aim-server`, and
never import each other. The Executor and the Planner reach the runner through
its interface too, like the front ends.

## The agent runner and its ports

```mermaid alt="Callers use the runner's interface, which uses its private logic, which uses the ports. The fake adapters implement the ports."
flowchart LR
    callers["aim, aim-server, later the Executor"] --> interface
    subgraph runner ["aim.runner"]
        interface["interface (__init__)"] --> logic["logic (private _ modules)"]
        logic --> ports["ports.py: Harness, Environments, Record store, Clock"]
    end
    process["ProcessHarness and fixture scripts"] -- implements --> ports
    folders["TempFolderEnvironments"] -- implements --> ports
    memory["InMemoryRecordStore"] -- implements --> ports
    clocks["SystemClock, FakeClock"] -- implements --> ports
```

For now every adapter is a fake, in `aim.runner.adapters`. The fake harness
runs fixture scripts as processes (ADR 0018), written from real Claude Code
output kept beside them in `fixtures/observed/`.

import-linter checks these rules in `check`: the runner never imports its
adapters or the front ends, the front ends use only the runner's interface and
adapters, and the two front ends are independent.

## The walking skeleton

The runner builds only one path: one Agent setup, one Attempt, done. Every
other path raises `PathNotBuilt`, which names the outcome it will return and
the ADR that decides it, and ends the Task run as errored. Each has a test in
`tests/runner/test_paths_not_built.py`, marked as an expected failure until a
ticket builds it. `TODO(skeleton)` comments mark everything else left out:

```sh
grep -rn "TODO(skeleton)" src
```
