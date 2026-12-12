# Reading quota and token cost per Plan

Research for [issue #4](https://github.com/tnek213/aim/issues/4). Sources were read on 2026-12-12. Local checks ran against Claude Code 2.1.323, codex-cli 0.172.0 and opencode v2.4.2.

## Question

For each Plan aim may use, how can a program find out, without a human, how much subscription quota is left and when it resets, and how many tokens a Session used and what they cost on an API account? Which official mechanism exists per Plan, how fine and how fresh is it, and where is there none?

## Summary

| Plan | Quota left and reset | Tokens per Session | Cost per Session | Authoritative billing |
| --- | --- | --- | --- | --- |
| Claude subscription (Pro, Max, Ultra) | `claude -p "/usage"` returns `usage_report.rate_limits.limits[]` with no model call. Also `rate_limits` in status line JSON and `rate_limit_event` in stream JSON | `usage` and `modelUsage` on the result message | Not billed per token. `total_cost_usd` is a list-price estimate only | None per token. Usage credits spend appears in `extra_usage` |
| Claude Team or Enterprise seat | Same as above (seat has a 5-hour and a weekly window) | Same | Estimate only | Enterprise: Analytics API, data up to about 4 to 24 hours old |
| Anthropic API key | No quota. Per-minute rate limits in `anthropic-ratelimit-*` headers. Monthly spend cap shows only as a 429 | `usage` on every Messages response, and on the Claude Code result message | `total_cost_usd` estimate client side | Admin API usage and cost endpoints, delayed about 30 minutes (legacy) or up to 24 hours (analytics) |
| ChatGPT plan used by Codex | `codex app-server` method `account/rateLimits/read` and notification `account/rateLimits/updated` | `turn.completed.usage` in `codex exec --json`, `thread/tokenUsage/updated` in app-server | Not computed by Codex | Usage dashboard only (web) |
| OpenAI API key used by Codex | No quota. `x-ratelimit-*` headers | Same as above | Not computed by Codex. Multiply tokens by the price list yourself | Admin API `/v1/organization/usage/*` and `/v1/organization/costs` |
| opencode with OpenCode Go | `GET /api/experimental/usage/limits` on the opencode server | Assistant messages carry `tokens`. `opencode stats --json` aggregates | Assistant messages carry `cost` in USD | OpenCode Console |
| opencode with a ChatGPT plan | Not exposed by opencode. Use Codex app-server with the same login | `tokens` on messages | Shown as no cost | Usage dashboard only |
| opencode with Claude Agent | Not exposed by opencode. Use Claude Code `/usage` | Unverified | Unverified | As Claude subscription |
| opencode with an API key provider | Only what the provider exposes | `tokens` on messages | `cost` computed from the model catalog price | The provider's own billing API |
| Local model | No quota | `tokens` if the server reports them | Zero unless a price is configured | None |

## Claude subscriptions (Pro, Max, Ultra, Team, Enterprise)

Subscription usage is metered in rolling windows, not in dollars. Team and Enterprise seats have "a rolling five-hour window and a weekly window", shared with Claude chat and Cowork ([Claude Code costs](https://code.claude.com/docs/en/costs#claude-for-teams-and-enterprise)).

### 1. `/usage` as a non-interactive prompt (best fit for aim)

Sending `/usage` as the prompt returns the `/usage` report as an assistant message. With Agent SDK v0.3.273 or later, that message carries a structured `usage_report` field of type `SDKUsageReport` ([Agent SDK TypeScript reference, SDKAssistantMessage and SDKUsageReport](https://code.claude.com/docs/en/agent-sdk/typescript#sdkusagereport)). The type is marked experimental.

* `rate_limits.limits[]` has one row per meter: `kind` (for example `session`, `weekly_all`, `weekly_scoped`), `group`, `percent` (0 to 100), `resets_at` (ISO 8601), `scope` (a model or surface for scoped meters), `severity` and `is_active`. The docs say to classify rows by `kind` and render them in server order.
* `rate_limits.extra_usage` has usage credits spend: `is_enabled`, `monthly_limit`, `used_credits`, `utilization`, `currency`. Amounts are in minor units (cents).
* `session` has Claude Code's running totals for the current session (`total_cost_usd`, `model_usage` and so on).

Conditions: the session must use a claude.ai credential with a known plan type or the `user:profile` scope, and the account must not be on usage-based billing. A `claude setup-token` token in `CLAUDE_CODE_OAUTH_TOKEN` does not qualify by default because it only has `user:inference` ([same section](https://code.claude.com/docs/en/agent-sdk/typescript#sdkassistantmessage)). API key sessions get the text without the field.

Verified locally on 2026-12-12 with Claude Code 2.1.323: `claude -p "/usage" --output-format stream-json --verbose` printed an assistant message with model `<synthetic>` and a `usage_report` containing `session`, `weekly_all` and `weekly_scoped` rows plus `extra_usage`. The result message reported `total_cost_usd: 0` and zero tokens, so the probe itself does not consume quota.

Freshness and limits: the data comes from a server usage endpoint that can itself be rate limited. Interactive `/usage` then falls back to bars cached in the last 60 minutes and shows `Showing last-known usage` ([costs, when the usage request fails](https://code.claude.com/docs/en/costs#when-the-usage-request-fails)). Whether the `-p` path falls back the same way is unverified. aim should poll sparingly.

### 2. Status line JSON

A status line command receives `rate_limits.five_hour.used_percentage`, `rate_limits.seven_day.used_percentage` and matching `resets_at` (Unix epoch seconds) ([status line docs](https://code.claude.com/docs/en/statusline)). The object appears only for Pro, Max and Ultra subscribers (or behind a Claude apps gateway with spend limits), only after the first API response in a session, and each window can be absent. The same JSON has `cost.total_cost_usd` and `context_window.*`. This works for aim only if aim installs a status line script in the sessions it runs, and it only covers interactive sessions.

### 3. `rate_limit_event` in stream JSON

`claude -p --output-format stream-json` and the Agent SDK emit `SDKRateLimitEvent` messages with `rate_limit_info.status` (`allowed`, `allowed_warning`, `rejected`), `resetsAt` and `utilization` ([TypeScript reference, SDKRateLimitEvent](https://code.claude.com/docs/en/agent-sdk/typescript#sdkratelimitevent)). The docs describe it as "emitted when the session encounters a rate limit", so it is a warning signal during a Session, not a full readout. Which window `utilization` refers to is not documented (unverified). A `rejected` event with `errorCode: "credits_required"` means included usage is exhausted (Claude Code v2.1.181 or later).

### 4. Errors

"You've hit your session limit" and "You've hit your weekly limit" messages include the reset time. Model-family limits ("You've hit your Opus limit") can be avoided by switching model family ([costs, when a developer asks about a limit](https://code.claude.com/docs/en/costs#when-a-developer-asks-about-a-limit)). `system/api_retry` events carry `error: "rate_limit"` ([headless docs](https://code.claude.com/docs/en/headless#handle-api-retries)).

### 5. Team and Enterprise reporting

The spend report in org analytics is updated daily and covers usage credits only. Usage inside the seat allowance "isn't metered in dollars". Enterprise has the Enterprise Analytics API with a `read:analytics` key ([costs](https://code.claude.com/docs/en/costs#claude-for-teams-and-enterprise)). These are too slow for scheduling decisions.

### Not official

Third-party tools read an OAuth usage endpoint directly. It is not documented by Anthropic and was not checked here. aim should use the `/usage` path above instead.

## Anthropic API (Claude Console API key)

There is no quota window. Two limits apply: per-minute rate limits and a monthly spend cap.

### Per Session tokens and cost

* Every Messages API response has a `usage` object with `input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `server_tool_use` and `service_tier` ([Messages API reference](https://platform.claude.com/docs/en/api/messages)).
* Claude Code: the result message of `claude -p --output-format json` or `stream-json` has `total_cost_usd`, `usage` and per-model `modelUsage` ([headless docs](https://code.claude.com/docs/en/headless#pipe-data-through-claude), [cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking)). `modelUsage` includes subagents and `usage` undercounts when subagents run. `total_cost_usd` is computed client side from a bundled price table and "can drift from what you are actually billed". The managed setting `modelPricing` (v2.1.242 or later) makes the estimate use contracted rates ([costs](https://code.claude.com/docs/en/costs#report-spend-at-your-contracted-rates)). Resumed sessions report the whole conversation's total.
* OpenTelemetry: Claude Code exports `claude_code.cost.usage` (USD) and `claude_code.token.usage` with a `model` attribute, every 60 seconds by default (`OTEL_METRIC_EXPORT_INTERVAL`) ([monitoring docs](https://code.claude.com/docs/en/monitoring-usage)).

### Rate limits

Response headers `anthropic-ratelimit-{requests,tokens,input-tokens,output-tokens}-{limit,remaining,reset}`, with resets in RFC 3339 and token counts rounded to the nearest thousand ([rate limits](https://platform.claude.com/docs/en/api/rate-limits)). Claude Code does not surface these headers in its output (not found in its docs).

### Spend cap and billing

* When the monthly spend cap is reached, requests return 429 with `error.details.error_code: "enforced_spend_limit_reached"` and no `retry-after`. Usage resumes at 00:00 UTC on the first of the next month ([rate limits, reaching your spend cap](https://platform.claude.com/docs/en/api/rate-limits#reaching-your-spend-cap)).
* Usage and Cost Analytics API (recommended): `GET /v1/organizations/analytics/usage` and `/analytics/cost`, Admin API key, buckets of `1m`, `1h` or `1d`. Data "typically refreshes within 4 hours" and "can take up to 24 hours", and each response has `data_refreshed_at` ([analytics API](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api#data-freshness)).
* Usage and Cost API (legacy): `/v1/organizations/usage_report/messages` (buckets `1m`, `1h`, `1d`) and `/v1/organizations/cost_report` (daily only, in cents). Usage "typically appears within about 30 minutes". Polling once per minute is supported ([usage and cost API](https://platform.claude.com/docs/en/build-with-claude/usage-cost-api)).
* No documented endpoint for remaining prepaid credit balance was found (unverified that none exists).

## ChatGPT plans used through Codex

ChatGPT Work and Codex share usage limits. Plus and Business have a five-hour limit and a weekly limit, and "Pro plans currently have no five-hour limit". Current limits are on the [usage dashboard](https://chatgpt.com/codex/settings/usage) and in the TUI with `/status` ([Codex pricing](https://learn.chatgpt.com/docs/pricing)).

### Quota: `codex app-server`

`codex app-server` speaks JSON-RPC over stdio ([app-server docs](https://learn.chatgpt.com/docs/app-server), source in [openai/codex `codex-rs/app-server`](https://github.com/openai/codex/tree/main/codex-rs/app-server)).

* `account/rateLimits/read` returns `rateLimits` (single bucket view) and `rateLimitsByLimitId` (keyed by metered bucket, for example `codex`). Each bucket has `primary` and `secondary` windows of `{usedPercent, windowDurationMins, resetsAt}` (Unix seconds), plus `credits` (`hasCredits`, `unlimited`, `balance`), `planType`, `rateLimitReachedType`, `spendControlReached` and `individualLimit` ([app-server docs, rate limits](https://learn.chatgpt.com/docs/app-server), [RateLimitSnapshot.ts at commit 48056df](https://github.com/openai/codex/blob/48056df0e4609ead93c7224c0a0d15f8aa107ecb/codex-rs/app-server-protocol/schema/typescript/v2/RateLimitSnapshot.ts)).
* `account/rateLimits/updated` is a notification "emitted whenever a user's ChatGPT rate limits change", so a long-lived app-server gives near real time updates during Sessions.
* `account/usage/read` returns lifetime and daily token totals for ChatGPT auth only. It is not a quota readout.

Verified locally on 2026-12-12 with codex-cli 0.172.0 on a Plus login: `initialize`, `initialized`, then `account/rateLimits/read` returned bucket `codex` with a primary window of 300 minutes and a secondary window of 10080 minutes (7 days), no turn needed.

### Tokens per Session

* `codex exec --json` emits `turn.completed` with `usage: {input_tokens, cached_input_tokens, cache_write_input_tokens, output_tokens, reasoning_output_tokens}` ([non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode), [exec_events.rs at 48056df](https://github.com/openai/codex/blob/48056df0e4609ead93c7224c0a0d15f8aa107ecb/codex-rs/exec/src/exec_events.rs)). The exec JSONL stream carries no rate limit events (checked in the same source file).
* App-server emits `thread/tokenUsage/updated` with `total` and `last` breakdowns and `modelContextWindow` ([ThreadTokenUsage.ts](https://github.com/openai/codex/blob/48056df0e4609ead93c7224c0a0d15f8aa107ecb/codex-rs/app-server-protocol/schema/typescript/v2/ThreadTokenUsage.ts)).
* Codex reports no dollar cost (no cost field in either schema). On a ChatGPT plan cost is not per token anyway. Credits beyond the included limits are priced per million tokens on the [pricing page](https://learn.chatgpt.com/docs/pricing).

## OpenAI API key (Codex or direct)

* Responses API `usage` has `input_tokens`, `input_tokens_details.cached_tokens`, `output_tokens`, `output_tokens_details.reasoning_tokens` and `total_tokens` ([Responses API reference](https://developers.openai.com/api/reference/resources/responses/methods/create)). Codex passes these through as shown above.
* Rate limit headers: `x-ratelimit-{limit,remaining,reset}-{requests,tokens}` and project token variants, with resets as durations such as `6m0s` ([rate limits guide](https://developers.openai.com/api/docs/guides/rate-limits)).
* Billing: Admin key endpoints `GET /v1/organization/usage/completions` (and other usage types) with `bucket_width` of `1m`, `1h` or `1d`, and `GET /v1/organization/costs` with daily buckets only, in USD ([usage API reference](https://developers.openai.com/api/reference/resources/admin/subresources/organization/subresources/usage)). The data delay is not stated on that page (unverified).
* Neither Codex nor the API returns a per-request dollar figure. aim must multiply tokens by the price list.

## opencode

opencode v2 runs a background server that owns sessions ([CLI docs](https://opencode.ai/docs/cli/), API reference at [opencode.ai/docs/server](https://opencode.ai/docs/server/)).

* Tokens and cost: assistant messages carry `cost` (USD) and `tokens` (`TokenUsage.Info` with `input`, `output`, `reasoning`, `cache`). The event stream has `session.usage.recorded` and `session.usage.updated`. `GET /api/experimental/session/stats` aggregates usage over a time range ([server API reference](https://opencode.ai/docs/server/)). Locally, `opencode stats --cost --json` prints the same kind of aggregate and `opencode run --format json` gives machine readable run output (flags checked with `--help` on v2.4.2, output shape not inspected).
* Cost source: model prices come from the model catalog (`Model.Cost` per million tokens, refreshed from models.dev per the `models-dev.refreshed` event). So cost is an estimate at catalog price, like Claude Code's.
* OpenCode Go quota: `GET /api/experimental/usage/limits` returns the Go allowance and Console budgets, or null when not signed in. `UsageLimits.Go` has `rolling`, `weekly` and `monthly` meters of `{percent, limited, resetsAt}` (milliseconds since epoch). Budgets have `limit`, `spent` and `resetsAt` ([server API reference](https://opencode.ai/docs/server/)). The five-hour window is 20% of the monthly allowance and the weekly one 50%, resetting Monday 00:00 UTC. Each Go response reports its share in `opencode.allowance` ([Go docs](https://opencode.ai/docs/go/)). The endpoint is marked experimental.
* ChatGPT plan inside opencode: "Usage counts against your plan, so these models show no cost" ([providers](https://opencode.ai/docs/providers/)). No opencode endpoint for ChatGPT quota was found. The same login can be read with Codex app-server if both use one account (unverified that opencode and Codex share the login).
* Claude Agent provider: runs Claude Code locally (2.1.248 or later) with the user's Claude plan ([providers](https://opencode.ai/docs/providers/)). Quota is then readable through Claude Code's `/usage` path. Whether opencode reports tokens and cost for this provider was not verified.
* API key providers: tokens and catalog cost as above, plus whatever billing API the provider has.

## Local models

No quota and no bill. Token counts depend on what the local server reports (opencode records `tokens` when the provider returns them). Cost is zero unless a price is configured in the opencode model config (`cost` field on a model). Nothing to verify further.

## Gaps and unverified points

* `rate_limit_event.utilization` window meaning is undocumented.
* Whether `claude -p "/usage"` uses the 60 minute fallback cache when the usage endpoint is rate limited, and how often it may be polled.
* `SDKUsageReport` and the opencode usage limits endpoint are both marked experimental and can change shape.
* No documented API for remaining prepaid credit balance on either the Anthropic or the OpenAI API.
* OpenAI Usage and Costs API data delay is not documented.
* Shape of `opencode run --format json` output and whether the Claude Agent provider reports cost.
* No programmatic way exists to read ChatGPT plan quota except through Codex (app-server). The web usage dashboards have no documented API.
