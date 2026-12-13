# aim

aim runs AI coding agents as a workflow of tasks across your plans and hosts,
and stops at gates where you decide.

## Work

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

## Agents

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

## Paying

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

## Running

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
