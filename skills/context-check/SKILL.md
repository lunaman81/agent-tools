---
name: context-check
description: Use this skill when the user asks to "check the context", "is this getting messy?", "am I in the weeds?", "should I start a new window?", "give me a handoff", "summarize this for a new chat", or "help me get out of this". The skill diagnoses whether the current context window is clean, cluttered, or tangled, and generates a paste-ready prompt for continuing in a fresh window when switching helps. Also use proactively when the conversation has drifted from its original goal, multiple unrelated threads are tangled, or correction loops dominate recent turns.
---

# Context Check

One job: tell the user whether to keep going or restart in a fresh window — and if restart, hand them the prompt.

## The 5 checks

Run these against the current conversation. Claude tends to defend its own prior work, so look honestly rather than rationalizing.

1. **Goal clarity** — Can the current goal be stated in one sentence?
2. **Signal-to-noise** — How much loaded context still serves that goal? Flag large dumps, abandoned branches, stale search results.
3. **Thread count** — One goal, or multiple unrelated ones?
4. **Correction ratio** — In the last ~10 turns, is progress or error-fixing dominant?
5. **Stale foundation** — Is early context still load-bearing, or has it been superseded?

## The verdict

Pick one. Don't hedge.

- 🟢 **Clean** — Keep going. One line on why.
- 🟡 **Cluttered** — Optional switch. Name the noise. Offer the handoff.
- 🔴 **Tangled** — Switch now. Generate the handoff without asking.

The verdict line must carry its counts — the same evidence-first standard as
everywhere else. Not "this is tangled" but "3 unrelated threads (deploy, PM
hire, naming leftovers); 6 of the last 10 turns were corrections." A verdict
without countable evidence is a vibe; if a count can't be established, say so.

## Handoff prompt

Output inside a fenced code block so the user can copy in one motion. Structure:

```
**Goal:** [one sentence]

**Where we are:** [1–2 lines on current state]

**Decisions locked in:**
- [decision 1]
- [decision 2]

**Constraints:**
- [file paths, preferences, deadlines that must carry forward]

**Next step:** [the first concrete thing to do in the new window]
```

Leave out: dead ends, tangents, abandoned approaches, turn-by-turn history. The new window starts lean.

## Rules

- Verdict first, reasoning second. No preamble.
- On 🟢, skip the handoff. On 🟡, offer it. On 🔴, generate it.
- If the user is clearly frustrated and the diagnosis is 🟡 or 🔴, default to generating the handoff.

## Example

**User:** "check the context, this feels like a mess"

**Response:**

🔴 **Tangled — switch now.**

Two live goals running in parallel: debugging the failed deploy and deciding whether to hire the senior PM candidate. Plus leftover search results from an earlier naming exercise that's no longer active. Roughly half the loaded context doesn't serve either live goal.

Here's your handoff for the deploy debugging — paste into a new window:

```
**Goal:** Fix the 502 errors on api.example.com after yesterday's deploy.

**Where we are:** Nginx is routing correctly, but upstream gunicorn workers are timing out after ~30s on POST /auth requests only.

**Decisions locked in:**
- Rollback is off the table — fix forward
- Gunicorn worker count stays at 4

**Constraints:**
- Prod only; staging reproduces intermittently
- Customer-facing, no downtime windows

**Next step:** Check the auth middleware's DB connection pool — suspect a deadlock under concurrent load.
```
