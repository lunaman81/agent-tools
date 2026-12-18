---
name: setup-review
description: >-
  The recurring review of whether Gabriel's AI setup is making him more
  effective, and improving month over month. The weekly light pass finds what
  changed, what's drifting and the single highest-value fix; every 4th run is a
  deep pass by a Fable subagent across setup health, setup shape, self-model
  accuracy, knowledge compounding and trust boundary, plus a test of new models
  and tools and a list of what to drop. Use on "setup review",
  "audit my setup", "is my setup getting better", or when the weekly reminder
  fires; say "deep" to force the full pass. Not /checkup (mechanical hygiene)
  or /coach (how Gabriel collaborates).
allowed-tools:
  - Bash
  - Read
  - Edit
  - Write
  - Glob
  - Grep
  - Agent
  - AskUserQuestion
---

# /setup-review — is the setup making Gabriel more effective, and improving?

**One job:** make each month of working with Claude measurably better than the last, and prove it. Every run reads the prior baseline, grades what changed, finds what's drifting, and leaves a new baseline the next run grades against. **A run that doesn't reference the last run has failed** regardless of what it finds.

The five dimensions in §5 are the questions it answers. `/coach` (how Gabriel collaborates) and native `/checkup` (mechanical hygiene) are separate — this skill points at `/checkup` for mechanical debris, never duplicates it.

## 1. Ground rules (non-negotiable)

- **Read-only until Gabriel approves** fixes — except the one narrow exception in §6 (auto-apply near-zero-risk light fixes). Investigate and report first; everything else waits for his go, through the safety envelope.
- **Every finding cites evidence he can check without reading code** — a file + line in plain English ("line 40 of your global CLAUDE.md"), a count from a real command, a quoted duplicate pair, a transcript excerpt. No evidence → drop it, or label it "Likely, not verified."
- **Measure, don't estimate.** Numbers come from `wc`/`grep`/`ls`/`jq`/transcript scans — never eyeballed.
- **Never re-litigate.** The baseline's `refuted` list and `standing_answers` are settled — never re-flag them.
- **A regression outranks any new finding.** A previously applied fix that silently reverted is the #1 thing every run must catch and lead with.
- **Vendor vs owned.** Skills Gabriel authored get full scrutiny; vendor skills (gstack, vercel, banana upstream) are judged only for routing collisions and evidence of use — never rewritten.
- **Plain English**, and every report ends with a **confidence score (1–10)**.
- **One go/no-go.** All proposed fixes roll into a single approval — never per-item drip. Hard gates (live-data, external sends) still pause individually.

## 2. The baseline (what makes runs compound)

**Path:** `~/Projects/claude-config/audits/setup-review/`
- `baseline.json` — the single living state file, rewritten every run (git history in the private claude-config repo IS the archive — no append-only ledger).
- `YYYY-MM-DD-light.md` / `YYYY-MM-DD-deep.md` — the human-readable report from each run.

Not gbrain: this review audits gbrain among other stores, so it must stay readable when gbrain is down. Reports commit directly (private repo, standing approval).

**`baseline.json` schema:**

```json
{
  "last_run": { "date": "2026-07-09", "tier": "deep" },
  "runs_since_deep": 0,
  "scores": {
    "setup_health":          { "grade": "okay",   "evidence": "one line", "as_of": "2026-07-09" },
    "setup_shape":           { "grade": "strong", "evidence": "...", "as_of": "..." },
    "self_model":            { "grade": "okay",   "evidence": "...", "as_of": "..." },
    "knowledge_compounding": { "grade": "weak",   "evidence": "...", "as_of": "..." },
    "trust_boundary":        { "grade": "strong", "evidence": "...", "as_of": "..." }
  },
  "key_metrics": {
    "corrections_per_week": 4, "repeat_correction_rate": 2,
    "stale_memory_count": 3, "claude_md_lines": 210,
    "incidents_on_gated_surfaces": 0, "incidents_on_ungated": 1
  },
  "trend": [
    { "date": "2026-07-05", "corrections_per_week": 13, "repeat_correction_rate": 3, "grades": "1 strong / 2 okay / 1 weak" },
    { "date": "2026-07-09", "corrections_per_week": 8.5, "repeat_correction_rate": 1, "grades": "1 strong / 4 okay" }
  ],
  "applied": [
    { "date": "...", "finding": "plain-English one-liner", "file": "path",
      "change": "one line", "snapshot": "backup path",
      "verify_check": "the exact check that proves it's still in place" }
  ],
  "refuted": [ { "finding": "...", "why": "...", "date": "..." } ],
  "standing_answers": [ { "question": "...", "answer": "Gabriel's words", "date": "..." } ],
  "expiries": [ { "item": "...", "expires": "YYYY-MM-DD" } ],
  "open_findings": [ { "finding": "...", "first_seen": "...", "recommendation": "..." } ],
  "trust_snapshot": { "deny": ["full current list"], "ask": ["full current list"],
                      "mcp_count": 12, "launch_agents": 4 },
  "self_model_summary": "2-3 sentences: the current picture of who Gabriel is, so the next deep run starts from it"
}
```

