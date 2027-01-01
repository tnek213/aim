# Architecture

AIM is built from [**Components**](glossary.md): parts with one job that the
rest of AIM uses only through their interface. Each one reaches what varies,
such as a [**Harness**](glossary.md) or the database, through ports that
adapters fill in (ADR 0011). In code a component is one Python package.

## Components

A web UI, [**Users**](glossary.md) with sign-in and sharing, the
[**Executor**](glossary.md) and the [**Planner**](glossary.md) are not built
yet. The runner's adapters exist only as fakes so far: no real harness,
[**Sandbox**](glossary.md) or database, which will be SQLite. The colors follow
[the diagram conventions](writing-docs.md#what-shapes-and-colors-mean).

```d2 alt="The CLI and the REST server use the agent runner. Later a web UI will use the REST server, both commands will use Users, and they will start the Executor, which uses the runner and the Planner. The runner reaches harness adapters with Quota, Environments and the Record store, which are only fakes so far, and the Record store will use SQLite. The web UI, Users, the Executor and the Planner are not built yet."
vars: {
  d2-config: {
    layout-engine: elk
  }
}
classes: {
  exists: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; bold: false}}
  focus: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; stroke-width: 3; bold: true}}
  fake: {style: {fill: "#FFF3B0"; stroke: "#B08800"; bold: false}}
  later: {style: {fill: "#F2F2F2"; stroke: "#999999"; stroke-dash: 4; font-color: "#666666"; bold: false}}
  group: {style: {fill: "#FAFAFA"; stroke: "#BBBBBB"}}
  not-yet: {style: {stroke: "#999999"; stroke-dash: 4}}
}
direction: right

web: "Web UI (later)" {class: later}
cli: "aim (aim.cli)" {class: exists}
api: "aim-server (aim.api)" {class: exists}
users: "Users (later)" {class: later}
executor: "Executor (later)" {class: later}
planner: "Planner and Ticket sources (later)" {class: later}
runner: "Agent runner (aim.runner)" {class: focus}
harnesses: "Harness adapters and Quota (fakes only)" {class: fake}
environments: "Environments and Sandboxes (fakes only)" {class: fake}
store: "Record store (fakes only, later SQLite)" {class: fake}

web -> api {class: not-yet}
cli -> users {class: not-yet}
api -> users {class: not-yet}
cli -> runner
api -> runner
cli -> executor {class: not-yet}
api -> executor {class: not-yet}
executor -> runner {class: not-yet}
executor -> planner {class: not-yet}
planner -> runner {class: not-yet}
runner -> harnesses
runner -> environments
runner -> store
```

The CLI and the REST server are separate commands, `aim` and `aim-server`, and
never import each other. Later they will also start the Executor, which carries
out a whole [**Plan**](glossary.md). The Executor and the Planner reach the
runner through its interface too, like the front ends.

## The agent runner and its ports

The runner reaches everything that varies through four ports, and each port
can be filled by more than one adapter.

```d2 alt="Callers use the agent runner, which uses four ports. Harness: ProcessHarness with fixture scripts, a fake, and later Claude Code, Codex and opencode. Environments: TempFolderEnvironments, a fake, and later Sandboxes. Record store: InMemoryRecordStore, a fake, and later SQLite. Clock: SystemClock, real, and FakeClock for tests."
vars: {
  d2-config: {
    layout-engine: elk
  }
}
classes: {
  exists: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; bold: false}}
  focus: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; stroke-width: 3; bold: true}}
  fake: {style: {fill: "#FFF3B0"; stroke: "#B08800"; bold: false}}
  later: {style: {fill: "#F2F2F2"; stroke: "#999999"; stroke-dash: 4; font-color: "#666666"; bold: false}}
  group: {style: {fill: "#FAFAFA"; stroke: "#BBBBBB"}}
  not-yet: {style: {stroke: "#999999"; stroke-dash: 4}}
}
direction: down

callers: Callers {
  class: group
  aim: aim {class: exists}
  server: aim-server {class: exists}
  executor: "Executor (later)" {class: later}
}

runner: "Agent runner (aim.runner)\nuses these ports, never an adapter" {class: focus}

harness: "Harness port" {
  class: group
  fake: "ProcessHarness\n+ fixture scripts" {class: fake}
  later: "Claude Code\nCodex\nopencode" {class: later}
}
environments: "Environments port" {
  class: group
  fake: TempFolderEnvironments {class: fake}
  later: "Sandbox: none, systemd,\ncontainer, VM" {class: later}
}
records: "Record store port" {
  class: group
  fake: InMemoryRecordStore {class: fake}
  later: "SQLite" {class: later}
}
clock: "Clock port" {
  class: group
  real: SystemClock {class: exists}
  fake: "FakeClock (tests)" {class: fake}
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

The runner builds only one path: one [**Agent setup**](glossary.md), one
[**Attempt**](glossary.md), done. Every other path raises `PathNotBuilt`, which
names the outcome it will return and the ADR that decides it, and ends the
[**Task run**](glossary.md) as errored. Each has a test in
`tests/runner/test_paths_not_built.py`, marked as an expected failure until a
ticket builds it. `TODO(skeleton)` comments mark everything else left out:

```sh
grep -rn "TODO(skeleton)" src
```
