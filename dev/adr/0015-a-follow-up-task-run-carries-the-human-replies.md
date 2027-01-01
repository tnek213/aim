# A follow-up task run carries the human replies

A **Task run** is never reopened. To go on, the caller starts a new one with
the **Handover** and all a human replied at one sitting: answers, verdicts and
corrected **Assumptions**. If the caller passes a resume handle, the runner
first resumes that session with the same **Agent setup**, then falls through
as usual. The runner picks the session id before an **Attempt** starts, so
even a crash leaves a handle.

## Considered options

- The runner decides whether to resume. Rejected: the caller knows whether
  the reply fits the old session (ADR 0002: the runner reports, the caller
  decides).
- Continuing the old task run. Rejected: its record would change after it
  ended.
