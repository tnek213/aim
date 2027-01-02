# How a task run ends when no agent setup is left

Giving up falls through like any failure (ADR 0005). Needs input does not,
see ADR 0021. When no **Agent setup** is left, the outcome names the cheapest
way on (ADR 0013): limit reached if any **Attempt** reached its **Limits**,
else gave up if all gave up, else failed. Unavailable, a new outcome, means
no attempt could start, so the way on is a **Quota** reset or other agent
setups.

## Considered options

- Limit reached only when every attempt reached its limits (ADR 0010).
  Rejected: it hides that more budget may be all the work needs.
- Failed when nothing could start. Rejected: nothing was tried.
