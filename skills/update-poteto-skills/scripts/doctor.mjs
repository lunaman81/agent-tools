#!/usr/bin/env node
// Prove the poteto skills are project-agnostic, and that a project meets the companion contract.
// Usage: doctor.mjs global          (the poteto set in this repo)
//        doctor.mjs project <repo>  (a project that uses the global set)
// Exits 1 on any problem.
import { existsSync, readdirSync, readFileSync, realpathSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";

const here = resolve(dirname(new URL(import.meta.url).pathname), "..");
const skillsRoot = resolve(here, "..");
const toolsRoot = resolve(skillsRoot, "..");
const set = readFileSync(join(here, "poteto-set.txt"), "utf8").split("\n").filter(Boolean);
// Slot names come from the contract's table, so the prose and the check cannot drift.
const slots = [
  ...readFileSync(join(skillsRoot, "poteto-mode/companions.md"), "utf8").matchAll(/^\| `([a-z-]+)` \|/gm),
].map((m) => m[1]);
const markers = readFileSync(join(here, "markers.txt"), "utf8")
  .split("\n")
  .filter((line) => line && !line.startsWith("#"))
  .map((m) => new RegExp(m));

const isDir = (path) => existsSync(path) && statSync(path).isDirectory();
const markdown = (dir) =>
  readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (isDir(path)) return markdown(path);
    return /\.(md|toml)$/.test(name) ? [path] : [];
  });
// A skill reference is a bold name followed by "skill", "the **name**", or a skills/<name>/ path.
// URLs are dropped first: a path inside someone else's repository is not a skill reference.
const references = (text) => {
  const line = text.replace(/https?:\/\/\S+/g, "");
  return [...new Set([
    ...[...line.matchAll(/\*\*([a-z][a-z0-9-]+)\*\*(?=[^.\n]{0,40}\bskill)/g)].map((m) => m[1]),
    ...[...line.matchAll(/the \*\*([a-z][a-z0-9-]+)\*\*/g)].map((m) => m[1]),
    ...[...line.matchAll(/(?:^|[^a-z0-9-])skills\/([a-z0-9-]+)\//g)].map((m) => m[1]),
  ])];
};
const known = new Set([
  ...set,
  ...set.filter((n) => n.startsWith("principle-")).map((n) => n.slice("principle-".length)),
  ...slots,
]);

const problems = [];
const [mode, repo] = process.argv.slice(2);
if (mode === "global") {
  const files = [...set.flatMap((name) => markdown(join(skillsRoot, name))), ...markdown(join(toolsRoot, "agents"))];
  for (const file of files) {
    readFileSync(file, "utf8")
      .split("\n")
      .forEach((line, i) => {
        const where = `${relative(toolsRoot, file)}:${i + 1}`;
        for (const m of markers) if (m.test(line)) problems.push(`project marker /${m.source}/ at ${where}`);
        for (const r of references(line)) if (!known.has(r)) problems.push(`unknown skill or slot "${r}" at ${where}`);
      });
  }
} else if (mode === "project" && repo) {
  // Codex reads .agents/skills and Claude Code reads .claude/skills; one is often a symlink to the
  // other. Check every distinct root, and read each skill from the root that holds it.
  const roots = [...new Set([".agents/skills", ".claude/skills"].map((d) => join(repo, d)).filter(isDir).map((d) => realpathSync(d)))];
  const local = new Map();
  for (const root of roots)
    for (const name of readdirSync(root)) if (existsSync(join(root, name, "SKILL.md"))) local.set(name, [...(local.get(name) ?? []), root]);
  // A skill pinned by an installer's lock file is vendored: the project does not author its text.
  const lock = join(repo, "skills-lock.json");
  const vendored = new Set(existsSync(lock) ? Object.keys(JSON.parse(readFileSync(lock, "utf8")).skills ?? {}) : []);
  for (const name of local.keys()) if (set.includes(name)) problems.push(`project skill "${name}" shadows the global one; delete it`);
  for (const slot of slots) console.log(`${local.has(slot) ? "present" : "default"}: ${slot}`);
  // Codex reads only .agents/skills and Claude Code only .claude/skills: a companion must be in both.
  const seen = (d) => (isDir(join(repo, d)) ? realpathSync(join(repo, d)) : null);
  const [codexRoot, claudeRoot] = [seen(".agents/skills"), seen(".claude/skills")];
  for (const slot of slots.filter((s) => local.has(s))) {
    const visible = (root) => root !== null && existsSync(join(root, slot, "SKILL.md"));
    if (!visible(codexRoot)) problems.push(`companion "${slot}" is invisible to Codex; put it in .agents/skills`);
    if (!visible(claudeRoot)) problems.push(`companion "${slot}" is invisible to Claude Code; link .claude/skills (or the companion) to .agents/skills`);
  }
  const agentsFiles = ["AGENTS.md", "CLAUDE.md"].filter((f) => existsSync(join(repo, f)));
  if (agentsFiles.length === 1) console.log(`note: only ${agentsFiles[0]} exists; the other harness does not read it`);
  for (const [name, at] of local)
    if (!vendored.has(name)) for (const root of at)
      for (const file of markdown(join(root, name)))
        readFileSync(file, "utf8")
          .split("\n")
          .forEach((line, i) => {
            for (const r of references(line))
              if (!known.has(r) && !local.has(r)) problems.push(`unknown skill "${r}" at ${relative(repo, file)}:${i + 1}`);
          });
} else {
  console.error("usage: doctor.mjs global | doctor.mjs project <repo>");
  process.exit(2);
}
for (const p of problems) console.log(p);
console.log(`# ${problems.length} problems`);
process.exit(problems.length ? 1 : 0);
