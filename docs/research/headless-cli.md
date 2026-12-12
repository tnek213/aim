# Headless CLI facts for Claude Code, Codex and opencode

Research for [issue #3](https://github.com/tnek213/aim/issues/3). Gathered on 2026-12-12.

## Versions checked

| Tool | Latest release on 2026-12-12 | Locally checked `--help` |
| - | - | - |
| Claude Code | 2.1.346 (npm `@anthropic-ai/claude-code`) | 2.1.323 |
| Codex CLI | 0.177.3 ([release `rust-v0.177.3`](https://github.com/openai/codex/releases/tag/rust-v0.177.3), 2026-12-11) | 0.172.0 |
| opencode | 2.5.1 ([release `v2.5.1`](https://github.com/anomalyco/opencode/releases/tag/v2.5.1), 2026-12-09, npm `@opencode/cli`) | 2.4.2 |

The vendor docs pages carry no version or date of their own. They describe the current release. Where a page states a minimum version, it is quoted below.

Important: opencode V2 is a breaking rewrite of V1. The npm package `opencode-ai` is still V1 (1.19.6) and the V1 docs live at <https://opencode.ai/v1/docs/>. Several assumptions in the issue (`--attach`, `/session/:id/...` paths) are V1 facts. See the opencode section.

## Summary

| Question | Claude Code | Codex | opencode V2 |
| - | - | - | - |
| 1. Headless with event stream | `claude -p --output-format stream-json --verbose` | `codex exec --json` (JSONL) or `codex app-server` (JSON-RPC) | `opencode run --format json` (NDJSON) or `opencode serve` plus `GET /api/event` (SSE) |
| 2. Message into a running session | `--input-format stream-json`, write `{"type":"user",...}` lines to stdin | Not possible in `codex exec`. App-server `turn/steer` | `POST /api/session/{id}/prompt` with `delivery: "steer"` or `"queue"` |
| 3. Interrupt a turn | SIGINT, or a `control_request` with `subtype: "interrupt"` on stdin | App-server `turn/interrupt`. `codex exec`: unverified | `POST /api/session/{id}/interrupt`. `opencode run` handles SIGINT and SIGTERM |
| 4. Resume with new message | `claude -p --resume <id> "msg"` or `--continue` | `codex exec resume <id> "msg"` or `--last` | `opencode run --session <id> "msg"` or `--continue` |
| 5. No prompts, no stdin | `--permission-mode` (`bypassPermissions`, `dontAsk`, `auto`, ...), `--dangerously-skip-permissions`, `--permission-prompts none` | `--sandbox`, `--approve-for-me`, `--dangerously-bypass-approvals-and-sandbox` | `--auto`. Without it, `opencode run` rejects every ask |
| 6. Subscription in a container | `claude setup-token` then `CLAUDE_CODE_OAUTH_TOKEN` | Copy a file-backed `~/.codex/auth.json`, or `codex login --device-auth`, or access tokens | `opencode auth export` and `auth import`, or the "Claude Agent" provider over a Claude Code login |
| 6. API key in a container | `ANTHROPIC_API_KEY` (always used in `-p` when set) | `CODEX_API_KEY`, or `codex login --with-api-key` | Provider env var on the server process, such as `ANTHROPIC_API_KEY` |

## Claude Code

### 1. Headless with a machine-readable event stream

- `-p` / `--print` runs non-interactively. `--output-format` takes `text`, `json` or `stream-json`. ([headless](https://code.claude.com/docs/en/headless#get-structured-output), [CLI reference](https://code.claude.com/docs/en/cli-reference#cli-flags))
- Token streaming: `claude -p "..." --output-format stream-json --verbose --include-partial-messages`. Each line is one JSON event. `--include-partial-messages` "Requires `--print` and `--output-format stream-json`". ([headless, Stream responses](https://code.claude.com/docs/en/headless#stream-responses))
- The first event is normally `system/init` with model, tools, MCP servers and a `capabilities` array for feature detection. A `result` message ends each turn, and a later message can start another turn, so readers should match `result` by `type`. Retries appear as `system/api_retry`. ([headless](https://code.claude.com/docs/en/headless#read-session-metadata))
- `--bare` skips hooks, skills, MCP servers and CLAUDE.md discovery and is "recommended for scripted and SDK calls". The docs say it "will become the default for `-p` in a future release". Bare mode does not read `CLAUDE_CODE_OAUTH_TOKEN`. ([headless, bare mode](https://code.claude.com/docs/en/headless#start-faster-with-bare-mode))
- Without `--bare`, `-p` runs project hooks and connects project MCP servers "even in a folder you've never trusted". ([headless](https://code.claude.com/docs/en/headless#start-faster-with-bare-mode))

### 2. Send a message to a running session

- `--input-format` takes `text` or `stream-json`. Example: `claude -p --input-format stream-json --output-format stream-json --verbose`. ([CLI reference](https://code.claude.com/docs/en/cli-reference#cli-flags))
- Each stdin message "must be one newline-terminated JSON line". ([errors](https://code.claude.com/docs/en/errors#stream-json-input-carried-over-256m-characters-with-no-newline))
- Messages sent while a turn runs are queued. The `--max-turns` entry says "a message still queued when the limit ends a turn stays queued and starts a new turn". ([CLI reference](https://code.claude.com/docs/en/cli-reference#cli-flags))
- `--replay-user-messages` echoes stdin user messages on stdout as acknowledgement. ([CLI reference](https://code.claude.com/docs/en/cli-reference#cli-flags))
- The user message line shape is not spelled out on the CLI pages. The official Python Agent SDK writes this to the CLI's stdin ([client.py](https://github.com/anthropics/claude-agent-sdk-python/blob/main/src/claude_agent_sdk/client.py)):

  ```json
  {"type": "user", "message": {"role": "user", "content": "text"}, "parent_tool_use_id": null, "session_id": "default"}
  ```

  The SDK launches the CLI with `--output-format stream-json --verbose --input-format stream-json` ([subprocess_cli.py](https://github.com/anthropics/claude-agent-sdk-python/blob/main/src/claude_agent_sdk/_internal/transport/subprocess_cli.py)). Treat this wire format as an SDK internal that is visible in source but not a documented CLI contract.

### 3. Interrupt a turn

- Documented: "To end the turn instead, send SIGINT, or call the Agent SDK's `interrupt()`". SIGTERM exits with code 143 and leaves the turn unfinished with no result. ([headless, Stop a run with SIGTERM](https://code.claude.com/docs/en/headless#stop-a-run-with-sigterm))
- `interrupt()` is "Only available in streaming input mode". When `system/init` advertises `interrupt_receipt_v1` (v2.1.205 or later) it returns `still_queued` message UUIDs. `interrupt_cancel_queued_v1` (v2.1.219 or later) lets a "raw `interrupt` control request" carry `cancel_queued: true`. ([TypeScript SDK reference](https://code.claude.com/docs/en/agent-sdk/typescript))
- The raw request on stdin, as sent by the Python SDK ([query.py](https://github.com/anthropics/claude-agent-sdk-python/blob/main/src/claude_agent_sdk/_internal/query.py)):

  ```json
  {"type": "control_request", "request_id": "req_1_ab12cd34", "request": {"subtype": "interrupt"}}
  ```

  Same caveat as above: source, not a CLI doc page.
- On resume, the interrupted turn is left as is unless `CLAUDE_CODE_RESUME_INTERRUPTED_TURN=1`. ([headless](https://code.claude.com/docs/en/headless#stop-a-run-with-sigterm))

### 4. Resume a session with a new message

- `claude -p "Continue that review" --resume "$session_id"`, with the ID taken from `.session_id` of `--output-format json`. `--continue` picks the most recent conversation. ([headless, Continue conversations](https://code.claude.com/docs/en/headless#continue-conversations))
- `--resume` also accepts a name or the absolute path of a session `.jsonl` file, and finds an ID in any project on the machine (before v2.1.223 only the current project). `--fork-session` gives a new ID. `--session-id <uuid>` sets the ID up front. `--no-session-persistence` disables saving. ([CLI reference](https://code.claude.com/docs/en/cli-reference#cli-flags))
- `claude -p --continue` includes `-p` and SDK sessions, while interactive `--continue` skips them. ([CLI reference](https://code.claude.com/docs/en/cli-reference#cli-flags))

### 5. Run without permission prompts or stdin

- `--permission-mode` accepts `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`, or `manual` (alias of `default`, v2.1.200 or later). `--dangerously-skip-permissions` equals `--permission-mode bypassPermissions`. ([CLI reference](https://code.claude.com/docs/en/cli-reference#cli-flags))
- Since v2.1.302, `-p` runs start in Manual mode when nothing sets a mode, and a call that needs approval is denied unless a hook or `--permission-prompt-tool` approves it. `dontAsk` denies anything that would prompt. ([headless, Auto-approve tools](https://code.claude.com/docs/en/headless#auto-approve-tools))
- `--permission-prompts none` (v2.1.259 or later) denies prompts instead of waiting for an SDK host or prompt tool, and removes tools like `AskUserQuestion`. Denials appear as `permission_denied` system messages. ([headless](https://code.claude.com/docs/en/headless#turn-off-permission-prompts-in-unattended-runs))
- Stdin: piped stdin is read as extra input (10MB cap). If stdin cannot be read, Claude Code warns and continues with the command line prompt. ([headless, Pipe data](https://code.claude.com/docs/en/headless#pipe-data-through-claude))

### 6. Subscription vs API key in a container

- Subscription: `claude setup-token` runs the browser flow once and prints a one-year OAuth token. Set it as `CLAUDE_CODE_OAUTH_TOKEN`. Requires a Pro, Max, Ultra, Team or Enterprise plan. It cannot start Remote Control or fetch claude.ai connectors. ([authentication](https://code.claude.com/docs/en/authentication#generate-a-long-lived-token))
- Alternative: persist `~/.claude` (Linux credentials are in `~/.claude/.credentials.json`) and set `CLAUDE_CONFIG_DIR` to the volume so `.claude.json` survives too. ([devcontainer](https://code.claude.com/docs/en/devcontainer#persist-authentication-and-settings-across-rebuilds), [authentication](https://code.claude.com/docs/en/authentication#credential-management))
- API key: `ANTHROPIC_API_KEY`. "In non-interactive mode (`-p`), the key is always used when present." ([authentication, precedence](https://code.claude.com/docs/en/authentication#authentication-precedence))
- Precedence: cloud provider vars, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_API_KEY`, `apiKeyHelper`, `CLAUDE_CODE_OAUTH_TOKEN`, Anthropic profiles, then `/login` subscription. So a stray `ANTHROPIC_API_KEY` silently wins over a subscription token. ([authentication, precedence](https://code.claude.com/docs/en/authentication#authentication-precedence))
- `claude auth status` prints JSON with `authMethod` and exits 0 when logged in, 1 when not. ([CLI reference](https://code.claude.com/docs/en/cli-reference#cli-commands))

## Codex

### 1. Headless with a machine-readable event stream

- `codex exec --json` makes stdout a JSONL stream. Events: `thread.started`, `turn.started`, `turn.completed`, `turn.failed`, `item.*`, `error`. Items cover agent messages, reasoning, command executions, file changes, MCP tool calls, web searches and plan updates. ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode))
- `-o` / `--output-last-message <file>` and `--output-schema <file>` are also documented there. In source, `--json` has the alias `--experimental-json`. ([exec/src/cli.rs at rust-v0.177.3](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/cli.rs))
- For a long-lived process, `codex app-server` speaks JSON-RPC: default `stdio` transport as JSONL, experimental `websocket` (`--listen ws://IP:PORT`, "experimental and unsupported"). Client sends one `initialize` then `initialized`. Notifications include `turn/started`, `item/started`, `item/agentMessage/delta`, `item/completed`, `turn/completed`. ([app-server](https://learn.chatgpt.com/docs/app-server)) The `codex app-server --help` text labels the command `[experimental]` (0.172.0).

### 2. Send a message to a running session

- `codex exec` has no documented channel for input after start. Stdin is read once for the prompt.
- App-server: `turn/steer` will "append user input to the active in-flight turn for a thread". `expectedTurnId` must match the active turn, and the call fails if no turn is active. ([app-server](https://learn.chatgpt.com/docs/app-server))
- `codex exec --remote <ADDR>` connects to an existing app server (`--help`, 0.172.0). Not described on the docs page.

### 3. Interrupt a turn

- App-server: `turn/interrupt` requests cancellation, and the turn ends with `status: "interrupted"`. ([app-server](https://learn.chatgpt.com/docs/app-server))
- `codex exec`: no documented interrupt. SIGINT behaviour is unverified.

### 4. Resume a session with a new message

- `codex exec resume --last "<prompt>"` or `codex exec resume <SESSION_ID> "<prompt>"`. The session reuses its working directory, roots and sandbox. Pass `-C` or `--sandbox` before `resume` to override. ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode))
- `--help` (0.172.0) adds: the ID may be a UUID or a thread name, `-` reads the prompt from stdin, `--all` disables cwd filtering, and `codex exec fork` forks a session.
- App-server: `thread/resume`, then `turn/start`. ([app-server](https://learn.chatgpt.com/docs/app-server))

### 5. Run without permission prompts or stdin

- Default `codex exec` sandbox is read-only. `--sandbox` takes `read-only`, `workspace-write`, `danger-full-access`. ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode))
- Version difference: "`--full-auto` is no longer supported". Use `--sandbox workspace-write`, or `--approve-for-me` to route approvals through automatic review. ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)) The version that removed it was not found.
- `--dangerously-bypass-approvals-and-sandbox` skips all prompts and the sandbox, "Intended solely for running in environments that are externally sandboxed". It is in `--help` and source ([exec/src/cli.rs](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/cli.rs)), not on the docs page. A `--yolo` alias was not verified.
- App-server: `approvalPolicy` (`never`, `on-request`) and `sandbox` on `thread/start`, `sandboxPolicy` on `turn/start`. Approval requests arrive as `item/commandExecution/requestApproval` and `item/fileChange/requestApproval`, answered with `accept`, `acceptForSession`, `decline` or `cancel`. ([app-server](https://learn.chatgpt.com/docs/app-server))
- Stdin: if the prompt argument is omitted (or is `-`), the prompt is read from stdin. If both are given, stdin is extra context. So always pass the prompt as an argument and close or redirect stdin. ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode))
- Also relevant: `--skip-git-repo-check`, `--ephemeral`, `--ignore-user-config`, `--trust` (`--help`, 0.172.0).

### 6. Subscription vs API key in a container

- API key, recommended for automation: `CODEX_API_KEY` set for the run. Do not set it job-wide in workflows that run repository code. ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)) Or `printenv OPENAI_API_KEY | codex login --with-api-key`. ([auth](https://learn.chatgpt.com/docs/auth))
- Subscription: `codex login --device-auth` (device code, beta), or log in on a machine with a browser and copy `~/.codex/auth.json`, or forward `localhost:1455` over SSH. Storage is set by `cli_auth_credentials_store` (`file`, `keyring`, `auto`, `ephemeral`). ([auth](https://learn.chatgpt.com/docs/auth))
- CI guide for subscription auth: set `cli_auth_credentials_store = "file"`, seed `auth.json` only if missing, Codex refreshes it when `last_refresh` is older than about 8 days and writes it back, do not share one file across concurrent jobs, and do not use this on public repos. ([CI/CD auth](https://learn.chatgpt.com/docs/auth/ci-cd-auth))
- Access tokens: `printenv CODEX_ACCESS_TOKEN | codex login --with-access-token`, "intended for trusted scripts, schedulers, and private CI runners". Needs admin permission in Enterprise workspaces. ([auth](https://learn.chatgpt.com/docs/auth))
- App-server: `account/login/start` with `apiKey`, `chatgpt` or `chatgptDeviceCode`. `chatgptAuthTokens` is experimental. ([app-server](https://learn.chatgpt.com/docs/app-server))

## opencode (V2)

V2 changes the model: CLI commands talk to a shared background service by default, `--standalone` runs a private server, and `--server <url>` targets a given one. ([CLI intro](https://opencode.ai/docs/cli/)) `opencode run` uses the background service when it is already up "but never leaves a new one running". ([run.ts](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/cli/src/commands/handlers/run.ts))

### 1. Headless with a machine-readable event stream

- `opencode run --format json "..."` emits newline-delimited JSON. ([CLI commands](https://opencode.ai/docs/cli/commands/), [source mdx](https://github.com/anomalyco/opencode/blob/v2.5.1/services/site/src/docs/content/cli/commands.mdx))
- Event `type`s seen in source: part kinds (text, reasoning), `tool_use`, `step_start`, `step_finish`, `error`, `retry`, `background_wait`. Each line carries `type`, `timestamp`, `sessionID`. ([noninteractive.ts](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/cli/src/run/noninteractive.ts)) The event schema itself is not documented.
- CI example in the docs: `opencode run --standalone --model anthropic/claude-sonnet-5-5 "..."` with the API key as a secret. ([CLI commands](https://opencode.ai/docs/cli/commands/))
- Server: `opencode serve [--hostname] [--port] [--cors] [--stdio]`. `GET /api/event` is a `text/event-stream` that is "Volatile by contract: a slow consumer overflows and fails the stream". ([OpenAPI](https://opencode.ai/docs/openapi.json), [API reference](https://opencode.ai/docs/build/api)) The OpenAPI document calls itself "Experimental HttpApi surface", version 0.0.1.
- Server auth: `OPENCODE_PASSWORD` (HTTP Basic, user always `opencode`). `OPENCODE_SERVER_PASSWORD` still works. `OPENCODE_SERVER_USERNAME` was dropped in V2. ([migrate from V1](https://opencode.ai/docs/migrate-v1/))

### 2. Send a message to a running session

- `POST /api/session/{sessionID}/prompt` "Returns once the message is queued, not when the agent finishes". Body has `text`, an idempotency `id`, `delivery` and `resume`. `delivery: "steer"` (default) "delivers before the agent's next model call, even mid-work", `"queue"` waits until current work ends. `resume: false` stores it without starting the agent. ([OpenAPI](https://opencode.ai/docs/openapi.json))
- `opencode api` calls the running server from the shell, for example `opencode api session.list`. ([CLI commands](https://opencode.ai/docs/cli/commands/))

### 3. Interrupt a turn

- `POST /api/session/{sessionID}/interrupt`. "interrupted=false means nothing was running". With `resume=true` it continues with pending steer items. ([OpenAPI](https://opencode.ai/docs/openapi.json))
- `opencode run`: "SIGINT and SIGTERM interrupt this fiber", and the run cancels its session before exiting. ([run.ts](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/cli/src/commands/handlers/run.ts))

### 4. Resume a session with a new message

- `opencode run --session ses_4f2a1c "Check edge cases"` or `opencode run --continue "..."`. ([CLI commands](https://opencode.ai/docs/cli/commands/)) In V2, `--session` creates the session if the ID does not exist, and `--fork` forks before continuing (`opencode run --help`, 2.4.2).

### 5. Run without permission prompts or stdin

- `opencode run --auto` will "Auto-approve permissions that are not explicitly denied". ([CLI commands](https://opencode.ai/docs/cli/commands/)) Source also accepts `--yolo` and `--dangerously-skip-permissions` as the same thing. ([run.ts](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/cli/src/commands/handlers/run.ts))
- Without `--auto`, `opencode run` auto-rejects every permission ask and tells the model "This non-interactive run cannot ask the user for permission". Even with `--auto`, a request with `metadata.required` is rejected. ([noninteractive.ts](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/cli/src/run/noninteractive.ts))
- Config: an ordered `permissions` array of `allow`, `ask`, `deny` rules, last match wins, unmatched means `ask`. The base policy allows everything except `.env` reads. ([permissions](https://opencode.ai/docs/permissions/))
- Over HTTP, pending asks are listed at `GET /api/session/{id}/permission` and answered at `POST /api/session/{id}/permission/{requestID}/reply`. ([OpenAPI](https://opencode.ai/docs/openapi.json))
- Stdin: with a message argument, piped stdin is extra context, and an open but silent stdin does not block the run. ([run.ts source](https://github.com/anomalyco/opencode/blob/v2.5.1/packages/cli/src/run/run.ts))

### 6. Subscription vs API key in a container

- API key: set the provider variable, such as `ANTHROPIC_API_KEY`, "on the server process that runs model requests". With the background service that is not the shell running `opencode run`, hence `--standalone` in CI. A saved account beats an env connection. ([CLI providers](https://opencode.ai/docs/cli/providers/), [CLI commands](https://opencode.ai/docs/cli/commands/))
- Credentials live in the server's SQLite DB (`~/.local/share/opencode/opencode.db`), not V1's `auth.json`. "API-key entry and provider forms require an interactive terminal." ([CLI providers](https://opencode.ai/docs/cli/providers/))
- Moving a login into a container: `opencode auth export anthropic > credentials.json` then `opencode auth import credentials.json`. ([CLI commands](https://opencode.ai/docs/cli/commands/))
- Subscriptions: ChatGPT Plus or Pro "instead of an OpenAI API key", GitHub Copilot via device OAuth, OpenCode Go, and a "Claude Agent" provider that "uses your Claude Code login" and needs Claude Code 2.1.248 or later. ([providers](https://opencode.ai/docs/providers/), [CLI providers](https://opencode.ai/docs/cli/providers/))

### V1 differences (for older installs)

V1 (`opencode-ai` on npm) documents `opencode run --attach http://localhost:4096`, `opencode serve --port --hostname` with `OPENCODE_SERVER_PASSWORD`, `opencode auth login --provider --method` saving to `~/.local/share/opencode/auth.json`, and `OPENCODE_PERMISSION` for inline permission JSON. ([V1 CLI](https://opencode.ai/v1/docs/cli/)) V1 HTTP paths have no `/api` prefix. V2 notes that "the server API is an intentional breaking change". ([migrate from V1](https://opencode.ai/docs/migrate-v1/))

## Corrections to the issue's assumptions

- Confirmed: `claude -p --output-format stream-json`, `--input-format stream-json`, `claude --resume`, `codex exec --json`, `codex exec resume`, `codex app-server`, `opencode run --format json`, `opencode serve`, `opencode run --session`.
- Add for Claude: `--verbose` is needed with `stream-json` in examples, and `--include-partial-messages` for token deltas.
- Codex `--full-auto` is gone. Use `--sandbox workspace-write` or `--approve-for-me`.
- opencode `--attach` is V1 only. V2 uses `--server <url>`.

## Unverified

- The Claude stream-json stdin message and `control_request` shapes come from the Python Agent SDK source, not a CLI doc page.
- `codex exec` behaviour on SIGINT, and whether partial `--json` output ends with `turn.failed` or nothing.
- Which Codex version removed `--full-auto`, and whether a `--yolo` alias exists for Codex.
- The full opencode `--format json` event schema (only read from source) and the `GET /api/event` event names.
- Whether vendor terms allow driving a consumer subscription from an orchestrator like aim. Not researched.
- Exact release dates of the Claude Code minimum versions quoted.
