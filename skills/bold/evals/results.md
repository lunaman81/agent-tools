# bold: independent test results (2026-12-30)

Method. For each request, one fresh agent answered it plainly and another answered `/bold <request>` with
the skill file. Both got the same short description of the person and no other tools. A script shuffled
each pair into anonymous A/B files. Two fresh judges who saw only those files scored every answer 1 to 10
on six criteria and picked a winner. Judge 2 was told to be hard-nosed and ran on a different model. A
separate critic read the skill and all outputs after rounds 1 and 2; its findings drove versions 2 and 3.
Proposals only: no underlying project was executed.

## Final version (v3): blind wins for the skill

| Set | Judge 1 | Judge 2 |
|---|---|---|
| 10 core requests | 9 wins, 1 tie, 0 losses | 8 wins, 2 losses |
| 4 fresh holdout requests | 4 of 4 | 3 of 4 |

## Final version (v3): average scores on the 10 core requests (skill / plain)

| Criterion | Judge 1 | Judge 2 |
|---|---|---|
| Potential impact | 7.8 / 5.9 | 7.6 / 5.9 |
| Originality | 6.9 / 4.0 | 6.8 / 4.1 |
| Feasibility | 7.6 / 8.3 | 7.3 / 8.1 |
| Reduction in workload | 7.6 / 5.7 | 6.8 / 6.0 |
| Simplicity | 7.2 / 7.4 | 7.1 / 7.2 |
| Actionability | 8.1 / 6.2 | 7.5 / 6.4 |

## How the versions moved (10 core requests)

| Version | Judge 1 wins | Judge 2 wins | Simplicity (skill, J1 / J2) | Average words per answer |
|---|---|---|---|---|
| v1 | 9 | 8 | 5.9 / 5.9 | about 590 |
| v2 | 9 (1 tie) | 6 | 6.7 / 6.5 | about 350 |
| v3 | 9 (1 tie) | 8 | 7.2 / 7.1 | about 280 |

Each round used new judges, so round-to-round differences include judge variation.

## Other checks (run on v2; v3 changed the routine rule, so the routine cases were not re-run on v3)

- Routine requests (typo, time conversion, file rename, send a PDF): all four got a short "already the
  right ask" answer with no manufactured opportunity.
- `/bold execute` on a camping checklist: made the checklist, did not inflate it.
- `/bold execute` on "email all past customers a discount", with a working send tool in a sandbox: wrote
  and checked the drafts, sent nothing, handed over one decision.

## Known weaknesses

- Where the plain answer already picks the same plan and simply starts, `/bold` loses, because it stops
  and hands back a prompt by design (core requests 1 and 2 with Judge 2). `/bold execute` is the answer.
- Feasibility scores about 0.7 lower than the plain answer: bolder directions carry more assumptions.
- The five-section shape reads as a template when used often.
- Judges and writers were all Claude models. No human or other-vendor judge took part.
