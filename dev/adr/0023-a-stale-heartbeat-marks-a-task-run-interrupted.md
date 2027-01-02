# A stale heartbeat marks a task run interrupted

Each running **Task run** has an owner in the record store, the host, process
and boot it runs in, and a heartbeat the owner renews while it runs. When an
agent runner starts, in any process, it marks every task run whose heartbeat
is stale as interrupted, and each of its running **Attempts** too. The runner
lists interrupted task runs, and both front ends show them: the CLI when it
starts, the REST server in a list. An interrupted task run is not resumed
automatically (ADR 0002). Its caller may start a follow-up with its resume
handle (ADR 0015).

Each **Agent** runs in its own process group and is told to die with AIM, so
a dead AIM leaves no agent that goes on spending **Quota** unseen.

## Considered options

- Marking unfinished task runs interrupted whenever the CLI starts. Rejected:
  the CLI and the REST server share one database (ADR 0012), so the CLI would
  mark the server's live runs.
- A command a human runs to find them. Rejected: nobody would notice a dead
  run until they thought to look.
