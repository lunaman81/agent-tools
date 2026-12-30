---
name: update-poteto-skills
description: Integrate upstream pstack (poteto) changes into the global poteto-mode, principle and routed workflow skills in ~/agent-tools. Reads what changed upstream, weighs it against our recorded deviations, proposes a strawman integration and asks the maintainer about substantial changes before applying. Use when asked to update, sync or rebase the poteto or pstack skills, to check what upstream changed, or to record a new local deviation from upstream.
---

# Update poteto skills

Status: implemented

## Upstream origin

Base: `cursor/plugins@7a583913eb1b8d1a0ee76753d1a2cf072e7b54f9` (2026-11-22, pstack 0.15.46; its last pstack commit is `0b46ec3`, "fix(pstack): run /statechart on native Windows and read TLC's \r\n line ends (#1292)").

- Repository `https://github.com/cursor/plugins`, subtree `pstack/`, by Lauren Tan, MIT
  ([license](../poteto-mode/LICENSE-pstack)). Not the backnotprop mirror.
- Upstream's Claude Code port, `harness/pstack/claude-code/`, is generated from `pstack/` and is
  the reference for platform mappings only.
- `create-skill` comes from Cursor's built-in skill (`~/.cursor/skills-cursor/create-skill`), not
  from pstack, and has no upstream to track.
- Last checked 2026-11-22 against `main` at `7a58391`, the base. Previous base `35a9094`;
  `35a9094..7a58391` is integrated per the 2026-11-22 decision log entry.
- `scripts/upstream-check.sh` proves the base: every `verbatim` row equals upstream there apart
  from our `Status:` line. Run it before an update; a mismatch means the base or a row is wrong.

How the original base, `c742dd6`, was established (audited 2026-11-04). Research on 2026-10-26 read the backnotprop
mirror at `f51fdeb`. The adoption itself (`b3b691320`, 2026-10-28) was drafted from a fresh clone
of `cursor/plugins` at `c742dd6`. The adopted copies match `c742dd6` and no earlier commit: 36 of
37 verbatim files matched it, and the 37th differed only by a recorded edit. The adopted text
contains changes from upstream's last two commits (`ab1f702`, `c742dd6`). No adopted line comes
from an older upstream version or from the mirror. Every upstream line at the base that ours lacks
is a recorded deviation, most of them Cursor model slugs, `Task` and cloud agents, and PRs.

[upstream.tsv](upstream.tsv) maps every adopted upstream file to ours, with a mode:

- `verbatim`: ours equals upstream at the base. Take upstream changes as they are.
- `adapted`: ours is upstream plus the deviations below. Replay upstream changes, then keep the
  deviations.
- `excluded`: the upstream path is a folder we chose not to copy, and our path is `-`. The
  scripts skip it, and files upstream adds there are not reported as new.

`statechart` (adopted 2026-11-04 at the base) is verbatim apart from its `Status:` line and one
deviation: it checks with everystate instead of Java TLC (`SKILL.md`, `scripts/run.ts`). Its
`scripts/test/` folder (376 files, 2.8 MB of TLC fixtures) is `excluded`: everystate's own gates
run upstream's unmodified script on that corpus with byte-identical reports and charts, so the
suite still covers it. Validate an update to it with a run on a small spec instead (step 6).

A file outside the table is ours alone. It has no upstream and this skill never touches it.

The set lives in `~/agent-tools/skills` and `scripts/install.sh` links it into `~/.agents/skills`
(Codex), `~/.claude/skills` (Claude Code), and `~/.gemini/config/skills` plus any T3 Code
Antigravity provider instance (Antigravity / `agy`). Projects add only the companion skills in
[companions.md](../poteto-mode/companions.md). [references/promotion.md](references/promotion.md)
records why the set is global and the commands that prove it still is.

## Deviations

### Rules applied everywhere

- The skills here are global and know nothing about any one project. What only a project knows
  comes from its companion skills, per [companions.md](../poteto-mode/companions.md). An upstream
  line that names a project's tools becomes a slot reference, such as the project's **verify**
  skill. `node scripts/doctor.mjs global` proves no project text leaked in.
