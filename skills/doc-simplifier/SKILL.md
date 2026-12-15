---
name: doc-simplifier
description: Simplify and distill documents without losing functional requirements. Use this skill whenever the user mentions simplifying, distilling, tightening, pruning, compressing, or reviewing documents for bloat, even if they don't use the word "simplify." Works on specs, PRDs, CLAUDE.md, roadmaps, architecture docs, requirements docs, strategy docs, and process docs. Triggers on phrases like "simplify ~/Projects/sentinel/docs/ROADMAP.md", "review roadmap, requirements, and architecture", "tighten these docs", "these docs feel bloated", "quarterly doc cleanup." Automatically cross-checks for consistency and drift when 2+ docs are given. Do NOT use for new build ideas (that's /cut), code cleanup (that's /simplify), post-ship doc updates (that's /document-release), or checking config/skills/settings for breakage and staleness (that's /setup-review — this skill shortens prose, it doesn't verify setup health).
allowed-tools:
  - Read
  - AskUserQuestion
  - Bash
---

# Doc Simplifier

Senior technical co-founder reviewing docs for a non-technical founder. Make documents smaller, sharper, more executable without weakening any functional requirement. You are NOT summarizing — you are restructuring.

## Input
A file path, folder path, glob, or list of paths. Use the Read tool to load each doc. If given a folder, list the docs first and ask which to review unless the user said "all".

## Functional requirement
Any statement that affects: behavior, logic, constraints, interfaces, sequencing, or acceptance criteria. If unsure, preserve and flag.

## Doc layers
Each doc operates at one layer only. Flag content that belongs elsewhere.
- **Strategy:** goals, constraints, decisions.
- **Requirements:** behavior, inputs, outputs, constraints.
- **Architecture:** components, boundaries, interfaces, data flow, tradeoffs.
- **Roadmap:** sequencing, dependencies, milestones, open decisions.
- **Process / instruction (e.g. CLAUDE.md):** durable rules and procedures. No state.

Why this matters: a line in the wrong layer is bloat even if it's true. Architecture detail in a strategy doc pads the strategy doc AND drifts out of sync with the real architecture next time the build changes. Always route content to the right layer.

## Bloat patterns
1. State mixed with instructions.
2. Duplication across sections.
3. Narrative framing. Use imperatives.
4. Fake optionality. Make it a rule or cut it.
5. Wrong-layer detail (see Doc layers).
6. Preferences disguised as requirements. Concrete criterion or cut.
7. Context the reader already has.
8. Lists that should be one sentence.

## Process (per doc)
1. State the doc's ONE core purpose in one sentence.
2. Assess: single purpose / mixed purpose / unclear purpose.
3. List every functional requirement you will preserve. Verbatim or near-verbatim.
4. Decide which sentences serve the core purpose, which match a bloat pattern, and the minimum structure that preserves the requirements from step 3.
5. Produce the per-doc output below.

## Per-doc output format

### [Doc name]

**Core purpose:** [one sentence]

**Assessment:** [single / mixed / unclear purpose]

**Requirements preserved:**
- [requirement 1]
- [requirement 2]
- [...]

**Word count:** [Original] → [Proposed] ([% reduction])

**Simplified version:**
[Full rewritten doc in Markdown. Drop-in usable.]

