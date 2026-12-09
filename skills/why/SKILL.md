---
name: why
description: "Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Returns a cited read on decisions and tradeoffs. Use how for runtime behavior."
disable-model-invocation: true
---

# Why

Status: implemented

Answer from the record, not the code: read the commits that introduced the target and each later change, with their full messages and, when the history has PR numbers, their PR discussions, and other sources if the trail is thin. Cite what the authors wrote, mark your own inferences as inferences, and say what the record does not answer.

Reach other sources through the MCP servers and CLIs this session has. From Codex, reach an MCP that only Claude Code has configured through a T3 thread on Claude Code (`--provider claudeAgent --model opus --wait`) in this checkout, per the **orchestrate** skill.
