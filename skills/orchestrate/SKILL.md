---
name: orchestrate
description: Start and drive T3 Code threads across Claude Code, Codex, and Antigravity. Write the kickoff, start a writer in its own checkout or a read-only thread, run a one-off request with --wait, follow up, read state and clean up. Use when work goes to an agent on another harness, a multi-turn agent, or a parallel writer, per poteto-mode's Subagents section.
---

# Orchestrate

Status: implemented

T3 Code is the macro system: every agent session that outlives one request, or runs on another
harness, is a T3 thread the user can watch and steer from any T3 client. It is our counterpart of
upstream pstack's Project workers. When to start an agent, which model, and how to supervise it
come from the **poteto-mode** skill's Subagents section and [`models.md`](../poteto-mode/models.md).
A same-harness delegate is a native subagent and needs none of this.

Global skills live in `~/.agents/skills` for Codex, `~/.claude/skills` for Claude Code, and
`~/.gemini/config/skills` (plus `$GEMINI_HOME/config/skills`) for Antigravity (`agy`). A project's
own skills live in `<repo>/.agents/skills` and `<repo>/.claude/skills`.

## Write the kickoff

Write it to a file and send its exact text. The first line is
`Read ~/.agents/skills/poteto-mode/worker.md before anything else.` The rest is the goal, the
task, and the bar that proves it done. Point to files, and paste only what the child cannot open,
such as another agent's report. Write `<repo>` as the child's actual checkout path, and name a
skill by its path so either harness can read it.

A child that lands a change also gets this line, which carries its landing authority:

> When the change is implemented and locally validated, read and follow the project's release skill at `<repo>/.agents/skills/release/SKILL.md` (if the project has none, commit on your branch, push nothing, and report the SHA with the evidence).

A child whose output feeds your decision, such as an `arena` candidate, a `swarm` worker whose
result you will merge, or an `interrogate` adversary, gets this line instead:

> Do not push, open a pull request or deploy. Commit your work in your own checkout and report its head SHA.

Every kickoff also includes:

> Communication is one-way: the parent polls your state and reads your output. Do not send messages to the parent's thread or start threads for it. Put progress, questions, blockers, and your final report in your own thread.

## Drive T3

Use the `t3` CLI from any shell (`t3 thread start|send|show|list`), or T3's MCP tools
(`t3_thread_launch`, `t3_thread_send`, `t3_thread_wait`, `t3_thread_read`,
`t3_thread_interrupt`, `t3_pending_request`) when you run in T3 Code yourself. Only the MCP tools
can steer or interrupt a running turn or answer a child's question; prefer them when you have
them. Check the server first: `t3 thread list --project .` prints threads or nothing, not a
connection error. On kan, `t3-serve-ensure` starts it. For syntax, `t3 thread <subcommand> --help`.

### One-off request and reply

A read-only question for another harness is a thread that waits for its reply:

```bash
t3 thread start . - --title sub-<group>-<name> --provider codex --model gpt-6.2-sol --wait \
  < "$tmp/kickoff.md" > "$tmp/<name>.out"
```

It exits 1 if the run fails and 2 if the child waits for an answer. Run it in the background.
A reply a caller validates against a schema, such as a release review record, uses the one-shot
CLI that skill names instead, since T3 does not check schemas.

### Naming

Every checkout and T3 thread this skill creates is named `sub-<group>-<name>`:

- `<group>` names the effort or batch (for example `realtime` or `auth`); reuse it for related
  children.
- `<name>` names this task (for example `ingress-401`).
- Both are lowercase letters, numbers and single hyphens. Keep the whole slug at most 24
  characters so it fits checkout, branch and project names.

The writer's branch is `agent/sub-<group>-<name>`.

### Start a writer in its own checkout

Write the kickoff first. Get an isolated writable checkout per the project's **workspace** skill.
Without one, the default is a git worktree on a new branch from the default branch:

```bash
git fetch origin
git worktree add -b agent/sub-<group>-<name> "$tmp/sub-<group>-<name>" origin/HEAD
```

Do any per-checkout setup the workspace skill names (dependencies, ports, local configuration),
and any preparation the task needs (checking out an exact head, copying uncommitted changes).
Then register the checkout as its own T3 project and start the child there:

