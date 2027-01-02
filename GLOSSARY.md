# AIM

AIM (AI Management) runs AI coding agents on tasks and stops where a human
must decide.

## People

**User**:
A person who signs in to AIM. Each user has their own **Accounts**, **Agent
setups**, **Ticket sources** and **Plans**. **Hosts** and **Environment
setups** may be shared between users.
_Avoid_: Member, customer

## Agents

**Agent**:
A third-party AI coding tool, started by AIM to carry out work. Never an AIM
process.

**Harness**:
The program around a model that AIM starts and talks to, such as Claude Code,
Codex or opencode. It runs the model with its own tools and code, which read
files, run commands and gather what the model needs. A running harness is an
**Agent**. Not every harness runs on every operating system.
_Avoid_: Tool, client

**Provider**:
Who serves the model an **Agent** uses, such as Anthropic or OpenAI. One
**Harness** may work with several providers.
_Avoid_: Vendor

**Account**:
One subscription or API key with a **Provider**. Several **Agent setups** can
share an account, and with it its **Quota**.
_Avoid_: Credentials, key

**Account kind**:
Whether an **Account** is a subscription or an API paid per use.
_Avoid_: Billing

**Agent setup**:
One complete choice of **Harness**, **Account**, model and effort, where the
model has one. The **Account** gives the **Provider** and the **Account
kind**. The set of available agent setups changes over time.
_Avoid_: Agent config, profile

**Quota**:
How much use an **Account** has left, when that resets, and what use costs.
Other work spends it too, so a value is only true when it is read, and it is
read again when it matters.

## Work

**Ticket**:
An item in an outside tracker, such as a GitHub issue or a Vikunja todo, where
a human describes work to be done. Before it can be planned it must be
plainly work for **Agents**, not for a human, and state its goal and
acceptance criteria, what it depends on and its **Requirements**, each at
least as "none" to show it was considered.
_Avoid_: Issue, todo, work item

**Ticket source**:
Where AIM reads **Tickets** from, such as a GitHub repository or a Vikunja
project.
_Avoid_: Tracker, backlog

**Plan**:
The **Tickets** chosen for one effort, each made a **Task**, with what each
waits for and the **Planner**'s choices for every task. Agents can carry it
out to the end without a human, and the **Executor** does.
_Avoid_: Workflow, schedule

**Task**:
What AIM makes of one **Ticket** in a **Plan**: its **Instructions**, its
**Requirements**, its **Limits** and, in priority order, the **Agent setups**
that can do it, each with an **Estimate**. It is done through one or more
**Task runs**, all in the same **Environment setup**. A ticket that passes the
check is still a ticket until a plan takes it in, so one ticket can be a task
in several plans.

**Requirements**:
What a **Task** needs from an **Environment setup**: operating system, network
access, tools and the weakest **Sandbox** it may run in.
_Avoid_: Needs, constraints

**Estimate**:
What the **Planner** expects a **Task** to take with one **Agent setup**:
time, tokens, cost and **Quota** use. Corrected over time by comparing it with
what **Attempts** really used.
_Avoid_: Guess, forecast

**Task run**:
One go at a **Task**: given its **Instructions**, **Limits**, the
**Environment** to work in and its **Agent setups** in priority order, it tries
them one **Attempt** at a time until one succeeds or none are left. It ends
with a structured result that accounts for every attempt.
_Avoid_: Agent run, job, dispatch

**Attempt**:
One **Agent setup** tried within a **Task run**. It can fail before an
**Agent** starts, such as when the agent setup is not available or its
**Quota** is too low, or with what the agent does. When it fails, the next
agent setup in the list gets its own attempt.
_Avoid_: Try, retry

**Limits**:
What one **Attempt** may use before it is stopped: time, money, tokens and a
share of a subscription's **Quota**. Not an estimate but a hard stop: the
**Planner** sets them from that attempt's **Estimate** with headroom, so a
normal overrun passes and a runaway is stopped.
_Avoid_: Budget

**Environment**:
Where an **Agent** works: a folder inside a **Sandbox** on a **Host**, made
from an **Environment setup**. It holds the **Workspace** and AIM's own files
beside it. Kept separate from the **Agent setup** so any environment can be
combined with any agent setup.

**Workspace**:
The folder in an **Environment** where the **Agent** works. It holds only the
work's own files, begun from the **Starting point**, never AIM's own.
_Avoid_: Working folder, work dir

**Environment setup**:
One complete choice of **Host**, **Sandbox** and **Starting point**, with how
many **Environments** it may hold at once. It gives an operating system,
network access and tools, and **Harnesses** are installed in it when needed.
_Avoid_: Environment config

**Host**:
A computer AIM reaches directly, such as the local machine or a server on the
network. A virtual machine reached only through another host is a **Sandbox**
on that host.
_Avoid_: Server, node, machine

**Sandbox**:
What keeps an **Agent** apart from the rest of its **Host**, and gives it its
operating system: none, systemd restrictions, a container or a virtual
machine. Sandboxes can nest, such as a container in a virtual machine, and
each is entered through what it runs in.
_Avoid_: Isolation, runtime

**Starting point**:
The files a new **Workspace** begins with, such as a copy of a folder. An
**Agent** may start over at any time, a few times at most, and then gets a
fresh **Environment** from the same starting point.
_Avoid_: Template, base

**Brief**:
A **Ticket**'s goal and acceptance criteria as written, handed to a **Task
run** unchanged. It has a goal and at least one acceptance criterion. The
ticket marks each criterion as checked by an **Agent** or by a human, such as
whether a game feels better to play.
_Avoid_: Spec, description

**Instructions**:
What an **Agent** is told: the **Brief**, inside AIM's own parts, which say
how to report back and, on a later **Attempt**, how to go on from a
**Handover**.
_Avoid_: Prompt

**Handover**:
An **Agent**'s account for the next one: what it did and why, whether its
approach still looks right, the problems it has and the next step it
suggests. AIM adds which files changed. The next agent weighs it rather than
follows it, and may take another way or start over.

**Assumption**:
A question an **Agent** answered itself to keep going, because the answer
was reasonable and cheap to undo. It is listed, with why, for a human to
confirm later.
_Avoid_: Guess

**Evidence**:
How an **Agent** checked one acceptance criterion of the **Ticket**, such as a
test or a command it ran. Done needs evidence for every criterion. AIM checks
that each one is covered, not that the evidence is true.
_Avoid_: Proof

**Verdict**:
A human's judgement of an acceptance criterion the **Ticket** marks for a
human: accepted or not, with feedback. A rejection leads to rework.
_Avoid_: Approval, review

**Planner**:
The **Component** that makes a **Plan** from the chosen **Tickets**: for each
**Task** it decides which **Agent setups** may do it, in which order to try
them, what each will take and the **Limits**, weighing **Quota**, cost and
time. It judges, and the **Executor** carries the result out.

**Executor**:
The **Component** that carries out a **Plan**: it starts each **Task** once
what it depends on has finished, works out the critical path
from the **Estimates**, and starts the **Task runs**. When a **Task** starts it
picks its **Environment setup**: the least busy one with room that meets the
**Requirements** and where at least one of the **Task**'s **Agent setups** can
run. It follows rules and never judges. A **User** starts it from the CLI or
the web app.
_Avoid_: Runner, orchestrator

## Structure

**Component**:
A part of AIM with one job, such as the agent runner or the **Planner**, that
the rest of AIM uses only through its interface. It reaches what varies, such
as a **Harness**, through ports that adapters fill in. In code it is one
Python package.
_Avoid_: Module, hexagon, service
