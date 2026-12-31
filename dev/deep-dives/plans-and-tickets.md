# Deep dive: plans and tickets

Things to think about when we go deeper into **Ticket**, **Ticket source** and
**Plan**. Not a complete list, and not every point may turn out to matter.

## Limits across tickets

Cost and **Quota** span many tickets, which is why the **Planner** sets
**Limits** rather than each ticket.

- Should a plan have limits of its own, such as a total cost or a share of an
  **Account**'s quota for the whole effort?
- How does the Planner split such a total into the limits of each **Task
  run**?

## What a ticket looks like

- How does a ticket state each point, including "none", in a GitHub issue and
  in a Vikunja todo? A shared format would let the skills that write tickets
  and AIM's check agree.
- How are dependencies written in each tracker?
- What makes a ticket plainly work for agents rather than for a human, so the
  skills that refine tickets and the **Planner**'s judgement agree?

## Writing back

- Should AIM report progress to the tracker, such as closing a ticket when its
  task is done or commenting when it stops?

## Planning again

- When a task fails, is the plan changed, or is a new plan made from the same
  selection?

## The planner's own work

- The **Planner** judges whether a ticket is plainly work for agents and
  orders agent setups. Is it then an **Agent** itself, with its own **Agent
  setups**, **Limits** and **Quota** use?
- When one ticket fails the check, should the planner offer to plan the rest,
  leaving out the failing tickets and what waits for them?
- What happens when a ticket changes in the tracker after a plan was made?
