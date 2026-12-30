# Deep dive: agent runs and attempts

Things to think about when we go deeper into **Agent run**, **Attempt** and
**Agent**. Not a complete list, and not every point may turn out to matter.

## More than one agent in an attempt

When an **Agent** chooses to start fresh, the runner starts a second agent from
the same **Agent setup** in a fresh **Environment**, within the same attempt.

- Can an attempt hold more than one agent, or should a fresh start be an
  attempt of its own?
- What does the record of an attempt then hold: one transcript and one usage,
  or one for each agent?
