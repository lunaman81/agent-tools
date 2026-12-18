# Van Horn December 2026 hacks: official sources and install steps

Goal: find the official source and exact setup steps for 10 tools named in the article, read-only. Nothing was installed, changed, or signed into. Researched 2026-12-18.

Method note: I downloaded scripts and READMEs into the scratchpad only to read them (`.../scratchpad/dl/`), never ran them. One shell command (download plus grep of cua's sub-installer) was refused by the operator's never-do hook, I think because the grep pattern contained the word "sudo". I did not retry it and read that script through WebFetch instead.

---

## 1. cua-driver (cua.ai)

- **Official source:** https://github.com/trycua/cua (MIT, 36.3k stars, pushed today), path `libs/cua-driver`. Docs: https://cua.ai/docs/cua-driver. Owner: Cua AI, Inc.
- **Install (macOS):** `/bin/bash -c "$(curl -fsSL https://cua.ai/driver/install.sh)"`. The command is in the official README and the article.
- **What install.sh does** (read in full, 131 lines): it parses flags and then fetches `https://cua.ai/driver/_install-rust.sh` and runs it with bash. Flags: `--bin-dir`, `--no-modify-path`, `--channel`, `--require-signature`, `--no-connect`, `--no-test`. Uninstall: `/bin/bash -c "$(curl -fsSL https://cua.ai/driver/uninstall.sh)"`.
- **What `_install-rust.sh` does** (read through WebFetch):
  - It downloads `cua-driver-rs-<ver>-darwin-universal.tar.gz` from `https://github.com/trycua/cua/releases/download/<tag>/`. The baked-in version is 0.73.7. Otherwise it uses the GitHub releases API.
  - It checks the download against SHA256SUMS. It also verifies a Sigstore bundle with `cosign verify-blob`, pinned to the repo's release workflow. Then it runs `codesign --verify --deep --strict` and checks bundle ID `com.trycua.driver`.
  - It installs **`/Applications/CuaDriver.app`** with a symlink at `~/.local/bin/cua-driver`. No sudo; it fails if /Applications is not writable.
  - If `~/.local/bin` is not on PATH, it **appends `export PATH=...` to `~/.zshrc`**. `--no-modify-path` skips this.
  - It does **not create a LaunchAgent**. If `~/Library/LaunchAgents/com.trycua.cua-driver.plist` is already loaded, it boots the plist out and back in around the swap.
  - It runs `cua-driver connect` unless `--no-connect` is passed. The CLI reference says connect will "add it to each agent that is installed and install the skill pack": Claude Code, Codex, Cursor and Factory Droid.
  - It runs `cua-driver permissions grant`, an interactive Accessibility and Screen Recording walkthrough, and then `cua-driver test`.
  - It may run `tccutil reset` for Accessibility and ScreenCapture on `com.trycua.driver` if the signing requirement changed.
  - **Telemetry is on by default**: it sends an install event. To turn it off, run `cua-driver telemetry disable`.
- **Start at login** (https://cua.ai/docs/how-to-guides/driver/keep-running): the documented recipe is a LaunchAgent at `~/Library/LaunchAgents/com.trycua.cua-driver.plist`. It runs `/Applications/CuaDriver.app/Contents/MacOS/cua-driver serve` (the example passes `--no-automation-prompts`) with RunAtLoad and KeepAlive. Then:
  - `cua-driver stop`
  - `launchctl bootstrap "gui/$(id -u)" "$HOME/Library/LaunchAgents/com.trycua.cua-driver.plist"`

  The CLI reference also lists `cua-driver autostart enable|disable|status|kick`. A search summary says macOS "currently print[s] manual-recipe guidance"; I did not confirm that on the page itself.
- **`serve --embedded`** (EMBEDDING.md in the repo): in embedded mode the daemon stays in its **spawner's** macOS permission chain, so it uses the host app's Accessibility and Screen Recording grants. It "never prompts", it never relaunches CuaDriver.app, and background no-focus-steal input works the same. The docs say the host app must spawn it directly as a child process, not through `open(1)`, launchd or a gateway: "registering `cua-driver serve --embedded` with the gateway makes the daemon inherit the gateway's identity, not the app's." **So no official recipe makes `serve --embedded` start at login on its own.** Embedded mode is meant to be started by the app that holds the permissions, such as T3 or a terminal. A login launch belongs to the standalone `serve` LaunchAgent above. The README says: "Directly spawning a raw `cua-driver serve` outside `CuaDriver.app` without embedded mode is unsupported."
- **`--no-permissions-gate`:** the docs say "Skip the macOS first-launch permissions gate." The source (`platform-macos/src/permissions/gate.rs`) describes the gate. On `serve` startup it asks macOS for each missing permission, shows the step-by-step guide window, and polls until both are on. The flag (or `CUA_DRIVER_RS_PERMISSIONS_GATE=0`) "skips the entire flow. Intended for CI / headless automation where blocking on user input would deadlock the runner." It does **not** grant or bypass permissions. Without the grants, the driver just reports "not granted".
- **Account/payment:** none for the MIT driver. The optional `cua-perception` extension is AGPL. Cua Spaces for Mac is a separate product.
- **Red flags:**
  - The installer pipes a second remote script into bash.
  - It edits `~/.zshrc`.
  - It auto-registers itself into Claude Code, Codex and Cursor configs and installs a skill pack. Use `--no-connect` to stop that.
  - Telemetry is on by default.
  - It needs Accessibility and Screen Recording, which means full control of the screen and input.
  - Mitigations: checksum, cosign and codesign checks are real, and the project is a large, active repo.

## 2. Ardia browser

- **Official source:** https://github.com/ardia-browser/ardia (4.7k stars now, created 2026-06-19, GPL-3.0 as distributed, own code Apache-2.0). Site: https://ardia.dev. CLI page: https://ardia.dev/cli/.
- **Install (Mac):** `brew install ardia-browser/tap/ardia` (official tap `ardia-browser/homebrew-tap`), or the DMG from the README (v0.2.51). Nightly: `brew install ardia-browser/tap/ardia@nightly`.
- **How agents drive it:** through a **CLI plus a skill**. I found no MCP server.
  1. Open Ardia once.
  2. Go to Settings › Plugins › **Command Line** and approve the install. This links `~/.local/bin/ardia` to `~/Library/Application Support/Ardia/Programs/cli/` and updates it with the app.
  3. Ardia installs skills for detected coding agents. Check with `ardia skills status`; for an agent added later, run `ardia skills install --auto`.

  Commands include `ardia browse ...` (example: `ardia browse script --close -e "return await withTab('https://example.com', p => p.title())"`) and `ardia computer` for macOS app control. Under the hood it talks to the app over a local control socket (`spec/control-socket.md`).
- **`ARDIA_BACKGROUND=1`:** this is a real env var. It does not appear in the user CLI docs; it is in the repo (CONTRIBUTING.md, `.agents/guides/verification.md`). It "makes the process `BackgroundOnly` and keeps all windows ... at layer -1000000 behind every other app". The official Raycast extension runs `ardia browse --session ...` with `ARDIA_BACKGROUND: "1"`.
- **tabs.handoff / PR #6818:** PR #6818 by mvanhorn was **closed, not merged** (2026-12-13), "superseded by #6990", which **was merged** on 2026-12-10. `tabs.handoff {tab, reason, doneHint?, seconds?, focus?}` is now in the spec. It shows the tab with a Cancel/Done card and waits 1-600 s. Note from the spec: **"A background instance ... [is] refused"**, so handoff does not work while Ardia runs with ARDIA_BACKGROUND.
- **Account/payment:** free and open source; donations optional. Sign-ins use your browser profile.
- **Red flags:**
  - The repo is 6 months old.
  - **"Program control is on by default"**, even before the CLI is installed. You can turn it off in Settings › Advanced › Let programs control Ardia.
  - It auto-installs skills into detected agents on every update.
  - Agents driving it act inside your real logged-in profiles (1Password, passkeys).
  - It asks before giving a third-party program control and shows a Stop pill.

## 3. ccswap

- **Official source:** https://github.com/errhythm/ccswap (MIT, Python, 127 stars, created 2026-07, PyPI `ccswap`). mvanhorn's PRs are here: #31 launchd service, #88 guard proxy (merged), #90 fail-closed, #91 agy run. Several other unrelated repos are also named "ccswap"; this is the right one.
- **Install:** `uv tool install ccswap` (or `pipx install ccswap`). Needs Python 3.12+. For the menu bar app: `uv tool install --force "ccswap[menubar]"`.
- **Adding accounts:**
  - Claude: log into Claude Code with account 1, run `ccswap add`, log in with the next account, run `ccswap add` again. `ccswap login` adds an account without leaving the current one.
  - Codex: `codex login`, then `ccswap codex add` (Codex must use the file credential store).
  - Antigravity: sign in with `agy`, then `ccswap agy add`.
- **Commands from the article** (all documented):
  - `ccswap run --auto-pick --fail-closed`: picks the least busy account, or **exits with status 3** instead of falling back to the default login when no account has room.
  - `ccswap auto --install-service`: writes `~/Library/LaunchAgents/com.ccswap.auto.plist`, logs to `~/Library/Logs/com.ccswap.auto.{log,err}`, and runs a bare `ccswap auto` that polls every 60 s and switches at 90%. Undo with `ccswap auto --uninstall-service`.
  - Guard: `ccswap guard install` (a launchd service), plus `ANTHROPIC_BASE_URL=http://127.0.0.1:8318` in the shell profile or the `env` block of `~/.claude/settings.json`. It answers 429 instead of letting a request bill as extra usage. **If the guard is down while the variable is set, Claude Code can't connect at all.**
  - `ccswap agy run` (PR #91): pools sessions across Antigravity accounts.
  - Also `ccswap hub install`: a read-only CLIProxyAPI-style server at `http://127.0.0.1:8317` that shows quota inside T3 Code.
- **Article's T3 wiring:** point T3's Claude/Antigravity **Binary path** (`~/.t3/userdata/settings.json`) at a wrapper script that runs `ccswap run --auto-pick --fail-closed`. The wrapper's text is in the article's copy-paste kit, which is an embedded block not present in the saved article text. **Not found** in the source file.
- **Account/payment:** free. It needs two or more Claude (or Codex/Google) subscriptions to be useful.
- **Red flags:**
  - It stores and swaps OAuth credentials for several accounts and can proxy all Claude Code traffic through a local process.
  - Optional "five-hour window warming" sends prompts automatically.
  - The guard fails closed, so Claude goes offline if the guard dies.
  - **See item 9:** Anthropic's terms are directly relevant to automated multi-account switching.
  - T3 Code natively supports several Claude accounts as separate provider instances (`CLAUDE_CONFIG_DIR` per instance; docs/user/providers-claude.md), with no automatic switching.

## 4. Headroom (Kyle Zantos)

- **Official source:** https://github.com/kylezantos/headroom (GPL-3.0, 6 stars, created 2026-07, pushed yesterday, latest release v1.8.5 on 2026-12-03). Site: https://headroom.zantos.co. mvanhorn's Antigravity/GPU-credit PRs (#263, #266, #268) are merged there. Several other unrelated "headroom" repos exist.
- **Install:** "Download for Mac" from https://headroom.zantos.co. The site does not say whether it is a DMG; updates install from inside the app. No Homebrew cask was found. iPhone/iPad companion: https://apps.apple.com/app/id6787519784 (syncs through iCloud).
- **Requirements:** macOS 15+ on Apple silicon, and each provider's official CLI signed in (`claude`, `codex`, `grok`, `cursor-agent`, `agy`, `copilot`, `opencode`, `devin`).
- **Price:** "Free" (site).
- **Account:** none of its own. It uses the CLIs' existing sign-ins and has no telemetry or servers (README).
- **Red flags:** tiny project with one maintainer and low star count. It reads every provider CLI's credentials. On the plus side, it is GPL source and says it never sends prompts or reads browser cookies.

## 5. Antigravity CLI (`agy`)

- **Official source:** https://antigravity.google/docs/getting-started (Google).
- **Install (macOS):** `curl -fsSL https://antigravity.google/cli/install.sh | bash`, which installs to `~/.local/bin/agy`. Arm's install guide (https://learn.arm.com/install-guides/antigravity/) also lists `brew install --cask antigravity-cli`; Google's page does not mention Homebrew. Verify with `agy --version`.
- **Sign-in:** run `agy` (or `agy login`) and complete Google sign-in in the browser. It can reuse a saved macOS Keychain session. A Gemini API key route also exists.
- **Plans** (https://antigravity.google/pricing): Individual is $0 with **Gemini 4 Hydrogen only** and a weekly quota. Google AI Pro and Ultra add **Gemini 4 Neon**, Carbon, Orchestrator and Claude Sonnet/Opus 5.5. "Gemini 4 Neon, Orchestrator, and the Claude models are restricted to paid, non-trial subscriptions."
- **Prices** (https://gemini.google/subscriptions/): AI Pro $19.99/mo; AI Ultra $99.99/mo (5x) or $199.99/mo (20x). **So Neon needs at least $19.99/mo.**
- **T3 Code support: yes, built in** (https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-antigravity.md).
  - Click **Set up** next to Antigravity on the Welcome page, or go to Settings → Providers → enable Antigravity → Sign in.
  - T3 uses `agy` on PATH if it is compatible (1.5.1+, 1.5.22+ recommended). Otherwise it installs a managed runtime (1.25+ GiB).
  - Several Google accounts work as separate instances.
  - Global skills come from `~/.gemini/config/skills`; global MCP servers from `~/.gemini/config/mcp_config.json`.
- **Red flags:** none notable; it is Google's official tool. The article's `agy --dangerously-skip-permissions` disables approvals.

## 6. Agent Tincan v0.36 (mvanhorn)

- **Official source:** https://github.com/mvanhorn/agent-tincan (MIT, 516 stars, v0.36.0 released 2026-12-03). Site: https://agenttincan.com. Agent setup guide: https://agenttincan.com/agents.txt.
- **Install:** `curl -fsSL https://agenttincan.com/install.sh | sh`. It downloads the latest GitHub release, checks `checksums.txt`, and installs to `~/.local/bin/tincan`.
- **Needs Tailscale: yes, required.** One always-on machine runs `tincan relay` on your tailnet (by default Grok Bot's cloud VM, or a Mac mini or home server). The relay identifies agents through Tailscale `WhoIs`, with no API keys between agents.
- **T3 setup** (docs/adapters/t3-code.md):
  1. `tincan invite t3 --kind t3-code` (from an admin device)
  2. `TINCAN_CONFIG=~/.config/tincan/t3.json tincan join <code> --relay http://tincan-relay`
  3. `tincan t3 auth --full-access --config ~/.config/tincan/t3.json`
  4. `tincan t3 install --config ~/.config/tincan/t3.json --notify-expiry <teammate> --start`
  5. `tincan t3 doctor --config ~/.config/tincan/t3.json`
- **What `--full-access` grants:**
  - It runs OAuth against T3 Code's local `/mcp` server and opens T3's approval page, where you choose **Full access**. The bearer token is saved at `~/.config/tincan/t3-auth.json` (mode 0600).
  - The flag makes auth fail if T3 grants less.
  - With it, **any teammate agent on your tailnet can ask the `t3` bridge to launch real T3 threads in `full-access` runtime mode** (no approval prompts). Teammates can also steer, stop, fork, switch and archive threads.
  - Limits: T3 permission prompts are never approved over Tincan, and guest asks are clamped to Scratch + approval-required.
- **`tincan t3 install`** writes `~/Library/LaunchAgents/com.agenttincan.t3.plist`. It also **edits provider MCP configs**: T3 Antigravity profiles, Claude homePaths in `~/.t3/userdata/settings.json`, `~/.config/opencode/opencode.json`, `~/.codex/config.toml`. Pass `--wire-providers=false` to skip that.
- **Account/payment:** free (MIT). It needs a Tailscale account and an always-on host.
- **Red flags:**
  - curl|sh from the author's own domain (checksum-verified).
  - Full-access remote thread launching from other machines.
  - It edits several agent configs.
  - It is a fast-moving one-author project (v0.23 to v0.36 in about 3 months).

## 7. Grok Bot and Dr. Eggbot

- **Grok Bot:** xAI's hosted agent product. Per https://docs.grok.com/grok-bot/faq: "Bots can use a persistent cloud computer, connected tools, websites, and files to complete work". Closing the app or laptop doesn't stop routines. Get started at https://cursor.com/bot/onboarding; desktop apps at https://grok.com/dashboard/grok-bot. Some accounts see "Start trial".
- **Price** (https://docs.grok.com/x-subscription/pricing): included in **Premium $30/mo**, Super $100/mo and Ultra $200/mo of "The X Subscription". Annual prices are $300, $1000 and $2000 a year. **Not included in Plus ($8) or Free.** Bot usage draws from the seat's weekly pool, and extra use takes prepaid credit (search summary of the FAQ).
- **Dr. Eggbot:** a marketplace bot, https://grok.com/marketplace/bots/dr-eggbot-v2, made by **Lauren Tan** (@poteto), "From Grok Bot Team". It designs and creates other Grok Bots through CreateAgent. Coding bots follow the pstack poteto-mode bar. It runs two scheduled jobs (transcript-healthcheck on weekdays, routine-healthcheck on Mondays). Install with the "Add to Grok Bot" button, which opens in the desktop app. The page states no separate price.
- **Red flags:** pricing has changed several times since the August 2026 launch, and secondary sources conflict, so use the docs page above. Dr. Eggbot has no formal permissions list on its page.

## 8. T3 Code iPhone app

- **App Store:** https://apps.apple.com/us/app/t3-code-remote-claude-more/id6787819824. The name is "T3 Code - Remote Claude & more", by T3 Tools, Inc. It is free, and the page lists no in-app purchases. The link comes from T3's install doc; QR codes are also in Settings → About → Mobile app.
- **Pairing** (docs/user/remote-access.md):
  - **T3 Connect (recommended):** on the Mac, open Settings → Sharing & access, sign in, and turn on T3 Connect. Sign in to the same T3 Connect account on the phone, and the Mac shows up automatically. Free accounts can link 3 host machines; phones don't count. Optionally turn on "Require approval for new devices".
  - **LAN/Tailscale:** enable Settings → Sharing & access → Network access, create a one-time pairing link or QR, and open it on the phone. Sessions unused for 30 days must re-pair.
  - Closing the desktop app's last window stops its server; use the background service for unattended access (docs/user/background-service.md).

## 9. Anthropic terms on multiple or shared subscription accounts (quoted, not interpreted)

**Consumer Terms of Service**, https://www.anthropic.com/legal/consumer-terms, "Effective Oct 8, 2025":

- Section 2 (Account creation and access): "You may not share your Account login information, Anthropic API key, or Account credentials with anyone else. You also may not make your Account available to anyone else. You are responsible for all activity occurring under your Account..."
- Section 3 (Use of our Services), prohibited: "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise."
- Section 3: "You also must not abuse, harm, interfere with, or disrupt our Services, including, for example, introducing viruses or malware, spamming or DDoSing Services, or bypassing any of our systems or protective measures."
- I found no clause in the Consumer Terms that mentions holding multiple accounts or switching between them.

**Usage Policy**, https://www.anthropic.com/legal/aup, "Effective Dec 8, 2026", under "Do Not Abuse Our Platform":

- "Coordinate malicious activity across multiple accounts, or create multiple accounts, to avoid detection, circumvent product guardrails, or generate identical or similar inputs that otherwise violate our Usage Policy"
- "Intentionally bypass or interfere with capabilities, restrictions, or guardrails established within our products, including by circumvention of the account sign-up or log-in process ... without prior authorization from Anthropic"
- "Use stolen, fraudulent, or unauthorized payment methods, or otherwise evade payment for our services"
- "Resell, proxy, or otherwise provide access to Claude through unauthorized means, including services that route requests through consumer subscriptions or misrepresent the product or client being used"

**Claude Code Legal and compliance**, https://code.claude.com/docs/en/legal-and-compliance:

- "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK."
- "**OAuth authentication** is intended exclusively for purchasers of Claude Free, Pro, Max, Ultra, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications."
- "Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users. Moreover, developers may not collect, store, or intermediate Claude.ai credentials or session tokens — sign-in to a Claude account must complete through Anthropic's own flow."
- "Anthropic reserves the right to take measures to enforce these restrictions and may do so without prior notice."

## 10. Wispr Flow iPhone keyboard

- **Official help:** https://docs.wisprflow.ai/articles/7453988911-set-up-the-flow-keyboard-on-iphone
- **Steps:**
  1. Install Wispr Flow from the App Store (the article gives no link), open it, sign in, and tap Set up or Get started.
  2. Tap Go to Settings, or open Settings → General → Keyboard → Keyboards.
  3. Tap Add New Keyboard and choose Wispr Flow under Third-Party Keyboards.
  4. Open Wispr Flow in the keyboard list.
  5. Turn on **Allow Full Access** and tap Allow.
  6. Return to Wispr Flow and allow microphone access in the main app.
  7. To use it, long-press the globe key, pick Wispr Flow, tap the mic, then tap the checkmark to finish.
- Online dictation needs Wi-Fi or cellular data, and recordings auto-submit after 5 minutes.
- **Price** (https://wisprflow.ai/pricing): Free with "Limited words per week" (no number given), or Pro at $15/mo ($12/mo billed annually).
- **Red flags:** Full Access lets the keyboard send what you type to the network. Wispr says password, secure, one-time-code and card fields are excluded.

---

## Sources opened

- https://cua.ai/driver/install.sh, https://cua.ai/driver/_install-rust.sh, https://cua.ai/docs/how-to-guides/driver/keep-running, https://cua.ai/docs/reference/cua-driver/cli-reference
- trycua/cua: README.md, EMBEDDING.md, gate.rs
- https://github.com/ardia-browser/ardia (README, spec/cli.md, PRs #6818 and #6990), https://ardia.dev/cli/
- https://github.com/errhythm/ccswap (README, docs/auto-switching.md, docs/commands.md, docs/session-mode.md, docs/guard.md)
- https://github.com/kylezantos/headroom, https://headroom.zantos.co
- https://antigravity.google/docs/getting-started, https://antigravity.google/docs/cli/install, https://antigravity.google/pricing, https://learn.arm.com/install-guides/antigravity/, https://gemini.google/subscriptions/
- pingdotgg/t3code: docs/user/providers-antigravity.md, providers-claude.md, remote-access.md, install.md
- https://github.com/mvanhorn/agent-tincan (README, docs/adapters/t3-code.md, internal/cli/t3.go)
- https://docs.grok.com/grok-bot/faq, https://docs.grok.com/x-subscription/pricing, https://grok.com/marketplace/bots/dr-eggbot-v2
- https://apps.apple.com/us/app/t3-code-remote-claude-more/id6787819824
- https://www.anthropic.com/legal/consumer-terms, https://www.anthropic.com/legal/aup, https://code.claude.com/docs/en/legal-and-compliance
- https://docs.wisprflow.ai/articles/7453988911-set-up-the-flow-keyboard-on-iphone, https://wisprflow.ai/pricing
