# Codex auth.json sharing and SIGINT behaviour

Research for [issue #19](https://github.com/tnek213/aim/issues/19). Gathered on 2026-12-12. Builds on `docs/research/headless-cli.md` on the `research/headless-cli` branch.

## Sources and versions

- Codex source at the latest release, [`rust-v0.177.3`](https://github.com/openai/codex/tree/rust-v0.177.3) (2026-12-11). All `codex-rs/...` links below point at that tag. Local `codex --help` is 0.172.0.
- OpenAI docs: [Authentication](https://learn.chatgpt.com/docs/auth), [CI/CD auth](https://learn.chatgpt.com/docs/auth/ci-cd-auth), [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode).
- openai/codex issues, cited where used. A maintainer comment counts as first-party but is not a documented contract.

Nothing was run against a real account. No sign-in, no real session, `~/.codex` untouched. Every claim below comes from reading docs and source.

## Summary

| Question | Answer |
| - | - |
| Per-Session copies of `auth.json`, written back to a master | Unsafe. Refresh tokens rotate. A refresh in one copy retires the refresh token the other copies hold, after a grace window. Write-back is last-writer-wins and can store a retired token |
| Does a refresh in one copy invalidate the others? | Yes for the refresh token, after a grace window "on the order of an hour" (maintainer, not documented). The other copies keep working until their access token expires, then fail with `refresh_token_reused` |
| Safe way to run several Sessions on one subscription | Let every Session use the same physical `auth.json` file on one machine. Codex locks and compare-and-saves across processes and re-reads the file before refreshing. Either share one `CODEX_HOME`, or give each Session its own `CODEX_HOME` whose `auth.json` is a symlink to the Plan's master file. Not one at a time |
| `codex exec --json` on SIGINT / SIGTERM (Unix) | Caught. Sends `turn/interrupt` to its in-process server, waits for the turn to end, exits with code 1 |
| End of the JSONL stream | No `turn.completed` and no `turn.failed`. The stream just ends. An `error` line can appear if something fails on the way |
| Session saved and resumable? | Yes, per source. History keeps the user prompt, completed items and a `<turn_aborted>` marker. `codex exec resume <id> "<msg>"` continues it. Not tested end to end with `exec` |
| What the resumed session sees | The original prompt, whatever finished before the cut, then a user-role `<turn_aborted>` message saying the user interrupted on purpose and aborted tools may have partially run, then the new message |

## 1. Parallel Sessions on one subscription

### What the docs say

- `auth.json` lives under `CODEX_HOME` (default `~/.codex`) with file storage. "Codex refreshes tokens automatically during use before they expire." "The CLI and extension share the same cached login details." ([auth](https://learn.chatgpt.com/docs/auth))
- The CI guide: Codex writes new tokens and `last_refresh` back to `auth.json` after a refresh and has a refresh-and-retry path on `401`. Its rules: "Use one `auth.json` per runner or per serialized workflow stream." "Do not share the same file across concurrent jobs or multiple machines." One listed cause of a dead session is "another machine or concurrent job rotated the token first". ([CI/CD auth](https://learn.chatgpt.com/docs/auth/ci-cd-auth))

The CI rule is written for runners that restore and save copies of the file. It names token rotation as the failure. It does not discuss several processes on one machine reading one file, which is what the interactive CLI and IDE extension do every day.

### Refresh tokens rotate

- Codex classifies three server error codes on refresh: `refresh_token_expired`, `refresh_token_reused` and `refresh_token_invalidated`. The `reused` message is "your refresh token was already used". All three are permanent failures that need a new sign-in. ([manager.rs L248-L256](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L248-L256), [manager.rs L1902-L1930](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L1902-L1930))
- A test fixture shows the server text: "Your refresh token has already been used to generate a new access token." ([util.rs](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/util.rs#L22-L37))
- The refresh response may carry a new `refresh_token`, which Codex stores in place of the old one. ([manager.rs `persist_tokens`](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L1798-L1842))
- Grace window: an OpenAI maintainer wrote that the server "allows a refresh token to be used multiple times over a limited time window (on the order of an hour) before it is permanently invalidated". ([openai/codex#10332](https://github.com/openai/codex/issues/10332#issuecomment-3831635259), comment by `etraut-openai`, 2026-02-01) Unverified against any doc, and the length is not stated precisely.
- When Codex refreshes: proactively when the access token expires within 5 minutes, or, if the expiry cannot be read, when `last_refresh` is older than 8 days. Also on a `401`. ([manager.rs L245-L246](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L245-L246), [manager.rs L3766-L3784](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L3766-L3784))

### Why per-Session copies with write-back are unsafe

With independent copies A and B of one login:

1. A refreshes. The server issues a new pair and retires A's (and B's) refresh token after the grace window.
2. B keeps working on its own access token until it nears expiry, then refreshes with the retired token. Inside the grace window it gets a new pair of its own. Outside it gets `refresh_token_reused` and the copy is dead.
3. Writing copies back to the master is last-writer-wins. A Session that never refreshed, or refreshed with an older token, can overwrite a newer master. The CI guide warns against exactly this kind of lost refresh ("an old file was restored").

Whether A's refresh also revokes B's current access token right away is unverified. Nothing in source or docs says so, and the access token is a JWT with its own expiry.

Merging carefully (write back only if `last_refresh` is newer) narrows the gap but cannot stop two copies from both refreshing, and aim would be reimplementing what Codex already does on a shared file.

### What Codex does on a shared file

The login code is built for several processes using one `auth.json`:

- Before asking the server, a refresh takes an in-process lock (one-permit semaphore) and does a "guarded reload": it re-reads storage, and if the stored token differs from its cached one it uses that and skips the network refresh. ([manager.rs L3566-L3632](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L3566-L3632))
- On a `401` it first reloads from disk (if the account ID matches), then refreshes. ([manager.rs L2079-L2090](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L2079-L2090))
- Saving refreshed tokens is a locked compare-and-save. It takes an OS file lock on `CODEX_HOME/auth.lock`, re-reads the file, refuses with "Account credentials changed during refresh." if the stored tokens are no longer the ones it refreshed from, and writes only if the file is still unchanged. ([manager.rs `persist_tokens`](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/manager.rs#L1798-L1842), [storage.rs L194-L237](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage.rs#L194-L237))
- A second lock, `auth.json.lock`, sits next to the resolved target of `auth.json`. The module doc: "Serializes cooperating processes' credential commits, including compare-and-save." It waits up to 5 seconds. ([storage_commit.rs](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage_commit.rs#L1-L70))
- Writes are atomic: a temp file in the same directory, `fsync`, then rename. "Readers see the complete old or new document, never a truncated auth.json." ([storage.rs L274-L296](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage.rs#L274-L296))

Known gap: the network refresh call itself is not under the cross-process lock ("network requests never hold it", [storage_commit.rs L2](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage_commit.rs#L2)). Two processes can still refresh at the same moment. The maintainer says the server grace window covers that race ([#10332](https://github.com/openai/codex/issues/10332)), and the compare-and-save keeps the loser from overwriting the winner.

### Per-Session `CODEX_HOME` with a symlinked `auth.json`

If aim wants a separate `CODEX_HOME` per Session (own config, own `sessions/` rollouts), the source supports pointing `auth.json` at a shared file by symlink:

- `auth.json` is resolved through up to 40 symlinks, writes go to the target (the link stays), and the commit lock is placed next to the target so that "resolvable chains must share the target's commit lock". ([storage_file.rs L10-L32](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage_file.rs#L10-L32), [storage_commit.rs L28-L39](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage_commit.rs#L28-L39), [storage_tests.rs](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage_tests.rs#L19-L40))
- Hard links are refused: "atomic credential replacement does not support hard-linked files". ([storage_file.rs L46-L55](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/login/src/auth/storage_file.rs#L46-L55))
- Caveat: the `CODEX_HOME/auth.lock` taken by `lock_for_write` is per home, so with several homes only the shared `auth.json.lock` and the compare step serialize writers. That is enough for correctness per the code above, but this setup is not documented. Treat it as supported by source and tests, not by docs.
- Set `cli_auth_credentials_store = "file"` in each home so the keyring is not used. ([CI/CD auth](https://learn.chatgpt.com/docs/auth/ci-cd-auth))
- Resume looks up rollouts under that home's `sessions/` directory ([rollout/src/lib.rs L88](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/rollout/src/lib.rs#L88)), so `codex exec resume` must run with the same `CODEX_HOME` as the original Session.

### Shutdown during a refresh

Rotation also makes it risky to kill a process while a refresh is in flight. [openai/codex#62688](https://github.com/openai/codex/issues/62688) (open, found with a mock OAuth server on 0.171.0) shows `codex app-server` exiting on stdin EOF or SIGTERM before it writes the rotated token, leaving the retired one in `auth.json`. A proactive refresh at startup is awaited before work begins, so this needs a background `401`-triggered refresh at the moment of exit. Whether `codex exec` has the same gap is unverified. Within the grace window the next process can still refresh with the old token, which softens this.

### Recommendation for aim

- One physical `auth.json` per Plan, on the machine (or volume) where its Sessions run. Never copy it per Session, never write copies back.
- Run Sessions in parallel against that file, either through a shared `CODEX_HOME` or a per-Session `CODEX_HOME` whose `auth.json` is a symlink to the Plan's file.
- Sessions on different machines or containers that cannot share the file need their own login each (separate `codex login`), or must run one at a time with the file handed over after each run, as the CI guide describes.
- Prefer SIGINT over SIGKILL when stopping a Session, so a refresh in flight is more likely to land.
- Subscription usage limits are shared across all Sessions of the Plan regardless. Not researched further.

## 2. Interrupting `codex exec --json`

The docs do not cover interrupts, signals or exit codes for `codex exec` ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)). Everything here is from source, and no integration test in `codex-rs/exec/tests` sends a signal.

### Signal handling

- On Unix, `codex exec` installs handlers for SIGINT (`ctrl_c`) and SIGTERM. Either one sends a single interrupt to the turn loop and tells the output writer it was interrupted. On Windows only Ctrl+C is handled. ([exec/src/lib.rs L1372-L1388](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/lib.rs#L1372-L1388))
- The turn loop answers by sending `turn/interrupt` to the in-process app server, untargeted so that it also works before the turn is announced. ([exec/src/lib.rs L1561-L1590](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/lib.rs#L1561-L1590))
- Core cancels the running task, gives it 100 ms to finish (so completed tool results can drain), then aborts it. ([core/src/tasks/mod.rs L87](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/core/src/tasks/mod.rs#L87), [tasks/mod.rs `handle_task_abort`](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/core/src/tasks/mod.rs#L1245-L1300))
- The turn then completes with status `Interrupted`. Exec marks that as an error, unsubscribes, shuts down the server, and exits with code 1. ([exec/src/lib.rs L1612-L1625](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/lib.rs#L1612-L1625), [exec/src/lib.rs L1716-L1726](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/lib.rs#L1716-L1726))
- The handler task waits for one signal only. A second SIGINT or SIGTERM is most likely ignored, because Tokio keeps the handler installed and the default action is not restored. Unverified, inferred from Tokio semantics. SIGKILL is the fallback.

### What the JSONL stream shows

- The JSONL processor maps `Completed` to `turn.completed` and `Failed` to `turn.failed`. For `Interrupted` it emits nothing and starts shutdown. ([event_processor_with_jsonl_output.rs L584-L609](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L584-L609)) The public event types have no interrupted variant. ([exec_events.rs](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/exec_events.rs))
- So after SIGINT the stream ends after the last `item.*` line, with no terminal turn event. aim should treat "stdout closed, no `turn.completed` or `turn.failed`, exit code 1" as interrupted.
- After the signal, each further write gets a shared 100 ms budget. If the reader is not draining the pipe in that time, the rest of the output is dropped, exit code is 1, and `--output-last-message` is not written. ([exec/src/event_processor.rs L196-L240](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/event_processor.rs#L196-L240), [exec/src/lib.rs L1716-L1726](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/lib.rs#L1716-L1726)) aim should keep reading stdout until EOF.
- Whether in-progress items (a running command, for example) get a closing `item.completed` line before the stream ends is unverified.

### Is the session saved, and what does resume see?

- On an interrupt, core records a model-visible marker in the thread history before the abort event: a user-role message wrapped in `<turn_aborted>` with the text "The user interrupted the previous turn on purpose. Any running unified exec processes may still be running in the background. If any tools/commands were aborted, they may have partially executed." ([core/src/context/turn_aborted.rs](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/core/src/context/turn_aborted.rs#L11-L13), [tasks/mod.rs L121-L142](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/core/src/tasks/mod.rs#L121-L142))
- The marker is on by default and can be turned off with `agents.interrupt_message = false` in config. ([core/src/config/mod.rs L4414-L4418](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/core/src/config/mod.rs#L4414-L4418))
- A core test interrupts a turn, restarts Codex from the saved thread, sends a follow-up, and checks that the next model request contains, in order, the original prompt, `<turn_aborted>`, and the follow-up. ([core/tests/suite/model_visible_layout.rs](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/core/tests/suite/model_visible_layout.rs#L236-L262)) Another test checks the marker reaches the next request in the same process. ([abort_tasks.rs L748-L816](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/core/tests/suite/abort_tasks.rs#L748-L816))
- Exec does not use `--ephemeral` by default, so the thread is written to the rollout under `CODEX_HOME/sessions` and can be resumed with `codex exec resume <id> "<message>"`. The ID is in the `thread.started` line, which comes before the turn starts.
- So the resumed session sees: the original user prompt, the items that finished before the cut (completed tool calls and their results, messages that were fully received), the `<turn_aborted>` note, then the new message. Background processes started through unified exec may still be running.
- Unverified: a full `codex exec` SIGINT then `codex exec resume` round trip was not run, and whether a partly streamed assistant message is kept in history was not checked.

## Unverified

- The refresh token grace window ("on the order of an hour") rests on one maintainer comment, not docs.
- Whether a refresh revokes other holders' current access tokens immediately.
- The per-Session `CODEX_HOME` with a symlinked `auth.json` setup is supported by source and unit tests but not documented, and was not run.
- Whether `codex exec` can exit mid-refresh and leave a retired token, as reported for `codex app-server` in #62688.
- Whether a second SIGINT is ignored, and whether in-progress items get a closing `item.completed` before the stream ends.
- The end-to-end `codex exec` interrupt and resume round trip, and whether partial assistant text survives in history.
