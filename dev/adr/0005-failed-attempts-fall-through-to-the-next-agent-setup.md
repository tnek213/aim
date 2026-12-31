# Failed attempts fall through to the next agent setup

The single choice below to continue or start fresh is replaced by starting
over at any time, see ADR 0009, and the environment source by ADR 0007.

A task run is given a prioritized list of agent setups. When an attempt
fails for any reason, whether the setup is unavailable, out of quota or crashed,
or the agent worked and failed, the next agent setup gets an attempt. An agent
setup in the list that is no longer available is recorded as an unavailable
attempt and skipped. The result records every attempt and why it ended, so the
planner can plan better next time.

A later attempt does not just start over. The runner adds instructions to read
the previous attempt's handover and inspect the environment, then choose
between continuing there and starting from scratch in a fresh environment from
the environment source. The agent reports its choice in the result.

Which failure kinds fall through is fixed for now. The input is shaped so a
caller can be given that choice later without breaking other callers.

## Considered options

- Falling through only when an agent setup could not start. Rejected: an
  agent that worked and failed is often what another agent setup can fix.
- The runner choosing by rule between continuing and a fresh start. Rejected:
  only an agent that has looked at the environment can judge if the earlier
  work is worth keeping.
