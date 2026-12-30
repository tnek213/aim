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

## Decisions

ADRs live in `dev/adr/`. Read those in the area you change, and record a new
lasting decision as a new ADR.

## Markdown

Wrap prose at 80 characters by hand, since `markdownlint --fix` does not
rewrap.
