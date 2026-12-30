# Skill homes

Every skill has one home. Use the requested brand or project. Ask only when unclear. Personal discovery folders hold shortcuts only. Never publish company materials to this public collection.

| Home | Repo | Folder | Copy for chat, Cowork, Slack |
|---|---|---|---|
| Openly | `openly-roofing/openly` (`~/Projects/openly`) | `.claude/skills/<name>/` | `node tools/slack/build-skills-plugin.mjs` builds `dist/openly-skills-plugin.zip`; upload it at claude.ai/admin-settings/skills?tab=inventory, replacing "openly-skills" |
| Orden | `openly-roofing/openly-monorepo`, the project Orden shares with Openly (`~/Projects/openly`) | `.claude/skills/<name>/` | Company download, for people who work outside the project: `~/Projects/orden-design-system-plugin` packages `.claude-plugin` and `skills` together. Copy the changed skill there, compare with the current company download first, and update the existing Orden design system entry only with approval; then verify the download and check a fresh cloud chat. Never link an Orden skill into a personal folder: it belongs to this project only. |
| Personal | `lunaman81/agent-tools` (`~/agent-tools`, this repo; the `gabe` plugin) | `skills/<name>/` | None: Claude Code only. Bump `version` in `.claude-plugin/plugin.json` so machines update |

Anthropic's own skills (docs, pdf, xlsx, pptx, docx, skill-creator, learn and the other examples)
come from Anthropic and are never copied into a home. Outside packs (marketing, last30days, rea)
stay their authors' plugins.
