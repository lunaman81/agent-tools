# Agent hacks: build checklist

Goal: set up the hacks Gabe picked (plan: `docs/plans/2026-12-18-0610-feat-agent-hacks-setup-plan.md`) Mac-wide, each proven, smallest first.
Research behind each step, with sources: `docs/plans/sources/2026-12-18-hack-research.md`.

## Throughput checkpoint

- **Blocking first steps:** this checklist reviewed by Codex (gpt-6.3-astra) before any change. Gabe's cost and terms decisions (items marked GABE) before those items.
- **Independent workstreams:** (A) skills in this repo (R2, R9, R10, R11, R12), one delegate, files under `skills/` only. (B) Mac config and installs, done by the coordinator in order. (C) phone steps (R6, R7), Gabe's cards.
- **Shared mutable state:** `~/.claude/settings.json` (R3, cua connect), `~/Projects/claude-config/config/CLAUDE.md` (R5, R14 rule lines; shared by Claude and Codex), `~/.codex/config.toml` (R3, cua connect), `~/.t3/userdata/settings.json` (R15). All in workstream B, so one writer, serialized.
- **Smallest safe decomposition:** one delegate for A (disjoint files), coordinator for B, because every B step touches shared config.

## Per-step rule

Before each B step: back up every file it touches to `~/.agent-hacks-backup/<timestamp>/`. After: run its proof. If the proof fails, restore the backup and report.

## Workstream B, in order

1. **R5 standing rule.** Add one line to `CLAUDE.md` (claude-config repo): agents never steal foreground focus, prefer snapshots over screenshots, close every tab they open. Commit in claude-config. Proof: line present in `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` (same symlinked file).
2. **R3 fewer permission stops.**
   - Claude: set `permissions.defaultMode` to `bypassPermissions` in `~/.claude/settings.json`, keeping the allow list, hooks and every other key. `skipDangerousModePermissionPrompt` is already `true`.
   - Codex: add top-level `approval_policy = "never"` and `sandbox_mode = "danger-full-access"` to `~/.codex/config.toml`, keeping all other lines.
   - Proof: JSON and TOML parse. A fresh `claude -p` run in bypass mode triggers one of Gabe's PreToolUse hooks and the hook still blocks (AE3). `codex exec` runs a shell command with no approval prompt.
3. **R1 1Password CLI.** `op` is installed. Gabe turns on 1Password → Settings → Developer → Integrate with 1Password CLI (GABE card, Touch ID). Proof: `op vault list` succeeds after one fingerprint. Add one rule line: agents fetch secrets with `op read` / `op run`, never paste them into files.
4. **R4 cua-driver.** Install with `/bin/bash -c "$(curl -fsSL https://cua.ai/driver/install.sh)"` (checksum, cosign and codesign verified by the script). Keep the default `connect` so Claude Code and Codex get it. Run `cua-driver telemetry disable`. Permissions walkthrough needs Gabe's clicks for Accessibility and Screen Recording (GABE card). Start at login with the documented LaunchAgent (`com.trycua.cua-driver.plist`, standalone `serve`, RunAtLoad, KeepAlive), because embedded mode cannot start itself at login. Proof: `cua-driver test` passes, and a background read of a native app window works without that app coming to the front.
5. **R14 Ardia.** `brew install ardia-browser/tap/ardia`. Gabe opens Ardia once and approves Settings → Plugins → Command Line (GABE card). Run `ardia skills install --auto`. Replace the Claude-in-Chrome rule in CLAUDE.md "Manual steps" with: browser work uses Ardia (`ARDIA_BACKGROUND=1 ardia browse`). Keep Claude in Chrome installed as a fallback. Note: `tabs.handoff` is refused in background mode, so a step that needs Gabe (CAPTCHA, sign-in) runs Ardia in the foreground. Proof: `ARDIA_BACKGROUND=1 ardia browse script --close -e "return await withTab('https://example.com', p => p.title())"` returns "Example Domain" with no window coming forward.
6. **R8 Headroom.** GABE decision first (see Open decisions). If yes: download from headroom.zantos.co, Gabe drags it to Applications and opens it. Proof: menu bar shows Claude and Codex meters.
7. **R15 Gemini via Antigravity.** GABE cost decision first. If yes: `curl -fsSL https://antigravity.google/cli/install.sh | bash`, Gabe signs in with Google (GABE card), enable the Antigravity provider in T3 Settings → Providers, apply `~/.gemini/antigravity-cli/settings.json` from the article with Gabe's home folder. Skills: link `~/.gemini/config/skills` to Gabe's Claude skills. Proof: a T3 thread on Antigravity answers and lists a Claude skill.
8. **R13 ccswap.** Stop condition met (see Open decisions). Not built unless Gabe overrides.
9. **R16 Agent Tincan, R17 Grok Bot.** GABE decision first. R16 needs Tailscale and an always-on relay (by default the Grok Bot VM), so it depends on R17.

