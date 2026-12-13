# Contributing

Collaborators are welcome and appreciated. Bug reports and ideas help aim grow
in the open, and so do docs fixes and code. To start on a new feature, open an
issue first ([Before you start on a feature](#before-you-start-on-a-feature)).

There is no promise of a review time or of a change going in.

aim is in early development and has no release yet. Anything may still change.

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). Report
behavior that breaks it to <tnek213.recollect098@slmail.me>.

## Who decides what

aim has one maintainer, the owner of the GitHub account `tnek213` that holds
the repository. The maintainer makes every final decision and settles a
disagreement. A decision that changes how aim works is made in the open, in an
issue or a pull request.

These are the roles and what each does:

- The maintainer decides which features fit and keeps the design, the docs and
  the dependencies. They triage issues, review and merge pull requests and
  make the releases. They answer security reports as [SECURITY.md](SECURITY.md)
  says and enforce the code of conduct.
- A contributor reports bugs, asks for features and takes part in the
  discussions. A contributor may also propose a change in a pull request and
  comment on the proposals of others. Taking part needs no permission.
- AI agents work for the maintainer and follow [AGENTS.md](AGENTS.md). Their
  changes go through pull requests and the same checks as anyone's.

## Before you start on a feature

Discuss a new feature before you write it, in an issue. Not every feature fits
what aim is for. Talking first saves you work on a change that will not go in.

A bug fix or a docs fix can go straight to a pull request.

If a feature you want does not fit, you are welcome to fork. The license allows
it.

## Where to start

- [GLOSSARY.md](GLOSSARY.md) names the ideas of aim. Code, docs and issues use
  its terms.
- `docs/adr/` holds the decisions that shape the code. Read the ones that touch
  your change.
- [AGENTS.md](AGENTS.md) has the workflow the maintainer's agents follow.

### Checks

The CI workflow (`.github/workflows/ci.yml`) runs markdownlint and Semgrep on
every pull request and every push to main. The maintainer merges a change only
when both pass.

To run markdownlint yourself:

```sh
npm ci --ignore-scripts --prefix tools/markdownlint
tools/markdownlint/node_modules/.bin/markdownlint-cli2
```

To run Semgrep yourself, install it (for example with `pipx install semgrep`)
and run the scan of the CI workflow:

```sh
semgrep scan --metrics=off --error \
  --config p/golang --config p/typescript --config p/react \
  --config p/dockerfile --config p/github-actions --config p/secrets .
```

### Markdown

markdownlint checks every Markdown file with the settings in
`.markdownlint-cli2.jsonc`. Wrap text by hand at 80 characters outside code
blocks, tables and headings.

The VS Code extension markdownlint (`DavidAnson.vscode-markdownlint`) shows
the same findings in the editor.

### Dependencies

Dependencies change only through the lock files. The markdownlint tool is
locked in `tools/markdownlint/package-lock.json`, changed with `npm install` in
that folder. The changed lock file goes into the change.

## Commits

Write commit messages as <https://cbea.ms/git-commit/> describes:

- The subject line is capitalized and in the imperative mood, as in "Add" or
  "Fix". It ends without a period and has about 50 characters, at most 72.
- A body comes only when the change needs more detail or its motivation
  explained. Leave a blank line after the subject and wrap the body at 72
  characters. It says what changed and why. The diff shows how.

aim does not use Conventional Commits. A subject has no `feat:`, `fix:` or
other prefix.

## License of your contribution

aim is licensed under the MIT license (`LICENSE`). By opening a pull request
you agree that your contribution is published under that license. You confirm
that you have the right to submit it.

## Reporting a bug or asking for a feature

Open an issue. Never paste secrets, tokens or credentials into an issue.
Describe them instead.

## Reporting a security issue

Do not open an issue. Follow [SECURITY.md](SECURITY.md).
