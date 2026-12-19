---
name: explainer
description: Make a narrated explainer page in Gabe's approved format - a dark page with three tabs (a narrated, animated diagram video with chapters, captions and summary cards; the same story as an article with diagrams; a one-screen cheat sheet), voiced by ElevenLabs, checked automatically, and added to Gabe's private Spacefast explainer library (plus a private Claude page for work topics). Use when asked for an explainer, a video explanation, a narrated walkthrough or "/explainer <topic>", and as the narrated output format of the `teach` skill.
---

# Explainer

Status: implemented

**You make one page that explains a topic three ways: a narrated video of animated diagrams, the same story written out, and a cheat sheet of what to do. The format is fixed. Gabe approved it on 2026-12-18 ([the reference page](https://claude.ai/artifact/WDHpxnjmhaQV2ghsVUVFzP), modeled on [hill-climbing](https://x.advait.lol/p/hill-climbing)). Only the content changes.**

`SKILL` below means this skill's folder (the folder this file is in).

## The format (fixed: never offer layout or look options)

- **Tab 1, "Video explainer":** an animated SVG diagram that builds up as the voice speaks, with a chapter rail beside it, play/pause, a scrubber with chapter ticks, captions with a CC toggle, a speed button, and hover-for-detail on boxes when paused. Under it, "Video summary at a glance": one card per chapter that jumps to that chapter.
- **Tab 2, "Article & diagrams":** each chapter written out, with its final diagram.
- **Tab 3, "Cheat sheet":** everyday situations, each with what to type or do, plus key dates. It must fit one desktop screen.
- Open items are said plainly ("Still open: ...") in the narration and the article, never hidden.

The template, player, styles and drawing helpers live in `SKILL/assets/page.template.html`. Do not edit the template for one explainer. If the format itself must change, that is Gabe's call.

## Steps

### 0. One line first

Say in one line what the explainer is for and who reads it (for example: "How the Tincan relay works, for Gabe, about 90 seconds"). No design pick is needed: this format is the standard, and `publish.sh` records that for the design-pick check. Pick the length from the topic: 60 to 90 seconds for one mechanism, up to about 5 minutes for a whole setup. Chapters run 20 to 60 seconds each; use 2 to 6 chapters.

If Gabe is the reader and the facts are already in the conversation or in files, produce straight through without asking. Ask first only for an explainer someone outside will see.

### 1. Collect the facts

Read the real sources (progress notes, task pages, files, the conversation). Every claim in the narration must trace to a source. Mark what is proven, what is planned and what is still open. Never invent numbers, dates or results. If a fact is missing, say it is open.

### 2. Write `explainer.json`

Make a folder `~/agent-tools/docs/explainers/<yyyy-mm>-<short-slug>/` (this folder is git-ignored, so personal content never reaches the public repo). Start from `SKILL/assets/example/explainer.json`. Fields:

```
title, lede            page heading (keep it under about 28 characters so it fits one line) and one-line
                       intro; "{{LENGTH}}" in the lede becomes "90-second" / "5-minute"
search                 one or two sentences describing the page (for search)
chapters[]             title; lines[]; card {tag, head, body}; article {heading, html, figure_height?}
                       (figure_height: the article diagram's height in stage units, default 620; lower it
                       to trim empty space under the final picture)
  lines[]              one caption line each: "text", or ["text shown", "text spoken"] when the spoken form
                       differs (say "T three" for T3, "One Password" for 1Password, "slash overnight" for /overnight,
                       numbers in words when the voice might misread them)
cheat {heading, sub, rows[[situation, what to do (HTML, commands in <code>)]], dates[[when, what]]}
open_items             only when nothing is open: [] (otherwise say "Still open: ..." in a line and the article)
```

Writing rules:
- Plain English for a non-technical founder. No jargon in the narration, cards or cheat sheet: say "sign-in" not "token", "the live version" not "deploy", "relay on the Mac mini" not "daemon". The check rejects a list of jargon words. Commands Gabe types go in `<code>` in the cheat sheet.
- One caption line is one short sentence, at most about 15 words, so it fits two caption lines.
- Each chapter answers one question. Open with the point, give the concrete proof (a real test result), end with what is still open.
- Do not read chapter titles aloud. Connect chapters with a sentence.
- Card tags look like `01 · The map`. Card heads are a short claim; bodies one or two sentences.
- The cheat sheet has 4 to 10 rows plus key dates, and must fit one screen at 1440x900.
- Length: the voice speaks about 2.7 words a second including pauses, so 60 to 90 seconds is about 165 to 240 words. Count before the paid build; a draft that comes out short costs a second paid run for the added lines. `--say` drafts are free.

### 3. Write `scenes.js`

One drawing function per chapter, in a `const SCENES = [ ... ];` array, same order as the chapters. Start from `SKILL/assets/example/scenes.js` and read `SKILL/references/diagram-craft.md`. Each function gets `S` and returns SVG markup for a 1200x720 stage:

- `S.on(k)`: 0 to 1, fades in when spoken line `k` (0-based, within the chapter) starts. Reveal each element on the line that talks about it. Reveals are tied to line numbers: when you add or remove a line, renumber every `S.on(k)` after it in that chapter.
- `S.c(k)`: chapter time of line `k`. `S.t`: chapter time now. `S.still`: true when drawing the final picture for the article.
- Helpers: `head(n, title)` chapter heading; `G(a, inner, tip)` fade group, and `tip` is the hover detail; `box(x, y, w, h, {title, sub, ts, col, dash, ty, fill, sw})` (`sub` is a line or a list of lines, `ts` title size, `ty` title baseline, `fill: 'none'` for a frame); `pill(x, y, w, h, text, col, {size, a})`; `line(points, progress, col, {dash, head, w})` arrow; `packet(S, points, startTime, col, period)` a dot that travels a path (it draws underneath and returns an empty string, so `o += packet(...)` is fine); `T(x, y, text, {size, w, fill, a, cls})` text; `check(x, y)`, `cross(x, y, r)`, `meter(x, y, w, fraction, col)`. Colours: `K.teal`, `K.mint`, `K.lilac`, `K.amber`, `K.rose`, `K.edge`, `K.mute`, `K.ink`, `K.card`.
- Keep everything between y 100 and y 600 (the phone view crops below 610, and captions sit at the bottom). Keep 40 px from the sides. Box `sub` lines are hidden on phones: never put meaning only in a `sub` (write "Paid extras: off" as the title, not "Paid extras" over "off").
- Wrap every meaningful box in `G(..., tip)` so hover detail works. Each chapter needs at least one.
- Keep the picture readable when every element is shown at once: that final picture is the article diagram.

### 4. Build

```
python3 SKILL/scripts/build.py <folder> [<folder> ...]
```

It narrates every line with ElevenLabs (voice Brian `nPczCjzI2devNBz1zQrb`, model `eleven_flash_v2_5`, the low-cost one), times captions and chapters from the real audio, and writes `index.html`, `narration.mp3`, `timeline.json`, `captions.vtt`, `transcript.md` and `build-report.json`. Lines are cached by text in `~/.cache/explainer-tts`, so a rebuild after a wording fix only pays for the changed lines. Gabe wants this free or low cost: change only the lines that need it.

The ElevenLabs key is read from 1Password (`op item get telwzlhotb4qihwjajsu3cdgc4 --account luna-o-family.1password.com --fields credential --reveal`), only when a line is not cached, once per run. Gabe approves it with Touch ID, so build several explainers in one run. The key is never written to a file or printed; it is speech-only, so credits cannot be read by the key. When there is no key, or the Touch ID prompt is not answered, the build falls back to the macOS `say` voice, and the `voice` check fails until it is rebuilt with ElevenLabs (pass `--allow-say` to the check only when Gabe asked for a free draft). `--say` forces the Mac voice for drafts.

The last line of the build prints the characters sent to ElevenLabs. Report that number.

### 5. Check, then look yourself

Run `bash SKILL/scripts/setup.sh` once per machine (safe to rerun; it skips what is installed). Then:

```
node SKILL/scripts/check.cjs <folder> [--min 60 --max 90] [--allow-say] [--no-asr] [--rate 4]
```

It runs a hidden headless browser (nothing comes to the front) and checks, with evidence for each:

| Check | What it proves |
|---|---|
| files, transcript-file | all outputs exist; transcript holds every line |
| plain-english | no jargon words in narration, cards, cheat sheet |
| length, chapter-lengths | duration in the target range; every chapter 15-75 s (aim for 20-60) |
| open-items | a "Still open" line exists, or explainer.json declares `open_items: []` |
| audio-has-sound, audio-length, voice | the mp3 has real sound (volumedetect), matches the timeline, and is the ElevenLabs voice |
| captions-match-voice | every caption starts within 0.2 s of the voice starting that line (silence detection on the mp3) |
| chapters-in-pauses | every chapter change sits in a pause right before its first line |
| three-tabs, chapter-rail, summary-cards, player-controls | format fidelity: the three tab names, one rail entry and scrubber tick per chapter, one card per chapter, all controls, dark 1200x720 stage |
| captions-on-time | the page shows each caption within 0.2 s of its line and keeps it up while spoken |
| full-playback | real playback runs to the end with no errors |
| chapters-on-time, captions-in-playback | during playback the chapter highlight and captions change on time |
| hover-detail | in every chapter, pausing and hovering a box shows its detail |
| cards-and-toggles | each card jumps to its chapter; CC and speed work |
| desktop/phone-no-sideways-scroll, -no-overlap | on 1440x900 and 390x844, no tab scrolls sideways and no text overlaps |
| cheat-sheet-one-screen, cheat-sheet-rows | cheat sheet fits 900 px; 4 to 10 situations |
| article-and-diagrams | one written section and one final diagram per chapter |
| narration-matches-script | on-device speech-to-text of the mp3 (Whisper, free) matches at least 85% of the script's words, numbers normalised |

Fix until it prints `ALL PASSED`. Then open the screenshots in `<folder>/checks/` (each chapter's final picture on desktop and phone, the hover in each chapter, each tab on desktop and phone) and look at them yourself: balance, labels inside their boxes, nothing cut off, the story readable. A pass is necessary, not enough. Fix what you see, rebuild, re-check.

### 6. Publish privately

```
bash SKILL/scripts/publish.sh <folder> <this session's scratchpad folder>
```

It refuses unless the last check passed, copies `index.html` and `narration.mp3` into the scratchpad, and records the standing design pick. Then publish with the Artifact tool: `file_path` = the copied `index.html`, `files` = `{"narration.mp3": "<copied narration.mp3>"}`, `icon` = `play`. To update an explainer published earlier, pass its `url`. Pages are private. Never share, send or post one unless Gabe asks for that specific share.

For a **Personal** or **Family office** explainer, skip this step: the library below is its only home, so personal and family-office content stays off company Claude accounts.

### 7. Add it to the library (always)

Every explainer that passed the checks goes into Gabe's private library: one Spacefast Space owned by g@jttlife.com, with a home page of cards (title, summary, date, length, topic tag) and each explainer at `/<folder name>/`.

```
python3 SKILL/scripts/library.py add <folder> --tag "<Personal | Family office | Openly | Orden | AI setup>"
python3 SKILL/scripts/library.py publish --message "Add <title>"
```

- `add` refuses unless the last check passed. It copies `index.html` and `narration.mp3` into the local copy of the library (`~/agent-tools/docs/explainer-library/`, git-ignored), takes the title, summary and length from `explainer.json` and `timeline.json`, and adds a card to `library.json`. Override any of them with `--title`, `--summary`, `--length`, `--date`, `--slug`. Re-adding the same folder replaces its card and files, so a fixed explainer keeps the same address.
- `publish` checks the Space is private (no public access, no links, nobody added) before and after, refuses if anything in the Space is missing from the local copy, then publishes the whole library. It prints the address and Spacefast's own privacy line ("Space access is: Private ...").
- Settings (which Space) live in `~/.config/explainer-library/config.json`, never in this repo. The Spacefast command line must be signed in on this Mac (`npx -y spacefast@latest whoami`). If a Spacefast step fails, the script prints the error's code, request id and fix: follow the fix, and report the code and request id.
- Never create share links, add people or make the Space public. Gabe opens the library by signing in to Spacefast as g@jttlife.com.
- To take an explainer out: `library.py remove <slug>`, then `library.py publish --allow-removed <slug>`.

## Reply

Lead with the link: the library address `<Space address>/<slug>/` (plus the Claude page, when step 6 ran). Then one line each: length and chapters, the check result (`ALL PASSED n/n`), characters sent to ElevenLabs, and anything still open. Never say it is done without the check output.

## Teach

The `teach` skill still answers quick questions in chat. When it needs a narrated explainer, it hands off here with its walk-away points and findings as the facts for step 1.
