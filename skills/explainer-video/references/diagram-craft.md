# Diagram and animation craft

Status: implemented

Polish is in the details a viewer never consciously notices: a box that glides instead of jumping, a label that never touches a line, a window that never covers the caption. This file lists the practices and the actual defects found in the approved videos, so the next video starts from them. The [Sumeru renderer](gia-sumeru-cx-summit/animation.js) implements every pattern named here.

## Build one world, move a camera

- **One persistent diagram.** Give each node one fixed world coordinate (`N = {id: {x, y, w, h, title, kind}}`) and draw every chapter from that same map. A viewer who saw "Timeline" in chapter 06 should find it in the same place in chapter 09.
- **Frame with camera presets, not by redrawing.** For example, `CAM = {full: [scale, dx, dy], ch08: [...]}` with `cam(c, inner)` wrapping the graph group. Ease between presets with `camLerp` as chapters need more or less room. Leave space for side material, such as a review queue or a fix list, by shrinking and shifting the graph rather than overlapping it.
- **Grow the diagram, do not replace it.** Nodes that only exist later carry a flag (`late: true` for "Salesforce emails") and enter with their edges when the story adds them.
- **Hand off objects between chapters.** When a chapter-05 card becomes a chapter-06 graph node, interpolate from its stage position to its world position **through the camera transform**. Interpolating raw world coordinates caused a visible jump at the 05→06 hand-off. Check the last frame of one chapter against the first frame of the next.

## Reveal with intent

- **Something meaningful must be visible within half a second of each chapter start.** Empty first seconds in chapters 02 and 03 read as dead air. Reveal the first element on the first spoken cue, or before it.
- **Cause before effect.** The new email appears, then its summary lights, then the timeline, then only the checks that read it. Unaffected nodes show "reused".
- **Anchor every reveal to a spoken cue phrase** from the alignment (`a[i]` in the renderer). Never place reveals at guessed times.
- **Hold.** End each chapter with about a second of stable state, and end a fast-forwarded session clip on its conclusive frame.
- **Use restrained easing.** Smoothstep fades and small pops (≤ 8% overshoot); no bouncing or spinning.

## Keep text and lines apart

- **Node tags** ("small model", "fixed", "ran again") sit centred **above** their node, never on an edge's path.
- **Use a side list with leader lines for multiple annotations.** When several fixes land on different steps, list them in a right-side callout column. Draw thin leader lines to each step, **under** the graph so they never cross card text. The first draft used pills on the nodes, which hid the nodes they described.
- **Keep loop labels clear of their arrows.** In ch08, the "Inner loop" label collided with the loop arrow; labels sit on the outside of curves.
- **Fan-in.** Converging edges get distinct entry ports. Avoid near-coincident trunks and repeated arrowheads.
- **Card text.** Cards fit their content; subtitles must fit inside the card at the smallest camera scale used. At the ch11 overview scale (0.66) the subtitle "what they own · open deals" crowds its card edge, which is a known imperfection in the reference.
- **Grids and labels.** A turn label overlapped the ch10 task grid; move the grid, do not shrink the label.
- **Attach an annotation to the step that actually changed.** The "already followed up" fix first pointed at the wrong check; fact-check every leader line against the source material.

## Respect the frame zones

- **Zones.** Heading is at the top left, y < 70; diagram and windows are in y 100–880; white captions with no box are in y 920–1080. Image windows must not cover the heading or caption zone; both happened in the first Sumeru render.
- **Margins.** Stay at least 40 px from the left and right edges, and keep arrows inside the frame. The ch04 loop arrow was clipped at the right edge.
- **Balance.** Fill the safe area across the width; do not leave the diagram in one half for a whole chapter.

## Make capture deterministic

- `window.renderAt(t)` is pure: the same `t` always gives the same SVG.
- **Preload, then settle.** Preload every image and session frame in `window.ready`. Then, after each `renderAt`, await `window.settle()`, which waits for pending image loads plus two `requestAnimationFrame` ticks. Without this, frames captured right after an image swap were blank.
- **Render per chapter, cached by a content signature.** Render with `render_segments.cjs`; set `ONLY=02,03` to re-render just the chapters you changed. Never re-render everything for a one-chapter fix.

## Lint, then look

1. **Run `scripts/layout_check.cjs stage.html` before every final capture.** It samples the whole timeline for:
   - text overlap;
   - text on a route;
   - a route through a card;
   - text overflowing its card;
   - bounds.

   Fix real findings. Intentional overlaps, such as a crossfade between two states, a popup deliberately over a dimmed graph, or a window over the diagram, may remain, but list them in the review notes. This lint was not run on the Sumeru video. Run afterwards, it found a few genuine small defects that had survived about 200 frames of manual review:
   - an added source's edge passing behind another card;
   - leader lines crossing cards;
   - a tight subtitle at overview scale.

   Run it early.
2. **Review source frames while building.** Grab frames with `shot.cjs t1 t2 ...`, then view them in a contact sheet with `sheet.py`.
3. **Review the encoded file.** `verify_exports.py` takes every chapter's start, middle and end, three frames around every transition, and dense runs around busy cues. Look at every board.
4. **Fix and re-check in the final file.** Re-render only the affected chapters and repeat step 3 on the new encode. Record each defect and its fix in the review notes.

A lint pass is necessary, not sufficient. Visual balance, rhythm and whether the motion explains the idea only show up when you look.
