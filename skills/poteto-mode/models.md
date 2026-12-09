# poteto-mode models

Status: implemented

One line per role. Every skill and playbook that names a role reads its model here. Commoditized or easy work runs on Codex `gpt-6-sol` (`medium`, liberal token limits); Claude Opus 5.5 (`high`) is the main daily driver for coordination and complex engineering. (Local deviation, 2026-12-09: Antigravity/Gemini is not installed on Gabriel's machines, so every `gemini-4-neon` role runs on Claude Opus 5.5, and `gpt-6.2-sol`/`gpt-6.2-astra` are the installed `gpt-6-sol`/`gpt-6-astra`.) Adjust effort per task, never the model, and never above xhigh. Fable 5.2 consumes quota rapidly and is categorically eliminated except for a single one-off read-only review or ultra-high complexity work, per poteto-mode's Subagents section.

| Role | Model | Effort |
|---|---|---|
| Coordinator (any run that starts other agents, `figure-it-out` included) | Claude Opus 5.5 | `high` |
| Complex engineering (main daily driver: schema changes, architecture changes, net-new features where getting architecture right is critical) | Claude Opus 5.5 | `high` |
| Hardest tasks (cross-cutting design, gnarly concurrency, subtle algorithms, highest-stakes architecture) | Claude Opus 5.5 | `xhigh` |
| Judgment (decisions and synthesis, including `reflect`) | Claude Opus 5.5 | `high` |
| Writing (reports, pages, write-ups, docs, a run's final page or summary) | Claude Opus 5.5 | `high` (`xhigh` for flagship deliverables) |
| Mid-tier engineering (between `gpt-6-sol` and the Opus roles above: non-trivial scoped fixes or features without schema or architecture risk; Claude-only MCP work) | Claude Opus 5.5 (`opus`) | `high` |
| Workhorse (commoditized or easy farmed tasks: routine bug fixes, mechanical refactoring, scoped perf-issue, hillclimb, swarm workers; liberal token limits, expendable OpenAI quota) | Codex `gpt-6-sol` | `medium` |
| Intense thinking (never the workhorse) | Codex `gpt-6-astra` | `xhigh` |
| Panels (`arena` runners, `interrogate` reviewers) | Claude Opus 5.5, Codex `gpt-6-astra`, and Codex `gpt-6-sol`, one seat each (no Fable) | `high` / `xhigh` / `medium` |
| Verifier (also the `arena` cross-judge) | Opus 5.5, `gpt-6-sol`, or `gpt-6-astra`, never the model that implemented or competed in the work (Fable only for an explicit one-off read-only review) | `opus` `high`, `sol` `medium`, `astra` `xhigh` |
| Fable exception (quota-heavy; categorically off all standard roles and panels) | Claude Fable 5.2 (`fable`) | `high` (one-off read-only review or ultra-high complexity escalation only) |

## Eligibility

A reviewer, verifier, judge, second opinion or adversarial panelist never runs on a model that
wrote the work under review. Remove each contributing model from the role's seats and fill the
seat with a remaining model. When no model remains, stop and report to the root. Fable 5.2 and
Opus 5.5 are different models when Fable is invoked under its explicit one-off review exception,
and the reverse.

## Role labels

Skills and playbooks keep upstream's role labels. Each label resolves to the table above by complexity.

| Label | Row |
|---|---|
| `orchestration` | Coordinator |
| `hardest tasks` | Hardest tasks |
| `judgment and prose` | Judgment for the decision, then Writing for the prose |
| `writing` | Writing |
| `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `swarm workers` | Workhorse (`gpt-6-sol` `medium`) for commoditized/easy work; Mid-tier engineering (`opus` `high`) in the middle; Complex engineering (`opus` `high`) for schema changes, architecture changes, or net-new features |
| `arena runners`, `interrogate reviewers` | Panels |
| `arena cross-judge pool` | Verifier: a model no candidate ran on |
| `poteto-agent` | The row of the job the delegate does |

## Passing the model

- Antigravity (`agy`) native subagent: `invoke_subagent` inherits the parent model (`model: "inherit"`). For another model or thinking level (`thought_level`), use a T3 Code thread.
- T3 Code thread (Antigravity): not installed here (see the deviation note above).
- T3 Code thread (Codex): `--provider codex --model gpt-6-sol` for commoditized workhorse tasks (`gpt-6-astra` for intense thinking).
- Claude Code `Agent`: `model: "opus"` with `effort: "high"` (or `model: "fable"` strictly under the Fable exception).
- Codex native subagent: the role's `model` and `model_reasoning_effort`.
- One-shot `codex exec -m gpt-6-sol -c model_reasoning_effort=medium` or `claude -p --model opus`: only where the caller validates the reply against a schema, such as a project's release review.

A coordinator that needs a role on another harness starts a T3 Code thread for it.
