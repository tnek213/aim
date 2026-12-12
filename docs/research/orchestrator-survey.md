# Orchestrator survey

Existing open-source AI coding agent orchestrators, compared with aim's first-release scope. The question was whether to build aim or extend one of them. Decision: build aim, and draw on these for ideas only (see the ticket "Build aim or extend an existing orchestrator?", tnek213/aim#12). Code is never copied from them.

Stars and commit dates come from the GitHub API, read 2026-12-12. Items marked "not seen" or "not verified" were checked in READMEs and docs only, not in the code.

## Named candidates

### codex-orchestrator

https://github.com/kingbootoshi/codex-orchestrator (the name is ambiguous, this is the one most often meant)

- **Basics:** MIT, TypeScript/Bun, 361 stars, last commit 2026-05-28, 2 contributors.
- **What it does:** a Claude Code plugin plus a `codex-agent` CLI that starts Codex jobs in tmux. You can send follow-up messages, capture output and kill jobs.
- **Scope:** live view, send and stop are partial (CLI only). No web UI, Workflows, Gates, PRs or quota reading.
- **Plug-in fit:** none, hardwired to Codex.
- **Red flags:** inactive for about 6 months, Codex only, CLI/tmux only.
- Others with the same name: alexzh3/codex-orchestrator and donvito/codex-astra-luna-orchestrator.

### FleetQ (agent-fleet-o)

https://github.com/escapeboy/agent-fleet-o

- **Basics:** AGPL-3.0, PHP 8.4/Laravel with PostgreSQL and Redis, 83 stars, last commit 2026-11-30, 1 contributor.
- **What it does:** a general agent platform with a visual DAG builder, human-task nodes, approval of risky actions, provider fallback chains and 670+ MCP tools. Claude Code and Codex are "local agent" backends.
- **Scope:** web UI and service yes. DAG, parallel and human gates partial. Model fallback partial (by provider, not quota). No opencode. Workflows are visual or in the database, not repo files. No line-comment diff review, sandbox per branch or PR flow.
- **Red flags:** one maintainer, paid cloud upsell, aimed at business automation rather than coding.

### dagain

https://github.com/knot0-com/dagain

- **Basics:** no license file, JavaScript, 11 stars, last commit 2026-03-22, 2 contributors.
- **What it does:** a SQLite-backed DAG of plan, task, verify and integrate nodes. Each node runs a CLI from config (`codex exec`, `claude -p`, `gemini -p`), with worktrees and a `needs_human` checkpoint.
- **Scope:** DAG, parallel, verify and resume yes. Agent questions as gates partial (auto-answered after 30 minutes). Web UI partial (`dagain ui`). No opencode, quota, PR, sandbox or diff review.
- **Plug-in fit:** runners are shell-command templates, close to an Agent trait.
- **Red flags:** no license, inactive for about 9 months, tiny.

### agent-swarm

https://github.com/desplega-ai/agent-swarm

