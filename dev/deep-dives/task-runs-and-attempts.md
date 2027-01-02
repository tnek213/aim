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
  guide has a screenshot"? ADR 0016 leaves a criterion only a human can judge
  to a human, and the agent may check others by inspecting the work.

## Human replies

A human goes through answers, **Verdicts** and **Assumptions** at one sitting,
and a follow-up **Task run** carries them (ADR 0015).

- The prototype asks for a verdict but never simulates a rejection and the
  rework that follows. What does the follow-up task run get: the verdict's
  feedback only, or the earlier answer and **Evidence** too?
- Work that waits for a verdict does not stop what depends on it (ADR 0013).
  When a rejection changes that work, who tells the tasks built on it?

## Left out when the runner was completed

- Corrections of **Estimates** keep one factor for each **Account**, model and
  effort, from tokens alone. Should older **Attempts** fade out, and is tokens
  the right measure?
- The wrap-up reserve is one share of every limit (ADR 0022). Does one share
  suit time, money, tokens and **Quota** alike?
- A **Task** cannot tighten an account's safety margin or its paid extra
  usage. Should it, to keep **Quota** for more important work?