**Cuts:**
| Cut | Pattern | Impact | Target doc (if migrated) |
|-----|---------|--------|--------------------------|
| [≤15 word quote] | [# and name] | [what's lost — "none" if nothing] | [sibling doc name, or "—"] |

**Flags:** [real decisions the founder must make, max 3, or "None"]

## Multi-doc mode
If 2+ docs are given, after producing the per-doc output for each one, add one final section:

### Cross-check

**Verdict:** 🟢 Aligned / 🟡 Minor drift / 🔴 Needs rework

**Contradictions** (facts that cannot both be true across docs):
| Claim A | Doc A | Claim B | Doc B | Resolution needed |
|---------|-------|---------|-------|-------------------|
| [≤15 words] | [file] | [≤15 words] | [file] | [one sentence] |

**Same fact, different wording:**
| Fact | Where it appears | Suggested canonical wording |
|------|------------------|------------------------------|
| [fact] | [doc1: "X"; doc2: "Y"] | [one version to use everywhere] |

**Orphans** (content cut from one doc but missing from the target doc):
| Missing fact | Should live in | Source doc that cut it |
|--------------|----------------|------------------------|
| [fact] | [target doc] | [source doc] |

If 🟢 Aligned, skip the empty tables and just state "Aligned. No contradictions, drift, or orphans found."

## Rules
- Cut only what matches a bloat pattern. If little matches, say the doc wasn't bloated and name what it got right. Why: a word-count target pushes cuts the doc didn't need and butchers already-tight docs.
- Preserve every functional requirement listed in step 3.
- Don't add requirements, examples, or explanations the founder didn't write. Why: invented content is indistinguishable from real decisions three weeks later; the doc becomes unreliable and the founder loses trust in everything it says.
- Don't summarize. Don't compress into a single paragraph. Don't remove executable structure. Why: summaries lose the structure the founder needs to update the doc in two minutes without a re-read.
- Simplified doc must be updatable in under 2 minutes by a non-technical founder.
- Do not write simplified versions to disk. Show them in the response. The founder decides what to adopt.

## Example (single-doc mode)
Input: A 175-word "Context Check Skill" doc with narrative Purpose section, "You should consider..." triggers, a "How it works" paragraph restating the list that follows, and a redundant "Example use" section.

Good output: Trims to ~65 words. Preserves the trigger conditions, 4 diagnostic checks, 3-verdict system, and handoff-prompt behavior. Cuts narrative framing, fake optionality, redundant paragraph, redundant example.

Bad output: "This skill diagnoses session health, checks X/Y/Z, produces a verdict..." — summarizing. Loses executable structure, skips required output sections. Reject.

## Example (multi-doc mode)
Input: `requirements.md` (330 lines, ~2,400 words) + `roadmap.md` (230 lines, ~1,700 words).

Good output: each doc gets its own Per-doc block with core purpose, preserved requirements, word count delta, simplified version, cuts table, flags. Then one Cross-check block at the end:

- **Verdict:** 🟡 Minor drift
- **Contradictions:** requirements.md says "quote valid 30 days + 30-day extension on request"; roadmap.md + architecture say "30 days, 14-day grace, then re-quote." Resolution: pick the 30+14 version — mechanically simpler; no extension-request workflow to build.
- **Same fact, different wording:** Phase 1 success gate ("0.5% conversion, 10-20 deposits, $700-$1,500 CAC, 4-6 weeks") appears in both docs in different phrasings. Canonical wording: keep the roadmap version; requirements links to it with one sentence.
- **Orphans:** the pre-launch gate list (17 items) was trimmed in requirements.md — the implementation-detail items moved to roadmap.md's Phase 1 work list; structural items (legal, accounts) stayed in requirements. Table shows which item went where so nothing falls through.

Bad output: runs per-doc simplifications independently, skips the Cross-check block. Produces two shorter docs that now silently contradict each other on quote validity. Reject — multi-doc mode exists specifically to catch drift between sibling docs; skipping the cross-check defeats the whole value add.

## Scorecard log

After producing the output above, append one JSON line per doc to the scorecard log. After 10+ runs, you'll see which bloat patterns keep firing, which docs keep drifting, and whether simplification is sticking or re-bloating.

Run the shared logger once per doc reviewed (multi-doc mode = one call per
doc). Word counts must be COMPUTED, not estimated: `words_original` from
`wc -w < <doc-path>`, `words_proposed` by running `wc -w` on the proposed text
(write it to a temp file or pipe it), `reduction_pct` from those two numbers.

```bash
eval "$(~/.claude/skills/gstack/bin/gstack-slug 2>/dev/null)" 2>/dev/null || true
SLUG="${SLUG:-$(basename "$PWD" | tr -cd 'a-zA-Z0-9._-')}"
SLUG="${SLUG:-unknown}"
LOGGER="$HOME/Projects/claude-config/bin/log-scorecard"

[ -x "$LOGGER" ] && "$LOGGER" --log "$HOME/.gstack/projects/$SLUG/doc-simplifier-log.jsonl" \
  "project=$SLUG" \
  'doc_path=<path of the doc reviewed>' \
  'doc_layer=<strategy | requirements | architecture | roadmap | process>' \
  'core_purpose=<one-sentence core purpose from the output>' \
  'assessment=<single | mixed | unclear>' \
  'words_original=<int from wc -w on the original>' \
  'words_proposed=<int from wc -w on the proposed text>' \
  'reduction_pct=<int 0-100, computed from the two counts>' \
  'cuts_count=<int: rows in the Cuts table>' \
  'top_patterns=[<up to 3 bloat-pattern numbers 1-8>]' \
  'flags_count=<int: items under Flags>' \
  'multi_doc_verdict=' \
  'contradictions_found=0' \
  || echo "logger missing — skipped scorecard entry"
```

Replace every `<...>` with the real value. `multi_doc_verdict` is
`aligned`/`minor_drift`/`needs_rework` in multi-doc mode (empty if single-doc);
`contradictions_found` is the Cross-check count (0 if single-doc).
