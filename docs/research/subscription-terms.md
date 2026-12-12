# Subscription terms for automated use

Research for issue #5. All sources read on 2026-12-12.

**This is a factual summary of what the vendors publish, not legal advice.** Terms change often and several points below are unclear. Before relying on any of it, read the current terms yourself or ask the vendor.

## Question

What do Anthropic (Claude Pro/Max/Ultra and Claude Code), OpenAI (ChatGPT plans and Codex) and opencode say about using a subscription from automated, headless or containerised Sessions, several Sessions at once, on several Hosts, or driven by another program? Where is an API account required instead?

## Short answer

- **Anthropic:** running the official, unmodified Claude Code binary with your own subscription is allowed, including headless (`claude -p`) and in CI with a `claude setup-token` token. Driving it from your own program is a grey zone: the docs say anyone building products or services, including with the Agent SDK, should use an API key, and that subscription limits assume "ordinary, individual usage". Using subscription credentials in any other client, or on behalf of other people, is forbidden.
- **OpenAI:** Codex accepts ChatGPT sign-in in the CLI, including on headless machines, and OpenAI now runs an official "Sign in with ChatGPT" programme that lets participating third-party apps use a plan. But OpenAI recommends API keys for automation and CI, and its terms forbid automatic or programmatic extraction of output. Business and Enterprise workspaces get dedicated Codex access tokens for trusted automation.
- **opencode:** it has no subscription terms of its own for these vendors. It removed its Claude Pro/Max login in March 2026 after legal requests from Anthropic. It now offers a "Claude Agent" route that runs your locally installed Claude Code, and a ChatGPT Plus/Pro sign-in for OpenAI models. Each vendor's own terms apply.
- **API account required:** for anything that serves other people, resells or intermediates usage, or is a product built on the Claude Agent SDK. Claude Code's `--bare` mode also only accepts an API key.

## Anthropic

### Which terms apply

Claude Code docs say Free, Pro, Max and Ultra users are under the Consumer Terms, and Team, Enterprise and API users under the Commercial Terms ([Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance)). The Agent SDK is governed by the Commercial Terms ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)).

### Key clauses

