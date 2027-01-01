# Fake harnesses are scripts run as a process

A fixture is a typed Python script that a fake harness runs as a process in
the **Environment**, like a real harness. It writes files itself, prints
AIM's own harness events as JSON lines and exits with a code. So processes,
crashes and, later, scripts that escape their folder or hang are tested
without parsing any one harness's output, which stays with that harness's
adapter.

## Considered options

- Replaying fixture data inside the process. Rejected: nothing about running
  a process gets tested.
