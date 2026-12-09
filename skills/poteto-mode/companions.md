# Project companions

Status: implemented

The poteto skills are global and know nothing about any one project. A project supplies what only
it knows through companion skills with the fixed names below, in `<repo>/.agents/skills/<name>/`
(Codex) and `<repo>/.claude/skills/<name>/` (Claude Code; a symlink between the two serves both).
When a global skill names a slot, as in "the project's **verify** skill", read that skill if the
project has it, and use the default below if it does not.

A companion never takes the name of a global skill, because Claude Code runs the personal copy
over the project one and Codex lists both. `../update-poteto-skills/scripts/doctor.mjs project <repo>`
lists each slot as present or default and fails on a shadowed name.

| Slot | What the project's skill says | Default when the project has none |
|---|---|---|
| `project-context` | Who uses the project and how many, what is one-way (durable state, wire contracts, deployed consumers), what failure costs most, the task runner or script entry point (mise, make, package scripts) with its canonical task names, and where follow-ups go (the backlog tracker). Every principle applies in proportion to it. | Establish the context from the project's own evidence (README, deploy config, history) before the first decision it changes, and state what you assumed. Treat durable state, wire contracts and anything outside users reach as one-way until shown otherwise. Run the project's documented commands. List follow-ups in the reply. |
| `coding-standards` | The language, framework and library rules that specialize the principle leaves and **typescript-best-practices**, and the check a diff must pass before commit. | The principle leaves and **typescript-best-practices** alone. |
| `verify` | How to prove a change on the project's real surface: the dev server, browser, CLI, integration and telemetry lanes, and the commands that run them. | Run the project's own test and check commands, then drive the changed surface yourself and record what you saw. |
| `release` | How a reviewed change lands and is checked after it lands: branch or trunk, review, CI, deploy, production verification, and who may push. | Before landing or handing back a diff that touches a trust boundary, durable state, a wire contract or private data, have it reviewed by a model that did not write it ([models.md](models.md) Eligibility); each finding is `fix` (a traced path to harm, blocks), `consider` or `drop`. Then commit on a branch, push nothing, and hand back the SHA with the evidence. A project's release skill keeps this review unless it says otherwise. |
| `workspace` | How to get an isolated writable checkout for each parallel writer, and how to tear it down. | `git worktree add` under a temporary directory, removed when the writer is done. |

A project skill outside these slots is the project's own business. A global skill never names it.
