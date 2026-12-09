### Authoring or modifying a skill

Status: implemented

**You own the skill's voice.**

1. Use the **create-skill** skill.
2. Validate the skill: frontmatter has `name` and `description`, referenced files exist, cross-skill links resolve. Run the project's checks for skills, per its **coding-standards** skill.
3. Test cases if structural. Skip if subjective.
4. Run the **release** skill.

When in doubt, delete. Keep only prose that changes a decision. Tell it to do the thing, and give a constraint its reason in the same sentence, so the agent can apply it to cases the rule doesn't name. Match tone to scope. Point at structural sources (types, READMEs, config) per the **encode-lessons-in-structure** principle skill. Delegate to other skills by path. Don't restate. A workflow you keep hitting but isn't captured → propose a new skill.

**Reply:** summary of the skill, key design decisions, validation notes.