- Upstream text is kept verbatim unless a decision below or a platform incompatibility (Claude
  Code, Codex, T3 Code, landing through the project's **release** skill) forces a change.
- No pull request steps in the global skills. Opening a PR, Babysit and Shipping become the
  project's **release** skill, which decides whether a change lands through a pull request or another
  way; a PR `## Why` becomes the commit message, which a rebase merge keeps; PR checks become the release skill's CI and production
  verification. Bugbot steps are dropped.
- Transport: T3 Code is our counterpart of upstream's Projects. Same-harness delegation uses
  native subagents, as upstream's `Task` does; every other agent is a T3 Code thread (upstream's
  Project worker), a one-off request and reply included (`--wait`); parallel writers each get a
  checkout from the project's **workspace** skill and a T3 thread. A one-shot `codex exec` or
  `claude -p` remains only where the caller validates the reply against a schema. Cursor cloud
  agents and automations are dropped.
- Models come from [models.md](../poteto-mode/models.md), never from `/setup-pstack`.
- One source of truth: where upstream conflicts with our practice, the upstream text is edited.
  The project's **coding-standards** skill owns comment policy and language and library idioms;
  a rule the project's linter enforces gets no prose.
- One-off scripts are committed only when they help a future investigation, and deleted after use.
- Every skill here carries a `Status:` line and an entry in
  [poteto-set.txt](poteto-set.txt). A skill Gabriel types by name must not carry
  `agents/openai.yaml` with `allow_implicit_invocation: false`: Codex then leaves it out of its
  skill list and typing `$name` finds nothing (tested 2026-12-30). Only `principle-*` skills, read
  by path, carry it.

### Not adopted

| Upstream | Why |
|---|---|
| `setup-pstack`, `poteto-help` | Install and model configuration; replaced by [models.md](../poteto-mode/models.md). The project half of `setup-pstack` (offer a project verification skill) became **setup-poteto**, which drafts every companion slot. It is ours, rewritten from scratch, so it has no row in `upstream.tsv`. |
| `no-comments`, `comment-sicko` agent, `deslop` (cursor-team-kit) | The project's coding-standards skill owns comment and cleanup policy |
| `tdd` | Bug fix starts from a test that reproduces the defect |
| `recall`, `automate-me`, `ketchup-video`, `make-bot-ui`, `create-verification-skill`, `create-formal-verification-skill`, `maintain-*-verification-skill` | Not needed yet; verification is the project's verify skill |
| Playbooks: Runtime forensics, Trace forensics, Babysit, Shipping, Opening a PR, Autopilot-full, Autopilot-stack, Multi-phase plan, Worktree cleanup | PR, cloud or Cursor specific, or folded into the project's release skill or `orchestrate` |
| `poteto-mode/references/bugbot-triage.md`, `poteto-mode/scripts/*` (watch-pr, check-plan, worktree-audit, bootstrap) | PR and Cursor tooling |
| Plugin packaging (`plugin.json`, `.cursor-plugin/`, `README.md`, `assets/`), `docs/guide/`, `automations/benny/` | Cursor install and marketing; our skills live in `~/agent-tools` |

### Per-file deviations

[references/deviations.md](references/deviations.md) records, per adapted file, what upstream
says, what ours says and why (decided, inferred or platform), plus the resolved questions and the
adoption decision log. Read the section for a file before resolving its replay.

## Update procedure

An update is an integration, not a rebase. Ours is not a fork branch to fast-forward: each upstream
change is understood, weighed against the deviation it touches, and either taken, translated to our
platform, or brought to the maintainer as a question. The scripts do the mechanical part; the
judgment is yours.

The skills live in the maintainer's own repo, `~/agent-tools` (skills under `skills/`, agent
definitions under `agents/`). Its root is the scripts' root: `upstream.tsv` paths are relative to
it. Work on a branch of `~/agent-tools`, never directly on its default branch, and run the scripts
from that checkout, not from an installed copy. Steps 1 to 4 change nothing in the repo.

1. **Check the base.** Run `scripts/upstream-check.sh`. Fix any mismatch first, because every
   merge below is only as right as its base.
2. **Understand what changed upstream.** Run `scripts/upstream-diff.sh [ref]` (default `main`).
   It prints the log, a `--stat` of all of pstack (so deletions and renames outside our rows show),
   and the diff of every tracked path. No pstack commits since `Base:` means nothing to do: update
   "Last checked" and stop. Otherwise
   read every pstack commit in the range, with its message and its pull request
   (`gh pr view <n> -R cursor/plugins`), and write one line per change: what it changes and the
   problem it solves. Group commits that change one behaviour. A version bump or a test-only
   commit for a part we did not adopt is one line saying so.
