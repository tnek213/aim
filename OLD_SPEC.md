# aim: the product spec before the restart

This is the spec of aim as it stood when the project was started over, at the
end of December 2026. It gathers what was decided in one place: the glossary,
the four ADRs and the release 1 spec of issue #49 (deleted). The repo as it
was on `main`, with its history, is on the branch
[`original`](https://github.com/tnek213/aim/tree/original). The linked closed
issues still hold the discussion behind each decision.

After the restart, the open issues (#49 and #52 to #112) and every branch
except `main` and `original` were deleted. References to them are marked
"(deleted)" and no longer link anywhere.

When this spec was written, the repo held only project files (community files,
issue and PR templates, CI with markdownlint and Semgrep, the Diátaxis docs
skeleton), the glossary and the ADRs. No product code had landed. A first build
ticket, the Go binary serving the embedded web UI (#52, deleted), was in
review as [PR #118](https://github.com/tnek213/aim/pull/118) (closed, its branch
deleted), and the build tickets were open (#52 to #112, deleted).

## Contents

- Glossary
- Lasting decisions (the ADRs)
- Release 1 spec: problem, solution, user stories, implementation decisions,
  testing, out of scope and notes

## Glossary

The words of the domain. Capitalized terms in the rest of this spec mean
what they mean here.

### Work

**Workflow**:
A definition of **Tasks**, how they depend on each other and where work waits at
**Gates**.
_Avoid_: Pipeline, DAG (as the name of the thing)

**Run**:
One execution of a **Workflow**.
_Avoid_: Job, execution

**Task**:
One unit of work defined in a **Workflow** and carried out in each **Run**, by
one **Agent** at a time.
_Avoid_: Node, step, job

**Brief**:
The instructions a **Task** gives its **Agent**, written in the **Workflow**.
_Avoid_: Prompt (for the written instructions), description

**Input**:
A value the **User** gives when starting a **Run**, declared by its
**Workflow**.
_Avoid_: Parameter, argument, variable

**Output**:
A file a **Task** declares it will produce, passed on to the **Tasks** that
depend on it, either in the **Source** or kept apart from it.
_Avoid_: Artifact, result

**Fast path**:
Starting a **Run** of one **Task** from the web UI, without a **Workflow** file.
_Avoid_: Quick task, ad-hoc run

**Gate**:
A point where work waits for a human decision, either set in a **Workflow** or
raised by an **Agent**'s question.
_Avoid_: Approval, checkpoint

**Verification**:
The check that decides whether a **Task**'s work is done, defined before work on
the **Task** begins.
_Avoid_: Verify step, test (for the general idea), validation

**Thread**:
A conversation at a **Gate** between the **User** and the **Agent**, tied to an
**Anchor**.
_Avoid_: Comment (for the whole conversation), discussion

**Review Thread**:
A **Thread** the **User** opens, which stays open until the **User** resolves
it.
_Avoid_: Review comment

**Explanation Thread**:
A **Thread** the **Agent** opens to explain a choice it made, accepted unless
the **User** answers it.
_Avoid_: Note, rationale

**Quick answer**:
A set of short replies an **Agent** offers with a message in a **Thread** or a
question, from which the **User** picks one or ticks several.
_Avoid_: Choice, option, button

**Anchor**:
The place in a given version that a **Thread** refers to: lines of code, a whole
file or a directory.
_Avoid_: Target, location

### Agents

**Agent**:
A CLI coding tool that can work on a **Task**, such as Claude Code, Codex or
opencode.
_Avoid_: Worker, bot, assistant

**Session**:
One running instance of an **Agent**, working on one **Task**.
_Avoid_: Agent (for the running instance), process

**Turn**:
One stretch of an **Agent**'s work in a **Session**, from a message until it
stops: done, asking a question, interrupted or failed.
_Avoid_: Step, round, iteration

**Model**:
A specific AI model an **Agent** uses, paid for through a **Plan**.
_Avoid_: Engine, LLM (as a name)

### Paying

**User**:
A person who coordinates their own work in aim, using only their own **Plans**.
_Avoid_: Tenant, team member, customer

**Plan**:
How the use of a **Model** is paid for, either a subscription with a quota or an
API account billed per token. A **Plan** belongs to exactly one **User**.
_Avoid_: Subscription (for the general idea), account, funding

**Budget**:
The rule on a **Plan** that decides when aim stops using it, such as a quota
floor or a spend cap.
_Avoid_: Limit, quota (for the rule itself)

**Meter**:
One measure of how much of a **Plan** is used over a window, such as the share
of a weekly quota or the tokens spent this month. A **Budget** decides from a
**Plan**'s **Meters**.
_Avoid_: Quota (for the measure), usage, gauge

### Running

**Sandbox**:
The isolation a **Session** runs in on a **Host**, such as a container or a VM.
A **Task** that must change the **Host** itself runs with the **Sandbox** off.
_Avoid_: Runtime, environment, container (for the general idea)

**Workspace**:
The files a **Task** works on and keeps between **Sessions**: its working copy
of the **Source** and the **Agent**'s session state, kept on the **Host**. A
**Sandbox** gives a **Session** access to a **Workspace**.
_Avoid_: Worktree, volume

**Host**:
A machine where **Sessions** run, such as one of your own computers or a cloud
VM.
_Avoid_: Worker, node, site

**Placement**:
The choice of **Host** for a **Task**, from the **Hosts** available and their
load.
_Avoid_: Scheduling

**Source**:
Where a **Run**'s project files come from and where its work goes back to, such
as a git or Mercurial repo or a plain folder.
_Avoid_: Repo (for the general idea), VCS, project

**Change**:
One recorded step of work with a message saying what it did, either a step of a
**Task**'s work in its **Workspace** or a **Task**'s work as it lands in the
**Source**.
_Avoid_: Commit (for the general idea), revision

**Land**:
To move a **Run**'s finished work back into its **Source**, either by proposing
it for the **User** to merge, such as a pull request, or by applying it directly
once the **User** agrees.
_Avoid_: Merge, deliver, ship

**Forge**:
The service that hosts a **Source** and its pull requests, for the kinds of
**Source** that have one.
_Avoid_: Git host, remote

## Lasting decisions

The ADRs recorded decisions that are hard to reverse.

### ADR 0001: Build aim from scratch

aim's core (Workflow, Run, Task, Gate, Placement and the plug-in traits for
Agent, Plan, Sandbox, Host and Forge) is written fresh, not built by forking or
extending an existing orchestrator. None of the nine projects in the
orchestrator survey (on the branch `research/orchestrator-survey`, deleted)
fits release 1 well enough to extend: none keeps Workflows as text files in the
User's repo, chooses a Model by quota floor or anchors Threads to code lines.
The closest are team or company platforms with database-defined workflows, and
the rest are tied to one Agent, TUI-first, built on the Claude Agent SDK, AGPL
or unlicensed.

#### Consequences

- Ordinary libraries are allowed and are chosen with the stack.
- The surveyed projects are a source of ideas only. No code is copied from any
  of them, whatever its license.

Decided in [Build aim or extend an existing
orchestrator?](https://github.com/tnek213/aim/issues/12).

### ADR 0002: aim's own Agent adapter trait, not the Agent Client Protocol

Each Agent plugs into aim as an in-process adapter module that implements aim's
own turn-based trait (start, resume, interrupt and stop, with a normalized event
set plus the raw JSON). The Agent Client Protocol (ACP) was the obvious
alternative, since it already describes how a client drives a coding agent. It
was ruled out because the Claude ACP adapter is built on the Claude Agent SDK,
which needs an API account, so it cannot carry release 1's use of the User's own
subscriptions.

#### Consequences

- aim talks to each Agent CLI directly (its streamed JSON events and resume
  flags), so every new Agent needs its own adapter.
- ACP stays possible later as one more Agent adapter, not as the trait itself.

Decided in
[Generic traits of an Agent](https://github.com/tnek213/aim/issues/8).

### ADR 0003: Go for the backend

aim's backend is written in Go, with the React web UI compiled into the same
binary. aim runs many Agent CLI processes at once, parses their streamed JSON
events, drives the Docker-compatible API and serves an MCP server, and Go suits
all of that: it handles many processes and streams well, has fuzzing built into
`go test` for the Workflow file and event parsers, has official Docker and MCP
SDKs, and builds to one static binary that is simple to install and sign.

#### Considered Options

- **Python**: bwtidy's stack, so its toolchain and practices would carry over
  directly. Rejected because shipping needs a Python environment, usually a
  container, and aim should run natively on the Host.
- **TypeScript (Node or Bun)**: one language from backend to UI, and the most
  common choice among the surveyed orchestrators. Rejected for its weaker
  fuzzing and a runtime to ship. The UI's types are generated from Go instead.
- **Rust**: the safest at runtime, but too slow to write and too hard to review
  in small PRs.

Decided in
[Which tech stack does aim use?](https://github.com/tnek213/aim/issues/13).

### ADR 0004: Version control behind a Source trait, with git, Mercurial and plain folders in release 1

aim does not hard code git. Preparing a working copy, recording a Change,
diffing, resetting, combining and landing all go through a Source trait, and
release 1 ships three kinds: `git`, `mercurial` and `none` (a plain folder). git
alone would have been simpler, since it is what almost every User and Forge
uses. Mercurial is in release 1 to prove the trait is not shaped by git. `none`
lets aim work on folders without version control: aim keeps a private git repo
inside the Workspace that the Agent never sees, so Changes, diffs, Anchors and
reset still work.

#### Consequences

- Nothing outside the Source adapters may call git directly, not even for diffs
  at a review Gate or for Anchors.
- Landing is either proposing (a PR, pushed branch or bookmark that the User
  merges) or applying (writing into a folder after the User clicks Land),
  declared by each kind.
- More kinds, such as Subversion or synced folders, plug in later without
  changing the core.

Decided in [Where does Run state live, and how does a Run
resume?](https://github.com/tnek213/aim/issues/17) and
[How does a Run's work land as a PR?](https://github.com/tnek213/aim/issues/18).

## Release 1 spec

The spec of release 1, from issue #49 (deleted). It was synthesized from the
[first-release map](https://github.com/tnek213/aim/issues/2), its closed
tickets and the decisions approved in PRs #36 to #48.

### Problem Statement

I use several AI coding Agents (Claude Code, Codex, opencode) on my own
subscription Plans. Today I drive each one by hand in a terminal: I write the
prompt, babysit the Session, watch my quota, copy results between Agents, check
the work myself and turn it into a PR. Real work is several steps (plan, build,
document), some of which could run in parallel, and each step needs my judgement
at the right moment, not all the time.

Existing orchestrators don't fit. They are team platforms with workflows kept in
a database, tied to one Agent, TUI-first, built on the Claude Agent SDK (which
needs an API account, not my subscription), or they don't let me review work
with comments on code lines before it moves on. None chooses a Model by how much
quota I have left, so I either burn my weekly limit or sit idle.

I want to hand a repeatable recipe of Tasks to my Agents, step away, and come
back only when a decision is mine to make, with my quota protected and nothing
landing in my repo without my approval.

### Solution

aim is a self-hosted, long-lived service with a web UI (usable from a phone
browser) that runs AI coding Agents as a Workflow of Tasks on the User's own
Plans and Host, and stops at Gates where the User decides.

- A Workflow is a YAML recipe kept in the User's own repo. Each Run fills in its
  Inputs from a web form. A one-Task Fast path needs no file.
- Each Task runs one Agent at a time in its own Sandbox (a container, or Sandbox
  off for Tasks that must change the Host), over a Workspace that outlives the
  container.
- Each Task lists Models in order of preference across Agents. aim takes the
  first whose Plan's Budget (a quota floor, 15% by default) allows it, and waits
  for quota resets rather than failing or spending overage.
- Verification commands decide when a Task is done, with retries that feed
  failures back to the Agent.
- Review Gates show the diff, Verification logs, rendered Markdown and the
  Change message. The User discusses in Threads anchored on lines, files and
  directories, with Quick answers, and approves, sends back or rejects. Agent
  questions become question Gates.
- The User can watch each Session live, send it a message, stop it and get an
  alarm when it goes silent.
- A Run's work lands as a PR on GitHub (or a pushed branch, a Mercurial
  bookmark, or files applied to a plain folder after the User clicks Land). The
  User merges, never aim.
- Runs survive aim crashes and resume when the User clicks Resume.

Release 1 is for one User on one Host, with Plans, Sources, secrets and Runs
already owned by a User, and traits ready for more Agents, Plans, Sandbox kinds,
Hosts, Sources and Forges.

### User Stories

#### Setup and sign-in

1. As a new User, I want aim to ship as one signed native binary for Linux
   (amd64, arm64) and macOS (arm64), so that I can install it without a
   container or a language runtime.
2. As a new User, I want a setup page on first start that creates my account
   with a password, so that the web UI is never open without sign-in.
3. As a User, I want aim to listen on 127.0.0.1 by default with a configurable
   address, so that it is not exposed on my network by accident.
4. As a User, I want to sign in with my password and stay signed in through a
   cookie, so that I don't type it on every page.
5. As the first User, I want to be admin, so that I can change instance settings
   such as Hosts, the listen address and the data directory.
6. As a User who forgot my password, I want to reset it on the Host with a
   maintenance subcommand, so that I can get back in without losing data.
7. As a User, I want aim to register the machine it runs on as the single
   `local` Host at first start, so that I need no Host setup step.
8. As a User, I want aim's data in `$XDG_DATA_HOME/aim` by default,
   configurable, so that it fits my system's conventions.

#### Plans, Budgets and Agent sign-in

1. As a User, I want to link each Agent to exactly one Plan with its Budget in
   the web UI, so that Workflow files never need to name a Plan.
2. As a User, I want to sign an Agent in from the web UI, through its own login
   command in a console on the page, so that I never need a shell on the Host to
   authenticate.
3. As a User, I want to answer the login CLI's prompts in a field that feeds its
   stdin, so that interactive logins work from the browser.
4. As a User, I want the login console's output discarded after login, so that
   tokens shown during login are not kept.
5. As a User, I want to import existing Agent credential files from my home
   directory as a shortcut, so that I can reuse a sign-in I already have.
6. As a User, I want each Plan's credentials kept apart per Plan, so that
   Sessions on one Plan never use another's sign-in.
7. As a User, I want to see each Plan's Meters (used share, window, reset time
   and the Model it covers), so that I know how much quota is left.
8. As a User, I want a quota floor that keeps 15% of every window free by
   default, changeable per window, so that aim never eats the quota I need for
   my own interactive work.
9. As a User, I want a floor on a Meter that covers one Model (such as a weekly
   Opus limit) to skip only that Model, so that other Models on the Plan stay
   usable.
10. As a User, I want aim never to spend paid overage credits, and to warn me
    when a reading shows overage is turned on, so that I am never billed by
    surprise.
11. As a User, I want a Plan whose Meter can't be read to show "quota unknown"
    and be skipped, so that aim never spends blind.
12. As a User, I want an optional maximum number of Sessions at once per Plan,
    so that parallel Tasks don't drain one Plan together.
13. As a User, I want aim to keep a usage record of tokens per Turn, Session,
    Model and Plan, so that I can see where my quota goes.

#### Sources and secrets

1. As a User, I want to add Sources in the web UI (kind, location and
   credentials), so that Runs and the Fast path can pick one.
2. As a User, I want git, Mercurial and plain-folder Sources, so that aim works
   with the projects I have, even without version control.
3. As a User, I want to give each GitHub Source its own token (such as a
   fine-grained token), so that aim has only the rights that Source needs.
4. As a User, I want to store named secrets in the web UI, so that a Task can
   ask for them by name.
5. As a User, I want secrets, Forge tokens and credentials encrypted at rest
   with an instance key file kept apart from the data directory, so that a
   copied database or backup leaks nothing.
6. As a User who lost the key file, I want aim to still start and mark the
   values it can't read, so that I only need to enter them again while my Runs
   and history stay intact.

#### Workflow files

1. As a Workflow author, I want each Workflow as a YAML file in
   `.aim/workflows/<name>.yaml` in my repo, so that recipes are versioned with
   the code they act on.
2. As a Workflow author, I want a published JSON Schema for Workflow files, so
   that my editor checks them as I type.
3. As a Workflow author, I want to declare text Inputs (optionally required or
   multiline) and use them in Briefs with `{{ inputs.<name> }}`, so that one
   recipe serves many Runs.
4. As a Workflow author, I want placeholders to be plain substitution with no
   conditionals or loops, so that a Brief reads the same as what the Agent gets.
5. As a Workflow author, I want to write a Brief inline or in a Markdown file
   next to the Workflow, so that long Briefs stay readable.
6. As a Workflow author, I want Tasks to declare `needs`, with Tasks that have
   no path between them running in parallel, so that I don't need a separate
   parallel block.
7. As a Workflow author, I want an ordered `agent:model` list at Workflow level
   and an optional replacement per Task, so that each Task uses the right Models
   in my order of preference.
8. As a Workflow author, I want to define `commands` Verification with a retry
   count (default 2), so that "done" is decided by checks, not by the Agent.
9. As a Workflow author, I want a review Gate after every Task by default, with
   `review: false` to skip one, so that the safe choice is the default.
10. As a Workflow author, I want to declare `outputs` that must appear in the
    Source, so that Verification fails when they are missing.
11. As a Workflow author, I want to declare `handover` files that pass to
    dependent Tasks without entering the Source, so that plans and notes don't
    pollute my repo.
12. As a Workflow author, I want a Task to ask for Sandbox capabilities (such as
    containers inside) instead of a Sandbox kind, so that my Workflow runs
    wherever a matching kind exists.
13. As a Workflow author, I want to mark a Task `sandbox: off` when it must
    change the Host, so that such Tasks are explicit and go through approval.
14. As a Workflow author, I want to name secrets, an egress allowlist and limit
    overrides per Task, so that each Task gets only what it needs.
15. As a Workflow author, I want to name a repo Dockerfile built `FROM` aim's
    base image, so that Sessions have my project's toolchain.
16. As a Workflow author, I want defaults to stack from my aim settings, through
    an optional repo `.aim/config.yaml`, the Workflow, then the Task, so that I
    set things once at the right level.
17. As a User, I want the web UI to list a Source's Workflows and show files
    with errors (unknown placeholder, unknown Task in `needs`, a cycle) with
    their errors, so that a broken file is visible and can't be started.
18. As a User, I want aim to read the Workflow from the Source's base version at
    Run start and keep that copy with the Run, so that editing the file mid-Run
    changes nothing for that Run.

#### Starting a Run

1. As a User, I want to start a Run by picking a Source and one of its
   Workflows, so that a recipe runs on that project.
2. As a User, I want the Run start form to show a field per Input, so that I
   fill in what the Workflow needs.
3. As a User, I want the Run start form to gather every approval that depends
   only on what is known at Run start, so that I answer up front and then can
   step away.
4. As a User, I want approvals that depend on a Task's work to wait until that
   work is done, so that I never answer questions that go stale.
5. As a User, I want a new or changed repo Dockerfile shown on the Run start
   form (or its diff) for me to confirm, so that untrusted repo code never
   builds unseen.
6. As a User, I want a Run refused at start when no Host offers a Sandbox kind
   matching a Task's capabilities, so that it fails before any quota is spent.
7. As a User, I want the Fast path: a form where I type a Brief and every other
   field starts from my defaults, so that a one-off Task needs no Workflow file.
8. As a User, I want the Fast path to run through the same machinery as any Run,
   so that it behaves identically.

#### Running Tasks

1. As a User, I want a Task with no `needs` to start from the Run's base
   version, and a Task with `needs` to start from the combination of the final
   versions it needs, so that each Task builds on the work before it.
2. As a User, I want a Task's first message to carry its Brief, its
   Verification, how to use `ask_user`, and the final messages, Outputs and
   handover locations of the Tasks it needs, so that every Agent starts with the
   same context.
3. As a User, I want Sessions to run with the repo's `AGENTS.md`, `CLAUDE.md`,
   hooks and project MCP servers, so that Agents follow my project's own rules.
4. As a User, I want a Task with conflicting `needs` to start in the conflicted
   state with the conflicting files named, so that its Agent resolves them as
   part of its checked and reviewed work.
5. As a User, I want each Task to take the first Model in its list whose Budget
   allows it, so that preferred Models are used while quota lasts.
6. As a User, I want a Task with no allowed Model to wait until the earliest
   reset among its Models and then choose again, with the reason and time shown,
   so that nothing fails just for lack of quota.
7. As a User, I want the Budget checked before each Turn, and a Task to wait for
   the reset after the current Turn when its Plan drops below the floor, so that
   a long Task can't overrun my floor.
8. As a User, I want to override the Budget for one Task until it ends
   ("continue below floor", or "use anyway" when quota is unknown), so that I
   can push an urgent Task through while other Tasks still respect the floor.
9. As a User, I want each Task's Sandbox and Workspace to be its own, so that
   parallel Tasks never step on each other.
10. As a User, I want a Task's container stopped whenever it waits (at a Gate or
    for a quota reset), freeing its Host slot, so that waiting work doesn't hold
    capacity.
11. As a User, I want a Host slot count (default half the CPUs, at least 1) that
    I can change, so that aim doesn't overload my machine.
12. As a User, I want a Task to wait for a Host slot when the Host is full or
    the container engine is down, shown apart from waiting for a Budget, so that
    I know why it isn't running.
13. As a User, I want a Task pinned to its Host once placed, so that its
    Workspace is always there for retries and resume.
14. As a User, I want Agent approvals turned off inside the Sandbox, so that
    Agents work unattended and the Sandbox is the boundary.
15. As a User, I want a Turn interrupted after 60 minutes by default, counting
    as a Verification retry, so that a stuck Agent can't run forever.
16. As a User, I want a failed Turn classified as quota exhausted (wait for
    reset, same Model), transient (retry with backoff), or auth failed or other
    (Task fails), so that aim reacts sensibly to each.
17. As a User, I want each Agent adapter to check the Agent CLI version and warn
    on a mismatch without blocking, so that CLI updates don't stop my work
    silently or loudly.
18. As a User, I want Verification to run when a Turn ends without a question,
    and its failure logs sent back to the same Session up to the retry count, so
    that the Agent fixes its own failures.
19. As a User, I want a Task without Verification marked unverified in the web
    UI, so that I know its "done" is only the Agent's claim.
20. As a User, I want Verification to check that `outputs` and `handover` files
    exist, so that missing deliverables fail the Task.
21. As a User, I want, when a Task fails, running Tasks to carry on to their end
    or their Gate and keep their work, no new Tasks to start, and the Run to
    fail once nothing runs, so that a failure wastes no finished work.

#### Watching and steering

1. As a User, I want a live event view per Session (assistant text, tool calls,
   results, file changes, usage, questions, errors), so that I can see what the
   Agent is doing.
2. As a User, I want events outside aim's normalized set shown raw, so that
   nothing an Agent emits is hidden.
3. As a User, I want to send a message to a running Session, so that I can steer
   it without waiting for a Gate.
4. As a User, I want to stop a Session, so that I can halt an Agent going the
   wrong way.
5. As a User, I want an alarm in the web UI when a Session has been silent too
   long, with a higher threshold while a tool call is open, adjustable per Task,
   so that I notice a stalled Agent.
6. As a User, I want notifications in the web UI, so that I see when something
   needs me.

#### Run overview

1. As a User, I want a header strip listing my Runs with how many Tasks need me
   in each, so that I can switch context quickly.
2. As a User, I want a Run header with the Workflow, the Source, how the Run
   lands and a count of Tasks per state, so that I see a Run's status at a
   glance.
3. As a User, I want one row per Task with a lane graph of dependencies whose
   edges turn green when the needed Task is done, so that I see the flow of
   work.
4. As a User, I want each row to show the Task's state and a one-line detail
   (Agent, Model and Turn, Gate wait time, why it failed, or what it waits for),
   so that I know what each Task is doing without opening it.
5. As a User, I want a time bar per Task showing Agent work (solid) and Gate
   waits (dashed) with a "now" line, so that I see where time goes, including my
   own delays.
6. As a User, I want filters for All, Needs you, Running, Waiting and Done with
   counts, so that I can find what needs me.
7. As a User, I want every Task page to show Before, This Task and After two
   steps each way, with a link back to the Run overview, so that I keep my
   bearings, and on a phone I want the same list as a sheet.
8. As a User, I want to land on the Run overview after deciding at a Gate, so
   that I see what to do next.
9. As a User, I want the web UI to work in a phone browser, so that I can decide
   Gates away from my desk.

#### Review Gates

1. As a User, I want a review Gate to open once a Task's Verification passes, so
   that I only review work that passes its checks.
2. As a User, I want parallel Tasks to open independent Gates, so that I can
   decide each on its own.
3. As a User, I want every Gate to wait until I decide, so that aim never
   decides for me.
4. As a reviewer, I want the diff side by side on a big screen and unified on a
   phone, switchable at any time with my choice remembered, so that I read diffs
   the way I like.
5. As a reviewer, I want an "All changes / Since last revision" toggle, so that
   after a send-back I review only what changed.
6. As a reviewer, I want panels for the diff, rendered Markdown (with a source
   toggle), Verification logs (earlier attempts folded) and the final message
   with the editable Change message, on a rail, so that everything I need to
   judge the Task is one click away.
7. As a reviewer, I want to start a Review Thread on a range of lines on either
   side of the diff, a whole file or a directory, so that I can comment exactly
   where the issue is, including on deleted lines.
8. As a reviewer, I want a stepper through open Threads, so that I don't miss
   any.
9. As a reviewer, I want the Agent to reply to my Review Threads, and only me to
   resolve them, so that I decide when a concern is settled.
10. As a reviewer, I want Explanation Threads in which the Agent explains a
    choice, accepted if I stay silent and opened by my reply, so that I see the
    Agent's reasoning without being forced to answer it.
11. As a reviewer, I want Threads to follow lines that only moved, and be marked
    outdated (keeping their original snippet and staying open) when the Anchor
    changed or is gone, so that comments stay meaningful across revisions.
12. As a reviewer, I want a Decide drawer with Approve, Send back and Reject as
    cards that say what each leads to, so that I know the consequences before I
    choose.
13. As a reviewer, I want Approve to warn when Review Threads are still open and
    record them as left open, so that I can approve consciously.
14. As a reviewer, I want Send back to take an optional note and preview the
    exact hand-off message, so that I know what the Agent will receive.
15. As a reviewer, I want a send-back to pass the note plus every open Thread
    (kind, file, side, lines, snippet, conversation and outdated flag) to the
    same Session, so that the Agent addresses all of it.
16. As a reviewer, I want any open Thread the Agent skipped flagged at the
    reopened Gate, so that nothing slips through.
17. As a reviewer, I want a send-back to continue on the next Model with the
    Brief added when the Budget skips the Session's Model, so that review isn't
    blocked on one Plan's quota.
18. As a reviewer, I want Reject (with confirmation) to throw away the Task's
    work and end the Run failed at that Task, so that a resume starts the Task
    over cleanly.
19. As a reviewer, I want to edit the Task's landed Change message at its Gate,
    so that history reads the way I want.

#### Questions and Quick answers

1. As a User, I want an Agent's question to become a question Gate showing the
   question, its Quick answer if any and the Session's recent events, so that I
   can answer with context.
2. As a User, I want the Sandbox stopped and the Host slot freed while a
   question Gate waits, so that a pending question holds no capacity.
3. As a User, I want my answer to resume the same Session and be final once
   sent, so that the Agent continues where it was.
4. As a User, I want to stop the Task from a question Gate, working like Reject,
   so that I can end a Task that went wrong.
5. As a User, I want Quick answers (pick one or checklist, 2 to 10 short items)
   on Agent Thread posts and questions, so that I can reply with a tap on my
   phone.
6. As a User, I want free text always allowed next to a Quick answer and an
   explicit "None of these" for an empty checklist, so that I am never boxed in
   by the Agent's options.
7. As a User, I want a Thread answer editable until the send-back or decision,
   and only the newest Quick answer in a Thread live, so that I can change my
   mind and stale options don't confuse.
8. As an Agent, I want a malformed Quick answer refused with an error saying
   what to fix, so that I can correct it in the same Turn.

#### Sandbox security

1. As a User, I want named secrets passed to a Session only as environment
   variables, never written to the Workspace, an image or the Workflow, and
   masked in transcripts and logs, so that secrets don't leak through aim's
   records.
2. As a User, I want the Forge token never inside a Sandbox, with aim pushing
   and opening the PR from its own side, so that an Agent can't misuse it.
3. As a User, I want full egress by default and an opt-in allowlist enforced by
   an aim egress proxy (the Agent's API hosts always allowed), so that I can
   lock down a Task when I need to.
4. As a User, I want CPU and memory per Sandbox to default to a fair share of
   the Host by slot count, overridable per Task, so that parallel Tasks share
   the machine.
5. As a User, I want a repo Dockerfile built with no secrets or credentials, the
   default network policy and the same limits, and checked to be `FROM` aim's
   base image, so that untrusted repo code is contained.
6. As a User, I want a Sandbox-off Task to first get a plan from a planning Turn
   in a normal Sandbox, approved by me on the Run start form (no `needs`) or at
   a question Gate (with `needs`), so that I know what it will do to my Host.
7. As a User, I want a Sandbox-off approval to last one Run and be asked again
   on resume only if what it covered changed, so that I am not asked twice for
   the same thing.
8. As a User, I want the approved plan in the Session's first message, the Agent
   required to ask before going outside it, and every command it ran listed
   against the plan at the review Gate, so that I can check it kept its promise.
9. As a User, I want the docs to say plainly that Sandbox off is a promise, not
   a boundary, so that I understand the risk.
10. As a User, I want a long-lived utility Sandbox per Plan for quota reading
    and Agent sign-in, so that my Host needs no Agent CLIs and their versions
    match the Sessions'.

#### Landing

1. As a User, I want aim to record one Change at the end of every Turn that
   changed files, so that review Gates can show "since last revision".
2. As a User, I want each Task's work squashed into one Change at landing, with
   a message the Agent writes in my repo's conventions, so that landed history
   is clean and reads like mine.
3. As a User, I want an optional trailer naming the Model, off by default, so
   that I choose whether history names it.
4. As a User, I want the final versions of the leaf Tasks combined into the
   Run's result, and an implicit combine Task (with a review Gate) added only
   when that combine conflicts, so that conflicts are resolved by an Agent and
   reviewed by me.
5. As a User with a git Source on GitHub, I want aim to push a Run branch and
   open a PR against the base branch automatically after the last Gate, so that
   my work arrives as a normal PR for me to merge.
6. As a User, I want the PR title and body drafted by an Agent from the Briefs,
   final messages and Change messages, following my PR template, editable at the
   last Gate, and opened ready for review, so that the PR reads like a human
   wrote it.
7. As a User, I want landed history and PRs to carry no aim metadata, and a Run
   link only if aim's public URL is configured, so that my project stands on its
   own.
8. As a User with a git Source without a Forge, I want the Run branch pushed or
   created only, so that I merge it my own way.
9. As a User with a Mercurial Source, I want a bookmark pushed to the default
   path, so that Mercurial projects land the same way.
10. As a User with a plain-folder Source, I want the result written into the
    folder only after I click Land over the final diff, so that nothing touches
    my files without my say.
11. As a User with a plain-folder Source, I want Land blocked and the
    conflicting files shown when the folder changed since the Run started, with
    an option to start an implicit combine Task, so that my own edits are never
    overwritten.
12. As a User, I want aim never to rebase, so that history and conflicts are
    handled the way I expect.
13. As a User, I want to see the PR's status (open, merged or closed) in the web
    UI without it changing the Run's state, so that I can follow it without aim
    pretending to own it.
14. As a User, I want nothing to leave the Host before landing, so that
    unapproved work never reaches a remote.
15. As a User, I want Explanation Threads of Tasks without a review Gate listed
    in the PR description, so that the Agent's reasoning still reaches me.

#### Resume, crashes and retention

1. As a User, I want a failed Run to resume only when I click Resume, using the
   Workflow copy and Inputs stored at Run start, so that resume is predictable.
2. As a User, I want done Tasks to stay done and, for each failed Task, a choice
   of Continue (default), Restart the Session or Start over, so that I pick how
   much to redo.
3. As a User, I want Verification retries to start from zero and the option to
   change a Task's Model list for this resume only, so that a resume gets a fair
   second chance.
4. As a User, I want aim to mark in-flight Turns interrupted at startup after a
   crash, stop their containers and resume their Agent sessions with a fixed
   message, shown in the Run's timeline, so that a crash costs me nothing.
5. As a User, I want a Task interrupted twice in a row without finishing a Turn
   to fail, so that a crash loop doesn't burn quota.
6. As a User, I want every Session's events (normalized and raw) and every
   Verification attempt stored with the Run, so that I can look back at what
   happened.
7. As a User, I want a Run's records, Threads and handover files kept until I
   delete the Run, with each Run's disk use shown, so that I control retention.
8. As a User, I want a Run's Workspaces destroyed when it succeeds or I abandon
   it, and kept while it is failed, so that disk is freed without losing
   resumable work.
9. As a User, I want to abandon a whole Run, so that I can give up on it
   explicitly.
10. As a User, I want deleting a Run never to touch what has landed, so that
    cleaning up aim is always safe.

#### Host view

1. As an admin, I want a Host view with slots, load, Workspace disk use,
   availability and Tasks waiting for a Host, so that I can see and tune
   capacity.

#### Project and contributors

1. As a contributor, I want `AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`,
   `CODE_OF_CONDUCT.md`, issue and PR templates, CI with tests and lint on every
   PR, and Diátaxis docs from day one, so that I can contribute safely from the
   first PR.
2. As a contributor, I want TypeScript types generated from Go and checked in
   CI, so that the UI and API never drift.
3. As a contributor, I want depguard to enforce adapter boundaries, so that
   nothing outside the Source adapters calls git and the core stays modular.
4. As an adapter author, I want each trait (Agent, Plan, Sandbox, Host, Source,
   Forge) to hold only what every kind shares, so that a new kind plugs in
   without changing the core.
5. As a prospective User, I want a docs site, signed releases with provenance,
   security scans, an OpenSSF Scorecard and Best Practices badge, and an honest
   `ACCESSIBILITY.md` at release 1, so that I can trust and install aim.

### Implementation Decisions

#### Principles (they override any section that seems to break them)

- The User stays in control: work waits at Gates, Agents never merge, nothing
  lands without the User's approval or own merge.
- Ask up front: the Run start form gathers every approval that depends only on
  the Inputs, the Workflow and the Source as it is at Run start. Anything
  depending on a Task's work waits until that work is done. A fixed rule, not an
  Agent's guess.
- Deterministic by default: process, order and checks are programmatic. Agents
  are used only where reasoning is needed.
- Modular: Agents, Plans, Sandboxes, Hosts, Sources and Forges each sit behind a
  small trait. Release 1 ships few kinds.
- One User, own Plans: a Plan belongs to exactly one User and is never shared or
  pooled.
- Losing aim's data never hurts the project: landed work carries no aim
  metadata.
- Public and installable.

#### Stack and shape (ADR 0003)

- Go backend: standard library HTTP with method and path routing, no web
  framework. Server-Sent Events for live updates, plain HTTP POSTs for steering,
  answers, decisions and stops. SQLite through a pure-Go driver so the binary
  stays static.
- React, TypeScript and Vite single-page app built with npm and embedded in the
  Go binary. A dev flag proxies to the Vite dev server. The component library is
  chosen in the web UI work.
- Go structs are the source of truth for API and event types. TypeScript types
  are generated from them and checked in CI.
- Tooling: golangci-lint (govet, staticcheck, gosec, depguard for adapter
  boundaries), race-enabled tests, native Go fuzzing, toolchain pinned.
  Frontend: vitest, oxlint, knip, dependency-cruiser.
- One repo with the backend and frontend side by side, docs at the root, and a
  Makefile that local work and CI both call.
- Signed native binaries for Linux amd64, Linux arm64 and macOS arm64. No
  container image (aim needs the engine socket, and the `host` kind changes the
  Host). macOS built but not tested in CI. No Windows, but OS details (signals,
  paths, symlinks, process control) stay behind the Host and Agent adapters.
- Built from scratch (ADR 0001): libraries allowed, no code copied from surveyed
  orchestrators.

#### Modules

- **Workflow loader:** parses and validates Workflow files and
  `.aim/config.yaml` against a published JSON Schema, applies default stacking
  (User, repo config, Workflow, Task), substitutes Inputs, and builds the
  implicit one-Task Workflow for the Fast path. Reports load errors per file.
  Fuzzed.
- **Run engine:** owns Run and Task state machines, the dependency graph,
  parallelism, Budget and Placement checks, Verification and retries, Gates,
  failure propagation, resume and crash recovery. Deterministic, with all
  outside effects through the traits below.
- **Store:** an interface over embedded SQLite in the data directory holding
  Users, Plans, Sources, Runs, Tasks, Sessions, Gates, Threads, the usage
  record, all Session events (normalized and raw), Verification output and
  handover files. Another database can replace it later.
- **Agent trait and adapters (ADR 0002):** in-process adapters for Claude Code,
  Codex (`codex exec` and resume, not app-server) and opencode.
- **Plan trait and the subscription Plan adapter, plus the Budget (quota
  floor).**
- **Sandbox trait with the container kind and the `host` kind.**
- **Host trait with the `local` kind, and Placement.**
- **Source trait (ADR 0004) with `git`, `mercurial` and `none`.**
- **Forge trait with GitHub.**
- **MCP server:** gives every Session `ask_user` and the Thread reply and
  Explanation Thread tools, validating Quick answers.
- **Egress proxy** for Tasks with an allowlist.
- **Secrets:** encryption at rest with the instance key file, masking in
  transcripts and logs.
- **Auth:** password sign-in, first-start setup, cookie sessions, admin flag,
  the reset-password maintenance subcommand.
- **HTTP + SSE API** that the web UI uses for everything.
- **Web UI.**

#### Workflow file contract

- YAML, `version: 1`, one file per Workflow at `.aim/workflows/<name>.yaml`. The
  file name is the Workflow's name. Keys use glossary words (`verification`, not
  `verify`).
- Workflow level: `version`, `inputs` (text only, each with optional `required`
  and `multiline`), `models` (ordered `agent:model` list), `image: { dockerfile
  }`, and defaults for `verification`, `review`, `network` and `limits`.
- `tasks` maps a Task id to a Task with: exactly one of `brief` or `brief_file`
  (relative to the Workflow file), `needs`, `models` (replaces, never merges),
  `verification: { kind: commands, run, retries }` (retries default 2), `review`
  (default true), `sandbox` (absent for the default isolated Sandbox, `off`, or
  `{ needs: [capability] }`), `outputs`, `handover`, `secrets`, `network: {
  allow }` and `limits`.
- Placeholders are `{{ inputs.<name> }}`, plain substitution.
- Load errors include an unknown placeholder, an unknown Task id in `needs` and
  a cycle. A file with errors is listed with them and cannot start.
- The optional repo `.aim/config.yaml` may set `models`, `verification`,
  `image`, `review`, `network`, `limits` and the Model trailer setting.
- A Workflow never names a Plan or a Sandbox kind.
- Handover: the Session writes to `/aim/handover`, each dependent Task reads
  them read-only at `/aim/from/<task>/`. Handover files are stored with the Run
  when their Task ends.

#### Run and Task state

- Run: `running`, `failed`, `succeeded` (its work has landed) or `abandoned`. A
  Run that only waits is `running`, with the reason shown.
- Task: `pending`, `waiting` (reason: Host slot, Budget or Gate), `running`,
  `verifying`, `done`, `failed` or `interrupted`.
- When a Task fails, running Tasks carry on to their end or Gate, no new Tasks
  start, and the Run fails once nothing is running.
- Resume: only on the User's click, from the stored Workflow copy and Inputs.
  Done Tasks stay. Per failed Task: Continue (new Turn saying why it failed,
  default), Restart the Session (fresh Session, same Workspace) or Start over
  (Workspace reset to the Task's start, new Session). Retries reset, and the
  Model list may be changed for this resume.
- Crash: at startup every Task with a Turn in flight is marked `interrupted`,
  its container stopped, and its stored Agent session resumed with a fixed "aim
  restarted, continue" message, shown in the timeline. Twice in a row without
  finishing a Turn fails the Task. aim never reattaches to running Agent
  processes.
- Workspaces live under the data directory per Run and Task, destroyed when the
  Run succeeds or is abandoned, kept while it is failed.
- Run records, events, Verification logs, Threads and handover files are kept
  until the User deletes the Run. No automatic retention in release 1.

#### Agent trait

- `start(prompt, Model)` returns the Agent's session id and an event stream.
  `resume(Session, message)`, `interrupt(Session)`, `stop(Session)`.
- Sending a message is interrupt then resume, never injection into a running
  Turn.
- `prepare_credentials(Plan)` returns env vars and files for the Sandbox and
  clears overriding variables (such as a stray `ANTHROPIC_API_KEY`).
- Optional `read_quota(Plan)`, called only by Plans and Budgets.
- The adapter declares its login command, how to tell whether it is signed in,
  the folders holding its session state (kept in the Workspace), and the CLI
  version it was tested with (checked at Session start, a mismatch warns but
  never blocks).
- Adapters keep no memory of a Session. A stored Agent session id plus the
  Workspace is enough to resume.
- Normalized events: Session started (with Agent session id), assistant text,
  tool call, tool result or file change, usage (tokens per Model), question
  asked, Turn ended (`done`, `failed`, `interrupted`), and error or retry. Each
  carries the raw JSON. Anything outside the set is shown raw, never
  interpreted.
- aim builds the first message identically for every Agent (Brief, Verification,
  how to use `ask_user`, hand-off from needed Tasks, conflict notice,
  Sandbox-off plan when relevant). Adapters only deliver it.
- Questions only through the `ask_user` MCP tool. It does not block: it records
  the question with an optional Quick answer and tells the Agent to end its
  Turn. aim interrupts an Agent that keeps working.
- Agent approvals are off inside the Sandbox (`bypassPermissions`,
  `--dangerously-bypass-approvals-and-sandbox`, `--auto`).
- A Turn ending without a question claims done, and Verification decides.
- Failed Turn classes: `quota exhausted` (wait for reset, same Model, no
  mid-Task Model switch), `transient` (retry with backoff), `auth failed` or
  `other` (Task fails). Turns are interrupted after 60 minutes by default, which
  counts as a Verification retry.
- A Model is an `agent:model` pair passed unchanged. No Model catalogue.
- Codex: each Session gets its own `CODEX_HOME` with `auth.json` symlinked to
  the Plan's single file, so several Codex Sessions per Plan run safely on one
  Host. A SIGINT ends a `codex exec` Turn with no end event and exit code 1, and
  the adapter must map that to `interrupted`.
- Silence alarm computed by aim from time since last event, with an idle
  threshold and a higher one while a tool call is open, both adjustable per
  Task, shown in the web UI only.

#### Plans, Budgets and Meters

- One Plan per Agent per User in release 1, linked in the web UI with its
  Budget. The trait still allows one Plan for several Agents and several Plans
  per Agent later.
- A Plan kind is an in-process adapter that reports Meters. A Meter has a kind,
  usage (percentage, tokens or money), a window, an optional reset time and
  optionally the one Model it covers.
- A Budget is a rule over Meters answering Allow, Wait until a time, or Skip.
- Subscription Plans read Meters through the Agent's `read_quota` (Claude
  `/usage`, Codex app-server rate limits, opencode usage endpoint), run in the
  Plan's utility Sandbox.
- The quota floor: 15% of every window by default, changeable per window. A
  Model-specific Meter skips only that Model. Overage is never spent and counts
  as below the floor, with a warning when overage is on.
- Checked before choosing a Model and before each Turn. First allowed Model
  wins. If none, wait until the earliest reset and choose again. Below floor
  mid-Task, wait for reset after the current Turn.
- An unreadable Meter means Skip and "quota unknown". A Task with no other Model
  waits and retries the reading.
- Per-Task overrides until the Task ends: "continue below floor" and "use
  anyway".
- Readings are cached for 60 seconds and updated from rate-limit events during a
  Session.
- The usage record (tokens per Turn, Session, Model and Plan) is kept for every
  Plan.
- No quota reservation. Optional maximum Sessions at once per Plan, unset by
  default.

#### Sandbox trait

- One Sandbox per Task, shared by all its Sessions, retries and Verification.
  The container is disposable and stops whenever the Task waits. The Workspace
  (working copy plus Agent session folders) lives on the Host and outlives it.
- Operations: `prepare(Workspace, spec)`, `start()`, `exec(command, env, files)`
  returning a process with streams, `stop()`, `destroy(Workspace)`.
- The spec maps Host paths read-write or read-only and carries limits (CPU,
  memory, disk, wall time) and a network policy. A kind refuses a spec it cannot
  enforce.
- Kinds declare capabilities: isolation (none, process or kernel), network
  control, resource limits, containers inside. Tasks ask for capabilities, aim
  matches them against the Host's kinds, and refuses the Run at start if none
  match.
- Release 1 kinds: one container adapter over the Docker-compatible API (Docker
  or Podman, rootless Podman recommended), and `host` (Sandbox off) with no
  isolation through the same trait.
- aim ships a base image with pinned Agent CLIs. A repo Dockerfile must be
  `FROM` it, is built and cached by aim in the same engine with no secrets or
  credentials, the default network policy and the same limits, and is confirmed
  on the Run start form when new or changed since the last approved build.
- Credentials reach the Sandbox as env vars through `exec` and as mounts,
  read-only except Plan files the Agent refreshes itself (such as Codex's
  `auth.json`). Nothing is baked into images.
- Named secrets reach the Session as env vars through `exec` only, and are
  masked in transcripts and logs. The Forge token never enters a Sandbox.
- Full egress by default. An opt-in allowlist goes through an aim egress proxy,
  always allowing the Agent's own API hosts.
- CPU and memory default to the Host's total divided by its slot count. No disk
  limit by default. Every limit overridable per Task.
- Sandbox off: runs as aim's OS user with the Workspace as working directory. A
  planning Turn in an isolated Sandbox produces a plan, approved on the Run
  start form (Task without `needs`) or at a question Gate (Task with `needs`).
  The approval lasts one Run and is asked again on resume only if what it
  covered changed. The plan goes into the first message, the Agent must use
  `ask_user` before going outside it, aim records every command run, and the
  review Gate lists them against the plan.
- Utility Sandboxes: one long-lived per Plan, base image, the Plan's
  credentials, no Workspace, used for `read_quota` and Agent sign-in. They don't
  count against Host slots.

#### Host trait and Placement

- A Host is an in-process adapter owning its Sandbox kinds, reporting
  `sandbox_kinds()` with capabilities, `capacity()`, `load()`, `cached()` and
  `available()`, and hiding how aim reaches it. Release 1 has only `local`,
  auto-registered at first start.
- Capacity is a slot count of running Sandboxes, default half the CPUs and at
  least 1, changeable by an admin. Waiting Tasks hold no slot.
- Placement answers Place (Host and kind), Wait (a Host matches but is full or
  unavailable) or Refuse (no matching kind, checked at Run start).
- A container engine that is down makes the Host unavailable and Tasks wait.
- A placed Task is pinned to its Host for all its Sessions, retries,
  Verification and resumes.
- `cached()` reports built image digests and present Workspaces. Release 1 uses
  it only to skip rebuilding an image.

#### Gates, Threads and Quick answers

- Review Gates follow a Task (`review`, default on) and open once Verification
  passes. Question Gates open on `ask_user`. Running out of Verification retries
  fails the Task and opens no Gate. Parallel Tasks open independent Gates. Every
  Gate waits for the User.
- Extension points with one implementation each: position (after a Task only),
  decision source (the User only), and review Gate panels from one registry (id,
  title, icon, badge, render).
- Approve: the Task is done, dependents start or the Run lands after the last
  Gate. Open Review Threads allowed after a warning, recorded as left open.
- Send back: optional note, new Turn, Verification again, the same Gate reopens.
  Only reaches the Task the Gate follows.
- Reject: work thrown away, the Run ends failed at this Task. Resume starts the
  Task over from its base with a fresh Session. Abandoning a Run is a separate
  action.
- Anchors: a line range on either side of the diff, a whole file or a directory.
  Anchors are mapped through the diff between revisions (via the Source trait):
  moved lines are followed, changed or removed ones mark the Thread outdated,
  keeping its snippet and staying open.
- Review Thread: opened by the User, the Agent replies through an MCP tool next
  to `ask_user`, only the User resolves.
- Explanation Thread: opened by the Agent in any Turn. A User reply makes it
  open. Silence means accepted, closing without reply gives no warning. Shown at
  the Task's next review Gate. Without a review Gate it is recorded accepted in
  the Run history and listed in the PR description.
- Send-back hand-off: one message with the note plus every open Thread (kind,
  file, side, lines, snippet, conversation, outdated flag). The same Session
  resumes. If the Budget skips its Model, a new Session on the next Model gets
  the same message plus the Brief. Skipped Threads are flagged at the Gate.
- Question Gate: one question per `ask_user` call, shows the question, its Quick
  answer and recent events. The Sandbox stops and the slot frees while it waits.
  The answer resumes the same Session and is final once sent. Stopping the Task
  from it works like Reject.
- Quick answer shape: an optional `options` field `{ multiple: false|true,
  items: [{ id, label }] }` on every Agent Thread post and on `ask_user`.
  Validation: 2 to 10 items, unique ids, each label one line of plain text up to
  80 characters. A bad one is refused with an error saying what to fix.
- Quick answer behaviour: pick-one items as toggle buttons, checklist items as
  checkboxes, then free text and Reply (Answer at a question Gate). Picking
  alone never posts. Free text always allowed. An empty checklist answer needs
  explicit "None of these". Thread answers are editable until send-back or
  decision, then frozen. Only the newest Agent message's Quick answer in a
  Thread is live, older unanswered ones show as superseded and are not sent. Any
  pick in an Explanation Thread is a reply. The hand-off and `ask_user` answer
  carry every item marked chosen or not, then the free text. An unanswered Quick
  answer in a Review Thread is sent as unanswered, one in an Explanation Thread
  is accepted by silence.

#### Source trait, landing and Forge (ADR 0004)

- Source operations: prepare a working copy in a Workspace, record a Change with
  a message, diff two versions, reset to a version, `combine` versions,
  `re-base` (unused in release 1) and land. Nothing outside the Source adapters
  calls git, including review diffs and Anchors.
- Kinds: `git`, `mercurial` (to prove the trait isn't git-shaped), and `none` (a
  plain folder, with a private git repo inside the Workspace the Agent never
  sees).
- Sources are added per User in the web UI. Workflow files are read from the
  Source's base version.
- Combining: a Task with no `needs` starts from the Run's base version, one with
  `needs` from the combination of their final versions. Leaf Tasks' final
  versions are combined into the Run's result. git and Mercurial merge, `none`
  does a three-way merge in its private repo. A conflict in `needs` starts the
  Task conflicted with the files named in its first message. A conflict in the
  final combine adds an implicit combine Task (conflicted start, the Workflow's
  default Models and Verification, a review Gate), existing only when there is a
  conflict.
- Changes: one recorded at the end of every Turn that changed files, with the
  Agent's final message, kept in aim to drive "since last revision". Agent-made
  Changes are kept. At landing each Task's work is squashed into one Change,
  combine steps keep the standard merge message. When Verification passes, the
  Agent writes the landed Change message in a short final Turn following the
  repo's conventions, editable at the review Gate. A Model trailer is a User or
  repo config setting, off by default.
- A Source kind declares whether land proposes or applies. Nothing leaves the
  Host before landing. The Run is `succeeded` once landed.
- Proposing happens automatically after the last Gate. Applying waits for the
  User's Land click over the final diff.
- `git` with a Forge: push a Run branch `aim/<run-id>-<workflow>` and open a PR
  against the base branch. `git` without a Forge: push or create that branch
  only. `mercurial`: push a bookmark of the same name to the default path.
  `none`: write into the folder after Land.
- Never rebase. Proposing kinds land against the Run's start version and the
  Forge shows conflicts. Applying kinds check whether files the Run changed were
  also changed in the folder since the Run started, and block Land showing the
  conflicting files, with an option to start an implicit combine Task.
- PR text: drafted by an Agent with the last review Gate from the Briefs, final
  messages and landed Change messages, following the repo's PR template. Short
  and human, no robotic metadata, a Run link only if a public URL is configured.
  Editable at the Gate. Opened as drafted if the Run has no review Gate. Opened
  ready for review, not as a draft PR.
- Forge trait: `detect(remote URL)`, `open(branch, base, title, body)` returning
  a URL, `status(proposal)` (open, merged, closed). Status is shown only and
  never changes Run state. A token per Source. Release 1 ships GitHub.

#### Users, sign-in and secrets

- Plans, Sources, secrets and Runs carry an owning User. Tasks, Sessions, Gates,
  Threads and the usage record hang off a Run or Plan. Workflows belong to their
  Source's owner. Hosts belong to the instance.
- Password sign-in always, first-start setup page, cookie sessions, listen on
  127.0.0.1 by default. An admin flag, the first User is admin and may change
  Hosts, listen address and data directory. No page for adding Users. Password
  reset through a maintenance subcommand on the Host (not a Run CLI). Passkeys
  later.
- Secrets, Forge tokens and credentials in SQLite are encrypted with an instance
  key file (mode 0600) in the config directory, apart from the data directory. A
  lost key marks unreadable values for re-entry without affecting Runs.
- Agent sign-in runs the adapter's login command in a pseudo-terminal in the
  Plan's utility Sandbox, streamed to a page console with stdin from a field.
  Output is not kept. Credentials live under the data directory per User and
  Plan and are mounted into that Plan's Sessions and utility Sandbox. Importing
  credential files from the Host's home directory is offered.

#### Web UI

- The only interface in release 1, usable in a phone browser, with notifications
  in the web UI only.
- Run overview (prototype on throwaway branch `prototype/run-overview`, deleted,
  variant C): header strip of the User's Runs with "needs you" counts, a Run
  header (Workflow, Source, how it lands, Tasks per state), one row per Task in
  Workflow order with a lane graph (edges turn green when the needed Task is
  done), state and one-line detail, a time bar (Agent work solid, Gate wait
  dashed, a "now" line), and filters All, Needs you, Running, Waiting, Done with
  counts. Clicking a row opens the Task.
- Task pages: a side column with Before, This Task and After, two steps each
  way, "+N earlier" or "+N later", no siblings, a link to the overview. At phone
  width it is a sheet from the rail's Run button. After any Gate decision the
  User lands on the Run overview.
- Review Gate view (prototype on throwaway branch `prototype/review-gate-view`,
  deleted, variant C): panel icons on a left rail (a bottom bar on phones), a
  top bar with the Task name, the "All changes / Since last revision" toggle, an
  open-Thread stepper and Decide. The Decide drawer holds Approve, Send back
  (note plus exact hand-off preview) and Reject (confirmation) as cards. Diff
  side by side by default on big screens, unified on phones, switchable and
  remembered. Threads started on selected lines on either side, a file or a
  directory, shown inline, outdated ones at the top of their file with the
  original snippet. Panels from one registry, and the layout only reads that
  list.
- Pages designed in the build, each with a quick prototype if needed, following
  the two prototyped views: the Workflow list with load errors, the Run start
  form and Fast path form, the live Session view (send a message, stop, silence
  alarm), the question Gate, the Host view, Settings (Plans with Budgets, Meters
  and Agent sign-in, Sources with Forge tokens, named secrets), first-start
  setup and sign-in.

#### Project practices

- Day one: `AGENTS.md` (Checks, "What a change brings along", writing rules, in
  bwtidy's style), `CONTRIBUTING.md`, `SECURITY.md` with private vulnerability
  reporting, `CODE_OF_CONDUCT.md`, issue and PR templates, CI with tests and
  lint plus markdownlint and Semgrep on every PR, dependabot once a dependency
  file exists, Diátaxis docs layout.
- Release 1: a zensical docs site on GitHub Pages, a ZAP baseline scan of the
  web UI, Trivy scans, signed releases with provenance, an OpenSSF Scorecard
  workflow, OpenSSF Best Practices at "passing", native fuzzing of the Workflow
  parser and Agent event parsers, `ACCESSIBILITY.md` targeting WCAG 2.2 AA
  stating honestly what was checked, pinned Agent CLI versions kept current by
  automation.
- README badges only for practices in place: CI from day one, then release,
  license, Scorecard and Best Practices. No container image badge.
- Later: bwtidy's check that screenshots are current before a push.
- Building: small PRs (2 to 5 minutes to review), one open at a time, a
  cross-model review before the human sees it. Agents never merge.

### Testing Decisions

A good test exercises external behaviour through a seam and would survive a
rewrite of the internals. Tests assert what the User or an adapter caller
observes (API responses, SSE events, stored Run history, files landed in a
Source), never internal function calls or private state. Prefer the highest seam
that can express the behaviour, and add a lower one only where the outside world
must be exercised for real.

#### Seam 1: the HTTP + SSE API (the main seam)

- Most behaviour is tested by starting a whole aim in-process with a temporary
  data directory and SQLite store and the real Run engine, then driving it only
  through the HTTP API and reading SSE events, as the web UI does.
- Outside effects are replaced by fake adapters registered through the same
  traits as real ones: a fake Agent that plays scripted event streams
  (questions, failures by class, Thread replies, Explanation Threads, Quick
  answers), a fake Plan with scripted Meters and reset times, a fake Host and
  Sandbox with controllable slots and availability, and a fake Forge recording
  what was opened.
- Sources are real: `git`, `mercurial` and `none` on temporary directories, so
  landing, combining, conflicts and Anchors are tested against real version
  control.
- Covers: Workflow listing and load errors, Run start and the ask-up-front
  approvals, the Fast path, Task ordering and parallelism, Budget choice,
  waiting and overrides, Placement answers, Verification and retries, failure
  propagation, review and question Gates and every decision, Threads (anchoring,
  outdated marking, send-back hand-off), Quick answer validation and hand-off,
  Sandbox-off approval flow, landing per Source kind, PR text, resume choices,
  crash recovery (restart the in-process aim over the same store), retention and
  deletion, sign-in, ownership and secret masking.
- A clock the tests control drives Budget resets, Turn time limits and the
  silence alarm.

#### Seam 2: one contract suite per adapter trait

- Each trait (Agent, Plan, Sandbox, Host, Source, Forge) gets one shared
  contract suite that every kind must pass, so a new kind is checked by running
  the suite against it. The fakes used in seam 1 pass the same suites, which
  keeps them honest.
- Agent adapters: recorded event streams from the real Claude Code, Codex and
  opencode CLIs as fixtures, checked against the normalized event set and
  failure classes, plus native Go fuzzing of the event stream parsers. The Codex
  SIGINT case (no end event, exit code 1) is a fixture.
- Sandbox container kind: run against a real Docker or Podman engine in CI,
  including path mapping, read-only mounts, limits, network policy and refusing
  specs it can't enforce.
- Source kinds: real git, Mercurial and plain folders, covering record, diff,
  reset, combine with and without conflicts, and land.
- Forge GitHub kind: against an HTTP fake of the GitHub API.
- Workflow loader: the JSON Schema and parser fuzzed with native Go fuzzing,
  with table tests of load errors.

#### Seam 3: web UI component tests

- vitest component tests of the views, with the API mocked from the generated
  TypeScript types, covering what the User sees and can do: the Run overview
  filters and rows, the Task mini map, the review Gate view (diff modes, Thread
  creation on lines, files and directories, the Thread stepper, the Decide
  drawer and hand-off preview), Quick answer controls and the question Gate.

#### Prior art

- None in aim yet, since no code exists. The first PR (the walking skeleton)
  sets the pattern for seam 1. bwtidy (tnek213/bwtidy) is the model for CI
  checks and project practices.

### Out of Scope

These are deferred past release 1, kept only so release 1 doesn't block them:

- API account Plans with token and cost caps.
- Several Hosts and Placement across them: a remote transport, moving
  Workspaces, sharing Codex credentials across Hosts.
- More Sandbox kinds (VMs, LXC, a locked-down directory).
- Several Users on one instance and a page for adding Users. Passkeys.
- A CLI for Runs, push notifications, native Windows support.
- Switching Model in the middle of a Task, automatic escalation when a Session
  stalls.
- Gates before a Task, sending back to an earlier Task, timed Gate decisions,
  starting Tasks early before a Gate (the Source `re-base` operation exists but
  is unused).
- More Anchor kinds: Markdown sections, paths, URLs and diagram elements.
- A Flow view of a Task's changes in execution order with a diagram, and
  Agent-drawn diagrams in a configurable set of syntaxes (Kroki, Mermaid,
  PlantUML, Graphviz).
- A Workflow editor in the web UI, and a skill that helps shape Workflows into
  good Change sets.
- aim checking in with the User when a Task grows large.
- A follow-up Run fed by PR comments.
- Sandbox-off approval per Workflow version instead of per Run.
- Other Forges, and a policy for skill packs inside Tasks.
- Model-judged Verification kinds.
- Automatic retention rules for Runs.
- Quota reservation across parallel Tasks.
- A Model catalogue.
- Non-text Inputs, conditionals or loops in Briefs.
- Disk limits on Sandboxes by default.
- bwtidy's screenshot-currency check.

### Further Notes

- Build starts with a walking skeleton: one Run of one Task, one Agent and one
  Gate in the web UI, landing as a PR. Build tickets come from `/to-tickets`.
- Issue #49 (deleted) replaced an earlier `docs/spec.md` as the release 1 spec.
  It was meant as a snapshot, disposable once release 1 shipped. Lasting
  decisions lived in `GLOSSARY.md` and `docs/adr/` (both copied into this spec):
  a decision that turned out wrong was to be fixed by a PR to the glossary or by
  a new ADR replacing the old one.
- Facts behind the decisions, from the research tickets:
  - Running unmodified Claude Code, Codex or opencode headless on one's own
    subscription is allowed, and several Sessions at once on one User's
    subscription is treated as normal use (the maintainer's decision). Anything
    serving others, or built on the Claude Agent SDK, needs an API account
    ([#5](https://github.com/tnek213/aim/issues/5)).
  - Subscription quota is readable only through each Agent's own CLI or server,
    partly experimental. Tokens per Session come in each Agent's events. API
    billing data lags too much for choosing Models, so API Budgets must count
    tokens themselves ([#4](https://github.com/tnek213/aim/issues/4)).
  - All three Agents can stream JSON events, resume a session, run without
    prompts and sign in non-interactively in a container. opencode V2 breaks V1
    paths and flags ([#3](https://github.com/tnek213/aim/issues/3)).
  - Per-Session copies of Codex `auth.json` are unsafe, a shared symlinked file
    is safe ([#19](https://github.com/tnek213/aim/issues/19)).
- Decision tickets, for detail beyond this spec: release scope
  [#7](https://github.com/tnek213/aim/issues/7), build vs extend
  [#12](https://github.com/tnek213/aim/issues/12), practices
  [#6](https://github.com/tnek213/aim/issues/6), Agent
  [#8](https://github.com/tnek213/aim/issues/8), Plan and Budget
  [#9](https://github.com/tnek213/aim/issues/9), Sandbox
  [#10](https://github.com/tnek213/aim/issues/10), Host and Placement
  [#11](https://github.com/tnek213/aim/issues/11), stack
  [#13](https://github.com/tnek213/aim/issues/13), Gates
  [#15](https://github.com/tnek213/aim/issues/15), Workflow file
  [#16](https://github.com/tnek213/aim/issues/16), Run state and resume
  [#17](https://github.com/tnek213/aim/issues/17), landing
  [#18](https://github.com/tnek213/aim/issues/18), Sandbox security
  [#20](https://github.com/tnek213/aim/issues/20), review Gate view
  [#26](https://github.com/tnek213/aim/issues/26), Quick answers
  [#32](https://github.com/tnek213/aim/issues/32), Run overview
  [#33](https://github.com/tnek213/aim/issues/33), ownership and sign-in
  [#35](https://github.com/tnek213/aim/issues/35).
- The orchestrator survey (on the branch `research/orchestrator-survey`,
  deleted) is a source of ideas for the web UI pages designed in the build.
  Ideas only, no copied code.
