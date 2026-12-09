# poteto-mode models

Status: implemented

One line per role. Every skill and playbook that names a role reads its model here. Commoditized or easy work runs on `gpt-6.2-sol` (`medium`, liberal token limits); Claude Opus 5.5 (`high`) sits in the middle; raw Antigravity `gemini-4-neon` (`medium` or `high` thinking level by complexity; never `gemini-pro-orchestrator-neon`) is the main daily driver for complex engineering (schema changes, architecture changes, net-new features where architecture is critical). Adjust effort per task, never the model, and never above xhigh. Fable 5.2 consumes quota rapidly and is categorically eliminated except for a single one-off read-only review or ultra-high complexity work, per poteto-mode's Subagents section.

| Role | Model | Effort |
|---|---|---|
| Coordinator (any run that starts other agents, `figure-it-out` included) | Antigravity `gemini-4-neon` (raw; never `gemini-pro-orchestrator-neon`) | `medium` or `high` (by complexity) |
| Complex engineering (main daily driver: schema changes, architecture changes, net-new features where getting architecture right is critical) | Antigravity `gemini-4-neon` (raw) | `medium` or `high` (by complexity) |
| Hardest tasks (cross-cutting design, gnarly concurrency, subtle algorithms, highest-stakes architecture) | Antigravity `gemini-4-neon` (raw) | `high` or `xhigh` |
| Judgment (decisions and synthesis, including `reflect`) | Antigravity `gemini-4-neon` (raw) | `high` |
| Writing (reports, pages, write-ups, docs, a run's final page or summary) | Antigravity `gemini-4-neon` (raw) | `high` (`xhigh` for flagship deliverables) |
| Mid-tier engineering (between `gpt-6.2-sol` and `gemini-4-neon`: non-trivial scoped fixes or features without schema or architecture risk; Claude-only MCP work) | Claude Opus 5.5 (`opus`) | `high` |
| Workhorse (commoditized or easy farmed tasks: routine bug fixes, mechanical refactoring, scoped perf-issue, hillclimb, swarm workers; liberal token limits, expendable OpenAI quota) | Codex `gpt-6.2-sol` | `medium` |
| Intense thinking (never the workhorse) | Codex `gpt-6.2-astra` | `xhigh` |
| Panels (`arena` runners, `interrogate` reviewers) | Antigravity `gemini-4-neon` (raw), Claude Opus 5.5, and Codex `gpt-6.2-astra`, one seat each (no Fable) | `high` / `high` / `xhigh` |
| Verifier (also the `arena` cross-judge) | `gemini-4-neon` (raw), Opus 5.5, `gpt-6.2-sol`, or `gpt-6.2-astra`, never the model that implemented or competed in the work (Fable only for an explicit one-off read-only review) | `neon` `high`, `opus` `high`, `sol` `medium`, `astra` `xhigh` |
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
| `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `swarm workers` | Workhorse (`gpt-6.2-sol` `medium`) for commoditized/easy work; Mid-tier engineering (`opus` `high`) in the middle; Complex engineering (raw `gemini-4-neon` `medium`/`high`) for schema changes, architecture changes, or net-new features |
| `arena runners`, `interrogate reviewers` | Panels |
| `arena cross-judge pool` | Verifier: a model no candidate ran on |
| `poteto-agent` | The row of the job the delegate does |

## Passing the model

- Antigravity (`agy`) native subagent: `invoke_subagent` inherits the parent model (`model: "inherit"`). For another model or thinking level (`thought_level`), use a T3 Code thread.
- T3 Code thread (Antigravity): always target raw `gemini-4-neon` (`--provider antigravity --model gemini-4-neon --option thought_level=medium` or `thought_level=high`, or `xhigh` for hardest tasks), never `gemini-pro-orchestrator-neon`.
- T3 Code thread (Codex): `--provider codex --model gpt-6.2-sol` for commoditized workhorse tasks (`gpt-6.2-astra` for intense thinking).
- Claude Code `Agent`: `model: "opus"` with `effort: "high"` (or `model: "fable"` strictly under the Fable exception).
- Codex native subagent: the role's `model` and `model_reasoning_effort`.
- One-shot `codex exec -m gpt-6.2-sol -c model_reasoning_effort=medium`, `claude -p --model opus`, or `agy --model gemini-4-neon`: only where the caller validates the reply against a schema, such as a project's release review.

A coordinator that needs a role on another harness starts a T3 Code thread for it.
