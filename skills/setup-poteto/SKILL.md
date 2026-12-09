---
name: setup-poteto
description: Set a project up for the global poteto skills. Reads the repository's own evidence, drafts each companion skill the contract asks for (project-context, coding-standards, verify, release, workspace), asks the maintainer only what the evidence cannot settle, then writes the companions and proves the global skills load with them. Use for /setup-poteto, "set this repo up for poteto", or re-checking a project's companions.
disable-model-invocation: true
---

# Setup poteto

Status: implemented

The poteto skills are global. A project tells them what only it knows through companion skills,
per [companions.md](../poteto-mode/companions.md). Read that contract in full first. This skill
writes those companions for the current repository, or audits the ones it already has.

Ask the maintainer only what the repository cannot tell you. A command, file, config or history
that answers a question means the question is yours, not theirs.

## 1. Check the ground

Fetch, and take evidence from the default branch's tip; if the checkout is on another branch or
behind, say which ref you read. Run these from the repository root and keep their output for the
report:

- `~/agent-tools/skills/update-poteto-skills/scripts/install.sh --check`. Anything other than
  0 to change and 0 conflicts means the global set is not installed cleanly; stop and say so.
- `node ~/agent-tools/skills/update-poteto-skills/scripts/doctor.mjs project .`. It lists each
  slot as present or default, and names any project copy of a global skill. A copy is always
  removed (it shadows the global skill in Claude Code and duplicates it in Codex); that removal
  goes in the strawman.
- Where the project keeps skills: `.agents/skills` (Codex) and `.claude/skills` (Claude Code).
  The target layout is real directories in `.agents/skills` with `.claude/skills` a symlink to
  `../.agents/skills`. Moving existing project skills there goes in the strawman. A skill pinned by
  an installer's lock file (such as `skills-lock.json`) is vendored: move it only if that installer
  writes to `.agents/skills`, never edit it, and the doctor does not check its text. When vendored
  skills keep `.claude/skills` a real directory, put the companions in `.agents/skills` and link
  each companion into `.claude/skills` instead; the doctor fails on a companion only one harness
  can see.
- Agent instruction files. Codex reads `AGENTS.md`, Claude Code reads `CLAUDE.md`. When only one
  exists and it holds rules agents must follow, linking the other to it goes in the strawman.

## 2. Gather the evidence

Read what the repository already says before drafting anything. Fan out read-only explorers per
the **how** skill when the repository is large. Per slot, look for:

| Slot | Evidence |
|---|---|
| `project-context` | README, agent instruction files (`AGENTS.md`, `CLAUDE.md`), deploy config, auth and access code, data stores and migrations, public API or wire schemas, the issue tracker or backlog folder, the commit log's authors and cadence. |
| `coding-standards` | Language and framework manifests, lint and format config and their baselines, type-check config, existing style docs, the pre-commit hook, the check CI runs on every change. |
| `verify` | Test layout and commands, dev server and its port, browser or CLI harnesses, seed data and fixtures, telemetry and log access, existing verification skills. |
| `release` | CI workflows and what triggers a deploy, the default branch and its protection (`gh api repos/<owner>/<repo>/branches/<branch>/protection`, rulesets), how changes land (PRs or direct pushes), review practice in history (commit subjects naming reviewers or review fixes, review records), deploy targets and how to read the deployed version. |
| `workspace` | Task-runner tasks for checkouts or dev environments, port allocation, per-checkout installs or databases, existing worktree conventions. |

Record each fact with its source (`path:line`, a command and its output, or a commit). A fact
you cannot source is a guess. An anonymous probe of a public endpoint (a health check, a version
URL) is evidence once you have read its handler and it changes nothing; never call an
authenticated endpoint, or one with side effects, during setup.

## 3. Draft the strawman

For each slot, decide one of three outcomes:

- **Write it.** The project differs from the contract's default in a way an agent would act on.
  Draft the skill's full text from the evidence, each claim traceable to a source.
- **Keep the default.** The default already says what the project does. Write nothing; an empty
  or restated companion is noise. Where an agent instruction file already states a rule, the
  companion points to it instead of restating it. A companion that is mostly such pointers is
  still worth writing when the contract's default would mislead an agent here.
- **Ask.** The slot turns on a fact the evidence cannot settle (step 4).

An existing companion is audited, not rewritten: check each claim against the evidence and propose
only the corrections and the gaps the contract column names.

## 4. Ask only what evidence cannot settle

A question qualifies only if all three hold:

1. No file, command or history answers it, and you have looked.
2. The answer changes what an agent does in this project.
3. It is the maintainer's to decide or to know: who uses the project and at what stakes, what an
   agent may do without asking (push to the default branch, deploy, touch production data), and
   where work goes when it is not code (backlog, review, sign-off).

The contract's release default already requires review of risky diffs by a model that did not
write them; do not ask about review unless the evidence contradicts it (then ask about that
contradiction only). Typical qualifying questions: whether agents may push straight to the default branch or must open a
pull request, and what counts as the go-ahead to do so; whether production may be read or exercised for verification, and with which
account; who the users are when the README does not say; what counts as one-way when the data
model leaves it unclear.

Evidence often settles half a question. "Release only with the user's go-ahead" settles that
agents need permission to push, not what counts as permission: ask only the open half. When the
contract's default is acceptable and cheap to change later (where follow-ups go, a naming
convention), apply it and state it in the strawman instead of asking.

Never ask which test command to run, where CI is, what the framework is, or anything else from
step 2's table. Never ask to confirm a fact you sourced; state it in the strawman instead.

Present the strawman first: per slot, the outcome, the drafted text or a summary of it, and its
sources. Where a draft depends on an answer, leave `[set by question <n>]` at that spot. Then ask the qualifying questions through the harness's question tool (`AskUserQuestion`
in Claude Code), at most four at a time, the most consequential first, each with two or three
options and your recommendation. Every question names the strawman line its answer changes. With no
qualifying question, the strawman is the proposal; still wait for the maintainer to accept it.

## 5. Write and prove

After the maintainer accepts, write each companion to `<repo>/.agents/skills/<slot>/SKILL.md` with `name`
equal to the slot, a description that says when to read it, and the project's own conventions for
skills (a status line, a registry, docs links), found in step 2. Apply the layout and copy-removal
changes from the strawman. Then:

- `doctor.mjs project .` reports 0 problems, and each slot reads present or the default you chose.
- The loading check in
  [promotion.md](../update-poteto-skills/references/promotion.md#loading-check), run from this
  repository: each companion listed once, no global skill listed twice.
- The project's own checks for docs or skills pass.

Commit on a branch and land it through the **release** companion you just wrote, or per the
contract's default when there is none.

## Reply

Per slot: written, kept default, or still open, with the evidence behind it. The questions asked
and how each answer changed the companions. The doctor and loading-check results. Anything the
evidence contradicted (a README that disagrees with the code, a CI step that never runs).
