# AIM

AIM (AI Management) will be a CLI, named `aim`, and a web app (Python
backend, TypeScript and React UI). It is in early development.

## This branch

This is the `architecture` branch, a living design workspace. It is never
merged into `main` and never gets a pull request. Commit every change here and
push it. When real work starts on `main`, the user decides what to bring over,
as new commits.

What it holds:

- `GLOSSARY.md`: the terms.
- `dev/adr/`: the decisions, from 0002 on.
- `dev/deep-dives/`: threads left for later, one note per topic, written as
  things to think about rather than complete lists.
- `prototypes/`: a prototype of the design and diagrams of the terms. See
  `prototypes/README.md`.

The prototype is a model that is refined along the way. Keep it current: when
a term, a decision or a rule changes, update in the same commit everything it
touches: the glossary, an ADR, the prototype page, the diagrams and the
deep-dive notes. Then run `node prototypes/check.prototype.mjs --sync` and
render the diagrams again. `check` runs the prototype check too, so a push
fails while the page and the glossary disagree or a scenario breaks.

Question the prototype, but do not settle doubts by guessing. When it
disagrees with the glossary or an ADR, or something in it looks wrong or
invented, ask the user which is right before changing anything. Its open
questions are choices nobody has made yet: never turn one into a decision
without the user. When something is left for later, add it to the matching
deep-dive note, or start a new one.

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

## Decisions

ADRs live in `dev/adr/`. Read those in the area you change, and record a new
lasting decision as a new ADR.

## Markdown

Wrap prose at 80 characters by hand, since `markdownlint --fix` does not
rewrap.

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