3. **Classify each change against our deviations.** For each change, read the
   [deviations](references/deviations.md) section of every file it touches, plus Rules applied
   everywhere and Not adopted. Put the change in exactly one class:

   | Class | When | Default |
   |---|---|---|
   | Take | It touches only text we keep verbatim, or merges cleanly beside our deviations | Take it |
   | Already ours | Our file already carries the change's intent, in our wording, because we made the same change or translated it before | Keep ours, one line naming where |
   | Translate | It touches text we changed only for the platform (Cursor `Task`, cloud agents, model slugs, PRs, Bugbot, `AskQuestion`) | Carry its intent into our wording, per Rules applied everywhere |
   | Supersedes | It solves the problem one of our deviations solved | Propose dropping the deviation and taking upstream |
   | Substantial | It changes the upstream text a `decided` deviation replaced, so the decision's reason may no longer hold; changes who reviews, verifies or decides, when to ask the user, which model runs a role, or a gate; adds, removes or renames a skill, playbook or principle; or reverses or contradicts our practice | Ask the maintainer |
   | Skip | It is in an upstream part listed as Not adopted | Skip it, one line |

   An `inferred` deviation is Translate or Supersedes, not Substantial, unless it is also one
   of the Substantial cases. When unsure between two classes, pick the more cautious one.
4. **Propose the integration.** Run `scripts/upstream-replay.sh [ref]` in a scratch checkout
   (`git -C ~/agent-tools worktree add --detach <dir>`, then that checkout's copy of the script),
   never in the working tree you will commit from. It takes Take changes mechanically and leaves
   conflict markers where upstream changed text we deviate from.
   Its per-row results:
   - `applied`, `merged`: a clean take. Read it anyway; a clean merge can still contradict a
     deviation elsewhere in the file.
   - `CONFLICT (n)`: resolve it in the strawman, by class.
   - `drift`: a verbatim file differs from the base. Upstream-check should have caught it.
   - `deleted upstream`, `new upstream`: always Substantial.

   The replay ends with a grep for upstream-only vocabulary in the lines upstream added to tracked
   files. Every hit is a Translate item unless it is Already ours or Skip.

   Then report to the maintainer, before writing anything to the real checkout:
   - The range and a one-line summary of what upstream did.
   - A table with one row per change: the change, its class, the deviation it touches (file and
     row), and the strawman, meaning the exact wording you would commit, or "take as is".
   - For each Substantial change, a question that names upstream's intent, our deviation and why
     we have it, and two or three options with your recommendation. Examples: adopt upstream and
     drop our deviation; keep ours and record why upstream's reason does not apply here; or merge
     both. Ask through the harness's question tool when it has one (`AskUserQuestion` in Claude
     Code), at most four questions at a time, with the most consequential first. Never decide a
     Substantial change yourself, and never let a default stand in for an answer.

   With no Substantial changes, the strawman is the proposal; still wait for the maintainer to
   accept it.
5. **Apply.** After the answers, apply the accepted strawman to the working checkout. Record in
   `references/deviations.md`, in the same commit: each new or changed deviation with its reason
   (`decided` with the date when the maintainer chose it), each deviation dropped because upstream
   superseded it, and a decision-log entry for every answered question. Update `upstream.tsv` for
   new, removed or re-moded rows.
6. **Record the new base.** Set `Base:` to the full SHA and refresh "Last checked". Then
   `scripts/upstream-check.sh` must pass, and `node scripts/doctor.mjs global` must report zero
   problems (project markers, unknown skill or slot names). When the change touches `install.sh`,
   `doctor.mjs` or [companions.md](../poteto-mode/companions.md), `scripts/selftest.sh` must pass
   and every proof in [references/promotion.md](references/promotion.md) must still hold. Read each
   changed skill end to end, because upstream renames break our cross-skill links and playbook
   names. Open the commit message with the range, as in
   `pstack c742dd6..<sha>`. When the range touched `statechart`, run it on a two-variable spec
   with one broken INVARIANT and check the report names that rule's shortest path.
7. **Land** only after the maintainer accepts the change. Commit on the branch, merge it to the
   default branch of `~/agent-tools` and push; the repo is the maintainer's own, so there is no
   pull request. Then run `scripts/install.sh` so every harness picks up the new copies.

To record a deviation outside an upstream update, edit the file, set its row to `adapted`, and add
the per-file entry in `references/deviations.md` in the same commit.
