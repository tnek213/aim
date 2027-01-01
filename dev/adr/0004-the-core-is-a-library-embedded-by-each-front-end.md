# The core is a library embedded by each front end

The files on disk below are one SQLite database, see ADR 0012, and the front
ends are adapters around the components, see ADR 0011.

AIM's core, the agent runner included, is a Python library. The CLI embeds it
and works without a server. The web app's backend is a separate process that
embeds the same library. The two share state only through files on disk.

So `aim` works on a laptop with nothing running in the background, and the web
app is optional. In exchange, the CLI and the web backend can both be running
at once, so state on disk must stay consistent when two processes use it.

## Considered options

- One server that owns all state, with the CLI and the web UI as thin clients
  of its HTTP interface. Rejected: every CLI use would need a running server.
- A CLI that embeds the core but attaches to a server when one is running.
  Rejected for now: two code paths for every command.