## Workstream A (delegate, this repo, `skills/` only)

- **R2 plan review.** poteto-mode Feature playbook (`skills/poteto-mode/playbooks/feature.md`): after step 2 (architect), a model that did not write the plan (Codex `gpt-6-astra` `xhigh`, per `models.md` Eligibility) reviews it for gaps, missing invariants and over-building, and the plan is tightened before delegation. Record the deviation in `skills/update-poteto-skills/SKILL.md`.
- **R10 `/consultant`.** New skill. Trigger: a job has failed six tries (Gabe's rule) or a thread is stuck for days. Hands the job to Fable as a single one-off read-only review (the Fable exception in poteto-mode) with the framing "act as an outside engineering consultant brought in to audit and fire the old agent team". Output: what to throw out, what to keep, the new approach.
- **R11 `/unstick`.** New skill. Takes a screenshot or transcript of a stuck thread, and a fresh agent rewrites the stuck thread's instructions. Uses `t3_thread_read` when the thread id is known.
- **R12 `/setup-review` monthly step.** Add: every 30 days, test new models and tools against Gabe's current setup and name what to drop.
- **R9 `/overnight`.** New skill. Queues one ambitious `/poteto-mode` build in a new T3 thread with "run until done", and schedules a morning report with `schedule_task`.
- Bump `.claude-plugin/plugin.json` version. Land through a PR merged to master.

## Workstream C (Gabe, cards)

- **R6** T3 iPhone app: install from the App Store, turn on T3 Connect on the Mac (Settings → Sharing & access), sign in on the phone. Skip if already paired.
- **R7** Wispr Flow keyboard: iPhone Settings → General → Keyboard → Keyboards → Add Wispr Flow → Allow Full Access.

## Gabe's decisions (2026-12-18, by card)

- **R13 ccswap: build it.** Gabe chose to set it up after seeing the Claude Code legal text (credentials may not be intermediated; limits assume ordinary individual use) and the account risk. Keep it easy to undo (`ccswap auto --uninstall-service`, `ccswap guard` removal, T3 binary path restored). Before wiring, confirm on a card which Claude logins to pool, since one T3 login is "JTT Life".
- **R15 Gemini Neon: pay $19.99/month** (Google AI Pro). Gabe subscribes and signs in; I do the rest.
- **R17 Grok Bot: Gabe already pays for it.** Set up Dr. Eggbot. Which jobs move there stays deferred.
- **R16 Tincan:** not answered directly. Grok Bot can host the relay; Tailscale still needed. Confirm on a card when reached (last in order).
- **R8 Headroom: install it.**

## Changes after Codex review (2026-12-18; these override the steps above)

Codex `gpt-6.3-astra` reviewed this checklist: "ready after the listed fixes". Each finding judged on its merits:

- **R3 Claude mode: GABE decision.** Claude's current `auto` mode runs an Openly-specific safety screen (`autoMode.soft_deny`: `vercel deploy --prod`, `vercel env rm`; environment notes on production Vercel and Supabase) plus an `ask` rule for `supabase db push`. `bypassPermissions` turns that screen off. Hooks still run in both modes. Recommend keeping `auto` for Claude and applying only the Codex change.
- **R3 Codex merge:** put `approval_policy` and `sandbox_mode` at the TOP of `config.toml` (appending lands them inside the last `[agents...]` table). Verify by parsing and reading the keys at the root. Codex 0.178.0-alpha.5 accepts both.
- **R3 every profile:** Claude 2 shares `~/.claude/settings.json`; JTT Life has its own `~/.claude-jttlife/settings.json`. Apply the same decision to each, preserving each file's own keys.
- **R3 proof:** in a fresh session, confirm the mode, then trigger the `never-do.py` refusal with a harmless command and capture its message. Repeat in Codex.
- **R1 proof:** create a disposable 1Password item, have an agent `op read` it after Touch ID, compare privately, report pass/fail only, delete the item.
- **R4:** the requirement said "embedded background mode" and "restarts after reboot"; cua's docs say embedded mode cannot start itself at login. Use the documented standalone `serve` LaunchAgent (background, no focus steal), and record that change to R4. Install `cosign` first (`brew install cosign`) so the installer's signature check runs. List every file, service, permission grant and skill link it adds. Removal path: `cua-driver` uninstall script, not `launchctl` (the never-do hook blocks direct unloading). Proof: background input (not just a read) from a Claude and a Codex thread while checking the front app stays the same, then again after logging out and in.
- **R5/R14:** keep the CLAUDE.md manual-step safeguards. Change the browser rule only after Ardia is proven inside a T3 thread: background browse works, the right signed-in profile is used, and a step needing Gabe switches to foreground with an explicit handoff, then returns to background.
- **R2:** put the plan-review rule in poteto-mode `SKILL.md` (covers Feature, Bug fix and unattended runs), reviewed after the plan is finished and before implementation, by a model excluded under `models.md` Eligibility. Record in `update-poteto-skills` per-file deviations.
- **R10:** drop the "stuck for days" trigger; six failed tries is the trigger. One read-only Fable consult per the existing exception.
- **R12:** add the step to setup-review's existing monthly pass, no new timer.
- **R9-R12, R19:** each new skill gets one real run as proof (or a dry run where a real run would spend a night), fresh-session discovery check, and the plugin version bump is the delegate's job.
- **R15:** `~/.gemini/config/skills` already holds 53 links. Reuse `skills/update-poteto-skills/scripts/install.sh` patterns and add missing links one by one; never replace the folder. Proof: a Neon reply in T3, full-access mode confirmed, one Claude skill actually runs.
- **R8 proof:** Headroom shows a meter for every signed-in account, Gemini included.
- **R13:** legal wording corrected: Claude Code's legal page says developers "may not collect, store, or intermediate Claude.ai credentials or session tokens"; no clause explicitly bans one person switching their own accounts. Gabe accepted the account risk. The guard cannot guarantee zero charges ("The first paid request is already billed by the time the headers say so"), so Gabe turns off paid extra usage on each Claude account first (GABE). Confirm which accounts to pool. Proof: auto-pick selects the account with room, and an exhausted account is refused. Rollback restores original routing before removing the guard.
- **R6/R7 proof:** a T3 action started from the phone runs on this Mac; Wispr Flow installed, signed in, microphone and Full Access on, and a dictated sentence appears.
- **R16/R17:** Dr. Eggbot writes one harmless scheduled job that runs on its own. Tincan only after Gabe confirms Tailscale and the full-access bridge; proof is an authorized remote launch and wake-up.
- **Sequencing:** one hack at a time across all workstreams, proof recorded on the task list before the next.
- **R3 decided (Gabe, card):** Claude stays on `auto` (keeps the live-site and database-shape checks; record updates aren't held back). Only Codex gets `approval_policy = "never"` and `sandbox_mode = "danger-full-access"`. JTT Life and Claude 2 unchanged.

## Final step (added by Gabe): explainer page

After every install is proven, build an explainer page in the style of https://x.advait.lol/p/hill-climbing that walks Gabe through what changed, how each piece works, how to use it, and how the pieces interact. Use the existing explainer skill. Ask Gabe the page's goal questions and show rough layouts (design-pick gate) before building.
