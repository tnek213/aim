# Docker is a dev convenience only

The dev tools run in a container (`dev/image`, driven by the shims in
`dev/bin`) so that every developer gets the same tools with almost no setup.
Neither the app nor its development may require Docker. Users install the CLI
and the server as an ordinary Python package on Linux, macOS or Windows, and a
developer with only uv can work without the container through
`DEVTOOL_ENGINE=none`.

## Consequences

- Tool versions are pinned in `pyproject.toml` and `uv.lock`, not in the
  Dockerfile. The image only holds uv, a default Python and OS-level needs of
  dev tools, so the container and native mode use the same versions.
- Everything the app needs at runtime is declared in `pyproject.toml`.
  Something installed in the image must never be what makes the app work.
- The app never reads the dev setup: no `/cache`, no `DEVTOOL_*` variables,
  nothing under `dev/`, and no assumptions that only hold in the container.
- CI runs natively on Linux, macOS and Windows with `DEVTOOL_ENGINE=none`, and
  tests the CLI installed from a built wheel, so a hidden dependency on the
  container turns CI red.
- The container keeps its project environment in its cache volume
  (`UV_PROJECT_ENVIRONMENT`), so it never fights a native `.venv` in the repo.
