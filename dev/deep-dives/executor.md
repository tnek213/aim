# Deep dive: the executor

Things to think about when we go deeper into the **Executor**. Not a complete
list, and not every point may turn out to matter.

## The critical path

- It uses the **Estimate** of each **Task**'s first **Agent setup**. Falling
  through to a slower one, or waiting for an **Environment setup** with room,
  costs time. Should the executor plan with something more pessimistic?
- When a task waits for room and the critical path slips, should the executor
  ask the **Planner** to plan again?

## Running at once

- Several tasks can spend the same **Account** at once. Should anything limit
  that, beyond each environment setup's capacity?

## When AIM itself stops

- After a crash of AIM, the next agent runner to start marks the **Task run**
  interrupted from its stale heartbeat, and the front ends list it (ADR 0023).
  How does the **Plan** go on, and does the **Executor** start its follow-up
  by itself?
