# Agents go as far as they can before a human

AIM moves every **Task** toward its goal as far as it can without a human, and
collects what only a human can give, such as answers and verdicts, so the human
can go through it all at once. A human may step in and unblock work at any
time, but nothing waits for a human unless it must.

- An **Agent** that meets a question it can answer itself with a reasonable
  and reversible **Assumption** makes it, goes on, and lists it in its answer
  with why. Needs input is kept for questions where no safe assumption exists.
- An acceptance criterion the **Ticket** marks for a human is prepared by the
  agent as far as it can, with what the human should try. Every criterion an
  agent can check, by a command, a test or by inspecting the work, is checked
  by the agent first.
- Work that ends with assumptions or waits for a human verdict does not stop
  the work that depends on it. The **Executor** starts those tasks anyway, and
  a later rejection means rework.
- No outcome dooms a Task. An outcome says why one **Task run** stopped, not
  that the task cannot be done. Every result but done keeps what is needed to
  go on, such as the **Handover**, the changed files and the **Environment**,
  and the caller may start another task run at any time, with raised
  **Limits**, other **Agent setups** or after a **Quota** reset.

## Considered options

- Asking a human at every question. Rejected: a human who is away stalls the
  whole **Plan**, and most questions have a safe answer that is cheap to undo.
- Letting dependent tasks wait for every human verdict. Rejected for the same
  reason. Building on unverified work risks rework, which costs less than
  waiting.