Every field exists so the *next* run can grade a delta: `applied[].verify_check` powers the regression sweep; `trust_snapshot` powers the deterministic reversion diff; `refuted`/`standing_answers` prevent re-litigating; `key_metrics` + `scores` make "improving / holding / regressing" a comparison, not a vibe. `trend` is the append-only history (never rewritten — cap at the last 12 entries) that the trend line reads.

### 2.1 The trend line (the glanceable improvement view — the FIRST thing in every report)

Both tiers open the report — light and deep — with ONE plain-English trend line reading the last 3 `trend` entries, so a non-technical founder sees his trajectory at a glance before any findings. Format (arrows show direction, and say which direction is good):

> **📈 Trend (last 3 runs):** Corrections/week 13 → 8.5 → 6 (↓ good) · Repeat mistakes 3 → 1 → 0 (↓ good) · Grades 1 strong/2 okay/1 weak → 1 strong/4 okay (holding)

On the first run, seed the line from `trend` and label it "baseline — one data point so far." Never render an estimated point — only real, measured numbers already saved in `trend`. No chart, no dashboard (standing founder rule) — one line of words and numbers.

## 3. Tier selection

- `runs_since_deep >= 3`, OR Gabriel says "deep"/"full", OR no baseline exists → **deep pass** (§5).
- Otherwise → **light pass** (§4). Light increments the counter; deep resets it to 0.
- Rhythm: weekly, paired with Friday `/coach` + `/retro`. Every 4th run is automatically the monthly deep one — Gabriel never tracks which week it is.

## 4. Light pass (weekly · main session · default model · cheap, ~minutes)

No subagent — mostly deterministic diffing, and the point is it costs almost nothing. Five things:

1. **Regression sweep** — run the `verify_check` for each of the last ~10 `applied[]` entries; diff current `deny`/`ask` in `~/.claude/settings.json` against `trust_snapshot` (a missing gate = **SILENT REVERSION** — lead with it loudly); check `expiries` against today.
2. **What changed since last run** — `git log` on claude-config + the skills repos; new/modified files in `~/.claude/` (skills, hooks, settings, memory dirs); MCP/LaunchAgent count vs `trust_snapshot` (new external capability = flag it).
3. **What the week's evidence says** — new `tasks/lessons.md` entries across `~/Projects/*/tasks/lessons.md` since last run: is any a *repeat* of a prior correction class (the number that must fall)? Did any incident land on a gated surface (gate failed) vs ungated (gate missing)?
5. **One home per skill** — from `~/Projects/openly` run `node tools/skills-doctor.mjs --fix --folders "$HOME/Projects/openly,$HOME/Projects/EOS ,$HOME/Projects/family-office"`. It lists skills loaded twice, claude.ai copies older than their home, dead Codex links and old `openly-wt-*` folders, and rebuilds the Openly bundle zip when it is stale. Remove a machine-only duplicate or dead link yourself. Anything only Gabriel can do on claude.ai (switch off a "By you" or Organization library copy, upload the rebuilt zip) goes to him as ONE card naming each item and the page. Never delete a work copy with unsaved changes.
4. **The single highest-value fix** — one recommendation, with risk-of-doing / risk-of-leaving / evidence. Not a list. If nothing clears the bar, say "nothing worth your time this week" — a valid, good outcome.

Then: write `YYYY-MM-DD-light.md` **opening with the §2.1 trend line** (≤1 screen: trend line, verdict improving/holding/regressing, deltas, the one fix, confidence), update the light-touch fields of `baseline.json` (last_run, counter, key_metrics measured, trust_snapshot), **append this run's data point to `trend`** (date + the measured key_metrics + grades summary; cap at 12), commit.

