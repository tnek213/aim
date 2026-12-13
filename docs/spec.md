# aim release 1 spec

aim runs AI coding agents as a workflow of tasks across your plans and hosts, and stops at gates where you decide. This spec says what release 1 does, clearly enough to cut the build into small PRs. Capitalized terms, such as Workflow, Run and Gate, are defined in [`GLOSSARY.md`](../GLOSSARY.md). Decisions that are hard to reverse are in [`docs/adr/`](adr/). Each section links the ticket where it was decided.

Sections arrive one PR at a time. Those not written yet are listed under [Sections to come](#sections-to-come).

## Principles

These hold for every part of aim. When a later section seems to break one, the principle wins and the section is wrong.

- **The User stays in control.** Work waits at Gates until the User decides. Agents never merge, and nothing lands in a Source without the User's approval or the User's own merge.
- **Ask up front.** The Run start form gathers every approval and question that depends only on what is known at Run start: the Inputs, the Workflow and the Source as it is now. Anything that depends on a Task's work waits until that work is done, so the User's time is not spent on answers that go stale. This is a fixed rule, not an Agent's guess.
- **Deterministic by default.** Process, order and checks are programmatic wherever possible. Agents are used only where reasoning is needed.
- **Modular.** Agents, Plans, Sandboxes, Hosts, Sources and Forges each sit behind a small trait that holds only what every kind has in common, so a new kind plugs in without changing the core. Release 1 ships few kinds, but the traits are ready for more.
- **One User, own Plans.** A User coordinates their own work with their own Plans. A Plan belongs to exactly one User and is never shared or pooled. One aim instance may serve several Users later, but aim is not a team collaboration tool.
- **Losing aim's data never hurts the project.** What lands in a Source or on a Forge stands on its own, with no aim metadata and no dependence on aim's store.
- **Public and installable.** aim is released publicly, documented and installable by anyone.

Decided in [What is in aim's first release?](https://github.com/tnek213/aim/issues/7), [How does a Run's work land as a PR?](https://github.com/tnek213/aim/issues/18) and [Sandbox security in release 1](https://github.com/tnek213/aim/issues/20), and in the notes of the [first-release map](https://github.com/tnek213/aim/issues/2).

## Scope

Release 1 runs small real Workflows of a few Tasks, good enough for daily work, for one User on one Host. It is a self-hosted, long-lived service with a web UI that also works in a phone browser.

**In release 1**

- **Agents:** Claude Code, Codex and opencode, driven headless.
- **Plans:** subscriptions, each with a Budget that is a quota floor. Each Task lists Models in order of preference, across Agents, and aim takes the first whose Plan its Budget allows.
- **Running:** one Host, the machine aim runs on. One container kind of Sandbox, plus Sandbox off for Tasks that change the Host.
- **Workflows:** text files in the User's repo. Dependencies between Tasks, parallel Tasks, Verification with retries, and resuming a failed Run. The Fast path starts a one-Task Run from the web UI without a Workflow file.
- **Gates:** review Gates after a Task and question Gates when an Agent asks. The User sees the diff, Verification logs and rendered Markdown, discusses in Threads on lines, files and directories, and approves, sends back or rejects.
- **Steering:** a live event view per Session, sending a message, stopping a Session, and an alarm when a Session goes silent.
- **Sources and landing:** git, Mercurial and plain folders. Work lands as a PR on GitHub, a pushed branch or bookmark, or applied to a folder once the User clicks Land. The User merges, never aim.
- **Users:** one User, but Plans, Sources, secrets and Runs already belong to a User so several Users fit later.
- **Notifications:** in the web UI only.
- **Platforms:** Linux (amd64 and arm64) and macOS (arm64).

The traits for Agents, Plans, Sandboxes, Hosts, Sources and Forges are designed for more kinds than release 1 ships.

**North star (later releases)**

These are not built in release 1. They are listed so release 1 does not block them.

- API account Plans with token and cost caps.
- Several Hosts and Placement across them: a remote transport, moving Workspaces, sharing Codex credentials across Hosts.
- More Sandbox kinds, such as VMs, LXC or a locked-down directory.
- Several Users on one instance.
- A CLI, push notifications and native Windows support.
- Switching Model in the middle of a Task, and automatic escalation when a Session stalls.
- Gates before a Task, sending back to an earlier Task, timed Gate decisions, and starting Tasks early before a Gate.
- More Anchor kinds: Markdown sections, paths, URLs and diagram elements.
- A Flow view of a Task's changes in execution order, with a diagram of how the parts connect.
- Agent-drawn diagrams in a configurable set of syntaxes, such as Kroki, Mermaid, PlantUML or Graphviz.
- A Workflow editor in the web UI, and a skill that helps shape Workflows into good Change sets.
- aim checking in with the User when a Task grows large.
- A follow-up Run fed by PR comments.
- Sandbox-off approval per Workflow version instead of per Run.
- Other Forges, and a policy for skill packs inside Tasks.

Decided in [What is in aim's first release?](https://github.com/tnek213/aim/issues/7) and refined by the later tickets on the [first-release map](https://github.com/tnek213/aim/issues/2).

## Workflow files

A Workflow is a reusable recipe, not a one-off plan. Each Run of it starts with Inputs the User fills in on the web UI.

### The file

- YAML with `version: 1`, one file per Workflow at `.aim/workflows/<name>.yaml`. The file name is the Workflow's name, and a repo may have several.
- aim publishes a JSON Schema so editors check the file as it is written.
- Keys use the glossary's words, such as `verification`, not `verify`.
- aim reads the file from the Source's base version at Run start and keeps that copy with the Run. Editing the file during a Run changes nothing for that Run.
- A file with errors is listed in the web UI with its errors and cannot be started. Errors include an unknown placeholder, an unknown Task id in `needs` and a cycle.

### Workflow-level keys

- `version`: always `1` in release 1.
- `inputs`: the Inputs, text only in release 1, each with optional `required` and `multiline`. They become fields on the Run start form.
- `models`: the default Model list, as `agent:model` in order of preference.
- `image: { dockerfile: <path> }`: an optional repo Dockerfile, built `FROM` aim's base image (see Sandboxes).
- Defaults for the Task keys `verification`, `review`, `network` and `limits`.

### Task keys

`tasks` is a map from Task id to Task.

- **Brief:** exactly one of `brief:` (inline text) or `brief_file:` (a Markdown file, relative to the Workflow file). A Brief uses Inputs through `{{ inputs.<name> }}`, plain substitution with no conditionals or loops.
- **`needs: [ids]`:** the Tasks this one depends on. Tasks with no path between them run in parallel, so there is no separate parallel block.
- **`models`:** replaces the Workflow's list for this Task, with no merging. A Workflow never names a Plan, since a Model gets its Plan from its Agent.
- **`verification`:** `{ kind: commands, run: [...], retries: N }`. See Verification and retries. A Task without Verification is done when its Agent says so, and the web UI marks it unverified.
- **`review`:** whether a review Gate follows the Task, `true` by default.
- **`sandbox`:** nothing for the default isolated Sandbox, `off` for a Task that changes the Host, or `{ needs: [<capability>] }`, such as `containers-inside`. A Task asks for capabilities, never for a Sandbox kind.
- **`outputs: [paths]`:** files in the Source the Task must produce.
- **`handover: [paths]`:** files for the Tasks that need this one, which must not go into the Source. The Session writes them to `/aim/handover`, and each dependent Task reads them read-only at `/aim/from/<task>/`. Verification checks that both `outputs` and `handover` files exist.
- **`secrets: [names]`:** named secrets of the User, passed to the Session as environment variables.
- **`network: { allow: [hosts] }`:** an opt-in egress allowlist. The Agent's own API hosts are always allowed.
- **`limits`:** overrides for CPU, memory and the 60 minute Turn limit.

### Defaults

Defaults stack from lowest to highest priority: the User's settings in aim, an optional repo `.aim/config.yaml` (`models`, `verification`, `image`, `review`, `network`, `limits`), the Workflow, then the Task.

### Between Tasks

Besides the code, a Task's first message carries the final message of each Task it `needs`, the list of their Outputs and where their handover files are. How their work combines is in Sources, landing and Forges.

When a Task fails, Tasks already running carry on to their end or their Gate and keep their work for resume. No new Tasks start, and the Run fails once nothing is running.

### Fast path

The Fast path builds an implicit one-Task Workflow from a web UI form. The User types a Brief, and every other field starts from the defaults and can be changed. It runs through the same code with no special case.

### Example

```yaml
# .aim/workflows/feature.yaml
version: 1
inputs:
  goal: { required: true, multiline: true }
image: { dockerfile: .aim/Dockerfile }
models: [claude:opus, codex:gpt-5.5]
tasks:
  plan:
    brief: |
      Plan this: {{ inputs.goal }}
    handover: [plan.md]
  build:
    needs: [plan]
    brief_file: briefs/build.md
    models: [codex:gpt-5.5, claude:sonnet]
    secrets: [NPM_TOKEN]
    verification:
      kind: commands
      run: [make lint, make test]
      retries: 2
  docs:
    needs: [plan]
    brief: Update the user docs to match /aim/from/plan/plan.md.
    review: false
```

Decided in [What does a Workflow file look like?](https://github.com/tnek213/aim/issues/16), with `handover` from [Where does Run state live, and how does a Run resume?](https://github.com/tnek213/aim/issues/17) and `secrets`, `network` and `limits` from [Sandbox security in release 1](https://github.com/tnek213/aim/issues/20).

## Runs

### Starting a Run

The User starts a Run from the web UI by picking a Source and one of its Workflows, or by using the Fast path. The Run start form has a field for each Input and gathers every approval that depends only on what is known at Run start, such as a Sandbox-off plan for a Task with no `needs` or a new or changed repo Dockerfile. aim stores the Workflow copy and the Inputs with the Run.

### States

- **Run:** `running`, `failed`, `succeeded` (its work has landed) or `abandoned`. A Run that only waits is `running`, and the web UI shows why it waits.
- **Task:** `pending`, `waiting` (with a reason: a Host slot, a Budget or a Gate), `running`, `verifying`, `done`, `failed` or `interrupted`.

### Resume

A failed Run resumes only when the User clicks Resume. It uses the Workflow copy and Inputs stored at Run start, never a fresh read of the file, so a changed Workflow means a new Run. Tasks that are `done` stay done with their work untouched. Failed Tasks and Tasks that never started run from there, each on its pinned Host, and may wait for a free slot. For each failed Task the User picks one of:

- **Continue** the same Session with a new Turn that says why it failed. This is the default.
- **Restart the Session:** a fresh Session over the same Workspace, keeping its files.
- **Start over:** reset the Workspace to where the Task began and open a new Session, like a Gate's Reject.

Verification retries count from zero again, and the User may change the Task's Model list for this resume only.

### When aim restarts or crashes

Waiting Tasks come back unchanged from the store. At startup, every Task whose Turn was in flight is marked `interrupted`, its container is stopped, and aim resumes its stored Agent session with a fixed "aim restarted, continue" message. Each restart shows in the Run's timeline. A Task interrupted twice in a row without finishing a Turn fails instead of looping. aim never reattaches to running Agent processes.

### The store

- aim keeps its records (Users, Plans, Sources, Runs, Tasks, Sessions, Gates, Threads and the usage record) in an embedded SQLite file in its data directory, `$XDG_DATA_HOME/aim` by default and configurable. The store sits behind an interface, so another database can come later.
- Every Session's events, normalized and raw, and the output of every Verification attempt are stored there too. The Agent's own session folders in the Workspace are used only to resume, never as history.
- Handover files are stored with the Run when their Task ends.
- Workspaces live at `<data>/workspaces/<run>/<task>`.

### What is kept

A Run's record, events, Verification logs, Threads and handover files are kept after it succeeds or is abandoned, until the User deletes the Run in the web UI. The web UI shows the disk each Run uses. Automatic retention rules come later. Deleting a Run never touches what has landed in the Source or on a Forge.

Decided in [Where does Run state live, and how does a Run resume?](https://github.com/tnek213/aim/issues/17), with the Run start form from [Sandbox security in release 1](https://github.com/tnek213/aim/issues/20).

## Sections to come

1. Agents, Sessions and Turns
2. Verification and retries
3. Plans, Budgets and Meters
4. Sandboxes and Sandbox security
5. Hosts and Placement
6. Gates, Threads and Quick answers
7. Sources, landing and Forges
8. Users, sign-in and secrets
9. The web UI
10. Stack and shipping
11. Project practices
