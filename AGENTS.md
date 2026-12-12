# aim

## Agent skills

### Issue tracker

Issues live in GitHub Issues for tnek213/aim, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels, each named after its role (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

### ADR and glossary review

ADR and glossary PRs are short, so the user reviews them in the terminal. For an ADR, show the full ADR text. For a glossary change, show the diff with 5 lines of context (`git diff -U5`). Then ask whether to merge (with AskUserQuestion in Claude Code). On yes, merge with `gh pr merge <n> --merge --delete-branch`.
