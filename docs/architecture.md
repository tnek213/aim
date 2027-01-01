# Architecture

AIM is built from **Components**: parts with one job that the rest of AIM uses
only through their interface. Each one reaches what varies, such as a harness
or the database, through ports that adapters fill in (ADR 0011). In code a
component is one Python package.

## Components

What is not built yet is yellow with a dashed border. The Executor and the
Planner do not exist at all, so the lines to and from them are dotted. The
runner's adapters exist only as fakes so far: no real harness, Sandbox or
database.

```mermaid alt="The CLI and the REST server use the agent runner, and later they will also start the Executor, which uses the runner and the Planner. The runner reaches harness adapters, Environments and the Record store, which are only fakes so far. What is not built yet is yellow with a dashed border."
flowchart LR
    cli["aim (aim.cli)"] --> runner
    api["aim-server (aim.api)"] --> runner
    cli -.-> executor["Executor (later)"]
    api -.-> executor
    executor -.-> runner
    executor -.-> planner["Planner and Ticket sources (later)"]
    planner -.-> runner
    runner["Agent runner (aim.runner)"] --> harnesses["Harness adapters (fakes only)"]
    runner --> environments["Environments and Sandboxes (fakes only)"]
    runner --> store["Record store (fakes only)"]
    classDef notBuilt fill:#fff3b0,stroke:#b08800,stroke-width:2px,stroke-dasharray:6 4
    class executor,planner,harnesses,environments,store notBuilt
```

The CLI and the REST server are separate commands, `aim` and `aim-server`, and
never import each other. Later they will also start the Executor, which
carries out a whole Plan. The Executor and the Planner reach the runner
through its interface too, like the front ends.

## The agent runner and its ports

The runner reaches everything that varies through four ports, and each port
can be filled by more than one adapter. Green is real, yellow a fake, and grey
with a dashed border not built yet.

```d2 alt="Callers use the agent runner, which uses four ports. Harness: ProcessHarness with fixture scripts, a fake, and later Claude Code, Codex and opencode. Environments: TempFolderEnvironments, a fake, and later Sandboxes. Record store: InMemoryRecordStore, a fake, and later SQLite. Clock: SystemClock, real, and FakeClock for tests."
# ELK keeps the ports in the order they are written
vars: {
  d2-config: {
    layout-engine: elk
  }
}
direction: down

callers: Callers {
  style.fill: "#FFFFFF"
  aim: aim
  server: aim-server
  executor: Executor (later) {style.stroke-dash: 4; style.fill: "#F2F2F2"; style.font-color: "#777777"}
}

runner: "Agent runner (aim.runner)\nuses these ports, never an adapter" {
  style.fill: "#E8EEFF"
  style.stroke: "#4A5FC1"
  style.stroke-width: 3
  style.font-size: 20
}

harness: "Harness port" {
  style.fill: "#FAFAFA"
  fake: "ProcessHarness\n+ fixture scripts" {style.fill: "#FFF3B0"}
  later: "Claude Code\nCodex\nopencode" {style.fill: "#F2F2F2"; style.stroke-dash: 4; style.font-color: "#777777"}
}
environments: "Environments port" {
  style.fill: "#FAFAFA"
  fake: TempFolderEnvironments {style.fill: "#FFF3B0"}
  later: "Sandbox: none, systemd,\ncontainer, VM" {style.fill: "#F2F2F2"; style.stroke-dash: 4; style.font-color: "#777777"}
}
records: "Record store port" {
  style.fill: "#FAFAFA"
  fake: InMemoryRecordStore {style.fill: "#FFF3B0"}
  later: SQLite {style.fill: "#F2F2F2"; style.stroke-dash: 4; style.font-color: "#777777"}
}
clock: "Clock port" {
  style.fill: "#FAFAFA"
  real: SystemClock {style.fill: "#D8F0D8"}
  fake: "FakeClock (tests)" {style.fill: "#FFF3B0"}
}

callers -> runner
runner -> harness
runner -> environments
runner -> records
runner -> clock
```

The adapters are in `aim.runner.adapters`. The fake harness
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
