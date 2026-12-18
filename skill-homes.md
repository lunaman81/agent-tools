# Skill homes

Every skill has exactly one home. `create-skill` asks "Openly, Orden, or personal?" and writes the
new skill to that home's folder, nowhere else. Nothing is uploaded to claude.ai by hand: a copy for
claude.ai chat, Cowork or Slack is built by the home's script and uploaded by an org Owner.

| Home | Repo | Folder | Copy for chat, Cowork, Slack |
|---|---|---|---|
| Openly | `openly-roofing/openly` (`~/Projects/openly`) | `.claude/skills/<name>/` | `node tools/slack/build-skills-plugin.mjs` builds `dist/openly-skills-plugin.zip`; upload it at claude.ai/admin-settings/skills?tab=inventory, replacing "openly-skills" |
| Orden | Being set up by the Orden session (Dec 17); until it lands, ask Gabriel | `.claude/skills/<name>/` | Same pattern once its folder exists |
| Personal | `lunaman81/agent-tools` (`~/agent-tools`, this repo; the `gabe` plugin) | `skills/<name>/` | None: Claude Code only. Bump `version` in `.claude-plugin/plugin.json` so machines update |

Anthropic's own skills (docs, pdf, xlsx, pptx, docx, skill-creator, learn and the other examples)
come from Anthropic and are never copied into a home. Outside packs (marketing, last30days, rea)
stay their authors' plugins.
