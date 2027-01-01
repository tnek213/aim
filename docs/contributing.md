# Contributing

## Pull requests

Until AIM 1.0 is released, only bug fixes and security fixes are accepted. A
bug fix can go straight to a pull request. A security fix goes through
[SECURITY.md](https://github.com/tnek213/aim/blob/main/SECURITY.md) instead,
never a public pull request. Ideas for features are welcome as issues, but a
pull request with a feature will not be merged before 1.0.

Keep a pull request to one goal. A bug fix comes with a test that covers it.
If you cannot write one, say so in the pull request: the maintainer may help.
Leave "Allow edits by maintainers" on, so tests or fixes can be pushed to your
branch.

Contributions made with AI are welcome on the same terms. Read and understand
the whole change before you open the pull request, as you answer for it.

## Working with an AI agent

[AGENTS.md](https://github.com/tnek213/aim/blob/main/AGENTS.md) sets the repo
up for the engineering skills from
[mattpocock/skills](https://github.com/mattpocock/skills), and they are the
expected way to work with an agent here. Keep a personal workflow in
`AGENTS.local.md`, which git ignores.

## Security issues

Report a vulnerability privately, as
[SECURITY.md](https://github.com/tnek213/aim/blob/main/SECURITY.md) says, and
never in a public issue or pull request.

## Dev environment

The commands in `dev/commands` (such as `ruff`, `uv` and `zensical`) run in a
dev container through the shims in `dev/bin`, or natively with
`DEVTOOL_ENGINE=none`. See
[ADR 0001](https://github.com/tnek213/aim/blob/main/dev/adr/0001-docker-is-a-dev-convenience-only.md).

### Editor

VS Code runs Python natively from a `.venv` in the repo, so the Python
extension, the debugger and the test explorer work. Create it with
`DEVTOOL_ENGINE=none uv sync`, with uv 0.14 or newer on the host. The
versions come from the same `uv.lock` as in the container. ty is the language
server (go to definition, types), so Pylance stays off. The extensions are in
`.vscode/extensions.json`.

### Docs

`docs-site build` builds the site from `docs/` and fails on any warning, a
page the nav in `zensical.toml` leaves out, or a page that loads anything from
another host. `check` runs it. Each pull request from a branch of this repo
gets a preview of its site, linked in a comment, and `main` is published on
GitHub Pages.

A diagram is a fenced code block whose language is a
[Kroki](https://kroki.io/) diagram type, with the alt text after it:

````markdown
```plantuml alt="What the diagram shows"
A -> B
```
````

The build renders it through Kroki (set `AIM_KROKI_URL` to use your own
server) and puts a PNG in its place. Each PNG is cached in `.cache/kroki/`, so
a later build needs no network. See `scripts/docs-site.py` for the details.

### Ports are not published yet

The container publishes no ports, so a server started in it cannot be reached
from the host. That rules out `zensical serve`, a FastAPI dev server and
`playwright show-trace` for now. Use `docs-site build site` and open
`site/index.html` instead.

The plan:

- `dev/bin/devtool.py` publishes a fixed set of ports when it starts the
  container, for example `DEVTOOL_PORTS=8000,9323`, bound to `127.0.0.1`. Ports
  can only be published when a container starts, and it starts on whatever
  command comes first, so the set must be fixed up front.
- A server in the container binds `0.0.0.0`, such as
  `zensical serve --dev-addr 0.0.0.0:8000`.
- Avoid `--network host`. It behaves differently in Docker Desktop on macOS
  and Windows.
