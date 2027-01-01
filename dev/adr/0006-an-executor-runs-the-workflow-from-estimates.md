# An executor runs the workflow from estimates

The workflow below is now the **Plan**, and it has no gates, see ADR 0008.

Carrying out a workflow is split from running one agent. A deterministic
**Executor** runs the workflow: it starts each task and gate once what it
depends on has finished, works out the critical path from the planner's
estimates, and calls the agent runner for each task run. The agent runner
(ADR 0002) stays the small component that does one task run.

The planner judges and the executor and agent runner follow rules. For each
task the plan holds, in priority order, the agent setups that can do it, each
with an estimate of time, tokens, cost and quota use. Nothing the planner saw
about quota is treated as true at run time, since other work spends the same
accounts.

- The executor gives each task run an allowed wait: none on the critical
  path, and the time left before the task's latest start elsewhere.
- Right before each attempt the agent runner reads the account's current
  quota and starts only if the estimate fits what is left, less a safety
  margin, plus any paid extra usage the account allows. If it does not fit and
  a reset comes within the allowed wait, it waits. Otherwise it moves on to
  the next agent setup. It never reorders them.
- How quota is read, how estimates are made and how they are corrected after
  each attempt are hidden in the harness adapters. They may work differently
  for each harness. The planner's estimates and the agent runner's check both
  go through the same correction, so they improve together.

## Considered options

- One component that runs both the workflow and each task run. Rejected: the
  agent runner would need the whole graph and could no longer be tested and
  swapped on its own.
- A least quota to start with, set by the planner for each agent setup.
  Rejected: only the agent runner knows the quota at the moment it starts, so
  the plan gives estimates and the check happens at run time.
- Letting the agent runner reorder agent setups when quota has drifted.
  Rejected: ordering is a judgement, so it stays with the planner, which can
  plan again.
