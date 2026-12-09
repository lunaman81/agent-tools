# Real web-app demos alongside animations

Status: implemented

## Choose what each medium teaches

For gia and other web products, real recorded flows often make an explainer clearer alongside mechanism animations. Show the actual navigation, interaction and result; use animation to explain relationships or causality that the UI cannot show. Storyboard each segment as narration → initial app state → action → visible result → useful hold. Preserve the distinction between deployed behavior, proposed behavior and illustrative data. Do not replace actual product results with invented content.

A useful gia sequence is Key Insights & Tasks → Tasks → task detail → scroll to the explanation → focus the relevant section → return to the full view. Select real data appropriate for the audience. Do not assume a previously used task still exists.

## Use a scriptable recorder

Use Playwright or agent-browser for navigation and lossless captures, with ffmpeg for assembly. Read the installed agent-browser core skill before using that tool. Keep recording tooling, auth state and generated media outside the product repository. Make executable/module paths configurable; do not bake one workstation's paths into portable tooling.


Expose a small scene API such as `open`, `waitFor`, `move`, `click`, `type`, `press`, `scroll`, `zoomTo`, `zoomOut`, `hold`, `fastForward`, `mark`, `spotlight` and `spotlightOff`. Emit output-time marks and source-time/factor metadata for narration synchronization. Script deliberate hover dwell and natural typing cadence. Re-running choreography does not freeze production data.

## Protect production and privacy

For production gia test recordings, use read-only `/kit`, `/kit/tasks`, account and task detail navigation. Hover, scroll, open a known safe menu/modal and close with Escape. Do not submit forms, choose workflow status options, or press task mutation shortcuts `y/n/d/s/b`. Allowlist scene actions and navigation; block non-read HTTP requests as a backstop. A request-method filter alone does not establish that an interaction is safe. Recheck route/control behavior before adding new actions.

Load authenticated cookies into browser memory from a configured secret source. Never print cookie values, save them in timelines/logs, commit them or expose them in recorded frames. Avoid persisted auth state and recorded developer/network panels.

Default to a clean sidebar: hide the recent-chat/session history region while preserving New Chat, Scheduled Prompts, Key Insights & Tasks, Tasks and the user chip. Keep its layout space or collapse it without losing needed navigation. Redact unread dots, notification counts and count-bearing labels; do not redact task counts or alter product data. Inject privacy rules before navigation and reapply/audit before every screenshot so hydration cannot produce a revealing frame. Fail capture if the expected privacy region is missing or history remains visible. DOM visibility audits supplement firsthand frame review. User-chip identity remains visible in this recipe; choose an audience-appropriate account or explicitly authorized redaction when necessary.

## Capture crisp, smooth footage

Prefer explicit frame capture and deterministic offline assembly over a lossy screencast. Use 60fps CFR for cursor/scroll/camera demos, a realistic laptop CSS viewport and DPR2 lossless screenshots. Await `document.fonts.ready` plus the required families before any recorded frame. For gia, use exact **Inter Variable** and **JetBrains Mono Variable**; local matching WOFF2 FontFace loading can cover blocked/slow page fonts. Verify actual rendered fonts (for example, Chromium platform-font inspection), not merely a successful load. Audit additional Unicode ranges separately.

Sample cursor and camera once per output frame with eased curved cursor paths, consistent macOS-style shape, subtle press-scale/ripple feedback and hover dwell. Drive the real pointer for hover/click behavior and composite the visible cursor consistently. Click the visible title/target, not a nested badge or hidden mobile duplicate; hit-test before clicking. Scroll the actual overflowing app container, taking a fresh screenshot for each changing page frame.

A paused JavaScript clock controls timers/rAF but does not universally freeze native CSS/compositor animation, video, WebGL or network streams. Static holds may reuse a stable image. Settle finite menu transitions if they are intentionally edited out. Capture animated/live spans with an appropriate browser frame/virtual-time strategy and verify them separately. Do not claim general live-session smoothness from a static-page sample.

## Compose for readable UI

A tested 1080p layout uses a 1600×750 CSS viewport at DPR2 and a window 1728px wide (90% of 1920), x=96, y=40, 48px title bar, bottom y=898. It leaves y=940–1079 clear for white captions on the background. Adapt viewport height and layout to the flow; never squeeze the app or let captions cover the window. This is a recipe, not a universal required viewport.

Use rounded macOS chrome, traffic lights, a restrained large soft shadow and a dark navy/teal gradient. Show the real URL and update it on navigation. Offer a few coherent background presets. Keep external player controls out of the captured composition. UI text must be comfortably readable at the delivery resolution, not just on a 4K monitor.

When practical, composite natively at 3840×2160 from DPR2 captures and export a Lanczos 1920×1080 downscale. Do not call an upscale of the 1080p video a native 4K master. In the tested recipe, the 3200×1500 source fills a 3456×1620 app region (8% enlargement); state that limit honestly. Export H.264/yuv420p/faststart at60fps and AAC when narration is added.

Use camera motion sparingly. Default maximum zoom 1.35×, cosine/ease-in-out around 0.9–1.2s; fit the relevant card/region fully and keep chrome fixed. Avoid rounded crop positions that cause pixel jumps. Zoom out before the next unrelated action.

## Add emphasis only when useful

Composite overlays over the **playing video**, anchored to the relevant UI and synchronized to narration. A subtle dim of the rest with a soft outline, one brief arrow, or a short label can make “this result” unambiguous. Keep a consistent visual language, fade gently, and remove emphasis when its teaching moment ends. Preserve readable product content and caption space. Do not add persistent decoration, redundant labels or multiple competing highlights.

Spotlight should be off by default. If its bounding box is sampled once, remove/reapply around scrolling, camera changes or layout shifts; otherwise track the element through the transform. Verify the outline stays aligned throughout playback, not just in a still. Pure compositor overlays should not modify product text or trigger product behavior.

## Time-lapse and narration

Mark long spans for explicit 8×/30× speed-up with a small elegant badge and optional source-time clock. Advance source time by factor/60 for each output frame when using deterministic decimation; use blending only when it improves motion without ghosting text. Default holds are not evidence of live agent work. Network responses still arrive in wall time, so real agent sessions need readiness checks and measured capture behavior.

Record a silent scene with semantic marks, then align important actions, overlays and holds to actual spoken cue timing using the main skill's narration/caption workflow. If runtime changes, rebuild the scene timing rather than speeding the finished narrated film. Narration must describe what the captured app actually shows.

## Verify and review the encoded result

Verify both master and downscale: dimensions, H.264/yuv420p, constant 60fps timestamps, expected frame count and faststart. Analyze differences between consecutive decoded frames and full-resolution source hashes/checksums. Separate intentional holds from cursor/camera and changing-scroll pairs; investigate identical frames during expected motion. A low-resolution difference alone can miss subtle camera movement. Report measured results and the animation classes covered, rather than treating encoded CFR as proof that source motion was smooth.

Extract a roughly 24-frame contact sheet plus start/middle/end of every action, transition, zoom, spotlight fade and cursor click. Inspect the encoded video and a native master frame firsthand. Check fonts, text clarity, privacy, cursor continuity, click alignment, URL changes, window masks/shadows, zoom clipping, overlay tracking and caption-band intrusion. Fix and re-render defects. Preserve timing/privacy audits, timeline marks, review notes and known limits with the deliverable; keep generated media and secrets outside the reusable skill.
