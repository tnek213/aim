# AIM

AIM (AI Management) will be a CLI, named `aim`, and a web app (Python
backend, TypeScript and React UI). It is in early development.

## Dev environment

- Run every tool through its command (`uv`, `ruff`, `pytest`, `check` and the
  rest of `dev/commands`). Each runs in the dev container with the versions
  locked in `uv.lock`. Without direnv, call `dev/bin/devtool <command>`.
- A `scripts/<name>.py` runs as the command `<name>`.
- `check` runs every check, as the pre-push hook and CI do. Run it before you
  push, and `check --fix` to let the tools fix what they can.
- Docker is a dev convenience only: the app never depends on it or on `dev/`.
  See `dev/adr/0001-docker-is-a-dev-convenience-only.md`.

## Types

Types are strict: annotate everything and keep `Any` out, explicit or
implicit. Turn outside data (JSON, environment, files) into typed values at
the edge. A third-party package without types gets stubs in `typings/`.

## Tests

Tests use only public interfaces, never a private module or name (ADR 0019).
Never add an exception, a file in `tests/private/` or its entry in
`[tool.aim.private-tests]`, unless the user has approved that exact exception
in chat.
Name it in the pull request's title or first line.

## Decisions

ADRs live in `dev/adr/`. Read those in the area you change, and record a new
lasting decision as a new ADR.

## Markdown

Wrap prose at 80 characters by hand, since `markdownlint --fix` does not
rewrap.

## Docs

Follow `docs/writing-docs.md` when you write docs, above all its diagram
conventions, so every diagram uses the same shapes and colors.

## Security

The repo is public. Never put details that help an attacker in an issue, PR,
comment, commit message or branch name. See the Security section of
`dev/agents/issue-tracker.md`.

## Agent skills

Work in this repo uses the engineering skills from
[mattpocock/skills](https://github.com/mattpocock/skills), set up by the
files below.

### Issue tracker

Issues live in GitHub Issues for `tnek213/aim`, managed with the `gh` CLI.
See `dev/agents/issue-tracker.md`.

### Triage labels

The five default labels, each named after its role (`needs-triage`,
`needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See
`dev/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` at the repo root and ADRs in `dev/adr/`.
See `dev/agents/domain.md`.

## Personal workflow

If `AGENTS.local.md` exists, read it and follow it. It holds one person's own
workflow and is never committed. For their own work it may replace the Agent
skills workflow above, but not the rest of this file.

@AGENTS.local.md
