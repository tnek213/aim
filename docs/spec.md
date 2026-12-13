# aim release 1 spec

aim runs AI coding agents as a workflow of tasks across your plans and hosts, and stops at gates where you decide. This spec says what release 1 does, clearly enough to cut the build into small PRs. Capitalized terms, such as Workflow, Run and Gate, are defined in [`GLOSSARY.md`](../GLOSSARY.md). Decisions that are hard to reverse are in [`docs/adr/`](adr/). Each section links the ticket where it was decided.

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

## Agents, Sessions and Turns

Each Agent plugs in as an in-process adapter that implements aim's own turn-based trait, not the Agent Client Protocol (see [ADR 0002](adr/0002-own-agent-adapter-trait-not-acp.md)). Release 1 ships adapters for Claude Code, Codex (`codex exec` and `resume`, not the experimental app-server) and opencode.

### The trait

- `start(prompt, Model)` returns the Agent's session id and an event stream. Then `resume(Session, message)`, `interrupt(Session)` and `stop(Session)`.
- Sending a message from the web UI is an interrupt followed by a resume, never an injection into a running Turn.
- `prepare_credentials(Plan)` gives the env vars and files for the Sandbox, and clears variables that would override the Plan's sign-in, such as a stray `ANTHROPIC_API_KEY`.
- `read_quota(Plan)` is optional and only called by Plans and Budgets.
- The adapter declares its login command and how to tell whether it is signed in (see Users, sign-in and secrets).
- The adapter names the folders that hold the Agent's session state, such as `~/.claude/projects`, `~/.codex/sessions` or the opencode database. They live in the Workspace, so they outlast the container.
- Adapters keep no memory of a Session. A stored Agent session id plus the Workspace is enough to resume.

### Events

