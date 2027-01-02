# Completing the agent runner

What is left to complete `aim.runner` after its walking skeleton, in the order
to build it. Each step removes the `PathNotBuilt` and `TODO(skeleton)` markers
it names, and its strict xfail tests in `tests/runner/test_paths_not_built.py`
turn into plain tests.

## Scope

In:

- The real harness adapters for Claude Code, Codex and opencode, behind one
  composite adapter that picks by the **Agent setup**'s harness, so the runner
  keeps one Harness port.
- Local Environments without a **Sandbox**, laid out as a **Workspace** with
  AIM's folder beside it (ADR 0024). A missing **Harness** on the host makes
  its agent setups unavailable.
- The SQLite record store in `aim/store/` (ADR 0011, ADR 0012), with the
  in-memory store kept as a fake.
- **Accounts** that point to each harness's own login (ADR 0020).
- The **Quota** check before each **Attempt** (ADR 0006) and a minimal
  correction of **Estimates**: one factor for each account, model and effort,
  from tokens used against tokens estimated, kept in SQLite.

Out:

- The **Planner**, with the headroom factor behind **Limits**. Until it
  exists, the front ends pass limits as options, with no limit by default.
- The **Executor**, with the pick of an **Environment setup**.
- **Ticket sources**.
- Real Sandboxes, installing harnesses, fading out old corrections, a
  **Task** that tightens an account's safety margin, and several task runs
  that spend one account at once.

## Order

Step 1 blocks every other step. Steps 2 to 5 change the same run loop, so they
go one after another. Step 6 can start once step 1 has settled the Harness
port, and runs beside steps 2 to 5. Step 7 comes last.

1. Fall-through core, on the fakes.
    - Every failure falls through to the next agent setup (ADR 0005): not on
      offer, could not start, crashed, gave up, a bad envelope or answer, and
      evidence that does not cover the criteria.
    - Needs input ends the task run at once (ADR 0021).
    - Awaiting verification (ADR 0016).
    - The outcome when no agent setup is left (ADR 0017).
    - A later attempt's **Instructions** on going on from a **Handover**
      (ADR 0009).
2. Workspace layout and starting over.
    - The Environments port and its fake lay out a workspace with AIM's
      folder beside it (ADR 0024).
    - A fresh environment when an agent starts over, at most 3 times per
      attempt, the old one kept until the attempt ends (ADR 0009).
    - After an attempt with no handover, the transcript goes beside the
      workspace for the next agent (ADR 0010, ADR 0024).
3. SQLite record store and interrupted task runs.
    - The store, with transcripts compressed (ADR 0012).
    - Owner and heartbeat, interrupted task runs marked and listed, agents
      that die with AIM (ADR 0023).
    - The CLI shows interrupted task runs when it starts, and the REST server
      lists them (ADR 0023).
    - The REST server finds a task run it did not start, such as one from
      before a restart, in the record store, for its status and result.
4. Limits, cancel and follow-ups.
    - Limits kept as they are spent, the time limit by a timer, the wrap-up
      reserve and the handover by resuming the session (ADR 0022).
    - Cancel, with the same wrap-up (ADR 0010, ADR 0022). In the CLI, Ctrl-C
      cancels the task run and prints its result.
    - The CLI and the REST server take **Limits** for each agent setup.
    - A follow-up task run that resumes the session with the human replies,
      then falls through (ADR 0015).
5. Quota.
    - The check before each attempt, the wait within the allowed wait, and
      not enough quota as an attempt status (ADR 0006).
    - Keeping the quota the harness reports, and the minimal correction of
      estimates.
6. Real harness adapters, in the order Claude Code, Codex, opencode.
    - First find out how each harness's headless CLI starts, resumes, reports
      use and quota, and names its session. A harness that picks its own
      session id gets it mapped to the runner's id once it reports it (ADR
      0015).
    - The composite adapter.
7. Accounts and wiring.
    - Accounts from a local config file (ADR 0020).
    - The front ends wire the real adapters, the fakes move to `tests/fakes/`
      and the front ends' `TODO(skeleton)` imports of them go (ADR 0025).
    - `docs/architecture.md` shows the real adapters in place of the fakes.

## Tests

Every runner path is tested through `AgentRunner` and its handle, with the
fake harness and fixture scripts (ADR 0018, ADR 0019). New fixtures:

- A resumable session, for the wrap-up handover and for follow-ups: the fake
  harness runs a resume script with the message it was given.
- An agent that hangs without output, for the time limit and for cancel.
- An agent that reports quota, and setups with quota that fits, does not fit,
  or resets within the allowed wait, driven by the fake clock.
- An agent that starts over once, and one that starts over past the cap.
- An agent that crashes with no handover, and a next one that reads the
  transcript beside its workspace.

The SQLite store is tested through the RecordStore port, against the same
cases as the in-memory store. Interrupted task runs are tested by writing a
stale owner, then starting a runner.

Each real harness adapter is tested in `check` against a stub executable that
replays recorded output (ADR 0026). Tests against the real harnesses have
their own marker and command, and are run by hand.

## Held back

Some steps build less than the full thing on purpose. The step that builds one
leaves a `TODO(later)` comment at the spot where the fuller version goes,
naming what is held back, so a search for `TODO(later)` finds them all.
`TODO(skeleton)` is different: every one of those goes before this effort is
done.

- Environments are local folders, with no **Sandbox**. Its marker is already
  on `EnvironmentRef`.
- Step 4: one wrap-up reserve for every kind of limit (ADR 0022), at the
  reserve.
- Step 4: front ends take **Limits** as options until the **Planner** sets
  them with headroom, at those options.
- Step 5: the safety margin and paid extra usage are set per **Account** only,
  and nothing coordinates several task runs that spend one account at once, at
  the quota check.
- Step 5: corrections of **Estimates** use tokens only and never fade out, in
  the correction.
- Step 6: a missing **Harness** makes its agent setups unavailable and is never
  installed, where the adapter lists what is available.
- Step 7: accounts come from a local config file, not from each **User**, where
  the front ends read them.
