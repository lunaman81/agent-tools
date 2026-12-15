# poteto stack: Advait's pstack setup

A global skill set for Claude Code, Codex and Antigravity (`agy`), hosted in T3 Code. It is built
on Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT, see
`skills/poteto-mode/LICENSE-pstack`), with local deviations recorded in
`skills/update-poteto-skills/references/deviations.md`.

## Install

The scripts expect the set to live in a git repository under `$HOME`, at `~/agent-tools`.

```sh
unzip poteto-stack.zip -d ~            # creates ~/agent-tools
cd ~/agent-tools
git init -q && git add -A && git commit -qm "poteto stack"
skills/update-poteto-skills/scripts/install.sh --check   # dry run: lists what it would link
skills/update-poteto-skills/scripts/install.sh
node skills/update-poteto-skills/scripts/doctor.mjs global
```

`install.sh` symlinks every skill in `skills/update-poteto-skills/poteto-set.txt` into:

- `~/.claude/skills` (Claude Code), plus `poteto-agent` into `~/.claude/agents`;
- `~/.agents/skills` (Codex), plus a marked `[agents.poteto-agent]` role in `~/.codex/config.toml`;
- `~/.gemini/config/skills` and every T3 Code Antigravity provider instance
  (`~/.t3/userdata/providers/antigravity/*/config`).

### One central copy, symlinked everywhere

Every skill lives once, in `~/agent-tools/skills`. The harness folders hold only symlinks into it,
one per skill, so an edit is seen by every harness at once and nothing drifts:

```text
~/agent-tools/skills/poteto-mode/                       the only real copy
~/.claude/skills/poteto-mode  -> ../../agent-tools/skills/poteto-mode
~/.agents/skills/poteto-mode  -> ../../agent-tools/skills/poteto-mode
~/.gemini/config/skills/poteto-mode -> ../../../agent-tools/skills/poteto-mode
~/.claude/agents/poteto-agent.md -> ../../agent-tools/agents/poteto-agent.md
```

Check one with `ls -la ~/.claude/skills/poteto-mode`. To add a central skill of your own, create
`~/agent-tools/skills/<name>/SKILL.md`, add `<name>` to
`skills/update-poteto-skills/poteto-set.txt`, and rerun `install.sh`. Rerun it as well after adding a T3
Antigravity provider instance.

In a project, keep real skill folders in `<repo>/.agents/skills` and make `<repo>/.claude/skills`
a symlink to it (`ln -s ../.agents/skills .claude/skills`). `/setup-poteto` sets this up.

The links are relative, so they also resolve inside a container that mounts `$HOME` elsewhere.
The installer replaces only links it owns. A real directory or a foreign link with the same name is
reported as a conflict and left alone. Rerunning is safe.

`explainer-video` is not in `poteto-set.txt`. Link it yourself if you want it:
`ln -s ~/agent-tools/skills/explainer-video ~/.claude/skills/explainer-video` (and the same for
`~/.agents/skills`).

## Make it yours

1. **Models.** `skills/poteto-mode/models.md` maps every role (coordinator, workhorse, panels,
   verifier, writing) to a model. It names the models this setup uses: Gemini 4 Neon through
   Antigravity, Claude Opus 5.5, and Codex `gpt-6.2-sol` and `gpt-6.2-astra`. Edit the table to
   the models you have. Every other skill reads roles from it, never model names.
2. **Projects.** The global skills know nothing about any project. In each repository, run
   `/setup-poteto`. It drafts the five companion skills (`project-context`, `coding-standards`,
   `verify`, `release`, `workspace`) from the repository's own evidence and asks you only what
   it cannot find. Without them, each slot falls back to the default in
   `skills/poteto-mode/companions.md`.
3. **Use it.** Start work with `/poteto-mode <task>`. It picks a playbook (Feature, Bug fix,
   Investigation, Refactoring, ...) and applies the principles.

## Stay current with upstream

`/update-poteto-skills` diffs upstream pstack against the recorded base, replays changes onto
the `adapted` files, keeps the recorded deviations and asks before substantial changes.
`skills/update-poteto-skills/upstream.tsv` maps every adopted upstream file to ours and marks it
`verbatim` or `adapted`.

## Not included

- The author's project companions. They describe one company's systems and stay private.
- `explainer-video`'s three reference videos, which contain company material. The skill's
  narration step calls the author's `gia integrations elevenlabs` and publishes with `gia pages`;
  point those at your own ElevenLabs key and page host.
- `orchestrate` mentions `t3-serve-ensure`, a helper on the author's host. Start your T3 server
  however you normally do.

## Shared skills package (Claude Code, every project, Mac and cloud)

`plugins/gabe/skills/` holds skills packaged as the `gabe` Claude Code plugin. Team admin settings
switch it on for every session; on a Mac without them:

```sh
/plugin install gabe --marketplace lunaman81/agent-tools
```

`ce-brainstorm` is Every's skill (MIT, `LICENSE-every`) with one local change: it hands off to
`/poteto-mode` instead of `ce-plan`/`lfg`. Upstream copy: `~/.claude/packs/compound-engineering`.
