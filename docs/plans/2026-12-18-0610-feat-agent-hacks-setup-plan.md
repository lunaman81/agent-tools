---
title: Agent Hacks Setup - Plan
type: feat
date: 2026-12-18
topic: agent-hacks-setup
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Agent Hacks Setup - Plan

## Goal Capsule

- **Objective:** Gabe's personal, Mac-wide agent setup gains the 17 hacks he picked from Matt Van Horn's "Every Agentic Engineering Hack I Know (December 2026)", each working and proven, so every project benefits without per-project setup.
- **Means:** follow the article's exact commands and settings (Appendix), adapted only where Gabe's existing setup or rules require it.
- **Product authority:** Gabe's picks as sent from the hack menu on 2026-12-18 (db `meta/send`, https://claude.ai/artifact/G5Ez1owtvcsEsJZ7YCFVLz). Maybe, Skip and Someday items are not active scope.
- **Open blockers:** none before planning. R13 carries a stop condition checked during the build.

---

## Product Contract

### Summary

Set up the 17 hacks Gabe moved into "Do it", one at a time, smallest first, with proof for each. Steps only Gabe can do (phone, sign-ins, purchases, Touch ID) reach him as single button cards. The live task list tracks progress: https://claude.ai/artifact/HFdpiPEAhptAePYpoxkffJ

### Key Decisions

- **Three-column pre-sorted menu, "more aggressive" rules.** Cost and over-an-hour setups can be Do it. (session-settled: user-directed — chosen over the default rules and a stricter version: Gabe wants more set up.)
- **Gabe's final picks override my sort.** He moved account pooling, Ardia, Gemini, Agent Tincan and Grok Bot into Do it, and moved meeting research and Spacefast to Maybe. (session-settled: user-directed — chosen over Claude's pre-sort.) Governs R13, R14, R15, R16, R17.
- **poteto-mode stays the build system.** The article's Compound Engineering plugin is skipped. Its plan-review idea is kept as R2. (session-settled: user-approved — Skip card left in place.) Governs R2.
- **Ardia, not OpenCode browse.** Ardia replaces Claude in Chrome for agent browsing. OpenCode browse stays a Maybe. Governs R14.
- **All personal, nothing per project.** Every hack is Mac-wide or a personal skill, so none is copied into Openly or Orden. (session-settled: user-approved — chosen over team copies in Openly/Orden and over leaving it in a scratch folder: none is business-specific, and copies would drift.) Governs R18, R19.

### Requirements

**Safety and secrets**

- R1. Agents get credentials from 1Password through the CLI with a Touch ID approval, not from plain-text files. Done when one agent run reads a test secret through `op read` after a fingerprint prompt.
- R3. Claude Code and Codex stop asking permission for routine steps, and Gabe's existing hooks still fire. Settings are merged, never overwritten. Done when a hook is shown still blocking in the new mode.
- R5. One standing line in the global agent rules: never steal foreground focus, prefer snapshots over screenshots, close every tab opened.

**Planning quality**

