# Contributing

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

### Ports are not published yet

The container publishes no ports, so a server started in it cannot be reached
from the host. That rules out `zensical serve`, a FastAPI dev server and
`playwright show-trace` for now. Use `zensical build` and open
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
