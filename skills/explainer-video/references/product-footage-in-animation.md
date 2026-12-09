# Real product footage inside the animation

Status: implemented

Viewers believe what they see working. In the Sumeru video, the moments that landed were real Gia screens and real agent sessions placed **inside** the animated story. Each one appeared exactly when the narration made a claim, as proof of that claim. This file covers that composited approach. For cursor-driven browser recordings with zoom and spotlight, see [web-app-demos.md](web-app-demos.md).

## Plan footage per slide

During the slide-by-slide loop ([presentation-workflow.md](presentation-workflow.md)), give each slide a "real product moment" line and ask: which claim on this slide could be shown instead of drawn? The approved Sumeru set:

| Claim | Real footage |
|---|---|
| Gia connects to every system | Integrations page, cropped to the connected list |
| Agents answer "what should we do next" | A real agent session, from typed prompt to task table, fast-forwarded |
| We tried agent skills | Skills page |
| A session discovered the method | A real session reading raw sources for one customer |
| You can open any step | The account's workflow (DAG) tab with one step hovered, so the app itself highlights its inputs and consumers |
| Daily review: yes or no with a reason | The real suggested-task view (reason and evidence), and a real "not useful" vote with its note |
| Weekly: trace the bad tasks | A real session that traced negative feedback back through the workflow and named the first wrong step |

Animation then explains what the screenshot cannot show: the shared steps, what re-runs, and the loops. Open on a real screen that collapses into the diagram; return to real screens whenever the narration says "this is real".

## Capture

Capture stills read-only, with `scripts/capture.cjs` or a Playwright script of your own.

- **Session.** The cookie value comes from a file named in `GIA_COOKIE_FILE`. Never print, log or commit it, and keep it outside the repo or gitignored.
- **Size.** A 1600×900 viewport at device scale 1.2 gives 1920×1080 PNGs. Collapse the sidebar so the content fills the frame. Use the dark scheme to match the stage.
- **Stills.** `stills shots.json` takes `{name, path, full?, hover?}` entries. Use `hover` to capture the app's own relationship highlight. A full-page shot gives room to crop a lower section.
- **Sessions.** `session <name> "<prompt>"` types the prompt with a natural cadence, sends it, and screenshots every ~1.5 s until the run ends. This starts real work in production. Use accounts and data the user has approved; demo accounts assigned to the user are ideal.
- **Prompts must be answerable.** Check that the account actually exists in the raw sources first; the first Sumeru attempt used a demo account that the raw-source tools could not see. Disambiguate by ID when names collide ("Middleton School District, Idaho, Salesforce ID …"). Ask for the outcome you need on screen, for example "tell me the first node that went wrong".
- **Look at every captured session before using it.** Pick the frame where the conclusion is legible. Cut the clip there (`mksessions.py --cut s09=0112.png`) so it ends on the finding, not on a scrolled-away frame.

## Compose

- **Windows.** `win(src, box, crop, opacity, {label})` draws a rounded window with a soft shadow, holding a cropped region of the 1920×1080 screenshot through a nested SVG `viewBox`. Crop tightly to the part that proves the claim. Full screens are unreadable at video scale.
- **Session windows.** Use one large fixed box (`SBOX`) with a zoomed content crop (`SCROP`), so chat text is legible.
- **Highlights.** `wmap(box, crop, x, y)` maps screenshot pixels to stage pixels for outlines, thumbs or arrows placed on a specific row.
- **Labels.** Label each window with a small pill ("Real Gia · daily review"). Label fast-forwarded sessions with their true speed ("Real Gia session · 37× speed"), computed from the clip's real duration and its slot.
- **Playback.** `sessFrame(name, secs)` returns the frame shown at session time `secs`. `sessP(t, start, end, hold)` maps stage time to session progress and leaves a hold on the final frame.
- **Drop the queued frames.** After a prompt is sent, the app briefly renders the new message below the visible crop, so the window looks empty for about a second. `mksessions.py` drops the "sent" frame and the first ~4.8 s of run frames and closes the gap.
- **Interact with the diagram.** Windows sit in the diagram zone (y 100–880), never over the heading or captions. Dim or shrink the graph while a window is up, and fade the window out before the graph needs the space again.

## Real data and honesty

- **Real names.** Customer and rep names may appear when the user allows it; ask once and record the answer. Otherwise use a demo account, or crop the names out.
- **Real versus illustrative.** Footage is real, so the narration must match what it shows. Illustrative rows (for example, a turn-by-turn improvement grid with no measured metric behind it) are animation, not footage. Name them in the report.
- **Media stays out of the skill.** Screenshots, session frames and cookies never go into this skill or the repo. Keep them in the work folder.
