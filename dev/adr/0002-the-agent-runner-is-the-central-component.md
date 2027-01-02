# The agent runner is the central component

The environment source below is replaced by the **Environment** itself, see
ADR 0007, and work is planned from tickets, see ADR 0008. Limits are per
attempt, and the outcomes also include cancelled and interrupted, see ADR
0010. A handover is optional on every outcome but done, since an attempt that
crashes or is cancelled may leave none, see ADR 0010. ADRs 0016 and 0017 add
outcomes. How an interrupted task run is found is in ADR 0023.

The agent runner is AIM's central component. Its job is to get a **Task run**
done. Planning, workflows, version control and the user interfaces live
outside it. It is a deep component: a small interface hides harness differences,
quota lookup, fallback between agent setups, limits, handovers and transcripts.
A commit, a push or a pull request happens elsewhere, so the runner works in
a folder without version control.

The interface is async and typed. It has two operations, both with
cancellation:

- Run a task run: given instructions, an output schema as a Pydantic model,
  limits, a prioritized list of agent setups and an environment source. It
  returns a structured result: an outcome (done, needs input, gave up, limit
  reached, failed), the typed answer when done, and a record of every attempt
  with its status, final message, transcript and cost. Every outcome but done
  includes a handover, and a resume handle when the harness can resume the
  session.
- List the agent setups available right now, with their quota and cost. It
  asks the harnesses live on every call, since agent setups change without
  notice.

The runner reports and the caller decides. It never chooses or reorders agent
setups. That is the planner's job, done before the call. When a limit is hit,
the runner stops and returns. Whether to ask the user or simply stop is decided
outside it.

The runner wraps the caller's output schema in an envelope of its own (outcome,
question, handover, answer) and adds instructions that explain the envelope to
the agent. So an agent can ask a human or give up in a structured way, whatever
the harness.

Each attempt's transcript and status are written to disk as the attempt goes.
If the process dies, the task run shows as interrupted. It is not resumed
automatically.

## Seams

- External seam, at the runner's interface. Callers (the planner, the CLI)
  depend only on the interface. Two adapters: the real runner, and a scripted
  fake for callers' tests.
- Internal seam, one harness adapter per harness (Claude Code first, then
  Codex and opencode) plus a fake harness for the runner's own tests. The
  adapters drive each harness's headless CLI. Harness adapters never appear in
  the external interface.

## Considered options

- A pure workflow engine at the centre (advance state on an event and return
  commands). Rejected for now: running agents well is the hard, risky part, so
  that is the part to make testable and swappable first.
- Calling vendor SDKs or APIs instead of the harness CLIs. Rejected: the
  harnesses bring tools, permissions and subscription billing that an API
  client would have to rebuild.
- A blocking interface, or start and poll. Rejected: task runs take hours, so
  callers need parallel runs and clean cancellation in one process.
