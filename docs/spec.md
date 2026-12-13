# aim release 1 spec

aim runs AI coding agents as a workflow of tasks across your plans and hosts, and stops at gates where you decide. This spec says what release 1 does, clearly enough to cut the build into small PRs. Capitalized terms, such as Workflow, Run and Gate, are defined in [`GLOSSARY.md`](../GLOSSARY.md). Decisions that are hard to reverse are in [`docs/adr/`](adr/). Each section links the ticket where it was decided.

Sections arrive one PR at a time. Those not written yet are listed under [Sections to come](#sections-to-come).

## Principles

These hold for every part of aim. When a later section seems to break one, the principle wins and the section is wrong.

- **The User stays in control.** Work waits at Gates until the User decides. Agents never merge, and nothing lands in a Source without the User's approval or the User's own merge.
- **Ask up front.** The Run start form gathers every approval and question that depends only on what is known at Run start: the Inputs, the Workflow and the Source as it is now. Anything that depends on a Task's work waits until that work is done, so the User's time is not spent on answers that go stale. This is a fixed rule, not an Agent's guess.
- **Deterministic by default.** Process, order and checks are programmatic wherever possible. Agents are used only where reasoning is needed.
- **Modular.** Agents, Plans, Sandboxes, Hosts, Sources and Forges each sit behind a small trait that holds only what every kind has in common, so a new kind plugs in without changing the core. Release 1 ships few kinds, but the traits are ready for more.
- **One User, own Plans.** A User coordinates their own work with their own Plans. A Plan belongs to exactly one User and is never shared or pooled. One aim instance may serve several Users later, but aim is not a team collaboration tool.
- **Losing aim's data never hurts the project.** What lands in a Source or on a Forge stands on its own, with no aim metadata and no dependence on aim's store.
- **Public and installable.** aim is released publicly, documented and installable by anyone.

Decided in [What is in aim's first release?](https://github.com/tnek213/aim/issues/7), [How does a Run's work land as a PR?](https://github.com/tnek213/aim/issues/18) and [Sandbox security in release 1](https://github.com/tnek213/aim/issues/20), and in the notes of the [first-release map](https://github.com/tnek213/aim/issues/2).

## Sections to come

1. Scope: what release 1 does, and the north star
2. Workflow files
3. Runs: start, state, resume and the store
4. Agents, Sessions and Turns
5. Verification and retries
6. Plans, Budgets and Meters
7. Sandboxes and Sandbox security
8. Hosts and Placement
9. Gates, Threads and Quick answers
10. Sources, landing and Forges
11. Users, sign-in and secrets
12. The web UI
13. Stack and shipping
14. Project practices
