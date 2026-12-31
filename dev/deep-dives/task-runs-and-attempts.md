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

Done needs evidence for every acceptance criterion, and the runner checks that
each one is covered, not that the evidence is true.

- Should another agent, or an automatic check, confirm the evidence before the
  task counts as done?
- What counts as evidence for a criterion no command can check, such as "the
  guide has a screenshot"?

## Limits

**Limits** are per **Attempt**, each from its own **Estimate** with headroom.

- Paid extra usage on a subscription costs money too. Does it count against the
  money limit, as the prototype assumes?
- Is one headroom factor right for time, tokens, money and **Quota**?

## Starting over

- When an agent starts over, is the old **Environment** worth keeping after the
  attempt, for the next agent to compare?
