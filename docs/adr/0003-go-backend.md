# Go for the backend

aim's backend is written in Go, with the React web UI compiled into the same
binary. aim runs many Agent CLI processes at once, parses their streamed JSON
events, drives the Docker-compatible API and serves an MCP server, and Go suits
all of that: it handles many processes and streams well, has fuzzing built into
`go test` for the Workflow file and event parsers, has official Docker and MCP
SDKs, and builds to one static binary that is simple to install and sign.

## Considered Options

- **Python**: bwtidy's stack, so its toolchain and practices would carry over
  directly. Rejected because shipping needs a Python environment, usually a
  container, and aim should run natively on the Host.
- **TypeScript (Node or Bun)**: one language from backend to UI, and the most
  common choice among the surveyed orchestrators. Rejected for its weaker
  fuzzing and a runtime to ship. The UI's types are generated from Go instead.
- **Rust**: the safest at runtime, but too slow to write and too hard to review
  in small PRs.

Decided in
[Which tech stack does aim use?](https://github.com/tnek213/aim/issues/13).
