---
name: overnight
description: >-
  Queues one ambitious /poteto-mode build to run unattended in its own T3 Code
  thread while Gabriel sleeps, and schedules a plain-English morning report on
  what landed, the proof, and anything that needs him. Use on "/overnight",
  "run this overnight", "build this while I sleep", "let it cook tonight" or
  "kick this off before bed". Say "dry run" to see the kickoff and schedule
  without starting anything.
---

# Overnight

Status: implemented

Before bed, Gabriel names one build that feels too big for one night. A fresh thread builds it with `/poteto-mode` and does not stop to ask. A morning report tells him what happened. One build per night: two overnight builds in the same repo fight over the same files.

## 1. Pin down the build

From his words, write three lines. Ask only if the build itself is unclear, as one card.

- **What:** the build in one sentence.
- **Where:** the project folder or repo. No project means a scratch thread.
- **Done when:** a check anyone can rerun in the morning (tests pass, the page loads and shows X, the change is merged and the live check passes). "Looks good" is not a check.

## 2. Write the kickoff

Write it to `<scratchpad>/overnight-kickoff.md`:

```markdown
/poteto-mode <What>. Run until done: this is an Autonomous run. Gabriel is asleep, so do not ask him anything; decide anything that can be undone and note why.

Exit condition: <Done when>.

Land only through the project's release skill. The Always-pause list still holds: no deploy outside release, no deleted data, no force-push, no message to anyone outside this run. If you reach one of those, stop there and write what is waiting.

Finish with a short report: what landed (links), the proof for the exit condition, what was dropped, and anything only Gabriel can do.
```

## 3. Start the thread

- **Dry run:** show the kickoff, the thread settings and the morning-report schedule below, start nothing, and stop.
- Otherwise call `t3_thread_launch`:
  - `title`: `overnight: <short name>`
  - `message`: the kickoff text
  - `projectId`: the project's T3 id (`t3_project_list`), or `scratch: true` with no project
  - `workspaceStrategy`: `{type: "worktree", baseRef: "origin/<default branch>", startFromOrigin: true}` for a repo, so the build has its own checkout and Gabriel's working copy is untouched
  - `runtimeMode`: `full-access`, since nobody is awake to approve steps
  - `modelSelection`: the Coordinator row in `../poteto-mode/models.md`
- Read the thread once (`t3_thread_read`) to confirm it started. A start error is fixed now, not discovered in the morning.

## 4. Schedule the morning report

Call `schedule_task` with `schedule: {type: "once", runAt: "<tomorrow 07:00, his time zone, ISO with offset>"}`, `title: "overnight report: <short name>"`, `bindToCurrentThread: true`, and this prompt:

```markdown
Read the overnight thread <thread id> with t3_thread_read. Write Gabriel a morning report in plain English, at most 8 lines: one line saying done or not done, what landed with links, the proof the exit condition holds (rerun the check yourself, do not trust the thread's word), what failed or was dropped, and anything only he can do as one button card. If the thread is still running, say so and say how far it got.
```

Use a different time only if he gave one.

## 5. Reply

One line: the thread link, the report time, and the exit condition. Then settle this chat: the morning report is the next thing he hears.

The Mac must stay awake. Its sleep setting is already "never", so there is nothing to change; if `pmset -g | grep ' sleep'` shows a number other than 0, say so in the reply.
