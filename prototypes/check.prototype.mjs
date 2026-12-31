#!/usr/bin/env node
// PROTOTYPE helper for agent-runner.prototype.html.
//
//   node prototypes/check.prototype.mjs          check the page
//   node prototypes/check.prototype.mjs --sync   copy GLOSSARY.md into the page, then check
//   node prototypes/check.prototype.mjs --steps "Happy path"   also print that scenario's steps
//
// The check fails when the page's glossary differs from GLOSSARY.md, when a
// scenario throws or prints NaN or undefined, when a bold word is not a
// glossary term, or when the happy path leaves a glossary term unused.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = dirname(fileURLToPath(import.meta.url));
const pagePath = join(here, "agent-runner.prototype.html");
const glossaryPath = join(here, "..", "GLOSSARY.md");

function parseGlossary(text) {
  const out = {};
  const lines = text.split("\n");
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^\*\*(.+)\*\*:$/);
    if (!m) continue;
    const def = [];
    let avoid = "";
    for (i++; i < lines.length && lines[i].trim(); i++) {
      if (lines[i].startsWith("_Avoid_:")) avoid = lines[i].replace("_Avoid_:", "").trim();
      else def.push(lines[i].trim());
    }
    out[m[1]] = [def.join(" "), avoid];
  }
  return out;
}

const args = process.argv.slice(2);
const glossary = parseGlossary(readFileSync(glossaryPath, "utf8"));
let page = readFileSync(pagePath, "utf8");
const marker = /(\/\/ glossary:begin\n)[\s\S]*?(\n\s*\/\/ glossary:end)/;
if (!marker.test(page)) throw new Error("glossary markers not found in the page");

if (args.includes("--sync")) {
  page = page.replace(marker, `$1  const GLOSSARY = ${JSON.stringify(glossary, null, 2).replace(/\n/g, "\n  ")};$2`);
  writeFileSync(pagePath, page);
  console.log(`synced ${Object.keys(glossary).length} terms into the page`);
}

const script = (id) => {
  const m = page.match(new RegExp(`<script id="${id}">([\\s\\S]*?)</script>`));
  if (!m) throw new Error(`script ${id} not found`);
  return m[1];
};
const load = (code) => { const module = { exports: {} }; vm.runInNewContext(code, { module, console }); return module.exports; };
const AIM = load(script("logic"));
const { defaultWorld, PRESETS } = load(script("shell"));

const problems = [];
if (JSON.stringify(AIM.GLOSSARY) !== JSON.stringify(glossary)) {
  problems.push("the page's glossary differs from GLOSSARY.md: run with --sync");
}

const terms = Object.keys(AIM.GLOSSARY);
const stepsFor = args.includes("--steps") ? args[args.indexOf("--steps") + 1] : null;
for (const p of PRESETS) {
  const w = defaultWorld();
  p.apply(w);
  for (const t of w.tickets) {
    for (const e of t.plan.order) {
      t.sc.attempts[e.id] ??= { behavior: "done", minutes: e.estMin, ktokens: e.estK, quotaUse: e.estQuota, startOvers: 0 };
    }
  }
  let r;
  try { r = AIM.simulate(w); } catch (err) { problems.push(`${p.name}: throws ${err.stack}`); continue; }
  const used = new Set(), unknown = new Set();
  let bad = false;
  for (const s of r.steps) {
    for (const text of [s.text, ...(s.detail || [])]) {
      if (/NaN|undefined|Invalid Date/.test(text || "")) bad = true;
      for (const m of (text || "").matchAll(/\*\*(.+?)\*\*/g)) {
        const term = AIM.resolveTerm(m[1]);
        if (term) used.add(term); else unknown.add(m[1]);
      }
    }
  }
  if (bad) problems.push(`${p.name}: a step shows NaN, undefined or an invalid date`);
  if (unknown.size) problems.push(`${p.name}: bold words that are not terms: ${[...unknown].join(", ")}`);
  if (p.name === "Happy path") {
    const missing = terms.filter((x) => !used.has(x));
    if (missing.length) problems.push(`Happy path: terms never used: ${missing.join(", ")}`);
  }
  const outcome = r.results.refused
    ? "refused"
    : `${r.results.items.map((i) => `${i.name.split(" ")[0]}=${i.status}`).join(" ")} | ${r.runs.map((x) => `${x.outcome}[${x.attempts.map((a) => a.status).join(",")}]`).join(" ")}`;
  console.log(`${p.name}: ${outcome}`);
  if (stepsFor === p.name) {
    for (const s of r.steps) {
      const plain = (x) => x.replace(/\*\*/g, "");
      console.log(s.kind === "head" ? `## ${s.text}` : `  ${AIM.fmt(s.time)} ${s.from || "note"}${s.to ? ` > ${s.to}` : ""}: ${plain(s.text)}${s.detail ? `\n      ${s.detail.map(plain).join("\n      ")}` : ""}`);
    }
  }
}

if (problems.length) {
  console.error(`\n${problems.length} problem(s):\n- ${problems.join("\n- ")}`);
  process.exit(1);
}
console.log(`\nall ${PRESETS.length} scenarios ran, the glossary matches GLOSSARY.md`);
