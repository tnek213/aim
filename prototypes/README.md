# Prototypes

A living model of how AIM is meant to work. It is refined as the design
changes and is always kept in step with `GLOSSARY.md`, the ADRs in `dev/adr/`
and the notes in `dev/deep-dives/`. See the "This branch" section of
`AGENTS.md` for the rules.

## Files

- `agent-runner.prototype.html`: the scenario simulator. Open it in a browser,
  no server needed. Pick a guided scenario or change anything and read the
  steps at the bottom, a sequence diagram in text. Bold words are glossary
  terms, with their definition on hover.
- `check.prototype.mjs`: runs every guided scenario in Node and checks that the
  page's glossary matches `GLOSSARY.md`. The repo's `check` runs it, and so
  does the pre-push hook. Run it after every change:
  `node prototypes/check.prototype.mjs`. Add `--sync` to copy the glossary into
  the page, and `--steps "Happy path"` to print one scenario's steps.
- `agent-runner-terms.prototype.puml`: a mind map of the terms, where a term
  that only makes sense in the context of another sits under it.
- `agent-runner-schema.prototype.puml`: a relational schema for the terms.
  `agent-runner-schema-tables.prototype.puml` is made from it, so never edit
  that one by hand.
- `render.prototype.sh`: renders the three diagrams to the PNGs the page shows.
  It needs `AIM_KROKI_URL`, the address of a Kroki server, which the user
  may set in `.envrc.local`. If it is not set, ask the user for it.

## Inside the page

The page has three scripts.

- `logic`: pure functions with no DOM. `AIM.simulate(world)` returns the steps,
  the results and the open questions. The `OPEN` table holds the questions the
  prototype had to answer without a decision. A question shows on the page
  when a scenario touches it.
- `shell`: `defaultWorld()`, the starting point, and `PRESETS`, the guided
  scenarios. Each preset changes only what its scenario needs.
- the last script: rendering and editing. It holds no rules of its own.

The glossary between `glossary:begin` and `glossary:end` is generated. Change
`GLOSSARY.md` and run the check with `--sync`.
