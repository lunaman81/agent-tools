### Eval

Status: implemented

**You own the experiment design. Plan, blind, run, synthesize.**

**Non-negotiables for blinding:**

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, or `arena` in any directory, file, or prompt the candidate sees.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- No chain-eliciting cues. Don't ask the candidate to list which skills, principles, or files they applied. Ask for design notes generally and grade chain-following from code shape, not self-report.
- Sanitize directory and slug names. Use project-shaped names a user might pick.
- Don't tell the candidate other candidates exist.
- The judge can know it's judging but sees outputs by sanitized label only, never by model name.
- Comparing two variants: one judge scores both sets in a single pass on one scale, blind to which set each came from.

**Steps:**

1. **Frame.** State what variant is under test and what behavior counts as success. Write the rubric (3-6 concrete criteria) for the judge only. Hold it back from candidates.
2. **Set up sanitized environments.** Per-candidate working dir with the variant in place. Plant any context an organic task would have: a project skeleton, the skills the candidate would naturally read.
3. **Author one organic prompt.** What a user would type. No leakage of what's being measured.
4. **Spawn N parallel candidates** on different models per the **arena** skill's Phase B, leaving at least one model in `models.md` unused for the judge (the default Neon, Opus and astra candidates leave sol). Run each candidate as a T3 thread or a native subagent, so step 6 has its transcript. Each works in its own sanitized dir. Same prompt to each. Pick each subagent's effort for the job, per the Subagents section. An agent that only dispatches, polls, or packs results runs on the Coordinator model at medium effort.
5. **Spawn one blinded judge** on the model step 4 left unused, per the **arena** skill's Phase C. Judge sees outputs by sanitized label and the rubric, never a model name.
6. **Verify the chain from transcripts, not self-report.** Read each candidate's transcript. A Claude Code candidate's is `~/.claude/projects/<slug>/<session>.jsonl`, where the slug is the candidate's working path with each `/` and `.` changed to `-`. A Codex candidate's is under `${CODEX_HOME:-~/.codex}/sessions/<yyyy>/<mm>/<dd>/`. A T3 thread also shows its run with `t3 thread show <threadId> --messages <n>`. Read only the candidates' own transcripts. Do not glob across other projects' folders, which holds private chats from unrelated work. Look at which files each candidate actually opened. Grade chain-following from the files it really read plus the shape of the code, never from the candidate's own claims.
7. **Read every candidate output yourself** end to end. Compare to the judge's verdict. Disagreement means a model is biased or the rubric is ambiguous. Synthesize.

**Reply:** variant under test, rubric, per-candidate notes, judge's verdict, your synthesis, and a recommendation for whether to promote the variant.