```bash
t3 project add <checkoutDir> --title sub-<group>-<name>
t3 thread start <checkoutDir> - --title sub-<group>-<name> --provider claudeAgent \
  --model <model-id> --json < "$tmp/kickoff.md"
```

Use `--provider codex --model gpt-6.2-sol` for Codex, or
`--provider antigravity --model gemini-4-neon --option thought_level=high` (or `medium` by complexity; never `gemini-pro-orchestrator-neon`) for Antigravity
(models from `models.md`). Record the
printed thread id; it is the only thread you may message later. When the workspace skill's
command already creates the T3 project and starts the thread, use the identifiers it records
instead; do not guess them, and do not start a second agent manually. Verify the expected agent
kind and checkout, and that the thread started. If setup fails, inspect the failure and the
existing state before retrying.

### Start a read-only T3 agent

A read-only, multi-turn child of the other family runs as a thread in your own checkout's T3
project, with no checkout of its own:

```bash
t3 thread start . - --title sub-<group>-<name> --provider codex --model gpt-6.2-sol --json \
  < "$tmp/kickoff.md"
```

Use `--provider claudeAgent --model <model-id>` for a Claude child, or
`--provider antigravity --model gemini-4-neon --option thought_level=high` (or `medium` by complexity) for Antigravity. Record
the printed thread id; it is the only thread you may message later. With T3's MCP tools,
`t3_thread_launch` does the same.

### Follow up

```bash
t3 thread send <threadId> - < "$tmp/followup.md"
```

`t3 thread send` delivers to an idle thread at once and queues behind a running turn; it never
interrupts. To change course mid-turn, use `t3_thread_send` with `mode: "steer"` (or `"restart"`
to interrupt and restart), or `t3_thread_interrupt`. To answer a question the child asked, use
`t3_pending_request`. Submission alone does not prove execution: inspect state and output to
confirm the follow-up started. Do not rely on a runtime-specific slash command in a message.

### Read state

You own monitoring. Poll state and read output; never ask a child to notify you.

```bash
t3 thread show <threadId> --json | jq '.thread | {status, pendingRequestCount}'
t3 thread show <threadId> --messages 6
git -C <checkoutDir> log --oneline -5
```

With T3's MCP tools, `t3_thread_wait` with `timeoutMs` blocks until the turn ends and
`t3_thread_read` reads its output.

- Status is `starting`, `queued`, `preparing` or `running` while the child works; `waiting` when
  it needs an answer; and `idle`, `completed`, `interrupted`, `failed`, `cancelled` or
  `rolled_back` when its latest run has ended. These are lifecycle states, not proof the work
  succeeded. Judge liveness by commits, pushes and files written.
- If `waiting`, read the actual question. Answer only from the agreed task and existing
  authorization.
- `failed` usually carries a provider error in the thread; read it before resending.
- A wait on an already-working thread may observe its current turn ending rather than a newly
  submitted follow-up; verify the follow-up's own response.

Always target the explicit thread id. Do not stop the T3 Code server or touch unrelated projects
or threads.

## Clean up

Clean up each child you created once it is done, without waiting to be asked. A child is done
only when all of these hold:

- `t3 thread show <threadId> --json` reports an ended status (not a working one or `waiting`);
- you have read its final report and checked the requested artifacts (for a release: the commit
  is on the remote default branch, the deploying run passed and production verification is reported);
- you have no follow-up for it; and
- its checkout holds no uncommitted changes or unpushed commits, unless the user agreed to
  discard them.

If any of these fail, leave it running and tell the user what remains.

- **A writer's checkout**: tear it down per the project's **workspace** skill. Without one,
  remove the child's T3 project and threads (stopping its agent), then the worktree, from your
  own checkout:

  ```bash
  t3 project remove <checkoutDir> --force
  git worktree remove <checkoutDir>
  ```

  `git worktree remove` refuses uncommitted work; do not add `--force` unless the user approves
  discarding it. Never delete a remote branch as cleanup. Always name the child's checkout: a
  teardown that defaults to the current checkout removes yours.
- **A read-only thread in your own project**: T3 cannot delete a single thread, so leave it
  idle under its `sub-<group>-<name>` title; never send it more work once it is done.

Never tear down an agent, thread, project or checkout you did not create, including the one you
run in. Confirm the cleanup (for a writer, the checkout directory is gone and `t3 thread show
<threadId>` no longer finds the thread) and include it in your report.
