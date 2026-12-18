---
name: ai-hacks
description: >-
  Turns an article, X post, thread or video transcript full of tips, hacks or
  setup advice into a pre-sorted Do it / Maybe / Skip board Gabriel moves cards
  on, then a requirements plan that /poteto-mode builds. Use when he shares a
  link and says "which of these should I do", "set these up", "go through these
  hacks", "pick from this article", "AI hacks" or "/ai-hacks". Not for a single tip or a
  verdict on one named tool.
---

# AI hacks

From a link to a plan /poteto-mode can build. Gabriel decides four things: the layout, the sorting rules, his picks, and where it lives. You do the rest. Every ask is a button card.

Make the task-list Claude Doc ("<source>: AI hacks") before step 1 and tick it after each step, per global CLAUDE.md section 6.

## 1. Get the whole source

The commands and settings are the point, so get every code block, not a summary.

- X post or X Article (x.com returns 402 to agents): `python3 -I scripts/fetch_x_post.py <url> > <scratchpad>/source.txt`. Code blocks come out inline.
- Anything else: fetch it. If a site refuses, say so and ask for the text. Never work from a summary.

Number the tips. Keep each tip's exact commands, file paths and settings with it.

## 2. Check what this Mac already has

For each tip, look before you label it: `command -v`, `/Applications`, the settings file it names (`~/.claude/settings.json`, `~/.codex/config.toml`, `~/.t3/userdata/settings.json`), installed skills and plugins, `pmset -g`. Tag each one "Already have", "Half set up: <what's missing>" or "Not installed". Write down what you checked. A tag with no check behind it is a guess.

## 3. Layout pick (design-pick gate)

Show 2-3 rough layouts on real tips with `html_render`, each naming the example it copies, and ask on a card. Recommend the three-column board (Do it / Maybe / Skip, pre-sorted, tap buttons to move, Send button), because he only moves the cards he disagrees with. Record the pick:

```bash
python3 ~/.claude/hooks/design-pick-gate.py record --for <folder of the page> --picture <layouts.html> --what "<source> tip board" --picked "<his pick>"
```

## 4. Agree the sorting rules

Send the rules with `send_to_user`, then ask on a card (default / more aggressive / stricter). The first rule that fits wins:

- **Skip:** already have it or something as good; weakens a safety rule he set (secrets, refusals, sending things out); not public or shutting down; fights a setup choice he made (e.g. poteto-mode).
- **Maybe:** needs his sign-in; replaces a tool he uses daily; posts publicly under his name; provider rules unconfirmed; costs money or takes over an hour (with "more aggressive", these two move to Do it).
- **Do it:** fixes a problem he actually has, can be undone, small.
- **Someday:** good for one kind of job only (launch videos, one hobby).

On 2026-12-18 he chose **more aggressive**. Offer it as the default unless he says otherwise.

## 5. Build and publish the board

Copy [board-template.html](board-template.html), fill every `FILL` and the `H` array: plain-English title, one-sentence what, time, have-tag, the rule that put it in its column, and the short setup step. Keep jargon out of titles. Publish with the Artifact tool, `capabilities: {db: {}}`, `contract: "latest"`.

The page saves moves to `picks/<id>` (`{c}`) and, on Send, writes `meta/send` (`{at, do, maybe, skip, later}`). After publishing, check that it saves: do one `ArtifactData set` at `as_level: "interact"` on `picks/selftest`, then delete it. Link the board and ask on a card: use my sort as is / I moved cards and sent / let me look first.

## 6. Read the picks, decide the home

`ArtifactData get meta/send`. Name what he moved compared with your sort.

Ask where it lives on a card. Recommend **personal** (Mac settings plus `~/agent-tools/skills`) when nothing is business-specific, because per-project copies drift. Openly and Orden only for tips the team should get too ([skill-homes.md](../../skill-homes.md)).

## 7. Write the plan

Write a requirements-only plan in that home's `docs/plans/YYYY-MM-DD-HHMM-feat-<topic>-plan.md`. Use the `ce-unified-plan/v1` frontmatter from `ce-brainstorm`'s `references/brainstorm-sections.md`, with `product_contract_source: ce-brainstorm`. Include:

- Goal Capsule: the objective, with his sent picks as the authority.
- Key Decisions with `session-settled:` labels (layout, rules, his moves, home).
- One R-ID per picked tip with a "done when" proof, grouped by concern and numbered without gaps.
- Two safety stops, always:
  - Check the provider's terms before anything that pools accounts or works around limits, and stop on a card if they forbid it.
  - Ask on a card before buying anything.
- Settings get merged into existing files, never overwritten, and existing hooks must still fire.
- Scope Boundaries listing every Maybe, Skip and Someday tip.
- What's installed today, from step 2.
- An appendix with the source's commands verbatim, per R-ID.

Save the source text beside it in `docs/plans/sources/`. A path in a card trips the plain-English check, so give the folder, not the file name.

## 8. Hand off

Ask on a card: build with /poteto-mode (recommended) / separate review first / more questions. Recommend having Codex review poteto's plan, not a separate review: poteto checks its own done-list, and the risky steps already stop and ask. Give the exact line:

```
/poteto-mode build the feature in <absolute plan path> — have Codex review your plan before you build
```

Don't build in this skill. Tick the task list, then settle the thread.

## Worked example

2026-12-18, Matt Van Horn's "Every Agentic Engineering Hack I Know (December 2026)": 38 tips. Sort: 13 Do it, 7 Maybe, 14 Skip, 4 Someday. He sent 17 Do it. Home: personal. Plan: `docs/plans/2026-12-18-0610-feat-agent-hacks-setup-plan.md` in this repo.
