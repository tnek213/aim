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
