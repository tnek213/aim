# Work is defined outside AIM as tickets

Humans define and split the work outside AIM, as **Tickets** in a tracker they
already use, with the dependencies between them. AIM never edits work in a UI
of its own. It reads tickets through a **Ticket source** seam, with an adapter
for GitHub issues and one for Vikunja (two adapters, so a real seam), and a
fake for tests.

A **Plan** starts from a selection: a query (milestone, label, project or a
list of ids) proposes tickets, and the human adds or removes some before
planning. Each selected ticket becomes a **Task**, or a **Gate** when it is
meant for a human. The plan holds them, what each waits for and the
**Planner**'s choices. It replaces the earlier Workflow, which was made from a
free-text plan.

Before planning, AIM checks that every selected ticket states its goal and
acceptance criteria, its dependencies, whether it is a gate, and its
**Requirements**. "None" is a valid answer and shows the point was
considered. If anything is missing, AIM makes no plan and lists each ticket
and what it lacks. A dependency on a ticket outside the selection is met if
that ticket is closed, otherwise AIM refuses and names it.

Helping a human write or complete tickets, such as suggesting macOS for an iOS
app, is not part of AIM. It belongs in agent skills outside it. **Limits** and
the shape of the answer are not on the ticket: the **Planner** sets them,
since cost and **Quota** span many tickets. Limits come from the first agent
setup's **Estimate** times a headroom factor, a setting, so a normal overrun
passes and a runaway is stopped. The Planner makes the tasks and the plan in
one step, with no separate preparation of tasks.

## Considered options

- Tasks written in AIM itself. Rejected: trackers and skills for writing work
  already exist, and dependencies already live there.
- A free-text plan that the Planner splits into tasks. Rejected: the human
  wants to do the splitting.
- The Planner fills in what a ticket lacks. Rejected: what a ticket states
  should be the human's decision, recorded in the tracker.
- AIM refines tickets with an agent and writes back. Rejected for now: it fits
  better as a skill, and AIM then only needs to read tickets.
- Pulling unselected dependencies into the plan. Rejected: the selection
  should only change when the human changes it.
