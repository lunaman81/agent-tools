# pstack deviations

Status: implemented

The per-file record of how the global pstack skills in `~/agent-tools` differ from upstream, read
when replaying an upstream change onto an `adapted` row. The rules that apply everywhere and the
list of upstream files not adopted are in [SKILL.md](../SKILL.md). Project-specific adaptations
live in each project's companion skills, per [companions.md](../../poteto-mode/companions.md).

## Resolved questions

- Codex project roles in `.codex/config.toml` load only in a trusted project; the brief line
  "read poteto-mode first" covers untrusted checkouts.
- `/loop` is Claude Code's; long runs keep an Opus coordinator, which drives Codex workers through T3 Code threads.
- MCP-backed `reflect` lanes run on Opus because Datadog and Atlassian MCPs are configured
  only for Claude Code. `why` reaches them from Codex through a one-shot `claude -p`.
- `orchestrate` is model-invocable; `poteto-mode` and the principle leaves are not.
- Separate Before Serializing keeps upstream's lock allowance. A project's stricter rule for
  persisted rows belongs in its **coding-standards** skill.

- Codex ignores `disable-model-invocation`, so `poteto-mode` and every `principle-*` leaf also
  carry `agents/openai.yaml` with `policy.allow_implicit_invocation: false`.
- Judges and verifiers never share a model with the work they judge: `arena`'s cross-judge is a
  model no candidate ran on (sol for the default Fable, Opus and astra runners), and Eval reserves that
  model before fanning out. Upstream picks the judge only by the parent's family.
- `reflect` MCP roles run on Claude: native subagents from a Claude caller, one-shot
  `claude -p` from a Codex caller.
- `interrogate` adversaries check out the scope's exact head in their workspace checkout.
- (Superseded 2026-11-15 by pstack `bf0c7cd`, which deleted `why/references/`: the
  `synthesizer-prompt.md` example-link fix and the open "You MUST follow" prompt-audit finding
  on that file have no file left to apply to.)

- `models.md` has one Eligibility rule for every reviewer, verifier, judge and panelist: never a
  model that wrote the work; when no model remains, stop and report.
- Codex transcripts are read from `${CODEX_HOME:-~/.codex}/sessions/`, so a non-default
  `CODEX_HOME` is honoured.
- `reflect` routes skill edits through create-skill's Skill Creation Workflow and the Eval
  playbook, since create-skill has no draft/test or description-optimization loop.

- `arena` repo-editing candidates start from the caller's head SHA plus its uncommitted diff,
  as `interrogate` adversaries do, since a new workspace checkout starts from the default branch.
- Panel skills cite `models.md`'s Eligibility rule and never name a replacement model.
- `orchestrate` gives only the landing child the `release` line; candidates, merged swarm
  workers and adversaries are told not to push, open a PR or deploy.

## Per-file deviations

### poteto-mode core

Files: `skills/poteto-mode/{SKILL.md,models.md,companions.md,LICENSE-pstack}`, `agents/poteto-agent.md`, `agents/poteto-agent.toml`, `agents/poteto-agent.agy.md`.

#### Deviations in SKILL.md