| Source | Short excerpt | What it means |
| --- | --- | --- |
| [Consumer Terms](https://www.anthropic.com/legal/consumer-terms), section 3, effective 2025-10-08 | forbids access "through automated or non-human means", except via "an Anthropic API Key or where we otherwise explicitly permit it" | Automation on a subscription is forbidden by default unless Anthropic has explicitly permitted it |
| Consumer Terms, section 2 | may not "make your Account available to anyone else" | No account sharing |
| Consumer Terms, section 11 | not to use the Services "for any commercial or business purposes" | Consumer plans are for non-commercial use (this applies to the Consumer Terms in general) |
| [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance) | usage limits "assume ordinary, individual usage of Claude Code and the Agent SDK" | Heavy parallel or round-the-clock use is outside what the plan limits are designed for |
| Legal and compliance | OAuth "is designed to support ordinary use of Claude Code and other native Anthropic applications" | Subscription login is for Anthropic's own clients |
| Legal and compliance | developers using the Agent SDK "should use API key authentication" | Products built on Claude Code or the SDK need an API key |
| Legal and compliance | may not "route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users" | No intermediating subscription usage for others |
| Legal and compliance | does not prevent "an end user from signing in to the unmodified Claude Code binary" | A person may log in to real Claude Code with their own plan, even where a platform hosts it |
| [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) | third parties may not "offer claude.ai login or rate limits for their products" unless approved | Same rule, stated for the SDK |
| [Usage Policy](https://www.anthropic.com/legal/aup), effective 2026-12-08 | forbids "circumvention of the account sign-up or log-in process" and access "through unauthorized means" | Workarounds such as proxying subscription tokens are forbidden |
| Usage Policy | "create multiple accounts, to avoid detection" | Splitting load across accounts to dodge limits or bans is forbidden |

### What the Claude Code docs explicitly support

The [Authentication](https://code.claude.com/docs/en/authentication) page documents subscription use outside an interactive terminal, which reads as the "explicitly permit" exception in the Consumer Terms:

- `claude setup-token` creates a one-year subscription token, set as `CLAUDE_CODE_OAUTH_TOKEN`, described as for "CI pipelines and scripts where browser login isn't available". It needs a Pro, Max, Ultra, Team or Enterprise plan.
- Several accounts on one machine through separate `CLAUDE_CONFIG_DIR` directories are documented.
- Dev containers that keep the login in a volume are documented.
- Unattended background sessions and Remote Control are documented features.

The [headless docs](https://code.claude.com/docs/en/headless) describe `claude -p` as the Agent SDK's CLI form. `--bare` mode does not read the subscription login or `CLAUDE_CODE_OAUTH_TOKEN`, so it needs `ANTHROPIC_API_KEY`. The docs say `--bare` "will become the default for `-p` in a future release", which would push scripted use towards API keys unless the subscription is explicitly kept.

### Anthropic summary

**Clearly allowed**

- Running the unmodified Claude Code CLI with your own Pro/Max/Ultra plan, interactively or headless with `claude -p`.
- A `claude setup-token` token in your own CI or scripts.
- Your own login inside a container or dev container.
- Several separate accounts on one machine, each with its own config directory.

**Clearly forbidden**

- Using subscription OAuth tokens in any client other than Anthropic's own (for example a third-party harness reusing the token).
- Offering claude.ai login in your own product, or routing other people's work through your plan.
- Sharing an account or its credentials with another person.
- Reselling or proxying access, or circumventing the log-in process.
- Creating multiple accounts to avoid detection or limits.

**Unclear**

- A personal orchestrator (like aim) that drives the official Claude Code binary with `claude -p` or the Agent SDK for the owner's own work. The binary and the token are permitted, but "Developers building products or services" with the Agent SDK should use API keys, and the SDK is under the Commercial Terms. Where personal tooling ends and a "product" begins is not defined.
- Several Sessions at once, or Sessions on several Hosts, on one subscription. Nothing explicitly forbids it, but limits "assume ordinary, individual usage" and Anthropic may enforce "without prior notice". No numbers are published for what counts as ordinary.
- Commercial work on a consumer plan. Section 11 of the Consumer Terms bans commercial use, which may matter if aim is used for paid work. Team or Enterprise plans fall under the Commercial Terms instead.

## OpenAI

### Which terms apply

Personal ChatGPT plans fall under the [Terms of Use](https://openai.com/policies/row-terms-of-use/) (effective 2026-01-01). Business and Enterprise workspaces are governed by OpenAI's business agreements, which were not reviewed here.

### Key clauses and docs

| Source | Short excerpt | What it means |
| --- | --- | --- |
| [Terms of Use](https://openai.com/policies/row-terms-of-use/) | may not "Automatically or programmatically extract data or Output" | A broad clause that on its face covers scripted use of a plan, though Codex itself is a scripted tool |
| Terms of Use | may not "make your account available to anyone else" | No account sharing |
| Terms of Use | may not "circumvent any rate limits or restrictions" | No splitting load to dodge limits |
| [Codex authentication](https://learn.chatgpt.com/docs/auth) | in "a remote or headless environment", "prefer device code authentication" | ChatGPT sign-in on a headless Host is documented and supported |
| Codex authentication | copy `~/.codex/auth.json` and treat it "like a password" | Moving your own login to another machine is a documented fallback |
| Codex authentication | "Use API key authentication for programmatic Codex CLI workflows, such as CI/CD jobs." | OpenAI recommends an API key for CI |
| Codex authentication | "API keys are still the recommended default for automation." | Same, for automation in general |
| [Codex pricing](https://learn.chatgpt.com/docs/pricing) | API key is "Great for automation in shared environments like CI" | Same |
| [Codex access tokens](https://learn.chatgpt.com/docs/enterprise/access-tokens) | for "a script, scheduled job, or CI runner" (Business and Enterprise only) | Workspace plans get a sanctioned subscription credential for automation |
| Codex access tokens | "Use access tokens only on trusted runners." | Not for public CI or shared machines |
| [Using your ChatGPT plan in other apps](https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites) | requests "use the included ChatGPT Work and Codex allowance" | Participating third-party apps may officially draw on a Go, Plus, Pro or Business plan, with per-app weekly caps |
| Same article | "Do not share passwords, API keys, access or refresh tokens." | Credentials stay with the owner |

### OpenAI summary

**Clearly allowed**

- Codex CLI, IDE extension and app signed in with your own ChatGPT plan, including on a headless or remote Host using device code login.
- Copying your own `auth.json` to another of your machines (documented fallback).
- Letting a participating third-party app use your plan through the official "Sign in with ChatGPT" flow, with per-app caps.
- On Business and Enterprise: Codex access tokens for `codex exec`, scheduled jobs and private CI runners.

**Clearly forbidden**

- Sharing an account or tokens with another person.
- Circumventing rate limits.
- Exposing access tokens on public CI, forked pull requests or shared machines (the docs warn against it).

**Unclear**

- Automated `codex exec` runs on a personal Plus or Pro plan. Not forbidden by the Codex docs, but OpenAI recommends API keys for automation, and the Terms of Use ban programmatic extraction of output. Access tokens, the sanctioned automation credential, exist only for Business and Enterprise.
- Many parallel Sessions on several Hosts with one personal login. The docs do not address it beyond shared usage limits. Local and cloud use draw from the same allowance.
- Whether a self-built orchestrator counts as a "participating app" or is simply the user running Codex. The developer requirements for Sign in with ChatGPT (client IDs, approval) were not reviewed.

## opencode

opencode is a client, not a model vendor, so it publishes no terms governing Anthropic or OpenAI subscriptions. The vendor's terms apply to whatever plan you connect.

- **Claude Pro/Max login removed.** The [v1.3.0 changelog](https://opencode.ai/changelog/v1.3.0.md) (2026-03-22) says "Removed anthropic oauth plugin". News reports link this to legal requests from Anthropic. That link comes from secondary sources and is not confirmed by an Anthropic or opencode primary source read here.
- **Claude Agent route.** The [v2.2.3 changelog](https://opencode.ai/changelog/v2.2.3) (2026-10-30) adds a "Claude Agent" provider that uses your local Claude Code login: install Claude Code, run `claude auth login`, then pick Claude Agent. The [providers page](https://opencode.ai/docs/providers/) describes it as "Use your Claude plan or another Claude Code login". It appears to run the Claude Code binary on your machine, which would fit Anthropic's "unmodified Claude Code binary" allowance. Whether it uses the binary directly or the Agent SDK was not confirmed.
- **ChatGPT plan.** The providers page offers ChatGPT Plus or Pro sign-in "instead of an OpenAI API key", with usage counted against the plan. A secondary source names opencode among OpenAI's Sign in with ChatGPT launch partners. That was not confirmed on an OpenAI page.
- **Community plugins** that restore Claude Pro/Max OAuth inside opencode exist. They fall under Anthropic's ban on using subscription tokens outside native Anthropic applications.

## Implications for aim

- Sessions that run the official Claude Code or Codex binary under the owner's own login are the best supported path. Sessions that reuse a subscription token in another client are the clearly forbidden one.
- Running several Sessions at once or on several Hosts on one personal subscription is not explicitly forbidden by either vendor, but neither publishes what volume counts as "ordinary". Both vendors recommend API accounts for automation.
- aim must never pool, share or proxy one person's subscription for other users. Each user brings their own login.
- An API account is the only option with no ambiguity for unattended, high-volume or commercial use, and is required for anything offered to other people or built as a product on the Claude Agent SDK.

## Unverified or not covered

- Anthropic's Commercial Terms and OpenAI's business agreements were not read in full.
- The exact date the Claude Code "Authentication and credential use" section was added (secondary sources say 2026-02-19).
- Whether opencode's Claude Agent provider uses the Claude Code binary directly or the Agent SDK.
- Whether opencode is an official Sign in with ChatGPT partner (secondary source only).
- Developer-side requirements for Sign in with ChatGPT.
- Help-center articles showed only relative "updated" dates, so they may have changed since 2026-12-12.