One normalized set: Session started (with the Agent's session id), assistant text, tool call, tool result or file change, usage (tokens per Model), question asked, Turn ended (`done`, `failed` or `interrupted`), and error or retry. Every event also carries the Agent's raw JSON for the live view. Anything outside the set is shown raw and never interpreted.

### The prompt

aim builds a Task's first message the same way for every Agent: the Brief, its Verification, how to use `ask_user`, and the hand-off from the Tasks it needs. Adapters only deliver it. Sessions run with the repo's `AGENTS.md`, `CLAUDE.md`, hooks and project MCP servers, plus aim's `ask_user` tool.

### Questions

An Agent never prompts interactively. aim gives every Session an `ask_user` MCP tool, and a question is that tool call and nothing else. The tool does not block: it records the question, with an optional Quick answer, and tells the Agent to end its Turn. If the Agent keeps working, aim interrupts it. The question becomes a question Gate, and the answer comes back through `resume`.

### Permissions

Inside a Sandbox each Agent's own approval layer is off (`bypassPermissions`, `--dangerously-bypass-approvals-and-sandbox`, `--auto`). The Sandbox is the boundary. Sandbox off is covered in Sandboxes and Sandbox security.

### Done is a claim

A Turn that ends without a question claims the work is done, and Verification decides.

### Failed Turns

The adapter classifies a failed Turn as one of:

- `quota exhausted`: the Session waits for the quota to reset and resumes on the same Model, shown in the web UI. There is no Model switch in the middle of a Task in release 1.
- `transient`: retried with backoff.
- `auth failed` or `other`: the Task fails.

A Turn is interrupted after 60 minutes by default, which fails that attempt and counts as one of the Task's Verification retries.

### Models

A Model in a Task's list is an `agent:model` pair, passed to the Agent unchanged. Release 1 has no catalogue of Models.

### Codex credentials

Each Codex Session gets its own `CODEX_HOME` with `auth.json` symlinked to the Plan's file, which Codex locks and refreshes safely across processes. Several Codex Sessions per Plan can run at once. This holds for one Host and must be solved again for several.

### Silence alarm

aim raises its own alarm from the time since a Session's last event, with one idle threshold and a higher one while a tool call is open. Both can be changed per Task, and the alarm only shows in the web UI.

### Versions

Each adapter declares the Agent CLI version it was tested with and checks `--version` and capability flags at Session start. A mismatch warns but never blocks.

Decided in [Generic traits of an Agent](https://github.com/tnek213/aim/issues/8), with facts from [Headless CLI facts for Claude Code, Codex and opencode](https://github.com/tnek213/aim/issues/3) and [Codex auth.json sharing and SIGINT behaviour](https://github.com/tnek213/aim/issues/19).

## Verification and retries

Verification is defined in the Workflow before work on a Task begins. Release 1 has one kind, `commands`: shell commands run in the Task's Sandbox, passing when all exit 0. It also checks that the Task's `outputs` and `handover` files exist.

- When a Turn ends without a question, Verification runs and the Task is `verifying`.
- On a failure the logs go back to the same Session as a new Turn, up to `retries` times (default 2). After that the Task fails.
- A Turn that hits its time limit counts as one of those retries.
- A Task without Verification is done when its Agent says so, and the web UI marks it unverified.
- When Verification passes, the Agent writes the Task's Change message in a short final Turn (see Sources, landing and Forges).
- Every attempt's output is stored with the Run and shown at the review Gate, earlier attempts folded.

Model-judged checks are a later kind.

Decided in [What does a Workflow file look like?](https://github.com/tnek213/aim/issues/16) and [Generic traits of an Agent](https://github.com/tnek213/aim/issues/8).

## Plans, Budgets and Meters

### Binding

In release 1 the User links each Agent to exactly one Plan in the web UI, together with its Budget. A Model gets its Plan from its Agent, and Workflow files never name a Plan. The trait still allows one Plan for several Agents (a ChatGPT plan used by Codex and opencode) and several Plans per Agent later.

### Traits

- A Plan kind is an in-process adapter. A Plan reports Meters. A Meter has a kind, how much is used (a percentage, tokens or money), a time window, an optional reset time, and optionally the one Model it covers.
- A Budget is a rule over a Plan's Meters that answers Allow, Wait until a time, or Skip.
- A subscription Plan gets its Meters from its Agent's `read_quota`: Claude's `/usage`, Codex app-server rate limits, and opencode's usage endpoint. An API Plan (later) gets them from aim's own usage record and a price table, and a spend cap is just another Budget rule.

### The quota floor

Release 1's only Budget is a quota floor.

- By default it keeps 15% of every window free. The floor can be changed per window.
- A floor on a Meter that covers one Model, such as a weekly Opus limit, skips only that Model.
- Paid overage credits are never spent. Running on overage counts as below the floor, and the web UI warns when a reading shows overage is turned on for the account.

### When the Budget is checked

- Before the Model is chosen and before each Turn. aim takes the first Model in the Task's list whose Budget allows it. If a Plan falls below its floor during a Task, the Task waits for the reset after the current Turn.
- If no Model in the list is allowed, the Task waits until the earliest reset among its Models and then chooses again. The web UI shows why it waits and until when. Nothing fails.
- A Meter that can't be read counts as Skip, and the Plan shows "quota unknown". The next Model is used, and a Task with nothing else waits and retries the reading.
- The User can override for one Task until it ends: "continue below floor", or "use anyway" when the quota is unknown. Other Tasks still respect the Budget.

### Readings and the usage record

- Meters are read before each Model choice and each Turn, cached for 60 seconds, and updated from rate-limit events during a Session.
- `read_quota` runs in one utility Sandbox per Plan.
- aim keeps its own usage record (tokens per Turn, Session, Model and Plan) for every Plan, including subscriptions. It is for display and history now, and the source of Meters for API Plans later.

### Parallel use

Release 1 reserves no quota, so parallel Tasks may push a Plan past its floor together. Each Plan has an optional maximum number of Sessions at once, unset by default.

Decided in [Generic traits of a Plan and its Budget](https://github.com/tnek213/aim/issues/9), with facts from [Reading quota and token cost per Plan](https://github.com/tnek213/aim/issues/4) and [Subscription terms for automated use](https://github.com/tnek213/aim/issues/5).

## Sandboxes and Sandbox security

### Lifetime and Workspace

- One Sandbox per Task. All its Sessions, retries and its Verification share it, and parallel Tasks each get their own.
- The Task's state lives in its Workspace on the Host and outlives every container: its working copy of the Source and the Agent's session folders. The running container is disposable. It stops whenever the Task waits, at a Gate or for a quota reset, and is recreated on resume with the Workspace attached again.
- A Workspace is destroyed when its Run succeeds or the User abandons it. A failed Run keeps its Workspaces so it can resume. The web UI shows the disk they use.

### The trait

- A Sandbox kind is an in-process adapter with `prepare(Workspace, spec)`, `start()`, `exec(command, env, files)` returning a process with streams, `stop()` and `destroy(Workspace)`.
- The spec maps Host paths into the Sandbox, read-write or read-only, and carries limits (CPU, memory, disk, wall time) and a network policy. Each kind decides how to map paths, and refuses a spec it cannot enforce.
- Each kind declares capabilities: isolation (none, process or kernel), network control, resource limits and containers inside.
- Sandbox off is a kind of its own, `host`, with no isolation and the same trait, so the rest of aim never special-cases it.
- A Workflow never names a kind. aim matches a Task's required capabilities against the kinds its Host offers, and refuses the Run at start if none match.

### Release 1 kind

One container adapter that talks the Docker-compatible API, so it works with Docker and Podman. The docs recommend rootless Podman.

### Image

aim ships a base image with pinned Agent CLIs. A repo may name a Dockerfile `FROM` that base in its Workflow or `.aim/config.yaml`, which aim builds and caches. Otherwise the base image is used.

A repo Dockerfile is untrusted repo code. aim builds it in the same container engine with no secrets or Plan credentials, the default network policy and the same limits, and checks that it is `FROM` aim's base image. When it is new or has changed since the last approved build, the Run start form shows it, or its diff, for the User to confirm.

### Credentials and secrets

- The output of the Agent's `prepare_credentials` reaches the Sandbox as env vars through `exec` and as mounts. Credentials are read-only, except Plan files the Agent refreshes itself, such as Codex's `auth.json`. Nothing is baked into an image.
- A Task's named secrets reach the Session as env vars through `exec`. They are never written to the Workspace, an image or the Workflow, and are masked in transcripts and logs.
- The Forge token never enters a Sandbox. aim pushes and opens the PR from its own side.

### Network and limits

- Full egress by default. A Task, or the repo config, can ask for an allowlist: the Agent's own API hosts plus the hosts it lists, enforced by an aim egress proxy. Security comes mainly from keeping secrets out of the Sandbox, not from blocking the network.
- CPU and memory default to the Host's total divided by its slot count. There is no disk limit by default, since the engine can't enforce one on most filesystems.
- A Turn is interrupted after 60 minutes.
- Every limit can be overridden per Task.

### Sandbox off

The Session runs on the Host as aim's OS user, with the Workspace as its working directory. aim can't restrict it further, and the docs say plainly that what follows is a promise, not a boundary.

- Before it runs, a planning Turn in a normal isolated Sandbox lists what the Task will do on the Host.
- A Task with no `needs` gets its plan made at Run start, and the User approves it on the Run start form. A Task with `needs` gets its plan made once upstream is done, and the User approves it at a question Gate.
- The approval lasts for one Run. A resume asks again only if something the approval covered has changed.
- The approved plan goes into the Session's first message, and the Agent must use `ask_user` before doing anything outside it. aim records every command the Session runs, and the review Gate lists them against the plan.

### Utility Sandboxes

`read_quota` runs in one long-lived utility Sandbox per Plan, with the base image, the Plan's credentials and no Workspace. The Host needs no Agent CLIs, and the CLI version always matches the Sessions'. Agent sign-in runs there too.

Decided in [Generic traits of a Sandbox](https://github.com/tnek213/aim/issues/10) and [Sandbox security in release 1](https://github.com/tnek213/aim/issues/20).

## Hosts and Placement

### The trait

A Host is an in-process adapter that owns its Sandbox kinds and reports `sandbox_kinds()` with their capabilities, `capacity()`, `load()`, `cached()` and `available()`. It hides how aim reaches it. Release 1 has only the `local` kind, which talks to the local container engine. The remote transport is left for several Hosts.

### Capacity

A Host has a slot count: how many Sandboxes run on it at once. The default is half its CPUs, at least 1, and the User can change it in the web UI. Slots count only running Sandboxes, so a Task waiting at a Gate or for a quota reset holds none. Utility Sandboxes don't count.

### Placement

Placement takes a Task's required capabilities and the Hosts (their kinds, free slots, load and availability) and answers:

- **Place** on a Host with a kind.
- **Wait:** a Host matches but is full or unavailable. The web UI shows the Task as waiting for a Host, apart from waiting for a Budget.
- **Refuse:** no Host has a matching kind. Checked at Run start, before any Session.

If the container engine is down, the Host reports itself unavailable and Tasks wait. Ranking several Hosts comes later behind the same answer.

### Pinning

Once placed, a Task is pinned to its Host, because its Workspace lives there. Its Sessions, retries, Verification and every resume go back to that Host, and if the Host is unavailable the Task waits rather than moving.

### Cache

`cached()` reports built image digests and the Workspaces present. Release 1 uses it only to skip rebuilding an image.

### Release 1 setup

aim registers the machine it runs on as the single `local` Host at first start, with no setup step. The web UI shows its slots, load, Workspace disk use and availability, and lets an admin change the slot count.

Decided in [Generic traits of a Host and Placement](https://github.com/tnek213/aim/issues/11).

## Gates, Threads and Quick answers

### Kinds

- A **review Gate** is set in the Workflow after a Task (`review`, on by default) and opens once that Task's Verification passes.
- A **question Gate** opens when an Agent calls `ask_user`.

When Verification runs out of retries the Task fails, and no Gate opens for that. Parallel Tasks open independent Gates. Every Gate waits until the User decides, and aim never decides on the User's behalf.

### Extension points

Each has one implementation in release 1:

- **Position:** only after a Task. Before a Task comes later.
- **Decision source:** only the User. A timer giving a default decision may come later.
- **Panels** of the review Gate view: the diff, rendered Markdown, Verification logs and the final message, from one registry (see The web UI).

### Decisions at a review Gate

- **Approve:** the Task is done. Dependent Tasks start, or the Run lands after the last Gate. Approving with Review Threads still open is allowed after a warning, and they are recorded as left open.
- **Send back:** with an optional note. The Agent gets a new Turn, Verification runs again, then the same Gate reopens. Send back only reaches the Task the Gate follows.
- **Reject:** the Task's work is thrown away and the Run ends failed at this Task. Resuming starts the Task over from its base with a fresh Session. Abandoning a whole Run is a separate action.

### Threads

Every Thread has an Anchor: a range of lines on either side of the diff (so deleted lines can be commented on), a whole file or a directory. General remarks go in the send-back note.

- **Review Thread:** opened by the User. The Agent replies through an aim MCP tool next to `ask_user`. Only the User resolves it.
- **Explanation Thread:** opened by the Agent in any Turn to explain a choice it made. The User may reply, which makes the Thread open. Silence means accepted, and closing it without a reply gives no warning. It shows at the Task's next review Gate. If the Task has no review Gate, it is recorded as accepted in the Run history and listed in the PR description.

aim maps each Anchor through the diff between revisions. If the lines only moved, the Thread follows them. If they changed, or the file or directory is gone, the Thread is marked outdated, keeps its original snippet and stays open.

### The send-back hand-off

A send-back sends one message to the Agent: the note plus every open Thread, with its kind, file, side, lines, snippet, conversation and outdated flag. An Explanation Thread the User replied to counts as open. The same Session resumes. If the Budget skips its Model, a new Session on the next Model gets the same message plus the Brief. The Agent must reply to every open Thread, and any it skipped are flagged at the Gate.

### Question Gates

One question per `ask_user` call. The Gate shows the question, its Quick answer if any, and the Session's most recent events. While it waits the Sandbox stops and the Host slot is freed. The answer resumes the same Session and is final once sent. The User can also stop the Task from the Gate, which works like Reject.

### Quick answers

- The Agent can attach a Quick answer to any message it posts in a Thread, and to `ask_user`, through an optional `options` field: `{ multiple: false|true, items: [{ id, label }] }`. `multiple: false` is pick one, `true` is a checklist.
- The tool checks it: 2 to 10 items, unique ids, each label one line of plain text up to 80 characters. A bad one is refused with an error saying what to fix, so the Agent can correct it in the same Turn.
- Under the Agent's message: pick-one items as toggle buttons, checklist items as checkboxes, then the free-text box and Reply (Answer at a question Gate). Picking alone never posts.
- Free text is always allowed. The User sends a pick, a text or both. An empty checklist answer needs an explicit "None of these".
- A Thread answer stays editable until the send-back or the Gate's decision, then it is frozen in the history.
- Only the newest Agent message's Quick answer in a Thread is live. Older unanswered ones show greyed as superseded and are not sent back.
- Any pick in an Explanation Thread is a reply, so the Thread counts as open. No item has a special meaning to aim.
- The hand-off and the `ask_user` answer carry every item, marked chosen or not, then the free text. An unanswered Quick answer in a Review Thread goes back marked unanswered. One in an Explanation Thread is accepted by silence.

Decided in [How does a Gate behave in release 1?](https://github.com/tnek213/aim/issues/15) and [How do quick answers and checklists work in Threads?](https://github.com/tnek213/aim/issues/32).

## Sources, landing and Forges

aim is an executor: how work is broken into Tasks and Changes is the Workflow author's business. Landed history and PRs carry no aim metadata.

### Sources

Version control is not hard coded. A Source kind is an in-process adapter with operations to prepare a working copy in a Workspace, record a Change with a message, diff two versions (for review Gates and Anchors), reset to a version (for start over), `combine` versions, `re-base` (unused in release 1, kept for early start) and land the Run's work. Release 1 ships three kinds:

- `git`.
- `mercurial`, chosen to prove the trait is not shaped by git.
- `none`, a plain folder. aim keeps a private git repo inside the Workspace that the Agent never sees, so Changes, diffs, Anchors and reset still work.

Each User adds Sources in the web UI (kind, location and credentials), and Run start and the Fast path pick one. Workflow files are read from the Source's base version.

### How Task work combines

- A Task with no `needs` starts from the Run's base version. A Task with `needs` starts from the combination of the final versions of the Tasks it needs.
- At the end aim combines the final versions of the leaf Tasks (those no Task needs) into the Run's result.
- The Source kind does the combining: a merge for git and Mercurial, a three-way merge in the private git repo for `none`.
- When a Task's `needs` conflict, its Workspace starts in the conflicted state and its first message names the conflicting files and asks the Agent to resolve them first. The resolution is part of its work, checked by its Verification and shown at its review Gate.
- When the final combine conflicts, aim adds an implicit combine Task. It starts conflicted, uses the Workflow's default Models and Verification, and has a review Gate. It exists only when there is a conflict.

### Changes

- aim records one Change at the end of every Turn that changed files, with the Agent's final message as its message. The Brief tells Agents not to record Changes themselves, and any they make anyway are kept. These Turn Changes stay in aim and drive "since last revision" at review Gates.
- At landing each Task's work is squashed into one Change. Combine steps keep the Source kind's standard merge message.
- When a Task's Verification passes, its Agent writes the landed Change message in a short final Turn, following the repo's own conventions (recent history, contributing docs, Conventional Commits or plain English). The review Gate shows it and the User can edit it before Approve.
- A trailer naming the Model is a User or `.aim/config.yaml` setting, off by default.

### Landing

A Source kind declares whether its land **proposes** or **applies**. Nothing leaves the Host before landing, and the Run is `succeeded` once its work has landed.

- **Proposing** (a PR, or a pushed branch or bookmark the User merges elsewhere) happens automatically after the last Gate.
- **Applying** (writing into the User's folder, which is itself the merge) waits for the User to click Land in the web UI over the final diff.

Per kind in release 1:

- `git` with a Forge: push a Run branch `aim/<run-id>-<workflow>` and open a PR against the base branch.
- `git` without a Forge (an unknown remote or a local repo): push or create that branch only.
- `mercurial`: push a bookmark of the same name to the default path. No Forge in release 1.
- `none`: write the result into the folder after Land.

aim never rebases. Proposing kinds land against the version the Run started from, and the Forge shows any conflict. Applying kinds check whether files the Run changed were also changed in the folder since the Run started. If so, Land is blocked, the conflicting files are shown, and the User can start an implicit combine Task.

### PR text

With the last review Gate of the Run, an Agent drafts the PR title and body from the Briefs, final messages and landed Change messages, following the repo's PR template if any. It is short and human, with no robotic metadata, and links the Run only if aim's public URL is configured. The Gate shows the draft for the User to edit. If the Run has no review Gate, the PR opens as drafted. It opens ready for review, not as a draft PR.

### Forges

A Forge kind is an in-process adapter with `detect(remote URL)`, `open(branch, base, title, body)` returning a URL, and `status(proposal)` (open, merged or closed). The status shows in the web UI only and never changes the Run's state. Credentials are a token per Source, set by the User in the web UI, such as a fine-grained token for GitHub. Release 1 ships GitHub.

Decided in [Where does Run state live, and how does a Run resume?](https://github.com/tnek213/aim/issues/17) and [How does a Run's work land as a PR?](https://github.com/tnek213/aim/issues/18).

## Users, sign-in and secrets

Release 1 has one User, but ownership is built in from day one so several Users fit later without a migration.

### Ownership

- Plans, Sources, secrets and Runs carry an owning User. Tasks, Sessions, Gates, Threads and the usage record hang off a Run or a Plan.
- Workflows come from a Source and belong to its owner.
- Hosts belong to the aim instance, not to a User, so later Users share Host slots.

### Signing in

- The web UI always asks for a password. On first start a setup page creates the User. Sessions are cookies.
- aim listens on 127.0.0.1 by default, and the address is configurable.
- Users carry an admin flag. The User created on first start is admin and may change instance settings: Hosts, the listen address and the data directory. Release 1 has no page for adding Users.
- A forgotten password is reset on the Host with `aim user reset-password <name>`, a maintenance subcommand, not a CLI for Runs.
- Passkeys come later.

### Secrets at rest

Secrets, Forge tokens and other credentials stored in SQLite are encrypted with an instance key file (mode 0600) in the config directory, apart from the data directory, so a copied database or backup leaks nothing on its own. If the key is lost, aim still starts, marks every value it can't read, and the User enters them again. Runs and history are unaffected.

### Agent sign-in

- A Plan's Agent is signed in from the web UI. aim runs the Agent's own login command in a pseudo-terminal in the Plan's utility Sandbox and shows its output in a console on the page. The User answers the CLI's prompts in a field whose input goes to its stdin.
- Each Agent adapter declares its login command and how to tell whether it is signed in, so new Agents plug in easily.
- The console output is not kept after the login ends.
- Credentials live in `<data>/users/<user>/plans/<plan>/` and are mounted into that Plan's Sessions and its utility Sandbox.
- Importing existing credential files from the Host's home directory is offered as a shortcut.

### Named secrets

The User stores named secrets in the web UI, and a Task asks for them by name with `secrets:`. How they reach a Session is in Sandboxes and Sandbox security.

Decided in [How do Plans, Runs and secrets belong to a User in release 1?](https://github.com/tnek213/aim/issues/35) and [Sandbox security in release 1](https://github.com/tnek213/aim/issues/20).

## The web UI

The web UI is aim's only interface in release 1 and works in a phone browser. Notifications show in the web UI only. Two views are designed in prototypes. The other pages are designed in the build, each with a quick prototype if needed, following their look.

### Run overview

The Run overview comes first, and the details after, since the User often switches context. The prototype is on the throwaway branch [`prototype/run-overview`](https://github.com/tnek213/aim/tree/prototype/run-overview/prototype/run-overview).

- A header strip lists the User's Runs with how many Tasks need the User in each.
- A Run header shows the Workflow, the Source, how the Run lands and a count of Tasks per state.
- One row per Task in Workflow order. A lane graph on the left draws the dependencies, and an edge turns green once the needed Task is done.
- Each row shows the Task's name, state and a one-line detail: Agent, Model and Turn, how long a Gate has waited, why it failed, or what it waits for (its needs, a Host slot or a Budget).
- A time bar on the right shows when an Agent worked (solid) and how long the Task waited at a Gate (dashed), with a "now" line.
- Filters on top: All, Needs you, Running, Waiting and Done, each with a count.
- Clicking a row opens the Task.

### Task pages and the mini map

Every Task page has a side column that lists Before, This Task and After, two steps each way, with each Task's state, "+N earlier" or "+N later" when more lie beyond, and a link back to the Run overview. Siblings are not shown. At phone width the column is hidden, and the rail's Run button opens the same list as a sheet.

After a decision at a Gate (Approve, Send back, Reject or an answer to a question) the User lands on the Run overview.

### Review Gate view

The prototype is on the throwaway branch [`prototype/review-gate-view`](https://github.com/tnek213/aim/tree/prototype/review-gate-view/prototype/review-gate).

- Panels are icons on a rail down the left, which becomes a bottom bar at phone width.
- A top bar holds the Task name, the "All changes / Since last revision" toggle, a stepper through open Threads ("Thread 1 of 6") and a Decide button.
- Decide opens a drawer with Approve, Send back and Reject as cards that say what each leads to. Send back shows the note field and a preview of the exact hand-off message. Approve warns when Review Threads are still open. Reject asks for confirmation.
- The diff is side by side by default on a big screen and unified at phone width. The User can switch at any time, and the choice is remembered.
- The User starts a Thread by selecting one or more lines on either side, or on a file or directory. Threads show inline in the diff, and outdated ones at the top of their file with the original snippet.
- Panels: the diff, rendered Markdown (with a toggle to source), Verification logs (earlier attempts folded) and the final message with the editable Change message. They come from one registry (id, title, icon, badge, render), and the layout only reads that list, so a new panel needs no layout change.

### Pages designed in the build

The behaviour behind these pages is decided in the sections above:

- The Workflow list of a Source, with files that have errors and their errors.
- The Run start form (Inputs and the approvals gathered up front) and the Fast path form.
- The live Session view, with sending a message, stopping the Session and the silence alarm.
- The question Gate.
- The Host view: slots, load, Workspace disk use, availability and Tasks waiting for a Host.
- Settings: Plans with their Budgets, Meters and Agent sign-in, Sources with their Forge tokens, and named secrets.
- First start setup and sign-in.

Decided in [What does the review Gate view look like?](https://github.com/tnek213/aim/issues/26) and [What does the Run overview and its Task mini map look like?](https://github.com/tnek213/aim/issues/33).

## Stack and shipping

- **Backend:** Go (see [ADR 0003](adr/0003-go-backend.md)). HTTP from the standard library with its method and path routing, no web framework. Server-Sent Events push live updates to the browser, and plain HTTP POSTs carry steering, answers and stops. SQLite through a pure-Go driver, so the binary stays static.
- **Web UI:** a React, TypeScript and Vite single-page app, built with npm and embedded in the Go binary with `go:embed`. A dev flag proxies to the Vite dev server instead. Node is needed at build time only. The component library is chosen in the web UI work.
- **Types:** Go structs are the source of truth for API and event types, and the TypeScript types are generated from them (for example with tygo), checked in CI.
- **Tooling:** golangci-lint (govet, staticcheck, gosec, and depguard to enforce adapter boundaries), `go test -race`, native Go fuzzing, and the Go toolchain pinned in `go.mod`. The frontend uses vitest, oxlint, knip and dependency-cruiser.
- **Repo layout:** one repo with `backend/` and `frontend/` side by side, docs at the root, and a Makefile that local work and CI both call.
- **Shipping:** signed native binaries for Linux amd64, Linux arm64 and macOS arm64, and no container image, since aim needs the container engine's socket and the `host` Sandbox kind changes the Host. macOS is built in CI but not tested there. `go install` from source does not work, since the frontend must be built first.
- **Windows:** not in release 1. OS details (signals for interrupting a Turn, paths, symlinks and process control) stay behind the Host and Agent adapters to keep it open.

Decided in [Which tech stack does aim use?](https://github.com/tnek213/aim/issues/13).

## Project practices

aim follows bwtidy's practices, each sorted by when it arrives. Day one means the first PRs, with or before the first code. Release 1 means the first public, installable release.

### Day one

- `AGENTS.md` with Checks, "What a change brings along" and writing rules, in bwtidy's style.
- `CONTRIBUTING.md`, `SECURITY.md` (private vulnerability reporting) and `CODE_OF_CONDUCT.md`.
- Issue and PR templates.
- A CI workflow running tests and lint on every PR, plus markdownlint and Semgrep. CI is the first check before a human reviews.
- dependabot as soon as a dependency file exists.
- Docs laid out by Diátaxis (tutorial, how-to, reference and explanation) in `docs/`.

### Release 1

- The docs site built with zensical and published on GitHub Pages.
- Security checks: a ZAP baseline scan of the web UI, Trivy scans of the filesystem, dependencies and config, signed releases with provenance, an OpenSSF Scorecard workflow, and OpenSSF Best Practices at "passing".
- Native Go fuzzing of the Workflow file parser and the Agent event stream parsers.
- `ACCESSIBILITY.md` in bwtidy's style, targeting WCAG 2.2 AA and stating honestly what has and has not been checked.
- Pinned Agent CLI versions that aim is tested against, kept current by automation.

### README badges

Only for practices in place: CI from day one, and release, license, Scorecard and Best Practices from release 1. No container image badge, since aim ships no image.

### Later

- bwtidy's check that screenshots are current before a push.

Decided in [Which bwtidy practices aim adopts, and when](https://github.com/tnek213/aim/issues/6), with tools from [Which tech stack does aim use?](https://github.com/tnek213/aim/issues/13).
