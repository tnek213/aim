# A reserve below each limit pays for the handover

When an **Attempt** reaches its **Limits** minus a wrap-up reserve, by
default 10% of each limit, the runner stops the **Agent** and resumes its
session with a request for a **Handover** only. At the limit itself it kills
the agent, with or without one. A cancel asks for the handover the same way,
within the same reserve. So ADR 0010's bound holds: a **Task run** spends at
most the sum of its attempts' limits.

A **Harness** that cannot resume a session gives no handover at a limit or a
cancel, and the next agent weighs the transcript instead (ADR 0010). The time
limit is kept by a timer, not only when the harness reports use, so an agent
that hangs silently is stopped too. Waiting for a **Quota** reset comes before
the attempt starts and does not count against its limits.

## Considered options

- Asking for the handover at the limit and allowing a small grace above it.
  Rejected: the limits would no longer be hard stops, and the bound in ADR
  0010 would gain a grace for every attempt.
- No handover at a limit, only the transcript. Rejected: the agent that did
  the work knows best what the next one should try, and a short request is
  cheap.
