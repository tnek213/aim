# Starting a task run returns a handle

`start()` returns a handle to the **Task run** at once, with its events,
status, cancel and result. A caller who cancels still gets a result (ADR
0010), and the REST server maps ids to handles.

An exception inside the runner, such as a bug, is not an outcome. The status
becomes errored and the result raises it, since an outcome says why the work
stopped and a bug in AIM says nothing about the work.

The **Planner** gets corrected **Estimates** through the runner, never from
the Harness port itself.

## Considered options

- A callback for events plus a cancel signal. Rejected: no result after a
  cancel, and nothing for the REST server to look up.
