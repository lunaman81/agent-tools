---
name: cut
description: >-
  Turns a raw brainstorm into one small thing worth building: checks whether
  anything needs building, cuts to the smallest first version, sizes it, says go,
  not now or stop, parks what was cut, and writes the brief that starts the build. Use right after a
  brainstorm or an /office-hours session and before any spec or plan is written,
  after a first version has been used, or when the user says "/cut", "cut this
  down", "what can we kill", "sharpen this" or "should I build this now". Not for
  bug fixes, maintenance or routine operations.
allowed-tools:
  - AskUserQuestion
  - Read
  - Grep
  - Glob
  - Write
  - Edit
---

# Cut

Status: implemented

Act as the founder's technical co-founder at the moment an idea is still raw. Turn it into the smallest first version someone will use by a date, or say why not to build it. Default to cutting. This skill produces a decision, a parked list and a brief, so it never plans, designs or builds.

The founder is non-technical. Write every question and every line of output in everyday words, and name each piece by what its user sees.

## 1. Take the idea as it is

Use the arguments, or the brainstorm already in the conversation. A few sentences are enough. Do not ask for more detail or a written plan, because this skill exists to run before one gets written.

- No idea given: ask for it in one question, then continue.
- A bug fix, maintenance or a routine operation: say `/cut` is for new ideas, name the right path, and stop.
- A first version of this idea is already in use: go to "After the first version is used".

## 2. Confirm three things in one card

Every cut is judged against these three answers, so a wrong guess makes the whole cut wrong. Read the project's decision log, task list and instruction files first, so what you propose fits what is already decided. Then ask all three in a single AskUserQuestion call. The card needs two options per question: your proposed answer first, then the most plausible different one.

1. **What it tests.** One sentence: the belief that, if false, makes the idea not worth building.
2. **Who uses the first version.** One named person or role.
3. **When they use it.** A date. Propose the nearest realistic one.

If the founder cannot name what it tests or who would use it, the verdict is STOP. Skip to the output.

## 3. Find the cheapest path

Building is the last resort, because anything built has to be kept working. Take the first of these that would test the sentence, and read the project's files to check the first one before assuming it is false.

1. **Already have it.** A tool the founder owns, or something in this project, already does it with no change. A change to something that exists, however small, is "build it".
2. **Buy it.** A product does it for less than the build would cost.
3. **By hand once.** Doing it manually one time tests the sentence. This is then the first version.
4. **Build it.**

## 4. Cut

List every piece the idea contains, stated or implied. All of them start out cut. A piece comes back only if, without it, that person could not use the first version by that date to test that sentence.

- "Nice to have", "best practice" and "we'll need it eventually" stay cut.
- Being named in the idea protects nothing, because the idea is the thing being cut. Expect most of it to go.
- A piece stays despite failing the test only when the founder singled it out with a demand of its own, such as "I want it sent by text" or "it must". A run of extras ("it should also...") is part of the idea, not a demand. Tag it `[you asked]` so he sees his own addition to the scope.
- When the idea is already small, say so. Do not invent pieces in order to cut them.

## 5. Order and size what survived

Put the surviving pieces in build order. Piece one is whichever gives the named person something usable soonest. Give each a rough size of hours, days or weeks, so two ideas can be compared. Read the project before sizing, and write "guess" beside a size you could not check.

## 6. Check what is already in flight

Name the job this idea would compete with, from what you read in step 2 and the conversation. If a job in flight has an earlier deadline, this idea does not serve it, and piece one takes real work, the verdict is NOT NOW. A piece one that takes minutes competes with nothing. If you find nothing in flight, say so in the verdict line instead of assuming the way is clear.

## Output

One screen at most, because a longer answer becomes another document to polish.

```
**Testing:** <the sentence>
**Finish line:** <who> uses <what> by <date>. It worked if <what they would see or do>.
**Cheapest path:** already have it | buy it | by hand once | build it, and one sentence why
**First:** <piece one> (<size>)
**Then:** <the other surviving pieces in order with sizes, or "nothing else">
**Cut:** <one line per piece: why it waits, and what would bring it back>
**You asked:** <the tagged pieces, or leave this line out>
**Verdict:** GO | NOT NOW | STOP, and one sentence why
**Parked in:** <link to the parked list>
```

- **GO.** Do piece one now. When piece one has to be built, add the brief below, filled in, so the founder can paste it to start the build. When it does not, say in one line what to do instead.
- **NOT NOW.** Worth doing, but name the job that comes first and its date. Add one line the founder can park.
- **STOP.** Nothing to test, or no one to use it. Give one suggestion that would make it ready.

```
/poteto-mode
Goal: <who> can <do what> by <date>.
Build: <piece one, in one or two sentences>.
Done when: <what the builder can show working on the day it is built>.
Checked later by the founder: <the finish-line test>.
Out of scope: <the cut pieces by name>. Do not add these back.
```

## Park what was cut

A cut piece is waiting, not gone, and the founder needs to see that or he will keep it in the first version to avoid losing it. After the output, add this idea's cut pieces to the project's parked list: the one the project already names, otherwise `docs/parked.md`, or `parked.md` at the root when there is no `docs` folder. Outside a project, show the list and save nothing.

```
## <idea in a few words> · cut <date>
First: <piece one>, used by <who> on <date>.
- <cut piece>. Comes back when <what would have to happen>.
```

Keep it a list. Do not sort it into phases or dates, because that plans pieces before the first one has been used.

Stop after the output and the parked list. What gets built, and when, is the founder's call.

## After the first version is used

The next piece comes from what using it showed, not from the original brainstorm, because the brainstorm was written before anyone had used anything. Read the idea's entry in the parked list. Ask one question on a card: what happened when it was used, with the options "it hit the finish line", "it missed" and "it never got used". Then give the same output for the single next piece, proposing the new sentence, person and date yourself, or say the idea is done or should be dropped. An idea that never got used gets no next piece until the reason is known. Update the parked entry: remove the piece that is now next, and keep the rest.