- **Basics:** MIT, TypeScript, 1,206 stars, last commit 2026-12-12, 74 contributors.
- **What it does:** a lead agent routes work from Slack, GitHub or Linear to Docker workers. Durable workflows with `validate`/retry and `human-in-the-loop` nodes, approvals with RBAC, PRs as output.
- **Scope:**
  - All three Agent CLIs: yes. Claude Code is spawned as the `claude` CLI by default, the Agent SDK is optional ([harness docs](https://github.com/desplega-ai/agent-swarm/blob/main/docs-site/content/docs/(documentation)/guides/harness-configuration.mdx)).
  - Subscriptions: yes (Claude and ChatGPT OAuth, credential pools).
  - Quota reading: yes, Claude 5h/7d windows and Codex limits (`apps/ui/src/lib/provider-quota.ts`).
  - Container per worker, approvals, resume from checkpoint: yes.
  - Cross-harness fallback groups: partial.
  - Workflows: partial, JSON in the database through the API, not repo files.
  - Diff review with line-anchored comments: not found.
  - Phone-friendly web UI: partial. The documented UI is the hosted app pointed at your local API, though `apps/ui` is in the repo.
- **Plug-in fit:** harness adapters exist. Team and multi-agent oriented.
- **Red flags:** very broad scope, heavy (4 vCPU, 8 GB RAM recommended), commercial cloud alongside.

### Agent Deck

https://github.com/asheshgoplani/agent-deck

- **Basics:** MIT, Go, 1,388 stars, last commit 2026-12-12, 100+ contributors.
- **What it does:** a tmux session manager with a TUI, CLI and web UI (`agent-deck web`, optional phone layout). Runs Claude Code, Codex, opencode and others interactively.
- **Scope:** live status, send and stop yes. Worktrees and Docker sandbox yes. Quota partial (`agent-deck limits`, [docs](https://github.com/asheshgoplani/agent-deck/blob/main/docs/guide/tools.md)). No Workflows, verify/retry, Gates, diff review or PR flow.
- **Red flags:** "research preview", TUI-first, interactive tmux panes rather than headless Tasks.

### Open Session

https://github.com/tellahq/opensession (the name is ambiguous)

- **Basics:** MIT, TypeScript/Bun, 429 stars, last commit 2026-12-11, 9 contributors.
- **What it does:** a self-hosted server with web UI, PWA and native apps. Sessions in worktrees or Daytona sandboxes, PR review, diffs, automations, GitHub approval gates, subscription usage display.
- **Scope:** web service, phone, sandbox and usage display yes. The three Agent CLIs no: Pi is the only production engine and Anthropic turns use the Claude Agent SDK ([engines.md](https://github.com/tellahq/opensession/blob/main/docs/generated/engines.md)). No repo-file Workflows.
- **Red flags:** Agent SDK rather than CLIs, no opencode, text-only contributions.
- Similar name: Ataraxy-Labs/opensessions (Rust tmux sidebar, no license).

## Other projects closer to aim's scope

### LoopForge (Tencent)

https://github.com/Tencent/LoopForge

- **Basics:** MIT (per LICENSE, GitHub shows "other"), Go with MySQL and Docker, 6,657 stars, last commit 2026-12-10, 24 contributors.
- **What it does:** a self-hosted web workspace. A LOOP is a sequence of Agent, Script, Human-gate and sub-LOOP nodes, each in a Docker sandbox, ending in a PR. Gates can approve or send back to a chosen step. Retry or rerun from any node.
- **Agent CLIs:** Claude Code, Codex, opencode and 7 others. Claude Code and Codex take a personal key, or the local login only on a "connected execution machine". opencode is key only.
- **Gaps:** quota-based Model choice not seen. LOOPs appear to be UI-defined and stored in the database (not verified). Has a direct-merge option. CodeBuddy-centric.

### Orchestrator.inc (agent-orchestrator)

https://github.com/OrchestratorInc/agent-orchestrator

- **Basics:** Apache-2.0, TypeScript, 15,787 stars, very active, 100+ contributors.
- **What it does:** a worktree and branch per task, PRs, CI and review feedback routed back to the agent. 35+ agents including Claude Code, Codex and opencode.
- **Red flags:** desktop app plus account-bound mobile apps, no plain self-hosted web UI. "From task to merged PR" implies merging.

### CloudCLI (claudecodeui)

https://github.com/siteboon/claudecodeui

- **Basics:** AGPL-3.0, TypeScript, 14,991 stars, 100+ contributors.
- **What it does:** a mobile-friendly web UI over Claude Code, Codex and Cursor CLI sessions, with a git explorer, plugins and an experimental Docker sandbox.
- **Red flags:** no Workflows or Gates, cloud upsell, opencode not listed.

## Comparison

| Project | License | Stars / last commit | Web/phone | 3 CLIs headless on subscriptions | Workflow DAG + verify/retry/resume | Quota-based choice | Gates / diff review | Sandbox + PR, no merge |
|---|---|---|---|---|---|---|---|---|
| codex-orchestrator | MIT | 361 / 2026-05 | no | Codex only | no | no | no | no |
| FleetQ | AGPL | 83 / 2026-11 | yes | partial (no opencode) | partial (visual) | no | partial / no | no |
| dagain | none | 11 / 2026-03 | partial | partial (no opencode) | yes | no | partial / no | worktree only |
| agent-swarm | MIT | 1.2k / active | partial | yes | yes (JSON in DB) | partial (reads quota) | yes / not found | yes |
| Agent Deck | MIT | 1.4k / active | partial | interactive tmux | no | partial | no | sandbox, no PR |
| Open Session | MIT | 429 / active | yes | no (Pi + Agent SDK) | no | display only | partial | yes |
| LoopForge | MIT | 6.7k / active | yes | yes (Claude subscription limited) | yes (UI-defined) | not seen | yes / partial | yes (merge optional) |
| Orchestrator.inc | Apache-2.0 | 15.8k / active | desktop + mobile apps | yes | partial | no | partial | yes, merges |
| CloudCLI | AGPL | 15.0k / active | yes | partial | no | no | no | partial |

None of the nine covers Workflows as plain text files in the User's repo, choosing a Model by quota floor, or review Threads anchored to code lines.

## Where to look for ideas

- Running: agent-swarm (CLI harness adapters, subscription credentials, quota reading, containers, validate/retry, resume).
- Workflows and Gates: LoopForge (step kinds, send back to a chosen step, rerun from any step), dagain (command-template runners, verify nodes).
- Live Session view and phone UI: Agent Deck, Open Session, CloudCLI.
- PR and diff review UI: Open Session, Orchestrator.inc.
