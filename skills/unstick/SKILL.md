---
name: unstick
description: >-
  Rescues a long-running T3 Code thread that went sideways. A fresh agent (this
  one) reads the stuck thread from a screenshot, link or thread id, works out
  why it is stuck, rewrites its instructions, and sends them back to it. Use on
  "/unstick", "this thread is stuck", "it's going in circles", "fix this
  thread", or a pasted screenshot of a thread gone wrong. Not for a job that
  failed six tries (use /consultant). Say "dry run" to see the rewrite without
  sending it.
---

# Unstick

Status: implemented

When a long thread goes sideways, more messages inside it rarely help: it keeps defending its own wrong turn. A fresh agent with clean context sees the problem faster. This chat is that fresh agent. Gabriel pastes a screenshot or a link into a new thread and types `/unstick`.

## 1. Read the stuck thread

- **Thread id or link given:** `t3_thread_read` it. Read the first message (the original instructions) with `afterPosition: -1`, then the last 20 messages.
- **Only a screenshot:** read the screenshot, then find the thread with `t3_thread_search` using its title or a distinctive phrase. Not found: work from the screenshot alone and say so.

## 2. Say why it is stuck

One line, picked from what the thread shows, with the message that proves it:

- **Loop:** the same fix tried again and again.
- **Wrong premise:** every try assumes something false.
- **Missing fact:** it needs a file, login, or answer it does not have.
- **Scope creep:** it drifted off the goal.
- **Waiting:** it is blocked on a question or a permission nobody answered.

If none fits because the thread finished or is making real progress, say so with the message that shows it, send nothing, and stop.

Waiting on an approval or a question is not stuck instructions: answer it from the thread's original goal, or put the question to Gabriel on a card if only he can answer.

## 3. Rewrite the instructions

Write the new instructions as if starting the job today, at most 15 lines:

- The goal, in one sentence, and the check that proves it done.
- What is already done and stays.
- What to stop doing, and why (the loop or premise from step 2).
- The next concrete step.
- What not to retry.

## 4. Send them

- **Dry run:** show the diagnosis and the rewrite, send nothing, and stop.
- **Thread found:** `t3_thread_send` with the rewrite. Use `mode: "restart"` if it is mid-turn in the loop, so the bad turn stops; `mode: "auto"` if it is idle. Read the thread again to confirm it took the new instructions.
- **The thread itself is the blocker** (its tools or sign-ins cannot reach what the job needs, so a restart would hit the same wall): start a new thread with the rewrite instead (`t3_thread_launch`, same project), and say so.
- **Thread on another machine or not found:** give Gabriel the rewrite as one copy-ready block to paste there.

## 5. Reply

One line: why it was stuck, and that the new instructions are in (with the thread's link). Then settle this chat.
