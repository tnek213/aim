# aim

aim runs AI coding agents as a workflow of tasks across your plans and hosts, and stops at gates where you decide.

## Work

**Workflow**:
A definition of **Tasks**, how they depend on each other and where they wait at **Gates**.
_Avoid_: Pipeline, DAG (as the name of the thing)

**Run**:
One execution of a **Workflow**.
_Avoid_: Job, execution

**Task**:
One unit of work in a **Run**, done by one **Agent** at a time.
_Avoid_: Node, step, job

**Gate**:
A point in a **Run** where it waits for a human decision.
_Avoid_: Approval, checkpoint

## Agents

**Agent**:
A CLI coding tool that can work on a **Task**, such as Claude Code, Codex or opencode.
_Avoid_: Worker, bot, assistant

**Session**:
One running instance of an **Agent**, working on one **Task**.
_Avoid_: Agent (for the running instance), process

**Model**:
A specific AI model an **Agent** uses, paid for through a **Plan**.
_Avoid_: Engine, LLM (as a name)

## Paying

**User**:
A person who coordinates their own work in aim, using only their own **Plans**.
_Avoid_: Tenant, team member, customer

**Plan**:
How the use of a **Model** is paid for, either a subscription with a quota or an API account billed per token. A **Plan** belongs to exactly one **User**.
_Avoid_: Subscription (for the general idea), account, funding

**Budget**:
The rule on a **Plan** that decides when aim stops using it, such as a quota floor or a spend cap.
_Avoid_: Limit, quota (for the rule itself)

## Running

**Sandbox**:
The isolation a **Session** runs in, such as a container or a VM, or none for a **Task** that must change the **Host** itself.
_Avoid_: Runtime, environment, container (for the general idea)

**Host**:
A machine that can run **Sandboxes**, such as one of your own computers or a cloud VM.
_Avoid_: Worker, node, site

**Placement**:
The choice of **Host** for a **Task**, from the **Hosts** available and their load.
_Avoid_: Scheduling
