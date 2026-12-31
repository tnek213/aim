# Deep dive: task runs and attempts

Things to think about when we go deeper into **Task run**, **Attempt** and
**Agent**. Not a complete list, and not every point may turn out to matter.

## More than one agent in an attempt

When an **Agent** starts over, the runner starts a new agent from the same
**Agent setup** in a fresh **Environment**, within the same attempt. That can
now happen several times in one attempt.

- Can an attempt hold more than one agent, or should a fresh start be an
  attempt of its own?
- What does the record of an attempt then hold: one transcript and one usage,
  or one for each agent?

## Checking that the goal was met

An attempt counts as done when the agent says so and its answer fits the
output schema. Nothing checks the ticket's acceptance criteria yet.

- Should the agent prove each criterion, such as with tests it ran?
- Should another agent, or an automatic check, confirm it before the task
  counts as done?

## Limits and fallbacks

The **Planner** sets **Limits** from the first **Agent setup**'s **Estimate**
with headroom, but they count across every attempt of a task run. One failed
attempt plus a fallback often passes them, as the prototype shows.

- Should the headroom cover fallbacks, or should limits count per attempt?
- Paid extra usage on a subscription costs money too. Does it count against the
  money limit, as the prototype assumes?

## Starting over

- Should the cap on starting over count per attempt, per task run or per task?
- When an agent starts over, is the old **Environment** worth keeping after the
  attempt, for the next agent to compare?
