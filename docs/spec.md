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

## Scope

Release 1 runs small real Workflows of a few Tasks, good enough for daily work, for one User on one Host. It is a self-hosted, long-lived service with a web UI that also works in a phone browser.

**In release 1**

- **Agents:** Claude Code, Codex and opencode, driven headless.
- **Plans:** subscriptions, each with a Budget that is a quota floor. Each Task lists Models in order of preference, across Agents, and aim takes the first whose Plan its Budget allows.
- **Running:** one Host, the machine aim runs on. One container kind of Sandbox, plus Sandbox off for Tasks that change the Host.
- **Workflows:** text files in the User's repo. Dependencies between Tasks, parallel Tasks, Verification with retries, and resuming a failed Run. The Fast path starts a one-Task Run from the web UI without a Workflow file.
- **Gates:** review Gates after a Task and question Gates when an Agent asks. The User sees the diff, Verification logs and rendered Markdown, discusses in Threads on lines, files and directories, and approves, sends back or rejects.
- **Steering:** a live event view per Session, sending a message, stopping a Session, and an alarm when a Session goes silent.
- **Sources and landing:** git, Mercurial and plain folders. Work lands as a PR on GitHub, a pushed branch or bookmark, or applied to a folder once the User clicks Land. The User merges, never aim.
- **Users:** one User, but Plans, Sources, secrets and Runs already belong to a User so several Users fit later.
- **Notifications:** in the web UI only.
- **Platforms:** Linux (amd64 and arm64) and macOS (arm64).

The traits for Agents, Plans, Sandboxes, Hosts, Sources and Forges are designed for more kinds than release 1 ships.

**North star (later releases)**

These are not built in release 1. They are listed so release 1 does not block them.

- API account Plans with token and cost caps.
- Several Hosts and Placement across them: a remote transport, moving Workspaces, sharing Codex credentials across Hosts.
- More Sandbox kinds, such as VMs, LXC or a locked-down directory.
- Several Users on one instance.
- A CLI, push notifications and native Windows support.
- Switching Model in the middle of a Task, and automatic escalation when a Session stalls.
- Gates before a Task, sending back to an earlier Task, timed Gate decisions, and starting Tasks early before a Gate.
- More Anchor kinds: Markdown sections, paths, URLs and diagram elements.
- A Flow view of a Task's changes in execution order, with a diagram of how the parts connect.
- Agent-drawn diagrams in a configurable set of syntaxes, such as Kroki, Mermaid, PlantUML or Graphviz.
- A Workflow editor in the web UI, and a skill that helps shape Workflows into good Change sets.
- aim checking in with the User when a Task grows large.
- A follow-up Run fed by PR comments.
- Sandbox-off approval per Workflow version instead of per Run.
- Other Forges, and a policy for skill packs inside Tasks.

Decided in [What is in aim's first release?](https://github.com/tnek213/aim/issues/7) and refined by the later tickets on the [first-release map](https://github.com/tnek213/aim/issues/2).

## Sections to come

1. Workflow files
2. Runs: start, state, resume and the store
3. Agents, Sessions and Turns
4. Verification and retries
5. Plans, Budgets and Meters
6. Sandboxes and Sandbox security
7. Hosts and Placement
8. Gates, Threads and Quick answers
9. Sources, landing and Forges
10. Users, sign-in and secrets
11. The web UI
12. Stack and shipping
13. Project practices
