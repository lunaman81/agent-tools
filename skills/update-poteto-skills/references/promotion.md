# Promotion to global skills

Status: implemented

On 2026-11-06 the poteto set moved from the project that first adopted it to `~/agent-tools/skills`, installed
for every project. This record ties each principle that shaped the move to the decision it changed
and to the command that proves the decision still holds. Rerun the commands after any update or
re-promotion; a failing row means the promotion regressed.

| Principle | Decision | Proof (run from `~/agent-tools/skills/update-poteto-skills`) | What the proof does not show |
|---|---|---|---|
| **principle-foundational-thinking** | The data shape came first: five companion slots in one table, [companions.md](../../poteto-mode/companions.md), which global text names and the doctor parses. | `node scripts/doctor.mjs project <repo>` prints one line per slot, read from that table. | That the five slots cover everything a project could need. A gap shows up as global text deferring to something no slot names, as the review found for the backlog. |
| **principle-boundary-discipline** | Global skills hold the general mechanism; each project supplies its policy at the edge through its slots. Operating context, task-runner conventions, isolated checkouts, framework rules and landing left the global text, and the default context is derived from the project's evidence rather than assumed. | `node scripts/doctor.mjs global` reports 0 problems. | Semantic independence. The doctor finds known markers and unresolved skill names, not an assumption phrased in generic words; the cross-model review below covers that. |
| **principle-encode-lessons-in-structure** | Agnosticism is a check, not a request: markers for known leaks in [markers.txt](../markers.txt), every bold skill reference resolved against the set and the slots, shadowing rejected in every project skill root. A newly found leak becomes a marker line or a self-test case. | `scripts/selftest.sh` passes; `doctor.mjs global` and `doctor.mjs project <repo>` exit 0. | Leaks of a kind no marker names yet. |
| **principle-build-the-lever** | The doctor and the installer were written before any rewrite. The copy measured 241 problems; the rewrite stopped at 0. | `node scripts/doctor.mjs global`; `scripts/install.sh --check` reports 0 to change. | The 241 baseline is history: rerunning it needs the pre-promotion copies from the first project's history. |
| **principle-subtract-before-you-add** and **principle-laziness-protocol** | One source of truth. A project keeps no copy of a global skill, because Claude Code runs the personal copy over the project one and Codex lists both. | `doctor.mjs project <repo>` fails on a shadowed name in `.agents/skills`, a separate `.claude/skills`, or a symlinked one; `scripts/selftest.sh` covers all three. | A shadow placed somewhere a harness reads but the doctor does not, such as a nested `.claude/skills` below the repo root. |
| **principle-make-operations-idempotent** | The installer converges: it relinks only its own symlinks, never replaces a real directory or someone else's link, and rewrites its marked Codex role block when a run was interrupted or its path went stale. | `scripts/selftest.sh`: fresh install, a second run with nothing to change, an interrupted role, a stale role, a foreign role table, and an unrelated symlink. | Concurrent installers. Run one at a time. |
| **principle-prove-it-works** | Loading was proved in fresh sessions, not inferred from the symlinks: each harness listed each skill once, companions only inside the project, and the `poteto-agent` role in both harnesses. Launcher containers mount `~/.agents` so Codex finds the set there too. | The loading check below. | That a spawned `poteto-agent` delegate reads its file, and loading inside a launcher container; the mount was checked with the launcher's dry run, not a started container. |
| **principle-exhaust-the-design-space** | A Claude Code plugin would namespace and version the set, but Codex does not read Claude plugins. Symlinks from one repository serve both harnesses, which matches how this machine already installs global skills. | The loading check below, in both harnesses. | A built plugin to compare against. The choice rests on the harnesses' documented discovery rules. |

## Cross-model review

The promotion was written by Opus. On 2026-11-06 a `gpt-6-astra` reviewer reran every proof above
and probed what they miss. Its five `fix` findings were fixed before landing: launcher containers
lacked `~/.agents`, the installer could replace a user's own symlink, the default context assumed
trusted users, an interrupted or stale Codex role survived reruns, and the project doctor
mishandled split and symlinked skill roots. Its `consider` finding, that no slot named the backlog,
put follow-ups in **project-context**. Each fix carries a self-test case or a doctor rule. A `gpt-6.1-sol`
round 2 on the fix diff found the role repair left a duplicate TOML table, plus two inherited
installer faults (no profiles, a path with a space); each became a self-test case, and round 3
found nothing. Rerun a review like it after any change to the contract, the doctor or the
installer.

## Loading check

From a project with companions and from an empty git repository, ask each harness for its skills
and agent types:

```sh
p='List every skill name available to you, one per line. Then a line ROLES: with the agent types you can spawn.'
claude -p --model haiku "$p"
codex exec --ephemeral --skip-git-repo-check "$p"
agy --model gemini-3.8-flash-low -p="$p"
```

Pass: no skill name repeats within one answer (Codex prints its answer twice, before and after
`tokens used`; count one copy), companions appear only in the project, and `ROLES` includes
`poteto-agent`. Claude Code and Antigravity (`agy`) list only model-invocable skills, so
`poteto-mode` and the principle leaves are absent from their lists by design.
