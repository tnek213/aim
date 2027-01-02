# Limits are per attempt and done needs evidence

When a task run ends as limit reached is replaced by ADR 0017. How the
handover at a limit is paid for is in ADR 0022, and where the transcript goes
for the next agent in ADR 0024.

**Limits** belong to each **Attempt**, not to the whole **Task run**. The
**Planner** sets them from that attempt's own **Estimate** times the headroom
factor, so a fallback starts with limits that fit it. A task may override them
with one set for every attempt.

An attempt that reaches its limits asks the **Agent** for a **Handover** and
then falls through to the next **Agent setup**, like any other failure. A task
run ends as limit reached only when every attempt that ran reached its limits,
and then a human may raise them for the next task run. What one task run can
spend is still bounded: at most the sum of its attempts' limits.

A task run ends with one of these outcomes: done, needs input, gave up, limit
reached, failed, cancelled or interrupted. Cancelled means the caller stopped
it, and the caller gets that result. Interrupted means AIM itself died. Nobody
is left to receive that result, so it is only in the record on disk, found
when AIM starts again.

When an attempt ends with no handover, such as after a crash, the next agent
gets the earlier attempt's transcript and its changed files and weighs them.
No extra agent writes a handover for it.

Done needs evidence. The answer lists every acceptance criterion of the
**Ticket** with how the agent checked it, such as a test or a command it ran.
The runner checks that every criterion is covered, not that the evidence is
true. An attempt that says done but leaves a criterion out has failed.

The cap on starting over counts per attempt, as ADR 0009 has it.

## Considered options

- Limits for the whole task run, from the first agent setup's estimate.
  Rejected: one failed attempt plus a fallback usually passed them, which
  stopped work that was going normally.
- Limits for the whole task run, sized for one fallback. Rejected: it guesses
  how many attempts will be needed.
- Stopping the task run at the first attempt that reaches its limits, for a
  human to decide. Rejected: a runaway in one agent setup says little about the
  next one, and the handover lets it go on.
- An agent that writes a handover from the transcript. Rejected for now: it
  costs another agent, and the transcript holds the same facts.
- A second agent that checks the acceptance criteria. Left for later, see the
  deep dive on task runs and attempts.
