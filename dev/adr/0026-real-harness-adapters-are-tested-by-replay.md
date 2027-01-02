# Real harness adapters are tested by replay

Each real **Harness** adapter is tested in `check` against a stub executable
that the test gives it in place of the harness's CLI. The stub replays output
recorded from a real run of that harness, so the adapter's parsing, exit
handling and resume are tested without a network or an **Account**. The
recordings are made by hand from real runs, stripped of anything private, and
kept beside the tests.

Tests against the real harnesses have their own pytest marker and their own
command. They run now and then by hand, never in `check` or CI (ADR 0011).
The runner's own paths are tested through its interface with the fake harness
(ADR 0018, ADR 0019).

## Considered options

- Testing real adapters only against the real harnesses. Rejected: nothing
  would catch a parsing mistake in the normal dev loop.
- Running the real-harness tests in CI on a schedule. Rejected: it needs
  provider secrets in a public repo's CI and spends **Quota**.