## 5. Deep pass (monthly · Fable subagent)

The main session gathers **materials** and hands the Fable subagent the **goal**, then gets out of the way. No step list inside the subagent prompt — goal, materials, dimensions with "what good looks like," evidence standards, and a report contract. The subagent designs and runs the investigation itself (it performs worse with rigid checklists).

**Invocation** (main session stays on its default model; the subagent is **read-only** — it investigates and reports, never edits):

```
Agent(
  subagent_type: "general-purpose",
  model: "fable",
  description: "Deep setup review",
  prompt: <the deep-review brief below, with the full baseline.json text pasted in>
)
```

Get today's date from `date` first (the subagent can't call it) and pass it in.

**The deep-review brief** (assemble and pass this — it is the heart of the skill):

> **Goal.** You are reviewing whether Gabriel's Claude Code setup is making him more effective and improving month over month. Gabriel is a non-technical founder: he cannot read code, and judges outcomes — screenshots, counts, before/after. Your report must be plain English with evidence he can check. Start from the prior baseline (below): grade every previously applied change (kept / adjustment needed / **silently reverted — reverted outranks everything new**), never re-flag anything refuted, honor standing answers, then score the five dimensions and find what's newly drifting. Design your own investigation — you know better than a checklist what to pull on once you've seen the materials. Measure with real commands, never estimates.
>
> **Materials** (paths, not contents — read what you need):
> - Setup: `~/.claude/CLAUDE.md`, `~/.claude/settings.json`, `~/.claude/hooks/`, `~/.claude/skills/`, owned-skill sources in `~/Projects/claude-skills` + `~/Projects/claude-config/skills`, project `CLAUDE.md`s under `~/Projects/*/`
> - Memory: `~/.claude/projects/*/memory/` (MEMORY.md + topic files)
> - Behavior ground truth: session transcripts `~/.claude/projects/*/*.jsonl` (recent weeks), `~/.claude/history.jsonl` (skill invocation counts), `git log` across the project repos, every `~/Projects/*/tasks/lessons.md`
> - The board: `gh` CLI against openly-roofing/projects/2
> - GitHub settings ground truth: live `gh api` read-backs of the org (`/orgs/openly-roofing`) and repo (`/repos/openly-roofing/openly-monorepo`, its `branches/main/protection`, `rulesets`), diffed against the hardened baseline in memory `project_github_team_upgrade_pending` (2026-07-29)
> - Prior baseline: [full baseline.json pasted here] · Today's date: [date — you can't call it yourself]
>
> **The five dimensions and what "good" looks like**:
> 1. **Setup health** — nothing broken (points at things that exist), stale (contradicts the live system — re-verify the stalest memory facts against reality), self-defeating (one rule cancels another), or false (makes a checkable claim that's wrong). Also hunt simplifications: could this be simpler with no loss of function? Propose those boldly. Includes **GitHub settings drift**: diff the live org/repo settings against the hardened baseline memory and flag any gate that quietly loosened (2FA requirement, the 4 required checks on main incl `secret scan`, squash-only, Dependabot, member privileges); roughly quarterly, also ask whether GitHub newly offers something worth adopting.
> 2. **Setup shape** — thin harness (auto-loaded context stays pointers, not an encyclopedia — count it), fat skills (owned skills teach reusable process, take parameters, define done-evidence), clean resolver (no two descriptions a single request could match — quote collisions verbatim; skills with zero invocations are dead weight), the latent/deterministic split (numbers come from commands, judgment stays with the model — a skill step that *estimates* what a shell command could *count* is a top-value fix), lean MCP surface (unused servers; deferred schemas make this surface-area, not per-turn cost).
> 3. **Self-model accuracy** — does what the setup *believes* about Gabriel (CLAUDE.md, memories, personalized skills, gbrain identity pages) match what his transcripts, commits, and lessons actually show? Report drift, not the whole model. Identity edits are never silent-tier.
> 4. **Knowledge compounding** — measure the same three numbers every run so trends are real: corrections/week (dated lesson lines, last 28 days), repeat-correction rate (correction classes appearing twice — the number that must fall), stale-memory count. Enforce: push beats pull (never fix a resurfacing gap with "remember to read X" — that needs a hook or scripted read); corrections replace, never append; a store nothing has read in 60 days gets archived or gets a reader. gbrain content is Hermes's working set — only the bridge is in scope.
> 5. **Trust boundary** — gate by risk (irreversibility × who-else-sees-it) against leverage, never habit. Under `bypassPermissions` only `deny`/`ask` fire — they're the real surface. Deny adds zero prompts; keep `ask` tight. A gate Gabriel always rubber-stamps without being able to evaluate is theater — propose removing it. An ungated action that texts a person, moves money-adjacent data, deploys, or publishes is a gate candidate however rarely it fires. Classify the month's incidents: gated surface (gate failed) vs ungated (gate missing).
>
> **Report contract.** Return: (1) verdict — improving/holding/regressing with the one number that matters; (2) delta — prior fixes kept/adjusted/reverted, grades that moved; (3) scorecard — five grades, one line of evidence each; (4) what's already right; (5) findings with evidence; (6) prioritized recommendations, **max 7**, each with what changes · dimension · risk of doing it · risk of leaving it · **the exact check that will prove it worked** (becomes its `verify_check`); (7) the updated 2–3-sentence self-model summary; (8) proposed refuted/expiry updates; (9) confidence 1–10. Anything mechanical (`/checkup` territory: unused-skill cleanup, dedup, slow hooks) gets one line pointing there, not a finding.

### 5.1 Assume the setup is obsolete (monthly, every deep pass)

Run by the main session, after the subagent's report and before §6. Its findings join the deep report's recommendations (the cap of 7 includes them).

1. **What's new.** List models and tools released or updated in the last 30 days that could replace a part of the setup: a `models.md` role, a T3 Code provider, the browser, computer use, usage meters, voice, a skill. Sources: `/last30days` on "AI coding agents" plus the providers' release notes. Each with a link and its release date.
2. **Test the top one or two.** Run each on one real task from the last month next to what the setup uses now, same prompt and same check. Record both results. A tool that needs money, a sign-in or an install only Gabriel can do is not tested: it becomes one card in §6.
3. **Name what to drop.** For each part of the setup, count its use in the last 30 days (skill and MCP tool calls in the session transcripts `~/.claude/projects/*/*.jsonl`, since T3 Code chats never reach `~/.claude/history.jsonl`; scheduled jobs that ran). Name what had zero use or lost a test in step 2. "Nothing to drop" is a valid answer only with the counts that show it.

Dropping and switching follow §6: nothing changes without Gabriel's go.

## 6. Approval + safety envelope (the one rigid machine)

After presenting the report (light or deep):

- **Auto-apply exception (light pass only, Gabriel's standing choice 2026-07-09):** a light-pass fix rated **near-zero-risk AND fully snapshotted** is applied automatically and reported as an FYI. Anything above near-zero-risk, and **every deep-pass fix**, waits for approval.
- **Triggers:** "execute"/"go" applies the full recommended set, pausing only on "needs your decision" items. "fix N" applies one. Nothing else applies without a trigger.
- **Per fix, in order, never skipped:** snapshot the target to `~/.claude/backups/setup-review-YYYY-MM-DD/` → verify the pre-state matches what the finding claimed → apply → re-verify with the recommendation's stated check → on failure, **auto-rollback from the snapshot and say so plainly**. Re-verify *between* changes, never batch blind.
- JSON config edits additionally re-validate the file parses and assert `defaultMode` + allow list unchanged unless that was the fix. `settings.json` changes route through `update-config`.
- Repo-file edits follow the push policy; gbrain edits via `gbrain put`; things only Gabriel can do (rotate a key) close the report as his ≤3-item to-do list.
- Every applied fix is recorded in `baseline.json.applied[]` with its snapshot path and `verify_check` — that record is what the next run's regression sweep re-checks.

## 7. Record and close (both tiers)

1. Rewrite `baseline.json` (new scores/metrics/applied/refuted/expiries/trust_snapshot/self_model_summary; counter updated) — and **append this run's point to `trend`** (never rewrite existing trend entries; cap at the last 12). The report's FIRST line is the §2.1 trend line read from `trend`.
2. Write the report file; commit both to claude-config.
3. Advance the permission-surface watcher so its between-run nudge resets: `python3 ~/.claude/hooks/permission-surface-watch.py snapshot`.
4. **Print the report as the final message of the turn with no tool calls after it** — a known display bug eats reports that precede tool activity.
