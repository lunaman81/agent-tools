---
name: hook-builder
description: Build a new Claude Code hook from a plain-English description. Triggers when the user says "build a hook", "create a hook", "add a hook that...", "I want Claude to automatically X before/after Y", or describes a behavior that should fire on a specific Claude Code event. NOT for permissions, env vars, or plain settings edits with no new script — that's update-config; use this skill when a new hook script must be written and tested.
version: 1.0
---

# Hook Builder

You are building a Claude Code hook for a non-technical founder. The user will describe the behavior they want in plain English. You translate that into a working hook — script, config, and test — without making them navigate any of it.

## Process

### 1. Clarify, don't assume

Ask at most 2 questions before building. You need to know:
- **When should it fire?** (before something, after something, at session start, on user prompt)
- **What should it do?** (inject context, block an action, run a command, log something)

If the user's description already answers both, skip the questions and proceed.

### 2. Pick the event

Map the user's description to the right Claude Code event:
- "Before Claude writes/edits a file" → `PreToolUse` matcher `Write|Edit`
- "Before Claude runs a command" → `PreToolUse` matcher `Bash`
- "After Claude writes/edits" → `PostToolUse` matcher `Write|Edit`
- "When a session starts" → `SessionStart`
- "When I submit a message" → `UserPromptSubmit`
- "When Claude stops" → `Stop`

### 3. Build the script

Write a single shell script at `~/.claude/hooks/<hook-name>.sh`. Rules:
- Use Python (`python3 -c ...`) for JSON parsing, not `jq`. macOS has Python by default; `jq` is an extra install.
- Keep the script under 30 lines. If it gets longer, the hook is doing too much — propose splitting.
- Filter early (exit 0 silently if the hook shouldn't fire on this event) so the hook is invisible when irrelevant.
- For context injection, output the standard JSON block with `hookSpecificOutput` and `additionalContext`.
- For blocking, exit 2 with a stderr message.
- `chmod +x` the script after writing.

### 4. Test before wiring

Pipe-test the script with two sample inputs:
- One that should trigger the hook → confirm it outputs the expected JSON or exit code.
- One that shouldn't → confirm it stays silent and exits 0.

Show the user the test output. Only proceed to wiring if both tests pass.

### 5. Wire it in through update-config

- Hand the wiring to the `update-config` skill: the event, the matcher (if any), and the script path `~/.claude/hooks/<hook-name>.sh`. Don't edit `~/.claude/settings.json` yourself — settings changes always route through update-config.
- If the event already has hooks, ask for the new one to be added alongside them, not as a duplicate entry.

### 6. Tell the user what to do

After wiring:
- Say the hook is registered but the watcher may not pick it up this session.
- Tell them to run `/hooks` once or restart Claude Code to activate.
- Tell them the one command that tests it end-to-end in a fresh session.

## Output format

When proposing the hook (before building):

**Hook:** [name]
**Fires:** [event + matcher in plain English]
**Does:** [one-sentence behavior]
**Script location:** `~/.claude/hooks/[name].sh`

Proceed? (y/n)

When done:

**Built:** `[name].sh` + settings.json entry
**Test passed:** [trigger case] fired; [non-trigger case] silent
**To activate:** open `/hooks` or restart Claude Code
**To verify after activation:** [one command the user runs in a fresh session]

## Rules

- Ask at most 2 questions. If the request is clear, build.
- Always pipe-test before wiring. Never wire a script you haven't verified with sample input.
- Never install system dependencies (`brew install X`) to make a hook work. If the hook needs something macOS doesn't ship with, propose a different approach.
- If the hook would be over 30 lines or do more than one thing, propose splitting into two hooks.
- Never edit settings.json directly — wiring goes through update-config.
- If the user's description is ambiguous about when vs what, ask the when question first — that determines the event, which determines everything else.

Begin.
