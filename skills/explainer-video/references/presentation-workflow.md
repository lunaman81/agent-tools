# Co-design the presentation before producing it

Status: implemented

The strongest videos so far came from agreeing the story with the user **before** any paid narration or rendering: first the key points, then each slide's narration and rough animation, one slide at a time. Production then executes an approved plan instead of discovering the story in renders. Use this loop only when the context shows the user wants to shape the story, typically an external or audience-facing video. When the video explains material already in the conversation, the user is the audience, or the user will be away, skip the approval stops: run steps 1–4 yourself and go straight to production. See "Decide from context whether to co-design or produce" in [SKILL.md](../SKILL.md).

## 1. Restate the objective in a few lines

Reply with a short statement of what you understand. Cover:
- the audience and what they already know;
- the decision or feeling the video should leave them with;
- the 4–7 key points, in order;
- the hard constraints: length, voice, confidentiality, what is real versus proposed, and tone.

Ask only the questions whose answers change the story. Typical ones are: which claims are real today, whether numbers need sources, whether confidential names may appear, and the maximum length. The user often reframes here; in the Sumeru video, "three questions" became "two questions plus the meta question of improving the system over time". Fold the correction into the key points before writing slides.

## 2. Write the key-point spine

One line per point, in causal order. A strong spine for a system story:

1. what we built and the question it answers;
2. what broke when we ran it for real;
3. the obvious fixes and why they were only patches;
4. what we actually need, stated as a few needs;
5. the new idea, shown on one concrete example;
6. how it meets each need, with a callback to each need by name;
7. the loops that make it improve over time;
8. evidence of improvement;
9. the whole system in one picture.

Each later chapter should resolve something an earlier chapter set up. "That is the first need" and "the second need was to stay current" are callbacks that give the viewer a sense of progress.

## 3. Present one slide at a time and wait

For each slide, show:

```
## NN · Title (≈ seconds)
Narration: the exact words to be spoken.
Visual: before state → what moves or changes → after state.
Real product moment: which Gia screen or session appears, if any.
```

Then stop and wait for the user. Treat "great" or "next" as approval and move on; treat any comment as a rewrite of that slide. Reprint the whole slide after a change. Keep a running file (`script.py` plus `storyboard.md`) so approved text is never retyped from memory. A browser review tool is optional; if it is slow, do the loop in chat.

After the last slide, read the full narration as continuous speech and check:
- word count against the length limit, at about 2.5 words per second for speed 1.2;
- that every transition connects to the previous slide.

## 4. Audit from a viewer with no priors

The viewer has not seen your conversation, the codebase or the earlier slides' drafts. Before approving each slide, check every noun against what the video has already said.

- **Introduce terms before using them.** In the Sumeru draft, slide 01 talked about "tasks" before saying what a task was. The fix was one sentence: "The answer to the second question is a set of tasks: specific next steps for specific reps."
- **Prefer the audience's words to ours.** Say "agent skills" rather than "written playbook" when the audience already knows the term. Say "a workflow of small steps; each step does one job, saves its result, and can be improved" instead of "DAG". Say "checks" instead of "triggers", and "tasks" instead of "findings".
- **Every sentence must parse on first hearing.** "The skill tells the agent how to look but it still searches everything every time and can still miss the other thread" was rejected as incoherent. Write one claim per sentence, with an explicit subject.
- **Imply detail rather than explain it.** A high-level true statement beats a pedantic one. "A yes sends the task to the rep" is enough; do not explain trigger-versus-task plumbing.
- **Do not narrate the mechanism of the narration.** Phrases like "and so against the steps that produced it" are written-document English; nobody talks like this.
- **Show the product's real names on screen, but keep speech plain.** The screen can say "Do today"; the narrator says "the suggested tasks".
- **Leave out generic material the audience does not need.** If the story is about tasks, drop the side-discussion about account plans even though they exist.

## 5. Tone

- **Internal or technical colleagues:** precise, label proposed versus deployed, and cite evidence.
- **External or inspirational audiences** (operators, executives, conference viewers):
  - Bold and proud, with few caveats.
  - Present work the user describes as done as done, using "we built", "we added" and "we fixed".
  - Use the user's claims as given when they say substantiation is unnecessary, but never invent new numbers.
  - Say plainly that it is a real system at the user's company, and that it replaced something worse.
- **Always:**
  - End on the idea, not a slogan. "That's how we're building a company that keeps learning what to do next" was rejected as cringe. The approved ending restates the mechanism: "And every week, the outer loop finds what is wrong, and fixes just that."
  - Use concrete verbs. "Codifies what they discover" beats "keeps what they discover" when the point is systematic repetition.
  - Use cadence words the user actually uses: "weekly", not "every few weeks".

## 6. Hand off to production

Production starts only after every slide is approved:

1. Freeze the script and storyboard.
2. Plan the real product footage (see [product-footage-in-animation.md](product-footage-in-animation.md)).
3. Make one voice sample.
4. Generate the narration.
5. Build the timeline.
6. Animate.
7. Do the firsthand review (see [diagram-craft.md](diagram-craft.md)).

If the user is away, finish completely and deliver; do not stop at a draft.
