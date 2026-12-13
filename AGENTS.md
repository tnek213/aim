# aim

## Agent skills

### Issue tracker

Issues live in GitHub Issues for tnek213/aim, managed with the `gh` CLI. See
`docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels, each named after its role (`needs-triage`,
`needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See
`docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See
`docs/agents/domain.md`.

### ADR and glossary review

ADR and glossary PRs are short, so the user reviews them in the terminal. For an
ADR, show the full ADR text. For a glossary change, show the diff with 5 lines
of context (`git diff -U5`). Then ask whether to merge (with AskUserQuestion in
Claude Code). On yes, merge with `gh pr merge <n> --merge --delete-branch`.

## Checks

The workflow `.github/workflows/ci.yml` runs two checks on every push to main
and every pull request. A finding of either fails it:

- markdownlint checks every Markdown file against `.markdownlint-cli2.jsonc`.
- Semgrep CE scans the repo with the community rule packs that `ci.yml` names.

Run markdownlint before every commit that touches a Markdown file:

```sh
npm ci --ignore-scripts --prefix tools/markdownlint
tools/markdownlint/node_modules/.bin/markdownlint-cli2
```

Run Semgrep before a commit that touches code or a workflow, with the command
of `ci.yml` and the image it pins. A check that cannot run locally is named in
the pull request, and its CI result settles it.

### What a change brings along

- A change to what a user sees updates the page under `docs/` that covers it
  (tutorial, how-to, reference or explanation) in the same commit.
- A new docs page gets its line in the `index.md` of its folder.
- A new term or a changed meaning updates `GLOSSARY.md`, and a decision that
  shapes the code gets an ADR in `docs/adr/` (`docs/agents/domain.md`).
- A change to the checks in `ci.yml` updates this section and the Checks
  section of `CONTRIBUTING.md` in the same commit.
- A dependency changes only through its lock file, as a dev step whose changed
  lock file goes into the commit (`CONTRIBUTING.md`, Dependencies).

## Building a ticket

When building a ticket, for example with `/implement`:

1. Check that no PR is open. One PR is open at a time, so if one is, stop and
   say so.
2. Start a branch named `feat/<ticket>-<slug>` from an up-to-date `main` and
   commit all the ticket's work there.
3. When the work is committed and reviewed, push the branch and open a PR
   written with `/pr`. The PR that finishes the ticket says `Closes #<ticket>`,
   and an earlier one says `Part of #<ticket>`.
4. A ticket lands in at most four PRs of 2 to 5 minutes of review each. When it
   grows past that, stop and propose a split.