- R2. A different model (Codex) reviews each poteto-mode plan for gaps, missing invariants and over-building before the build starts.
- R10. A `/consultant` skill hands a stuck job (six failed tries, per Gabe's rule) to Fable, framed as an outside engineering consultant allowed to throw out the old approach.
- R11. An `/unstick` skill takes a screenshot of a stuck thread into a fresh thread, which rewrites the stuck thread's instructions.
- R12. `/setup-review` gains a monthly step: test new models and tools, and name what to drop.
- R9. An `/overnight` skill queues one ambitious poteto-mode build to run while Gabe sleeps and reports results in the morning.

**Background computer use**

- R4. cua-driver runs in embedded background mode so agents work native Mac apps without taking focus, and it restarts after a reboot.
- R14. Ardia becomes the agents' browser, run with `ARDIA_BACKGROUND=1`, and Gabe's global rules point browser work at Ardia instead of Claude in Chrome.

**Phone and voice**

- R6. The T3 Code iPhone app is paired with this Mac (Gabe's step; skipped if already done).
- R7. Wispr Flow voice typing works as an iPhone keyboard (Gabe's step).

**Usage and accounts**

- R8. Headroom shows every Claude, Codex and Gemini allowance in the menu bar.
- R13. ccswap pools Gabe's Claude logins so each new T3 thread picks the account with quota left, and paid overage is blocked by the loopback guard. Stop condition: before enabling, read Anthropic's current consumer terms. If they forbid automated multi-account switching, stop and bring it back to Gabe on a card.
- R15. Gemini 4 Neon through the Antigravity CLI runs as a T3 provider, inheriting Gabe's Claude Code skills, with the article's unattended-permission settings.

**Agent mesh and bots**

- R16. Agent Tincan connects T3 Code so other agents can start and wake T3 threads.
- R17. A Grok Bot is set up for always-on recurring jobs, with Dr. Eggbot used to write its instructions. Which jobs move there is Gabe's call (Deferred to Planning).

**Where things live**

- R18. Mac settings and installed tools live in this Mac's global config (`~/.claude`, `~/.codex`, `~/.gemini`, `~/.t3`, menu-bar apps), so every project gets them with no per-project setup.
- R19. New skills and skill changes (R2, R10, R11, R12, R9) live in this repo as part of the `gabe` plugin, per `skill-homes.md`. The plugin version is bumped so Gabe's other machines update.

### Key Flows

- F1. One hack at a time
  - **Trigger:** the previous hack is proven, or this is the first.
  - **Steps:** read Appendix steps for the hack, check current state, apply, prove, tick the task list with the proof.
  - **Gabe's part:** only a phone step, sign-in, purchase or Touch ID approval, each as one button card naming the step, time and cost.
  - **Covered by:** R1–R19.

### Acceptance Examples

- AE1. **Covers R13.** Given Anthropic's terms forbid automated account switching, when R13 comes up, then ccswap is not enabled and Gabe gets a card with the quoted clause.
- AE2. **Covers R8, R15, R17.** Given a hack needs a paid plan, when its price is found, then Gabe approves the cost on a card before anything is bought.
- AE3. **Covers R3.** Given bypass mode is on, when an agent tries an action one of Gabe's hooks blocks, then the hook still blocks it.

### Scope Boundaries

- Not in scope: every Maybe, Skip and Someday card on the menu, including morning meeting research, OpenCode browse, Spacefast, the never-refuses model and Agent Cookie.
- Not in scope: Compound Engineering's `/ce-plan` and `/ce-work`.
- The article's "pmset disablesleep" is not needed. This Mac's sleep is already set to never.

### Dependencies / Assumptions

- Installed today: 1Password app and `op`, Codex CLI, T3 Code with three Claude logins, Granola, Wispr Flow (Mac), `yt-dlp`, `/last30days`.
- Not installed: cua-driver, Ardia, ccswap, Headroom, Antigravity CLI (`agy`), Agent Tincan.
- Claude Code is on `defaultMode: auto` today. Codex has no approval settings.
- Prices for Headroom, Gemini (Google AI Ultra) and Grok Bot were not checked.

### Outstanding Questions

**Deferred to Planning**

- Which recurring jobs move to Grok Bot (R17), versus staying as T3 scheduled tasks.
- Whether R16 Agent Tincan earns its keep without Instinct or Grok Bot on the other end. Check after R17.
- Build order beyond "smallest first". Suggested: R5, R3, R1, R2, R10, R11, R12, R9, R4, R14, R8, R6, R7, R13, R15, R16, R17.

### Sources / Research

- Article: https://x.com/mvanhorn/status/2129342988807725062. Full text saved at `docs/plans/sources/2026-12-18-vanhorn-agentic-hacks.txt` (fetched through the fxtwitter mirror; x.com returned 402).
- Hack menu and Gabe's sent picks: https://claude.ai/artifact/G5Ez1owtvcsEsJZ7YCFVLz

---

## Appendix

### Article setup steps (verbatim, for the hacks in scope)

R1. 1Password CLI:

```sh
brew install --cask 1password-cli
# then 1Password -> Settings -> Developer -> Integrate with 1Password CLI
# agents use: op read / op run
```

R3. Unattended permissions (merge, keep existing hooks):

```json
// ~/.claude/settings.json
{
  "permissions": { "defaultMode": "bypassPermissions" },
  "skipDangerousModePermissionPrompt": true
}
```

```toml
# ~/.codex/config.toml
approval_policy = "never"
sandbox_mode = "danger-full-access"
```

R15. Antigravity (Gemini Neon), and inside T3 set the thread runtime mode to full-access:

```json
// ~/.gemini/antigravity-cli/settings.json
{
  "toolPermission": "always-proceed",
  "trustedWorkspaces": ["/Users/YOUR_USERNAME"]
}
```

R4. cua-driver:

```sh
/bin/bash -c "$(curl -fsSL https://cua.ai/driver/install.sh)"
CUA_DRIVER_ALLOW_CAPTURE_CONSENT_ALERT=1 nohup cua-driver serve --embedded --no-permissions-gate --no-overlay >/tmp/cua-driver.log 2>&1 &
```

R14. Ardia: run as `ARDIA_BACKGROUND=1 ardia browse`.

R5. Standing rule: "never steal foreground focus, prefer snapshots over screenshots, and close every tab you opened."

R13. ccswap wrappers (T3's `~/.t3/userdata/settings.json` points `claudeAgent` and `antigravity` at these), plus `ccswap auto --install-service`:

```sh
#!/bin/sh
# ~/bin/claude-auto
unset ANTHROPIC_API_KEY
export ANTHROPIC_BASE_URL="http://127.0.0.1:8318"
exec ccswap run --auto-pick --fail-closed --quiet -- "$@"
```

```sh
#!/bin/sh
# ~/.local/share/agy-auto/agy
exec ccswap agy run --auto-pick --fail-closed --quiet -- "$@"
```

R16. Agent Tincan v0.36:

```sh
tincan t3 auth --full-access
tincan t3 install
tincan t3 serve
```

R10. Consultant framing: "act as an outside engineering consultant brought in to audit and fire the old agent team behind the project."

R11. Unstick: "screenshot it, paste the screenshot into a fresh T3 thread with context, and ask that second agent to rewrite the instructions for the first one."

R2. Plan review: "One model drafts the plan, a second model audits it for edge cases, missing invariants, and over-engineering, the plan gets tightened, and only then does /ce-work build it." Here: poteto-mode instead of /ce-work.
