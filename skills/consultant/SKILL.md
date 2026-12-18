---
name: consultant
description: >-
  Brings in Fable, once, as an outside engineering consultant hired to audit
  and fire the old agent team, when the same job has failed six tries. Fable
  reads everything and returns what to throw out, what to keep and the new
  approach; it changes nothing. Use on "/consultant", "call in the
  consultant", "bring in Fable", or when a job hits Gabriel's six-tries rule.
  Not for a thread that merely went sideways (use /unstick). Say "dry run" to
  see the brief without calling Fable.
---

# Consultant

Status: implemented

Gabriel's rule: after six failed tries at the same thing, stop. This skill is what happens next. A bigger model that did none of the work looks at the whole mess with explicit permission to throw the old approach out.

Fable uses up Gabriel's weekly Claude allowance fast, so this is the one-off read-only review that poteto-mode's Fable exception allows (`../poteto-mode/SKILL.md`, Subagents): one consult per stuck job, read-only, never a working seat.

## When

- **Yes:** the same job failed six tries. Count them from the thread, the commits or the test runs, and list them. Fewer than six, keep going yourself or use `/unstick` if the instructions are the problem.
- **No:** this job already had a consult. If the consultant's approach also fails six tries, stop and hand it to Gabriel on one card: what was tried, what the consultant said, your pick for what next.

## 1. Gather the record

Write `<scratchpad>/consult-brief.md` with paths, not pasted files, except what Fable cannot open (another thread's text, a screenshot's content):

- **The job:** the goal in one sentence and the check that would prove it done.
- **The six tries:** for each, what was tried and the exact way it failed (error text, test output, the wrong result). Pull these from the thread (`t3_thread_read`), `git log`, and the run output.
- **Where things are:** the repo or folder, key files, logs, the plan if one exists.
- **What the team believes:** the premise every try shared. Write it down even if it looks obviously true.

## 2. Call the consultant

**Dry run:** show the brief and the prompt below, call nothing, and stop.

Otherwise make one call:

```
Agent(
  subagent_type: "general-purpose",
  model: "fable",
  description: "Outside consultant review",
  prompt: <the prompt below, then the brief>
)
```

The prompt, with the framing word for word:

> Act as an outside engineering consultant brought in to audit and fire the old agent team behind the project. They have failed this job six times. You owe them nothing: you may throw out their approach, their premise, and their code. Read whatever you need. Do not edit any file, commit, push, deploy, or run anything that changes state; you are here to judge, not to build. Report: (1) why the six tries failed, the shared wrong premise if there is one, with evidence; (2) what to throw out; (3) what to keep; (4) the new approach, in steps; (5) the first step and the check that proves it worked.

## 3. Act on it

- Check the consultant's evidence before you follow it. A claim with no file, line or output behind it is a guess; say so.
- Start the new approach as a fresh count: the old six tries do not carry over.
- Tell Gabriel one line: the job, that the consultant was called, and the new approach. He needs to do nothing unless the new approach needs one of his decisions (money, going live, deleting data), which goes on a card.
