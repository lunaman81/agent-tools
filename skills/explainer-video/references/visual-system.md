# Visual system and repo references

Status: implemented

Inspected 2026-10-05. This system comes from the actual assets, with deliberate improvements for the current caption requirement.

| Role | Preferred value | Inspected basis |
|---|---|---|
| Canvas | `#0e1828` | orchestration/progress/video-prep/index.html |
| Surface / edge | `#172436` / `#30435b` | same animatic |
| Main / muted text | `#edf3fa` / `#acbed2` | same animatic |
| Sources, information flow | cyan/teal `#79d5ce` | same animatic; overview uses `#87cbd1` |
| Retained intermediate/output | mint `#99debf` | animatic; overview success `#83c5a7` |
| Processing / transform | lilac `#c4b5ec` | animatic; overview primary `#b7a0ef` |
| Checkpoint / caution | amber `#f0c780` | animatic |
| Captions | white `#ffffff`, transparent background | latest user requirement |

The inspected assets lived under `docs/ocv-compute-dag/`, which has since been deleted; recover them from Git history if needed. They are anchors, not immutable brand tokens. The overview page had generous card columns, selected/dim states, muted edges, system sans, mono labels, and Georgia headings. The spec page used Inter/system sans, JetBrains Mono/system mono, serif headings, and OKLCH purple/teal/success tokens in light/dark themes. The raster video drawing modules used locally installed DejaVu Sans, Sans Mono and Serif, smoothstep easing, revealed routed paths, packets, and shared object identity. The animatic used DejaVu Sans and Mono with 44 px headings and 27 px node titles. Match fonts intentionally; wait for `document.fonts.ready` before capture. Prefer local fonts for reproducibility.

The old drawing/render scripts and video-prep animatic contained subtitle **panels**. Do not copy those panels: the current requirement is white text with no background box. Video-prep's provisional word-count timing and evidence-pending status must also remain clearly provisional. Existing narrate.py is useful for alignment, audio signatures, and decoded duration; never run it against an unrelated old story.

Use 80–100 px outer margins, a clear title tier, one focal mechanism per view, consistent node widths and baselines, and generous space between lanes. Use 2–3 px muted routed edges; active edges/packets carry semantic color. Avoid diagonals across cards, gratuitous particles, continual camera movement, pulse loops, gratuitous gradients, and simultaneous fan-outs. Make transformations happen at a spoken cue: packet arrives → processing focus → output reveals → downstream consequence. Fade unrelated objects to about 0.3 while preserving readable context. Hold the result long enough to inspect. Smoothstep over roughly 0.6–1.0 seconds suits focus/reveal; longer travel can show dependency flow. Easing should not mask order. Symmetry, balance, elegance, simplicity, whitespace, and beauty should support the concept.

## Installed Plannotator integration

Installed CLI help confirms `plannotator annotate <file.html | URL | folder/>`, raw HTML by default; `--markdown` converts HTML and loses the interactive composition. The installed binary includes a scoped HTML asset registry (`/api/html-assets`) and rewrites local document media for serving. Do not hardcode that internal route. Keep relative media beside the document and open the file via `annotate`; verify actual rendered iframe/media requests in the viewer. Folder annotation is available for multi-document review. No custom publication or viewer-control API is required. **The installed CLI enables sharing by default. For local/private review use `PLANNOTATOR_SHARE=disabled plannotator annotate <file.html>`**; `PLANNOTATOR_REMOTE=1` prints a loopback URL without launching a browser. `PLANNOTATOR_PORT=0` selects an available port in this installation. Inspect current CLI behavior before using these environment options elsewhere.

Use standard DOM APIs inside the document: `<video controls preload="metadata">`, chapter buttons assigning `video.currentTime`, `timeupdate` for active chapter, and interactive scene sections with IDs. Synchronize sections through the same chapter metadata and `renderAt` entrypoint. Provide transcript/evidence links alongside video. Native video controls stay outside the exported SVG; burn white subtitles into exported frames. **Installed local media registry limits each asset to 50 MiB, omits VTT/SRT MIME types, and does not rewrite `<track src>` or ordinary download links.** For optional captions in this viewer, populate a native text track with `video.addTextTrack` and `VTTCue` using inline cue JSON, or use a Blob VTT URL created inside the document. Keep it disabled by default to avoid duplicate burned captions. For larger MP4s and downloads, serve only the output folder on loopback and use that verified absolute URL; do not invent internal asset URLs. Verify CORS if serving track data from another origin. In this installation, annotation mode intercepts even chapter-button clicks. Use **Show tools → Annotate/Interact toggle** (the button label says “Esc to interact”) before playback/seeking; dismiss first-run onboarding when shown. Actual 0/4/8.5-second seeks were verified in Interact mode, with matching animation state and captions. Test first/middle/last chapter seeks and media MIME/loading. If a viewer version blocks interaction, retain the annotated document and offer a plain loopback browser player for playback; this does not require changing Plannotator. Serving private media in this local UI is not publication.

For a plain browser preview, serve only the intended output directory on loopback with a discovered free port. Do not serve the repo root or kill a process because it uses a preferred port. Keep the task's server PID/session and stop only that task-owned server when finished. `plannotator annotate` can remain open for user review; its annotation UI is the delivery surface when requested. No unrelated viewer teardown.
