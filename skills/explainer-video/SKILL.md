---
name: explainer-video
description: Create narrated technical explainers and polished audience-facing presentations using HTML animations and real web-app footage, with ElevenLabs speech, aligned subtitles, chapter links, and firsthand motion review. Deliver by default as an interactive, non-rasterized gia page (live animation, narration, chapters, captions, hover detail); render an MP4 only when a rasterized file is needed. Use for video explanations, product demos, or animated walkthroughs, and as the narrated output format of the `teach` skill.
---

# Explainer video

Status: implemented

Make the concept understandable through moving objects and causal transformations. Visual beauty, clarity, balance, and rhythm are acceptance criteria. Prefer HTML/SVG animation that also works as an interactive explanation. A sequence of static slides with text fades does not meet this workflow.

This is the richest output format of the **teach** skill. When teach escalates to a video, it hands over the walk-away points and its `how` and `why` findings; treat them as the evidence for [Establish the story](#establish-the-story).

**Primary target: an interactive gia page, not a rasterized file.** The same pure `renderAt(t)` stage that would be captured to MP4 runs live in the browser, driven by the narration audio, and is published with `gia pages`. Viewers get every animation at full fidelity plus chapters, captions, scrubbing and hover detail. Render an MP4 only as a separate, additional path when the user needs a file to attach, embed or play offline (see [Deliver as an interactive gia page](#deliver-as-an-interactive-gia-page-default) and [Render an MP4](#render-an-mp4-when-a-rasterized-file-is-needed-and-personally-inspect)).

## Ideal reference videos

The author's three approved reference videos are not shipped with this copy, because they contain company material. Their standards, in short:

- **Polished, audience-facing presentation** (about 5 minutes): a story agreed slide by slide, one persistent animated workflow, real product screens and real agent sessions, and a bold tone.
- **Long mechanism explainer** (about 11 minutes, for technical colleagues): continuous speech with complete presenter transitions, sparse thought pauses, and diagrams whose elements keep their identity from scene to scene.
- **Research-backed pitch** (about 7 minutes): many agent research sessions become a few ranked bets. Each bet opens with one real, verified example, shows its evidence, says what we would do in three steps, then zooms out to scale. Every bet names its specific edge, the artifact handed to the customer, and how the product produces it.

Replicate their concrete teaching, presenter transitions, deliberate pauses, persistent visual relationships and inspection standard. Adapt the subject, claims and voice; their Adam voice was each user's choice and does not override the default voice.

## Decide from context whether to co-design or produce

Before asking anything, read the conversation and decide whether the user wants to shape the story or wants the finished video. Waiting on an approval the user did not expect leaves them with a prompt instead of a video, which is the worst outcome for an asynchronous request.

**Produce straight through, without stopping for approval, when any of these hold:**
- the video explains material already in this conversation or its artifacts (a report, an arena, a design discussion), so the evidence and the walk-away points already exist;
- the user is the audience, for example "I don't understand this, make a video";
- the user has said or implied they will be away, or the request came from an unattended or scheduled run;
- the user supplied an approved script and storyboard.

In this mode, write the spine and storyboard yourself, apply the viewer-with-no-priors audit from [presentation-workflow.md](references/presentation-workflow.md) on your own, generate the narration and deliver the page. Report the choices you made (audience, length, examples) with the delivered URL so the user can ask for a revision. A revision is cheap; an idle wait is not.

**Co-design first ([presentation-workflow.md](references/presentation-workflow.md)) only when the context shows that the user wants to shape the story:**
- an external or audience-facing video whose claims, tone or confidential names the user must sign off;
- the user asks to agree the story, the script or the slides first;
- the material is not in the conversation, and a wrong guess about its claims would waste paid narration.

When co-designing, agree the key-point spine, then present one slide at a time and wait. Once the story is approved and the user is away, finish and deliver rather than stopping at a draft. When the signals conflict, produce: an unwanted draft costs one revision, but an unwanted approval prompt costs the user's whole absence.


## Establish the story

Read the actual specification, receipts, and existing visuals before writing narration. Map each factual claim to evidence; distinguish proposed behavior, verified implementation, and measured results. Never turn an illustrative animation into a claim of deployed functionality. For an external audience where the user states their claims as true and asks for bold framing, follow the tone rules in [presentation-workflow.md](references/presentation-workflow.md#5-tone): present done work as done, without hedges, and still never invent numbers.

Use clear, compelling, technically precise spoken English inspired by the user's voice. Prefer collaborative “we” and direct statements, never “we believe.” Remove disfluencies, combine repetitions, and let the animation carry concepts already visible. Preserve explicitly exact supplied passages; elsewhere, choose natural phrasing while preserving meaning. Avoid marketing slogans and unnecessary metaphors. The latest brief takes precedence over earlier wording constraints.

Use plain controlled English, roughly 80% guided by ASD-STE100 principles: short active sentences, one meaning per term, concrete verbs, explicit subjects, and few idioms. This is a writing target, not a claim of certified compliance. Introduce terms before using them. Choose the opening and causal chapter order to fit the brief: a concrete workflow limitation can motivate the construct, or the proposition can lead directly. Avoid generic preambles. When the opening establishes a problem, make later demonstrations resolve it with brief callbacks. Each chapter should answer one question, usually in 20–60 seconds. Adapt length to the requested audience; omit repeat summaries and filler. Estimate words from a representative sample, then use actual audio duration.

Before final voice generation or animation, write a scene-by-scene storyboard: narration → graph or mechanism state before → animation/change → state after → on-screen text → approximate duration. Include chapter ID/title, evidence reference, important spoken cue, and caption-safe region. Then read the narration as continuous speech to check coherence and natural delivery. Audit it from the perspective of a viewer who knows none of the project: every term, reference, benefit, and qualification must be supported by the explanation so far. Remove implementation asides and rebuttals to objections the viewer has not raised. Use complete presenter transitions and deliberate audible pauses. Do not read section titles aloud or announce clipped labels such as “Next, objects.” Connect the next concept to the previous example in a sentence. Show what changes, what stays, and why. Preserve object identity across steps; route edges around labels and make fan-out readable. Give converging edges distinct entry ports; avoid nearly coincident trunks, repeated arrowheads, and labels crossing edges. Compact cards to their actual content rather than leaving large blank lower areas. Use focus and restrained reveal to guide attention. Do not imitate a famous educator's surface style; choose motion that explains this mechanism.

For vision explanations to technical colleagues, read [vision-pitches.md](references/vision-pitches.md) for language, concrete-example structure, and persistent graph animation guidance.

## Show real product flows

When explaining gia or another web app, show real product footage **in addition to** animations. The strongest pattern is to plan one real product moment per slide: a cropped real screen or a fast-forwarded real agent session that proves the claim being spoken, composited inside the animated story. Read [product-footage-in-animation.md](references/product-footage-in-animation.md) for planning, read-only capture, session recording, cropping and labelling. A real session shows where the user acts and what the app actually returns; animation can explain the underlying mechanism. Choose the combination that makes the story clearest. Label proposed behavior separately from recorded functionality.

Read [web-app-demos.md](references/web-app-demos.md) when the story includes browser footage. It covers safe gia navigation, privacy, crisp 60fps capture, cursor/camera motion, window composition, time-lapse, narration marks and review. Draw elegant overlays over the playing video only when they help viewers follow a specific action or result: a short spotlight, outline, arrow or anchored label can connect narration to the UI. Keep overlays sparse, timed to spoken cues, and clear of product text and captions; omit decoration that adds no explanatory value.

## Compose and animate

Read [visual-system.md](references/visual-system.md) for the inspected repo palette, fonts, motion, and viewing integration. Start with [causal-flow.html](assets/causal-flow.html) only when its mechanism fits; replace its illustrative content and timing. It exposes `window.renderAt(seconds)` and `window.duration` for deterministic capture. Keep a pure time-to-state renderer; live playback and frame export must show the same scene.

Read [diagram-craft.md](references/diagram-craft.md) before building the renderer. It covers one world with camera presets, cross-chapter hand-offs, cue-anchored reveals, label and leader-line placement, frame zones, deterministic image loading, cached per-chapter renders, and the lint-then-look review loop, with the actual defects found in the reference videos.

For diagram animations, default export: 1920×1080, 30 fps. Reserve y=920..1080 for **white bottom subtitles, with NO BACKGROUND BOX**. Keep diagram content above y=880 and away from title space. Use 32–38 px captions, at most two lines, with a subtle text shadow if necessary; balance the lines and never leave one word alone on the last line. Reflow content rather than shrinking labels. Composition must remain understandable without surrounding document UI. For diagram animations, capture only the stage: no browser frame, controls, window bars, scrubber, or Plannotator chrome. Real app footage may use the restrained browser-window composition in the demo reference.

## Narrate and synchronize

Read [elevenlabs.md](references/elevenlabs.md) before paid generation. Default voice is **Nhs7eitvQWFTQBsf0yiT**, generated at **speed 1.2**; earlier voices are superseded. Start with `eleven_multilingual_v2` for steady technical narration. Model and settings are explicit, configurable choices; a newer model is not automatically compatible with speed control.

Use `scripts/narrate.py --help`. Python 3.10+ standard library only. It accepts a UTF-8 text file and writes MP3 and alignment JSON by calling `gia integrations elevenlabs text-to-speech convert-with-timestamps`; Gia owns the ElevenLabs key, so no local credential is needed (pass `--gia-flag=--staging` to target staging). Dry-run is the default; `--generate` performs one paid chunk. Make one representative 10–20 second sample, listen firsthand for pace/pronunciation, then generate the narration chapter by chapter. No redundant approval is needed within an already authorized bounded generation task. Reuse matching audio signatures; stop on ambiguous failures rather than spending through retries.

The same `gia integrations elevenlabs` surface offers sound effects (`text-to-sound-effects convert`), music beds (`music composition-plan create`, `music compose`), multi-voice dialogue, and `forced-alignment create` for re-timing edited or externally recorded narration. Each is paid and bounded; apply the same sample-first discipline and keep music well under the narration.

Show spoken numbers as digits in captions (`captions.py --display`), and check captions for leaked SSML. Use returned character timing to form subtitle phrases and anchor important visual changes to spoken cues. `scripts/captions.py` creates timed JSON, SRT, and VTT from an alignment response. Validate repeated phrases, normalized numbers, cue order, and audible onset by listening; never estimate final captions by word count. For concatenated chapters, offset captions by **decoded audio durations plus deliberate gaps**, not the final character timestamp. Save transcript and chapter metadata with the deliverable. Regenerate timing after changing audio; do not accelerate the completed video to meet a duration target. Treat approximate durations as targets: remove repetition, preserve necessary causal explanation and visual holds, and let actual speech determine the final runtime. For alternate voices, share the approved script and visual design but rebuild cue anchors, subtitles, chapter offsets, and animation timing for each generated track; do not swap audio under the first voice’s timing.

## Deliver as an interactive gia page (default)

The page is the video: the production folder's `timeline.js`, data files and `animation.js` run live, and the narration drives time. Nothing is rasterized. Every frame matches what an MP4 export would show.

1. **Build** the page from the production folder with `scripts/player/build_page.py <prod_dir> <out_dir> "<title>" "<subtitle>"`. It does three things:
   - copies `timeline.js`, the data scripts and `animation.js`;
   - encodes the narration to MP3;
   - wraps them in `scripts/player/index.template.html` with `scripts/player/player.js`.

   The player provides:
   - play/pause, and a scrubber with chapter ticks;
   - a chapter rail;
   - a captions toggle and speed control;
   - keyboard shortcuts (space, ←/→, [ ], c).
2. **Make it explorable.** Give important objects hover detail.
   - Wrap a card, tile or ledger in a `<g data-tip="…">` group. The player outlines it and shows the tooltip while paused.
   - For dense point layers such as maps, expose `window.hitTest(t, x, y)` returning `{x, y, html}`. The player hit-tests in stage coordinates instead of creating thousands of DOM targets.
   - Keep the renderer pure; the player only re-renders when time changes.
3. **Check it in a real browser before publishing.** `scripts/player/check_page.cjs <dir> <out.png> <seconds> [x y]` seeks and hovers. Confirm seeking, captions, chapter jumps, hover tooltips and that the console has no errors. Browsers can render mono labels slightly wider than the capture, so give pill labels some slack.
4. **Publish and share with `gia pages`.** Pages are versioned, private by default, and shared per person. For publishing, versions, sharing, limits and file access, **use `gia pages --help` and the `gia-user-manual` skill's pages reference**: `gia skills get gia-user-manual --output-dir ./gia-user-manual`, then read `references/pages.md`. Don't rely on remembered details; pages features and limits change. Share only with the people the user names, and report the page URL.

A knowledge-base page (reports, data, prompts, and the interactive video under one URL) works well alongside the video: publish it next to the video.

## Render an MP4 (when a rasterized file is needed) and personally inspect

Render an MP4 when the user asks for a file: a Slack or email attachment, a slide embed, offline playback, or a backup of the live page. It is a separate path from the same production folder, not a replacement for the page.


`scripts/capture.cjs --help` uses Node 18+, Playwright with installed Chromium, and ffmpeg (or Python's installed imageio-ffmpeg binary). It saves temporal frames and a silent MP4. Supply a resolvable Playwright package or `PLAYWRIGHT_MODULE`; do not embed workstation paths. Run `scripts/test_offline.py` to validate narration/caption behavior without network or credentials. Before every final capture, run `scripts/layout_check.cjs stage.html` and fix every reported text overlap, label spilling out of its card, edge crossing a label, edge routed through a card, and bounds violation; it samples the whole timeline, so it catches collisions that a contact sheet misses. A pass is necessary but does not replace firsthand review. The approved reference stage passes it. For narration, export captions into the HTML timeline, capture, then mux audio with ffmpeg. Produce H.264/yuv420p, AAC, and faststart; verify duration and audio tail before delivery.

**Mandatory firsthand visual review** applies to both the page and the MP4: the producing agent must view the rendered motion, either real playback or a sampled temporal sequence with timing review. Source review, lint, or an isolated still is insufficient. Inspect every chapter's start/middle/end, every transition and meaningful transformation, and caption changes. Sample densely around reveals/edge fan-outs; inspect normal-speed playback when available. Verify visible cause precedes effect, useful holds, no line tangles, collisions, asymmetry, clipping, caption overlap, or baked controls. Fix obvious defects and render again. Inspect the final encoded file as well as source frames, and listen to the final narration. Record times inspected, findings, fixes, and remaining limitations. Synthetic silent previews prove motion/layout only, not speech quality.

## Deliver in context

Deliver the **gia page URL** first, plus its full-screen link (`<url>?nochrome`) for presenting it. When an MP4 was rendered, attach it where the user wants it, e.g. `gia slack messages dm|mpim … --attach video.mp4`. Slack sends are not idempotent: check before retrying. Keep MP4, transcript, chapters, SRT/VTT, evidence links and review notes accessible, for example as files inside a knowledge-base page.

**Local review in Plannotator.** Plannotator is the local preview and annotation surface, not a delivery target. Use it to review a draft stage or a storyboard page with the user before publishing, and for the lighter animated explainers the `teach` skill builds. Run `PLANNOTATOR_SHARE=disabled plannotator annotate <file.html>` as described in the visual reference. `mise.toml` sets `PLANNOTATOR_PORT=42123`; when another session holds it, prefix `PLANNOTATOR_PORT=42124` or `42125`. Load the Plannotator skill when the user asks for a Plannotator delivery. The finished explanation is still published with `gia pages`. Put inline video, chapter/time seek links, and matching interactive sections in the document. A chapter link should seek video **and** reveal the same mechanism in the interactive scene. UI controls belong outside the captured stage. Keep MP4, transcript, chapters, SRT/VTT, evidence links, and review notes accessible. Verify media loading/seeking in the actual viewer; do not invent a Plannotator API or stop an unrelated session. Use `--gate` only for a requested approval workflow.

Keep generated media, secret material, and temporary review artifacts out of the reusable skill payload. Report exact outputs, validation and firsthand review evidence, costs/characters if available, and limits candidly.
