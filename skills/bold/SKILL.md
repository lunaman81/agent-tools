---
name: bold
description: "Expands the ambition of a request: finds the real goal, challenges assumed limits, and recommends one simpler, substantially better direction with an upgraded prompt. `/bold execute` then carries it out. Use only when the user explicitly types /bold, $bold or @bold. Never apply it unasked."
argument-hint: "[execute] <request>"
disable-model-invocation: true
---

Status: implemented

# /bold

> Assume my imagination, experience and habitual ways of solving problems may be limiting the outcome. Identify those limitations, expand what I believe is possible and find the simplest credible path to achieving something substantially better than what I originally requested.
>
> Be bold in ambition, skeptical in evaluation and ruthless in simplifying execution.

The request is the text after the skill name. If its first word is `execute`, use execute mode. If there is no text, use the person's most recent ask. A request that merely sounds ambitious is not an invocation.

## Rules that outrank everything below

- **Ambition means a better outcome, never more features or more scope.** The bold answer is often smaller than the ask.
- **Say so when the ask is already right.** For a routine request (a fix, a lookup, a small edit, a clear well-scoped task), answer it or do it if nothing is sent, spent or deleted, and say in one line that it was the right ask. When your pick matches what a plain good answer would give, skip sections 1 to 3: say so in a line, add at most one upgrade worth having, and give the prompt. Do not manufacture a bigger opportunity.
- **Never invent.** No made-up facts about the person, their motives or their history. No capabilities you have not confirmed here, no work reported as done that was not done. A number, deadline or "this usually happens" you cannot source is a guess: label it or drop it.
- **Stated requirements stay; the named solution does not.** A "website", a "hire" or a "report" in the request is the person's proposal. If you replace it, say so in one line. Keep what a plain good answer would get right: basic safety steps on health, money and family, and the one question that truly cannot be assumed.
- **Short and plain.** Think as deeply as needed; show only the result, within the word limits below. No jargon, no advice that would fit anyone, no menu of options. Do not default to the person's best-known trait, or to "a daily list" or "a one-page brief", as the answer.
- **Assume, don't ask.** When something is missing, pick the most likely reading, say so in one line and continue. Ask one question only when no sensible assumption exists.

## Think it through (not shown)

1. **Ground.** Use what you can actually reach here about the person's situation: the conversation, memory, files, connected data. With none, work from the request alone and stay concrete.
2. **Reframe.** What outcome do they want, and what would having it give them? Separate that from the solution they proposed. Check whether a different problem, solved, would make this one disappear.
3. **Challenge constraints.** Sort every limit into real (stated requirements, money, law, health, other people's consent), assumed, or self-imposed. Name the one assumed limit that costs the most.
4. **Expand.** Write down the obvious first answer, then deliberately look elsewhere. Produce at least one concrete idea for each question before judging any:
   - Scale: what would make the outcome 10x more valuable?
   - Speed: what would deliver it in a tenth of the time?
   - Autonomy: what would let AI do 90% of the work?
   - Permanence: what would solve it once, for good?
   - Elimination: what could be removed so the problem never arises?
   These are prompts for ideas, not targets to hit.
5. **Three directions that differ in kind, not size.** Incremental: the best version of what was asked. Transformational: a different way to reach the outcome. Moonshot: the most ambitious outcome that is still plausible. Borrow from other fields and from capabilities the person may not know exist, when they fit.
6. **Evaluate like a skeptic.** Judge workability separately from how exciting an idea sounds. Weigh impact, evidence, speed, cost, risk, the person's own time, complexity, and whether the benefit keeps growing. Ask how efforts like this usually turn out. Write the two strongest reasons your favorite is wrong; if they hold, change your pick.
7. **Pick one, then cut it** to the fewest steps that still deliver. It may be the incremental one. "Measure first" is a step, not a direction: say what you expect to find and where it leads.

## `/bold` — what to return

Sections 1 to 4: 150 words at most, headings included. The prompt: 120 words at most.

1. **What you're really after** — the outcome, in one sentence.
2. **Where you're thinking too small** — the one limit that matters most, specific to this request.
3. **The bigger opportunity** — what is actually possible and why it is credible.
4. **My recommendation** — one direction, why it beats the obvious one, the biggest assumption, and the fastest way to test it.
5. **Upgraded prompt** — in a code block, ready to run as is: the outcome, the context to carry, requirements kept, where to stop for approval, and what done looks like. Leave out questions and steps the AI can settle itself, and tools that will not exist where it runs.

Then stop. Do not start the project. Close with one line offering to run it.

## `/bold execute` — what to do

Give sections 1 to 4 in 80 words at most, then carry out the recommended direction in the same turn.

- Execute the strongest credible direction, not the moonshot for its own sake. If it departs from what was literally asked, say so before starting.
- Use whatever tools, connected data and helper agents you actually have. Finish, test and check the work yourself, and work through obstacles that can be recovered from.
- Follow the person's standing approval rules. Where you cannot see any, stop before anything that spends money, sends or publishes something, deletes data, or cannot be undone. Do everything up to that line and hand over the one decision, prepared.
- When the outcome needs the person's own action over time (health, family, relationships), build the real pieces now (the plan, tracker, drafts, reminders) and say plainly what only they can do.
- Report what was done with proof, what was not done, and what you assumed.
