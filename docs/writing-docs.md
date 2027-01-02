# Writing docs

The docs in `docs/` are built into the site by `docs-site build`. This page
says how to build them and how diagrams look, so every page draws the same
thing the same way.

## Building the site

`docs-site build` builds the site from `docs/` and fails on any warning, a
page the nav in `zensical.toml` leaves out, or a page that loads anything from
another host. `check` runs it. Each pull request from a branch of this repo
gets a preview of its site, linked in a comment, and `main` is published on
GitHub Pages.

## ADRs

Mention an ADR as "ADR 0011" in plain text. The build links each mention to
the ADR's file on GitHub: on the published site the version on `main`, in a
pull request's preview the version in that pull request. A mention of an ADR
that does not exist fails the build.

## Glossary terms and bold

Every [glossary](glossary.md) term shows its meaning when you hover over it,
on every page: the build makes a tooltip for each term and its plural from
`GLOSSARY.md`. Write a term as the glossary does, such as "Task run", so the
tooltip finds it.

Bold means "this word is a term with an exact meaning". In prose, make only a
glossary term bold, once per page at its first use. Use italics for the rare
word that needs emphasis. In a diagram, bold marks only the part the diagram is
about (below). The glossary itself makes every term bold wherever it is used.

## Diagrams

A diagram is a fenced code block whose language is a
[Kroki](https://kroki.io/) diagram type, with the alt text after it:

````markdown
```d2 alt="What the diagram shows"
a -> b
```
````

The build renders it through Kroki (set `AIM_KROKI_URL` to use your own
server, for example in `.envrc.local`, which git ignores) and puts a PNG in
its place, which opens larger on a click. Each PNG
is cached in `.cache/kroki/`, so a later build needs no network. See
`scripts/docs-site.py` for the details.

Draw structure, such as components, ports and adapters, in D2 with the ELK
layout, which keeps boxes in the order they are written. Draw a sequence or a
state machine in PlantUML. Avoid Mermaid: its labels render poorly this way.

### What shapes and colors mean

| Look | Means |
| --- | --- |
| Blue box | Exists and is real |
| Blue box, thick border, bold | The part the diagram is about |
| Yellow box | A fake: exists, but stands in for the real thing |
| Grey box, dashed border, grey text | Not built yet |
| Light grey box holding boxes | A group, such as a port or a set of callers |
| Solid arrow | Uses or calls |
| Grey dashed arrow | A use that does not exist yet |

Say what is not built in the label too, such as "(later)" or "(fakes only)",
so the diagram reads without the colors.

```d2 alt="The legend: a blue box that exists, a bold blue box in focus, a yellow fake, a grey dashed box not built yet, and a light grey group holding a box. A solid arrow means uses, a grey dashed arrow a use that does not exist yet."
vars: {
  d2-config: {
    layout-engine: elk
  }
}
classes: {
  exists: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; bold: false}}
  focus: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; stroke-width: 3; bold: true}}
  fake: {style: {fill: "#FFF3B0"; stroke: "#B08800"; bold: false}}
  later: {style: {fill: "#F2F2F2"; stroke: "#999999"; stroke-dash: 4; font-color: "#666666"; bold: false}}
  group: {style: {fill: "#FAFAFA"; stroke: "#BBBBBB"}}
  not-yet: {style: {stroke: "#999999"; stroke-dash: 4}}
}
direction: right

focus: "In focus" {class: focus}
exists: "Exists" {class: exists}
fake: "Fake" {class: fake}
later: "Not built yet" {class: later}
group: "Group" {
  class: group
  member: "Member" {class: exists}
}

focus -> exists: uses
exists -> fake: uses
fake -> later: not yet {class: not-yet}
```

### The D2 classes

Start every D2 diagram with these classes, and give each box and dashed arrow
one of them, as in `cli: aim {class: exists}`:

```text
classes: {
  exists: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; bold: false}}
  focus: {style: {fill: "#E8EEFF"; stroke: "#4A5FC1"; stroke-width: 3; bold: true}}
  fake: {style: {fill: "#FFF3B0"; stroke: "#B08800"; bold: false}}
  later: {style: {fill: "#F2F2F2"; stroke: "#999999"; stroke-dash: 4; font-color: "#666666"; bold: false}}
  group: {style: {fill: "#FAFAFA"; stroke: "#BBBBBB"}}
  not-yet: {style: {stroke: "#999999"; stroke-dash: 4}}
}
```