| # | Upstream | Ours | Reason |
|---|---|---|---|
| 1 | frontmatter `icon`, `color` | removed; `Status: implemented` + provenance line added | decided (+ every skill here carries a Status line) |
| 2 | "Bundled skills live at `../<name>/SKILL.md`… absolute path in every `poteto-agent` prompt" | "Run another skill by name: invoke it, or when the harness refuses… `Read` `~/.agents/skills/<name>/SKILL.md`" | inferred (Claude adapter: Skill tool refuses `disable-model-invocation` skills) |
| 3 | PR `## Why` | "open each commit message with it" | decided |
| 4 | `AskQuestion` | `AskUserQuestion` | decided |
| 5 | create-skill "(Cursor's built-in…)" | parenthetical dropped | inferred (we vendor it) |
| 6 | technical-writing "PR descriptions" | dropped from list | inferred (no PRs) |
| 7 | Before commit → `deslop` | → check diff against the project's **coding-standards** skill | decided |
| 8 | Before review → `no-comments` | removed | decided |
| 9 | Shipping UI/IDE/CLI → control-ui/control-cli | → the project's **verify** skill | inferred |
| 10 | Babysit trigger (PR status) | deploy-status request → the project's **release** skill's CI and production verification, plus correct-CI-run rule | inferred + decided rule |
| 11 | Shipping trigger | → the project's **release** skill; "Green CI is not verified" | inferred |
| 12 | Bugbot / security review skeptical posture | → `release` reviewer skeptical posture + "block only on a problem you can show" | inferred + decided rule |
| 13 | broken skill "in its own PR" | trigger dropped, as upstream dropped it | superseded (2026-11-18) |
| 14 | show-me-your-work trigger | upstream's short "Long or unattended work" trigger; "converge" still routes through Autonomy | superseded (2026-11-18) |
| 15 | (none) | Operating context subsection, filled from the project's **project-context** skill or the contract's default | decided (2026-11-06) |
| 16 | index leaf naming rule | + a sentence naming the leaf's path | inferred |
| 17 | Sequence Work entry "commits and PRs" | "commits" | inferred |
| 18 | Autonomy / Subagents | per decisions log; the Comments section is gone, as upstream removed it, and comment policy stays with the project's **coding-standards** skill | decided (2026-11-18) |
| 19 | Subagents "Transport" paragraph | two tiers: same harness → native subagent; everything else → a T3 Code thread (upstream's Project worker), one-offs via `--wait` | decided (2026-11-18) |
| 20 | "dev server, a simulator, or a babysit watcher" | upstream's short Fresh-subagents text, taken | superseded (2026-11-18) |
| 21 | Reply: PR link line | dropped, as upstream dropped it; upstream's one-paragraph reply rule taken | superseded (2026-11-18) |
| 22 | (none) | task-runner conventions come from the project's **project-context** skill | decided (2026-11-06) |
| 23 | Playbooks: figure-it-out paragraph | taken: large, cross-cutting, unattended or no-fit work → **figure-it-out**; the `skip: <reason>` line kept | decided (2026-11-18) |
| 24 | Playbook list | upstream's one-line list minus Runtime/Trace forensics, Babysit, Shipping, Autopilot-full/-stack, Multi-phase plan, Worktree cleanup, Opening a PR; "release ends every code playbook" kept | decided |
| 25 | Orchestrate entry | removed with the Orchestrate playbook, as upstream removed it | decided (2026-11-18) |
| 26 | Session pickup "cloud-agent URL" | "a T3 Code thread" | inferred |
| 27 | Pause safely "a Cursor restart" | "a harness restart" | inferred |
| 28 | (none) | provenance line points to the **update-poteto-skills** skill | decided (2026-11-03) |
| 29 | Shipping trigger "land or ship" | "land, ship, or deploy", through the **release** slot's production verification | decided (2026-11-05) |
| 30 | Autonomy: landing is not a pause point | + a failure inside `release` is work to diagnose and retry; hand back only for Always-pause or a `release` stop | decided (2026-11-05) |
| 31 | "Starting any agent, whether a Task subagent or a Project worker" | "whether a native subagent or a T3 Code thread"; PR `## Why` → commit message | platform |
| 32 | Task defaults, `-fast` slugs, Gemini caps, slug-rejection chain, `# defaults: 3` | models from `models.md`; Fable exception and xhigh cap kept; a failed model → the role's next eligible model | platform + decided (2026-11-18, Q1) |
| 33 | Triggers: deslop, no-comments, control skills, Babysit/Shipping, bot reviews | coding-standards, verify, release, "Reviewer comments → judge each on its merits" | inferred (rows 7-12 in short form) |
| 34 | (none) | Non-negotiable: a finished plan is reviewed before implementation by a model excluded under `models.md` Eligibility (it wrote none of the plan), for gaps, missing invariants and over-building, then tightened | decided (2026-12-18, Gabriel's agent-hacks pick R2, from Matt Van Horn's "a different model reviewing every plan"; placed in SKILL.md so Feature, Bug fix and unattended runs all get it) |

Inferred count: 14 (#2, 5, 6, 9, 10, 11, 12, 13, 14, 16, 17, 20, 26, 27).

#### Codex role verification

Verified 2026-10-28 with codex-cli 0.163.0. A throwaway trusted git repo with `.codex/config.toml` `[agents.poteto-probe] description=… config_file="agents/poteto-probe.toml"` listed `poteto-probe` (with its description) alongside `default`, `explorer`, `worker` as spawnable `agent_type`s. `config_file` resolves relative to `.codex/`. Project config loads only when the project is trusted (`-c projects."<path>".trust_level="trusted"` in the probe).

### Playbooks

Source: cursor/plugins@c742dd6 `pstack/skills/poteto-mode/playbooks/`.
Not adopted: runtime-forensics, trace-forensics, babysit, shipping, opening-a-pr, autopilot-full, autopilot-stack, multi-phase-plan, worktree-cleanup. Orchestrate was adopted, then deleted with upstream on 2026-11-18.

#### Applied everywhere (decided)
- "Run **Opening a PR**" -> "Run the project's **release** skill". "Cite the measurement in the PR" -> "in the commit message". Investigation "No PR, no babysit" -> "No commit, no `release`".
- "your configured <x> model (default `grok-4.7-xhigh-fast`)" -> "the `<x>` model in `models.md`". Role labels used: `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `hardest tasks`, `arena cross-judge pool`, `orchestration`. `models.md` defines these exact labels (+ `orchestration`, which upstream lacks).
- "reasoning level and fast or standard speed" -> "effort" (fast mode dropped).
- "matching control skill / control-ui / control-cli" -> the project's **verify** skill.
- "worktree" for parallel writers -> a checkout from the project's **workspace** skill, per the **orchestrate** skill (hillclimb step 5, visual-parity step 3).
- Cursor `/loop` -> `/loop` (Claude Code built-in skill of the same name).
- `AskQuestion` -> `AskUserQuestion`.

#### Per-file deviations
- bug-fix 4 (inferred): added a step that runs the project's check and test tasks for the owning package. Same in feature 5.
- bug-fix 3 (decided, role map): added "A fix that meets the `hardest tasks` bar goes to that line's model instead." feature 4: "Difficult feature work goes to the `hardest tasks` model instead."
- bug-fix 5 (inferred): upstream "See the `tdd` skill… Skip it when the test would be expensive, integration-heavy, or unclear." -> start from a test that reproduces the defect. Reason: `tdd` not adopted. OPEN: adopt `tdd`, or keep the skip clause?
- refactoring intro: upstream's "Large or cross-cutting structural work belongs to the **figure-it-out** skill." taken (2026-11-18).
- refactoring 5 (inferred, one source of truth): "No compatibility shims, no parallel old-and-new paths" + ", unless live state or a deployed consumer requires them", per the project's **coding-standards** skill.
- prototype 3 (inferred, one-off scripts rule): added "Never commit it."
- authoring-a-skill 1 (decided): dropped "(Cursor's built-in…)"; create-skill is ours. 2 (inferred): added the `Status:` line and the project's checks.
- authoring-a-skill closing paragraph (decided 2026-11-15): upstream "Tell it to do the thing and skip the reason. Explain only when the rule is confusing without one." -> "Tell it to do the thing, and give a constraint its reason in the same sentence, so the agent can apply it to cases the rule doesn't name." Reason: current models follow rules literally and generalize from stated reasons (prompt audit 2026-11-15).
- bug-fix 2, feature 1, hillclimb 1, investigation 1, perf-issue 2, refactoring 1: upstream `bf0c7cd` replaced "run `how`" with "trace"; taken.
- eval 5 (decided, verifier rule): "a different model family" -> "the model step 4 left unused (sol for the default Neon+Opus+astra candidates; updated 2026-12-01 to drop Fable from panels)". eval 4: candidates run as T3 threads or native subagents so step 6 has their transcripts; upstream's dispatch-only agent on `claude-opus-5-5-medium-fast` -> "the Coordinator model at medium effort" (platform).
- eval 6, session-pickup 1 (platform): Cursor `agent-transcripts/` -> Claude `~/.claude/projects/<slug>/<session>.jsonl` (per adapter) and Codex `${CODEX_HOME:-~/.codex}/sessions/<yyyy>/<mm>/<dd>/`; session-pickup adds `t3 thread show` and the writer's workspace checkout.
- autonomous-run 1/2/4 (flow): "all N PRs merged" -> "all N changes landed and verified in production"; "a merge" -> "a deploy"; "own PR" -> "own commit through the project's **release** skill".
- pause-safely (flow): "No PR and no push unless you already had one out" -> no push unless a landing through the project's **release** skill was already in flight; then finish its verification first. Added "converge" to the no-pause list (decided override) and a zero-writes hold for owned T3 workers (decided, orchestrate).
- orchestrate: deleted with upstream (2026-11-18). Program-scale work routes to **figure-it-out**; the T3 mechanics stay in the **orchestrate** skill.

### Principles, typescript-best-practices

Source: cursor/plugins@c742dd6 `pstack/skills`.

#### Principles (24 dirs, verbatim otherwise)

| File | Upstream | Ours | Why |
|---|---|---|---|
| all 24 `principle-*/SKILL.md` | no status line | `Status: implemented` after the H1 | every skill here carries a Status line before the first `## ` |
| principle-outcome-oriented-execution | (guardrail list ends at "full static and runtime verification") | + "Intermediate breakage lives on a branch or isolated checkout, never on the default branch. Each landed commit must pass the project's **release** skill on its own, since landing may deploy." | decided C1 |
| principle-never-block-on-the-human | "Irreversible actions (force-push, delete production data, send external messages) still require confirmation." | "Irreversible actions (the Always-pause list in poteto-mode's Autonomy section) still require confirmation." | decided C2 |
| principle-build-the-lever | "Commit it when the work outlives the session." (short text, 2026-11-18) | one-off lever rule (decision log C2b) | decided |
| principle-sequence-verifiable-units | "Each commit lands on its own." (short text, 2026-11-18) | + "Where a push to the default branch deploys, push the sequence together and let only its green head reach it." | inferred (release review round 3) |

Kept verbatim on purpose: Type System Discipline's short text and its `typescript-best-practices` pointer (2026-11-18).

##### Principle edits weighed during adoption

- **Prove It Works** "Commit [the check artifact] only for large or complex work" sits next to the new Build the Lever one-off rule. Compatible; no edit proposed.

##### Notes

- Upstream principles stay truncated (08bd59b37). Not restored.

#### typescript-best-practices

- Status line added to SKILL.md and `references/patterns.md`.
- Intro: + one sentence saying the project's **coding-standards** skill specializes this guidance for its framework and libraries and wins where they differ. Decided (2026-11-06).
- Examples link: a real markdown link in place of upstream's code span, so link checkers reach it.

Platform check: Claude Code 2.1.287 recognizes skill frontmatter `paths` (found in the binary's field list next to `disable-model-invocation`). Kept verbatim. Open: with `disable-model-invocation: true` the model can't load it on its own, so outside poteto-mode it is reached only through the project's coding-standards skill. Matches "do what poteto does"; flagging in case you want path-triggered loading instead.

### Routed workflow skills

Source: cursor/plugins@c742dd6 pstack/skills. Everything not listed is verbatim (frontmatter incl. `disable-model-invocation: true` kept, per "do what poteto does").

#### Cross-cutting (decided)
- All `pstack-models.mdc` lines + slug defaults + Task-rejection fallback chains -> "the `<role>` role in `poteto-mode/models.md`". Role labels kept verbatim from upstream setup-pstack (`how explorer`, `how explainer`, `why investigators`, `why synthesizer`, `reflect tooling`, `reflect judgment, divergent, synthesizer`, `arena runners`, `arena cross-judge pool`, `swarm workers`, `architect runners`, `interrogate reviewers`). `models.md` defines these exact labels.
- `Task`/`generalPurpose`/`readonly`/`run_in_background`/`environment: "cloud"` and Project workers -> transport rule from poteto-mode Subagents: a native subagent in the same harness, otherwise a T3 Code thread (`--wait` for a one-off reply), a checkout from the project's **workspace** skill for a writer. Decided (2026-11-18).
- "fast or standard speed" dropped (Cursor fast slugs).
- PR body / Opening a PR / "before you merge" -> commit message / land.

#### Per skill
- how (pstack `bf0c7cd`, one file): upstream's one Task `generalPurpose` `readonly: true` subagent -> "one read-only native subagent", so it runs on the caller's model as upstream's does. No `how` roles. Decided (2026-11-15, Q3).
- why (pstack `bf0c7cd`, one file): "commits and PR discussions" -> the commits "with their full messages and, when the history has PR numbers, their PR discussions" (commit messages are the record; no PRs). Added one sentence: other sources come from the session's MCP servers and CLIs, and a Codex caller reaches a Claude-only MCP through a one-shot `claude -p --model opus` (platform: Datadog, Atlassian and Google MCPs exist only in Claude Code). Our earlier why deviations (investigator roster, Claude MCP routing, discovery, code anchor, source playbooks without Slack/Sentry, incident-postmortem edits) went with the files upstream deleted. Decided (2026-11-15, Q1).
- swarm: model line -> `swarm workers` role (+ verifier/reviewer worker must differ from author model); cloud spawn -> transport rule; `cloud_base_branch` -> the worker's checkout checks out the branch.
- arena: runners -> `arena runners` (Neon+Opus+astra; Fable dropped 2026-12-01 due to rapid quota burn); families Gemini (raw `gemini-4-neon` through Antigravity), Claude (`opus`), and OpenAI (`gpt-*` through Codex); failed seat -> another family's runner. Output location: a workspace checkout when editing the repo, else /tmp. Judge -> a model no candidate ran on (sol for the default Neon+Opus+astra runners; Fable allowed only when justified as a single one-off read-only cross-judge), one-shot; long slug-rejection chain dropped.
- architect (pstack `2f87c85`, one file): taken verbatim plus the Status line. The `architect runners` role and the scaffold-lands-with-implementation guardrail went with the long text; **principle-outcome-oriented-execution** still keeps intermediate breakage off the default branch. Decided (2026-11-18, Q4).
- interrogate: "PR description" -> commit messages; reviewers -> `interrogate reviewers` (Neon+Opus+astra; Fable excluded 2026-12-01); worktree -> a workspace checkout; adversaries run as T3 threads in their checkouts (multi-turn, write repros).
- reflect (pstack `2f87c85`, one file, no subagents): taken. Platform: the transcript location for Claude Code and Codex; destination `~/agent-tools/skills/<skill>/` or `<repo>/.agents/skills/<skill>/` for `.cursor/skills`; "Never open a PR or push" -> never commit or push, a project skill lands through **release**, a new global skill needs `install.sh`. The reflect roles are gone from `models.md`. Decided (2026-11-18, Q4).
- show-me-your-work: evidence "PR number" -> "CI run URL"; transcript path -> Claude/Codex paths; cross-model reviewer "another vendor's model" -> "a model other than the one that did the work" (Neon/Opus/sol/astra, or Fable strictly as a single one-off read-only review; matches verifier rule), as a native subagent or a T3 thread with `--wait` (2026-11-18, updated 2026-11-22 and 2026-12-01).
- benchmark-checklist: "a PR's before and after" -> "a change's"; PR body line -> commit message (Opening a PR playbook dropped).
- blast-radius: "pull the PR and commits" -> commits + messages; "Before you merge" -> "Before you land".
- correct: "agent instruction file" -> the project's **coding-standards** skill, for both the mistake source and the rule table; lint bar -> that skill's lint bar; "same command locally and in CI" -> the same task, named per the project's **project-context** skill.
- in-your-own-words: ADDED verbatim (7 lines) because interrogate references it. Not on adopt list.
- statechart (`SKILL.md`, `scripts/run.ts`): checks with [everystate](https://github.com/mattzcarey/everystate) 0.4.6 instead of Java TLC. `findTlc` installs `github:mattzcarey/everystate@0.4.6` through mise (the npm package is newer than mise's 30-day package-age gate; the GitHub release is the same build) and `runJava` calls `everystate java ...` with upstream's arguments, which stands in for `java -cp tla2tools.jar <main>`; `EVERYSTATE` overrides the binary and replaces `TLA2TOOLS`/`JAVA`. `SKILL.md`'s install line says so. When replaying, keep upstream's arguments and only swap the launcher. Decided (2026-12-03, Advait: "migrate our TLA+ setup to everystate").

### teach, ketchup, writing skills, create-skill

Every one carries `Status: implemented`.

#### teach (`skills/teach/SKILL.md`)
- Step 5: upstream "reach for the image-generation tool… marker-on-whiteboard" -> "draw it as an SVG sketch on a page". Reason: incompat, Claude Code/Codex have no image tool here.
- Step 5: "A mermaid diagram" -> "A mermaid diagram on a page". Reason: terminal prints mermaid as source.
- NEW step 6 "Pick the output format from the context": chat (ASCII/box figures) -> animated explainer page (inline SVG build-up, `renderAt(t)` + scrubber, opened with `PLANNOTATOR_SHARE=disabled plannotator annotate`; `PLANNOTATOR_PORT=0` when another session holds the port) -> a narrated-explainer skill when one is installed. Reason: decided.
- Step 6 narrated bullet (2026-12-18): "hand off to it" -> "hand off to the `explainer` skill", which replaced `explainer-video`. Reason: decided (Gabe: one /explainer skill, teach stays for quick chat answers).
- Kitty: a static image shows inline in T3 Code, never in a terminal session. Reason: subagent finding; Herdr replaced by T3 Code.
- Reply: + one line with the local path or URL. Decided-adjacent.
- Kept `disable-model-invocation: true` (verbatim).

#### ketchup
- Write the reply (decided 2026-11-15): upstream's numeric caps ("under 100 words", "about 30 words", "well under 150 words") -> "Keep what happened brief", "Give each item only what the user needs to decide it", "Never cut items or shrink them to keep the reply short". Reason: numeric output caps tuned for older models squeeze content on current models (prompt audit 2026-11-15).
- Description: + "and as the report format for Orchestrate catch-ups". Decided.
- PR -> commit / CI run + deploy / checkout (3 sites). Reason: no PRs.
- `/visualize` dropped (Cursor-only); "Embed inline screenshots/videos" -> link them by path/URL; diagrams inline as ASCII/box-drawing, not Mermaid source. Reason: terminal is text-only (kitty finding). Ketchup stays read-only, so it links existing pages rather than opening Plannotator.
- "merge" kept in "such as merge, approve, or pick" (reads as "land"). Minor.

#### bro, unslop
- Verbatim + Status line.

#### technical-writing
- Description "PR descriptions, or commit messages" -> "commit messages, or anything under `docs/`". Decided.
- "PR descriptions and commit messages… A PR body is a briefing" -> commit message is the briefing and the investigation record (no PRs). Reason: flow incompat.
- Kept "Don't edit [unslop]; propose the offender in your reply" verbatim even though we now own unslop.
- "Indent code snippets with tabs" -> "the way the project's formatter formats them" (inferred: projects own formatting). The short text (pstack `2f87c85`) is taken otherwise.

#### create-skill (from `~/.cursor/skills-cursor/create-skill/SKILL.md`, 504 lines, no license file)
- Title/description: Cursor -> Claude Code and Codex.
- Paths `~/.cursor/skills/`, `.cursor/skills/` -> `~/.agents/skills/` and `<repo>/.agents/skills/`; dropped the `skills-cursor` warning.
- AskQuestion -> AskUserQuestion (4 sites).
- Added: a project's `<repo>/.claude/skills/` symlink serves both harnesses; a skill carries a `Status:` line and passes the project's checks.
- Changed the default: omit `disable-model-invocation` except for opt-in modes and path-loaded leaves, because the flag hides a skill from the model in Claude Code.
- Kept Windows-path anti-pattern (harmless).
- Licensing: user approved usurping; no license file upstream.
- Decided 2026-12-17 (Gabriel, "Skills: one home each" plan): the location question became "which one home" (Openly, Orden or personal, read from `skill-homes.md` at the repo root); personal skills go to this collection's `skills/`, never a machine folder, and nothing is uploaded to claude.ai by hand.

## Decision log

The adoption was decided rule by rule with the maintainer on 2026-10-28. This is that record.


Source: cursor/plugins@c742dd6 pstack/skills/poteto-mode (MIT, Lauren Tan). Not the backnotprop mirror.

### Frontmatter / router
- name `poteto-mode`; keep `disable-model-invocation: true` (explicit opt-in). Drop icon/color, drop `../<name>/SKILL.md` plumbing line.
- Router: keep todolist-verbatim + `skip: <reason>` + playbooks/<kebab>.md. Drop figure-it-out; no-fit -> Feature (code) / Investigation (question), say so.
- "Opening a PR" ending -> every code playbook ends in `release`.
- Attribution: LICENSE-pstack + provenance line in poteto-mode/.

### Playbooks (multi-agent)
- Orchestrate playbook kept, adapted; mechanics in `orchestrate` skill (renamed handoff-herdr). Coordinator never codes; topology/supervision rules kept (see transcript table).
- Autopilot-full/stack, multi-phase plan: discarded. pr-stack-driver punted.
- Sub-coordinators dropped for now. Worker cap default 10, up to 50 (logical limit).
- Landings: owners may land. Owner must watch correct CI run; if superseded/cancelled, watch first later run containing its SHA. Post-deploy prod validation expected.
- Program state: scratch file.
- Pulled from autopilot into release: block only on demonstrable problem; patch-id carry; "can trunk affect patch?" pre-land check. Into orchestrate: countersign gate loosening; zero-writes hold on stop.

### Transport
- Same family -> native subagent. Cross family -> herdr. Parallel writers -> one isolated checkout per writer + herdr.
- One-shot `codex exec` / `claude -p` encouraged for pure req->res with no human interaction; multi-turn/longitudinal -> proper herdr instance.
- 2026-10-31: T3 Code replaced Herdr as the agent host (`handoff-t3` superseded `handoff-herdr`). Every Herdr transport above now means a T3 Code thread; the `orchestrate` skill owns the mechanics.
- 2026-11-06: a writer's checkout comes from the project's **workspace** skill, or `git worktree add` by default.

### Subagents section
1. poteto-agent: both. `agents/poteto-agent.md` for Claude Code, a Codex role (`[agents.poteto-agent]` + config_file w/ developer_instructions; verify project-level support), and mandatory brief line for herdr. Support claude+codex incl. crosses.
2. Keep: chat receiving /poteto-mode runs the playbook; never delegate the playbook.
3. Keep: routed skills set their own agent type AND transport.
4. Keep, generalized: never block your turn on one agent while others may report.
5. Dropped: readonly/MCP note (models follow readonly instructions).
6. Keep: point to files; paste only what delegate can't open (e.g. another agent's report).
7. Keep explicit model per role; committed `poteto-mode/models.md`; drop /setup-pstack.
8. Keep: own every subagent's work; read diff, write own summary.
9. Keep + "Disagreement is a finding; resolve with evidence, not a third vote."
10. Keep fresh-by-default; reuse the checkout, fresh agent inside it.
11. Keep; "PR owner" -> "branch owner".
- Match-the-model paragraph: replaced by effort rule; fast-mode/slug-fallback dropped.

### Role map (models.md)
(Historical adoption baseline; see 2026-11-15, 2026-11-18, 2026-11-22, and 2026-12-01 entries below for later changes.)
- Orchestration/coordinator: Opus 5.5 originally; moved 2026-12-01 to raw gemini-4-neon (`medium`/`high`).
- Hardest tasks: Opus 5.5 high originally; moved 2026-12-01 to raw gemini-4-neon (`high`/`xhigh`).
- Workhorse (commoditized / easy tasks: routine bug-fix, mechanical refactoring, scoped perf, hillclimb, swarm workers): codex gpt-6.2-sol medium.
- Complex engineering daily driver (schema changes, architecture changes, net-new features): raw gemini-4-neon (`medium`/`high`), added 2026-12-01; Opus 5.5 (`high`) sits in the middle between `gpt-6.2-sol` and `gemini-4-neon`.
- Writing (reports, pages, write-ups, docs): gemini-4-neon (`high`, `xhigh` for flagship deliverables). Decided 2026-11-24 by Advait; Opus no longer writes them.
- Intense thinking: gpt-6.2-astra xhigh; never workhorse.
- Panels (arena/interrogate reviewers): Neon + Opus + astra (3 seats; Fable removed 2026-12-01 due to rapid quota burn), minus any model that wrote the work (Eligibility in models.md). Cross-judge: a model no candidate ran on (`sol` by default; Fable allowed only as an explicit one-off read-only review).
- Verifier: Neon, Opus, sol, or astra, must differ from implementor model (Fable strictly for an explicit one-off read-only review).

### Autonomy
1. Keep upstream as written (liberal): reversible work AND external actions (chat, tickets, evals) proceed without asking.
2. Always pause: force-push to shared branches; deploys outside the project's release skill (a manual deploy, a rollback); production data deletion; messages to customers/end users.
3. Session overrides: "don't stop" / "going to bed" / "run until done" / "be fully autonomous" / "converge" -> keep going; overrides remove check-ins, not Always-pause. "converge" also routes to Autonomous run (predicate first).
4. "No is an acceptable answer. When you're asked whether to do something, invited to add scope, or shown an approach, reply with your real judgment. Decline or push back, and say plainly when something isn't worth doing. A recommendation is a judgment, not a validation. Agreement is not the default. Candor over sycophancy."

### Non-negotiables
- Opening principle-citation rule: DEFERRED to Principles section.
- T1 first-message goal restatement: keep; PR `## Why` -> commit message opening line.
- T2 how skill: keep verbatim.
- T3a AskQuestion fork classification: keep; AskQuestion -> AskUserQuestion.
- T3b full-autonomy grant: keep verbatim.
- STANDING RULE (user): accept upstream verbatim unless a platform incompatibility (Claude Code / Codex / herdr / our repo flow) requires rewriting.
- T4 data shape, T5 architect, T7 interrogate, T8 throughput checkpoint: verbatim.
- T6 swarm/arena: verbatim. ADOPT `swarm` skill; rewrite only cloud lines (environment cloud -> native/one-shot for read-only, an isolated checkout + herdr for writers; cloud_base_branch -> the checkout checks out the branch; model lookup -> models.md = sol).
- T9: adopt `unslop`; adopt Cursor's built-in `create-skill` (from ~/.cursor/skills-cursor/create-skill, 504 lines; user OK'd usurping; path swaps .cursor->.agents, AskQuestion->AskUserQuestion). writing-great-skills eliminated from this flow.
- T10: adopt `technical-writing` (poteto, MIT).
- T11: DROP deslop. -> "Before commit -> check the diff against coding-standards" (pending coding-standards merge).
- T12: DROP no-comments + comment-sicko. Comment policy lives in coding-standards.
- Reference for platform rewrites: upstream harness/pstack/claude-code/docs/harness/claude-code.md (Cursor->Claude adapter).

### Principles merge
- Upstream truncated 4 principles deliberately (08bd59b37, 2026-10-12, eval-checked). Verbatim = short versions; long text at mirror f3afb70~1.
- Layering: principles are the main canon, cited by name. A project's coding-standards skill holds what only that project needs; a rule there that applies a principle names it. Divergence edits the principle (one truth, no precedence rule).
- Layout: upstream verbatim, 24 `principle-<name>` skills, keep disable-model-invocation: true. Index stays inline in poteto-mode SKILL.md; poteto-agent reads it; leaves Read on demand; cite only leaves read.
- C1 Outcome-Oriented Execution: add a guardrail that intermediate breakage stays off the default branch and each landed commit passes the project's release skill on its own.
- C2 Never Block on the Human: "Irreversible actions (the Always-pause list in poteto-mode's Autonomy section) still require confirmation."
- C2b Build the Lever: replace "Commit the lever when the work outlives the session." with "Commit a one-off lever, such as a backfill or migration script, only when its presence in git history will help a future investigation. Delete it in a follow-up commit once it has run or gone defunct. Otherwise, never commit it. A lever that keeps doing work, such as a codemod, generator or check, is committed like any other tool."
- C3 Comments: poteto-mode Comments section defers to the project's coding-standards skill. A verify or test script gets no phase-narrating comments such as `// Phase 1: add cards`. The assertion or log string documents the step, as in `assert(ok, 'persisted across restart')`.

### Switch to draft-and-flag mode (user approved)
Inferred rules: verbatim default; no PRs (-> release, commit msg, correct CI run + prod verify; bugbot dropped); transport rules; models.md; one source of truth (edit upstream, our comments, lint-enforced -> no prose); liberal autonomy except Always-pause; one-off scripts rule.
- Playbooks: keep Authoring a skill (uses create-skill); drop Runtime forensics, Trace forensics (my guess, user didn't object).

### statechart adopted (2026-11-04)

- Adopted at the base, verbatim apart from the `Status:` lines in `SKILL.md` and
  `references/render.md`, with `agents/openai.yaml` because it disables model invocation.
- `scripts/test/` is not copied (an `excluded` row): 376 TLC fixture files, 2.8 MB, that test a
  runtime we keep byte-identical to upstream. A run on a small spec validates our copy.
- First run installs `java@temurin-25` and the checksummed `tla2tools` 1.7.4 through mise; no repo
  config changes. Superseded 2026-12-03: it now installs everystate (see the statechart per-skill entry).

### Update procedure is an integration (2026-11-04)

- An update reads each upstream change, classifies it against these deviations (Take, Already
  ours, Translate, Supersedes, Substantial, Skip), proposes a strawman, and asks the maintainer
  about each Substantial change before applying anything. It is never a mechanical rebase.
- A trial on 2026-11-04 (a scratch checkout with the base rewound to `519d36a`) classified the
  14 changes in `519d36a..c742dd6`, stopped with one question, and applied nothing. Its feedback
  added the Already ours class, the full-pstack `--stat`, and the vocabulary grep on added lines.

### Skills promoted to global (2026-11-06)

- The poteto skills moved from one project to `~/agent-tools/skills/`, with agent definitions in
  `~/agent-tools/agents/`, so every project shares one copy updated in one place.
- A project supplies what only it knows through five companion slots (`project-context`,
  `coding-standards`, `verify`, `release`, `workspace`), per
  [companions.md](../../poteto-mode/companions.md). Each global line that named a project's tool
  now names a slot.
- An update is validated by `scripts/upstream-check.sh` and `node scripts/doctor.mjs global` with
  zero problems. It lands as a commit pushed to `~/agent-tools`, the maintainer's own repo, after
  the maintainer accepts it, followed by `scripts/install.sh`.

### Deploy requests converge (2026-11-05)

A fix asked for "verification + deploy" was handed back unshipped after one push rejection that a
retry minutes later got past. The agent ended the turn on an infrastructure error no rule covered.
Decided: poteto-mode routes "deploy" with "land" and "ship", and treats any failure inside
`release` as work to diagnose, not a pause point (SKILL.md rows 29, 30).

### setup-poteto (2026-11-06)

Upstream's `setup-pstack` writes a per-user Cursor model rule, then offers to generate a project
verification skill. The model rule stays replaced by `models.md`. The project offer grew into
**setup-poteto**: draft each companion slot from the repository's own evidence, ask only what the
evidence cannot settle, write, and prove with the doctor and the loading check. Two trials on a
real project at the commit before it had companions, compared with the companions it later
shipped, shaped the question rules: ask only the open half of a half-settled question, apply a
cheap default instead of asking, and read release review practice from commit history.

### pstack c742dd6..bf0c7cd (2026-11-15)

Upstream `bf0c7cd` (#1236, pstack 0.15.42): new default models, one-file `why` and `how`,
statechart fixes, `sharpen` and `reflect` text. Before the replay the maintainer decided to
integrate all of it, to make Fable 5.2 (`claude-fable-5-2`) the strongest model, for the hardest
tasks, and to add the ketchup and authoring-a-skill deviations above. Four questions were then
answered on 2026-11-15, each with the recommended option:

- Q1 `why`: take upstream's one file, translated (commit messages plus PR discussions when the
  history has PR numbers; other sources from the session's MCPs and CLIs, Claude-only MCPs through
  `claude -p` from Codex). Not kept: our multi-source sweep, investigator roster and source
  playbooks. Upstream's reason (one skill that works the same in every project) holds here, and
  it removes twelve files we had to replay. Supersedes the Slack/Sentry Not adopted row, the why
  MCP-routing and code-anchor deviations, and the synthesizer-prompt link fix.
- Q2 panels: `arena`, `architect` and `interrogate` panels are Fable 5.2 high, Opus 5.5 high and
  astra xhigh, one seat each; Fable is its own family, as upstream says. The verifier pool adds
  Fable. The arena cross-judge stays a model no candidate ran on (sol). Hardest tasks is Fable 5.2
  max; Coordinator and Judgment and prose stay Opus 5.5 high.
- Q3 `how`: take upstream's one file. poteto-mode's "nontrivial change -> how" trigger is dropped
  and the playbooks trace the code directly. `how` runs one read-only native subagent.
- Q4 workhorse: keep `gpt-6.1-sol` medium. Upstream moved code roles to Opus because it retired
  Grok, which we never used.
- Roles `how explorer`, `how explainer`, `why investigators`, `why synthesizer` are removed from
  `models.md`, as upstream removed them from setup-pstack. The 12 `how/references` and
  `why/references` rows are removed from `upstream.tsv`.

### Codex 6.2 models (2026-11-18)

- Workhorse is `gpt-6.2-sol` medium and intense thinking is `gpt-6.2-astra` xhigh, replacing
  `gpt-6.1-sol` and `gpt-6-astra`. Same roles, efforts and seats; both answer through kanhub.
  Not an upstream change: upstream names neither model.

### pstack bf0c7cd..35a9094 (2026-11-18)

One pstack commit, `2f87c85` (#1249): shorter skill texts, `worker.md`, Opus-first routing capped
at xhigh. Answers from the maintainer:

- Q1 routing: adopt upstream. Hardest tasks is Opus 5.5 xhigh; no role above xhigh; Fable 5.2
  runs outside a panel only when the user names it or after two failed Opus 5.5 xhigh runs.
  Panels keep their Fable seat; the other Opus rows stay high. `poteto-agent.md` pins `opus`.
  Supersedes the 2026-11-15 Q2 "Hardest tasks is Fable 5.2 max".
- Q2 `worker.md`: adopt, translated. PR lines become landing through **release** only with
  kickoff authority, and commit messages that open with the goal; "a deploy" becomes "a deploy
  outside the project's **release** skill". Every kickoff opens with its read line.
- Q3 Orchestrate: adopt `figure-it-out` (worktree -> a **workspace** checkout; the trail is
  committed with the change) and delete our Orchestrate playbook. T3 Code is our counterpart of
  upstream's Projects: native subagents within a harness, T3 threads for everything else, one-offs
  via `t3 thread start --wait`. One-shot `codex exec` / `claude -p` stays only where a caller
  checks a schema (release review). The **orchestrate** skill keeps only T3 mechanics; its brief
  template, panel, monitoring-policy and fresh-agent rules come from poteto-mode now. Dropped with
  the playbook: one owner per branch, the 10-to-50 worker cap, start-with-one-unit, countersigned
  gate loosening, stand down on stop, retry by cause.
- Q4 short texts: take all, translated. reflect and architect are one file each (reference files
  deleted, rows removed from `upstream.tsv`); poteto-mode's triggers, Subagents, reply and
  Playbooks sections follow upstream's short form with our slots; the Comments section is gone.
- Taken as is: 11 principle leaves, `unslop`, the "and fast or standard speed" removals, and
  "`architect` for the shape".

### pstack 35a9094..7a58391 (2026-11-22)

Three pstack commits: `e58dd04` (#1283) and `dd24b67` (#1284) moved the Gemini panel and
cross-judge seat to `gemini-4-neon-xhigh`; `0b46ec3` (#1292) made `/statechart` run on native
Windows without `/bin/sh` and split TLC output on `/\r?\n/`. Answers from the maintainer (all
three recommended options):

- Q1 panels: 4-seat panel — Claude Fable 5.2 (high), Claude Opus 5.5 (high), Codex `gpt-6.2-astra`
  (xhigh), and Antigravity `gemini-4-neon` (xhigh, `--provider antigravity --model gemini-4-neon
  --option thought_level=xhigh`). Keeps `astra` while adding Gemini (`gemini-*` through
  Antigravity) as a fourth family in `models.md`, `arena`, `interrogate`, `eval`, and `orchestrate`.
  `poteto-mode/SKILL.md` notes that a Gemini seat runs at `xhigh` unless its role names another
  effort.
- Q2 verifier / cross-judge pool: add `gemini-4-neon` (`xhigh`) to the Verifier and `arena`
  cross-judge pool in `models.md` and `show-me-your-work` (`sol` remains the default unused
  cross-judge when all four panel seats run).
- Q3 `statechart`: adopt all 6 files from #1292 verbatim (preserving `Status: implemented` in
  `SKILL.md`) and add `skills/statechart/scripts/janitor.ts` and `skills/statechart/scripts/kill.ts`
  as `verbatim` rows in `upstream.tsv`.

### Raw Neon daily driver, 3-tier routing, and Fable elimination (2026-12-01)

Decided by Advait after an evaluation comparing `gemini-4-neon` (`xhigh`), Antigravity
`gemini-pro-orchestrator-neon`, `claude-opus-5-5`, `gpt-6.2-astra`, and `gpt-6.2-sol`:

- **Three-tier daily routing:** Commoditized and easy work goes to Codex `gpt-6.2-sol` (`medium`,
  liberal token limits, expendable OpenAI quota); Claude Opus 5.5 (`high`) sits in the middle for
  non-trivial scoped work without schema or architecture risk (plus Claude-only MCP tasks); raw
  Antigravity `gemini-4-neon` at `thought_level=medium` or `high` (depending on task complexity;
  never `gemini-pro-orchestrator-neon`) is the main daily driver for complex engineering (schema
  changes, architecture changes, net-new features where getting architecture right is critical),
  Coordination, Hardest tasks (`high`/`xhigh`), Judgment (`high`), and Writing (`high`/`xhigh`).
- **Categorical Fable elimination:** `claude-fable-5-2` consumes quota very rapidly, so it is
  removed from all standard roles, coordinators, workhorses, and multi-turn panels (`arena`
  runners, `interrogate` reviewers). Fable is allowed strictly for a single one-off read-only
  review or ultra-high complexity escalation (user-named or two failed Hardest-tasks runs).
- **3-seat panels:** `arena` runners and `interrogate` reviewers default to raw `gemini-4-neon`
  (`high`), Claude Opus 5.5 (`high`), and `gpt-6.2-astra` (`xhigh`), leaving `gpt-6.2-sol` as the
  default unused cross-judge (plus fixing two pre-existing project-marker strings in `models.md` and
  this file so `doctor.mjs global` reports 0 problems).

## Gabriel's local deviations (2026-12-09)

- No Antigravity: every `gemini-4-neon` role runs on Claude Opus 5.5, and `gpt-6.2-sol`/`gpt-6.2-astra` are the installed Codex `gpt-6-sol`/`gpt-6-astra`. Edited in `poteto-mode/models.md`, `poteto-mode/SKILL.md` (Match the model to the job) and `orchestrate/SKILL.md` (provider flags). Keep these through every upstream replay.
- Gabriel's own skills live here too (2026-12-10): `boost-prompt`, `cut`, `end-session` and `reorganize-files`, moved from github.com/lunaman81/claude-skills so they install everywhere Poteto does (Mac, MacBooks, cloud). They are not from pstack and have no row in `upstream.tsv`, so an upstream replay never touches them. They are listed in `poteto-set.txt` so `install.sh` links them. Edit them here; the old repo is frozen with a pointer.
- Plan review before building (2026-12-18): `poteto-mode/SKILL.md` Non-negotiables gains the plan-review trigger, row 34 above. Keep it through every upstream replay.
- `explainer-video` became `explainer` (2026-12-18). It came with the poteto-stack zip (Advait's setup, not pstack, so no `upstream.tsv` row). Renamed and reworked so Gabe types one `/explainer`, in the format he approved on 2026-12-18 (three tabs: narrated diagram video with chapter rail, summary cards, captions and hover detail; article with diagrams; one-screen cheat sheet). Deviations from the zip copy: the author's narration-and-pages host and Plannotator are gone, because neither is installed here; narration is ElevenLabs over plain HTTPS (voice Brian, `eleven_flash_v2_5`, cached per line) with the key from 1Password and macOS `say` as fallback; the page is one fixed template (`assets/page.template.html`) built by `scripts/build.py` from `explainer.json` + `scenes.js` and published as a private Claude page; `scripts/check.cjs` replaces `layout_check.cjs`/`check_page.cjs` with the full self-check list; the MP4 path, real-footage capture, co-design workflow, vision-pitch and host visual-system references are dropped; `diagram-craft.md` is trimmed to this stage. It joins `poteto-set.txt` so `install.sh` links it for Claude Code, Codex and Antigravity, and the `explainer-video` leak marker is removed. Keep it through every upstream replay.
- `reframe` and `sharpen` adopted (2026-12-30) because Gabriel asked for them. Text is upstream's at `aa9d1df` plus the `Status:` line. `sharpen` is unchanged since the base, so it has an `upstream.tsv` row. `reframe` was added upstream after the base (`2dd5c0c`, `9e278fe`), so `upstream-check.sh` would report it missing; add its `verbatim` row when the base next moves.
- `agents/openai.yaml` removed from `poteto-mode`, `figure-it-out`, `setup-poteto` and `statechart` (2026-12-30). It hid them from Codex's skill list, so `$poteto-mode` found nothing in ChatGPT accounts. Tested with codex-cli 0.179.0-alpha.5.1: listed and read in full only without it. Supersedes the earlier lines here that require the file; `principle-*` keep it.
- Eleven more pstack skills adopted (2026-12-30, decided by Gabriel): `automate-me`, `create-formal-verification-skill`, `create-verification-skill`, `ketchup-video`, `maintain-formal-verification-skill`, `maintain-verification-skill`, `make-bot-ui`, `no-comments`, `no-prose`, `recall`, `tdd`. Text is upstream's at `af458a9`. He had never been asked about them; the earlier "Not needed yet" was an agent's guess. Platform edits only: `.cursor/` folders become `.claude/`, `AskQuestion` becomes the harness's question tool, `automate-me` and `recall` read Claude Code and Codex chats, and `no-comments` runs its reviewer from `references/comment-sicko.md` because the plugin ships one agent. `no-prose` came after the base, so add its `adapted` row when the base next moves. `setup-pstack` and `poteto-help` stay out: they configure and document the Cursor install.
