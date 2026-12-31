# Agents hand over and may start over

What used to be called an agent run is now a **Task run**: one go at a
**Task**, trying its **Agent setups** one **Attempt** at a time. "Agent run"
sounded like one agent at work, which is what an attempt is.

The **Instructions** carry the **Ticket**'s goal and acceptance criteria as
written. Nobody rewrites them. AIM wraps them in its own parts: how to report
back (outcome, question, **Handover**, answer and, since ADR 0010, evidence
for each acceptance criterion) and, on a later attempt, how
to go on from the earlier work. Anything added later is a new part, not a
rewrite of the ticket.

A handover has fixed contents: what the **Agent** did and why, whether its
approach still looks right, the problems it has and the next step it
suggests. The runner kept the before-state, so it adds the list of changed
files itself, and the agent cannot get it wrong. The next agent is told to
weigh the handover, not follow it.

An agent may start over at any time, not only right after it has inspected
the earlier work. The runner then gives it a fresh **Environment** from the
**Starting point** and keeps the old one until the attempt ends. A setting
caps how often, by default 3 times per attempt. This replaces the single
choice to continue or start fresh in ADR 0005.

## Considered options

- Keeping the name agent run. Rejected: it blurred with attempt and agent.
- The **Planner** writes the instructions from the ticket. Rejected: the
  ticket is the human's words, and rewriting them hides what was asked.
- The agent lists the changed files. Rejected: the runner knows them for
  certain.
- Starting over only once, right after inspecting. Rejected: an agent may
  find out late that the earlier work leads nowhere.
