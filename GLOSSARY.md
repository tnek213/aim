# AIM

AIM (AI Management) runs AI coding agents on tasks and stops where a human
must decide.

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
One complete choice of **Harness**, **Account**, model and effort. The
**Account** gives the **Provider** and the **Account kind**. The set of available
agent setups changes over time.
_Avoid_: Agent config, profile

**Quota**:
How much use an **Account** has left, when that resets, and what use costs.
Other work spends it too, so a value is only true when it is read, and it is
read again when it matters.

## Work

**Ticket**:
An item in an outside tracker, such as a GitHub issue or a Vikunja todo, where
a human describes work to be done. Before it can be planned it must state its
goal and acceptance criteria, what it depends on, whether it is a **Gate**,
and its **Requirements**, each at least as "none" to show it was considered.
_Avoid_: Issue, todo, work item

**Ticket source**:
Where AIM reads **Tickets** from, such as a GitHub repository or a Vikunja
project.
_Avoid_: Tracker, backlog

**Plan**:
The **Tickets** chosen for one effort, each made a **Task** or a **Gate**, with
what each waits for and the **Planner**'s choices for every task. The
**Executor** carries it out.
_Avoid_: Workflow, schedule

**Task**:
What AIM makes of one **Ticket** in a **Plan**: its **Instructions**, its
**Requirements**, its **Limits** and, in priority order, the **Agent setups**
that can do it, each with an **Estimate**. It is done through one or more
**Agent runs**, all in the same **Environment setup**. A ticket that passes the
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

**Gate**:
A point in a **Plan**, made from a **Ticket** meant for a human, where progress
stops until a human decides.

**Agent run**:
One request to get a piece of work done by an **Agent**, given **Instructions**,
**Limits**, the **Environment** to work in and a prioritized list of **Agent
setups** to try in order. It ends with a structured result that accounts for
every **Attempt**.
_Avoid_: Job, dispatch

**Attempt**:
One **Agent setup** tried within an **Agent run**. When it fails, the next
agent setup in the list gets its own attempt.
_Avoid_: Try, retry

**Limits**:
What an **Agent run** may use before it is stopped: time, money, tokens and a
share of a subscription's **Quota**. Not an estimate but a hard stop: the
**Planner** sets them from the **Estimate** with headroom, so a normal overrun
passes and a runaway is stopped.
_Avoid_: Budget

**Environment**:
Where an **Agent** works: a folder inside a **Sandbox** on a **Host**, made
from an **Environment setup**. Kept separate from the **Agent setup** so any
environment can be combined with any agent setup.
_Avoid_: Workspace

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
The files a new **Environment** begins with, such as a copy of a folder. An
**Agent** that starts over gets a fresh **Environment** from the same starting
point.
_Avoid_: Template, base

**Instructions**:
What an **Agent** is told to do and how to report back.
_Avoid_: Prompt

**Handover**:
An **Agent**'s account of what it did and what the next steps are, written so
another **Agent** can continue the work.

**Planner**:
The part of AIM that makes a **Plan** from the chosen **Tickets**: for each
**Task** it decides which **Agent setups** may do it, in which order to try
them, what each will take and the **Limits**, weighing **Quota**, cost and
time. It judges, and the **Executor** carries the result out.

**Executor**:
The part of AIM that carries out a **Plan**: it starts each **Task** and
**Gate** once what it depends on has finished, works out the critical path
from the **Estimates**, and starts the **Agent runs**. When a **Task** starts it
picks its **Environment setup**: the least busy one with room that meets the
**Requirements** and where at least one of the **Task**'s **Agent setups** can
run. It follows rules and never judges.
_Avoid_: Runner, orchestrator
