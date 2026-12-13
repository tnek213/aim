# aim's own Agent adapter trait, not the Agent Client Protocol

Each Agent plugs into aim as an in-process adapter module that implements aim's
own turn-based trait (start, resume, interrupt and stop, with a normalized event
set plus the raw JSON). The Agent Client Protocol (ACP) was the obvious
alternative, since it already describes how a client drives a coding agent. It
was ruled out because the Claude ACP adapter is built on the Claude Agent SDK,
which needs an API account, so it cannot carry release 1's use of the User's own
subscriptions.

## Consequences

- aim talks to each Agent CLI directly (its streamed JSON events and resume
  flags), so every new Agent needs its own adapter.
- ACP stays possible later as one more Agent adapter, not as the trait itself.

Decided in
[Generic traits of an Agent](https://github.com/tnek213/aim/issues/8).
