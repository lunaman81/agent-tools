# Skill homes

Every skill has one home. Use the requested brand or project. Ask only when unclear. Personal discovery folders hold shortcuts only. Never publish company materials to this public collection.

| Home | Repo | Folder | Copy for chat, Cowork, Slack |
|---|---|---|---|
| Openly | `openly-roofing/openly` (`~/Projects/openly`) | `.claude/skills/<name>/` | `node tools/slack/build-skills-plugin.mjs` builds `dist/openly-skills-plugin.zip`; upload it at claude.ai/admin-settings/skills?tab=inventory, replacing "openly-skills" |
| Orden | Existing Orden design system package | `~/Projects/orden-design-system-plugin/skills/<name>/` | Compare with the current company download first. Preserve existing skills. Package .claude-plugin and skills together. With approval update the existing Orden design system entry, verify the download and check a fresh cloud chat. Do not create a personal upload. If the source is unavailable, stop before writing anywhere else. |
| Personal | `lunaman81/agent-tools` (`~/agent-tools`, this repo; the `gabe` plugin) | `skills/<name>/` | None: Claude Code only. Bump `version` in `.claude-plugin/plugin.json` so machines update |

Anthropic's own skills (docs, pdf, xlsx, pptx, docx, skill-creator, learn and the other examples)
come from Anthropic and are never copied into a home. Outside packs (marketing, last30days, rea)
stay their authors' plugins.
