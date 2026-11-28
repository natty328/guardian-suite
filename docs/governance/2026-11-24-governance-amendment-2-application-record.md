# Governance amendment 2: application record

- Type: GOVERNANCE APPLICATION RECORD. Not test evidence. Status: **Implemented** (not Verified; only Forge's evidence can mark it Verified).
- Date: 2026-11-24. Branch: feat/mvp-core. Base: 7da6f73 (commit 3).
- Specification: [2026-11-24-governance-amendment-2-team-and-skills.md](2026-11-24-governance-amendment-2-team-and-skills.md).
- Applied in a governance maintenance session (default Claude Code session, outside the agent team) authorized by Natty in chat on 2026-11-24.
- Scope applied: sections A, B, C, and D (nine reviewed skills). Section E (knowledge-folder migration) was not executed; it was already completed in commit 3.

## Owner-approved resolution of a specification mismatch

Section D, skill 4 (source-recording): the "Before" text in the specification did not match the draft. Commit 3 had partly updated line 13 of `docs/agents/skill-drafts/source-recording/SKILL.md` to:

```
`knowledge/<area>/sources.md`, using your own area (vera, atlas, nexus, cipher, sage, forge, quill).
```

This matched neither the specification's Before nor its After, and omitted orion, cipher-review, sable and wren. Work stopped and the mismatch was reported. Natty resolved it in chat on 2026-11-24 (quoted):

> Replace the inconsistent line with: "Record sources in `knowledge/<agent-id>/sources.md`, using your own agent identifier as defined in your agent configuration." This applies to all 11 current agents and any future agents that use the source-recording skill. I authorize this specific correction in both the source-recording skill draft and the installed SKILL.md so they remain consistent. [...] No other deviations are authorized.

Applied: that line replaces line 13 in both the draft and `.claude/skills/source-recording/SKILL.md`. The specification's second source-recording edit (`- All knowledge/<area>/sources.md files` → `- All knowledge/<agent-id>/sources.md files`) matched exactly and was applied to the installed copy only, as the specification says.

## Items left open after the first pass (both now closed)

1. Section D2, skill `design-specification`: the specification required Natty's separate "yes". It was not given in the first pass, so the skill was not installed then, and `sable.md` and `wren.md` (created exactly as section C specifies) named a skill that did not yet exist.
2. The source-recording frontmatter `description` still said `knowledge/<area>/sources.md`. Neither the specification nor the first resolution covered that line, so it was left unchanged.

Natty approved both in chat on 2026-11-24 (quoted):

> I explicitly authorize both outstanding corrections: 1. Install the tenth skill, design-specification, using the exact approved text in amendment 2, section D2, at `.claude/skills/design-specification/SKILL.md`. Retain design-specification in the skills lists of sable.md and wren.md. 2. Update the source-recording skill's frontmatter description from `knowledge/<area>/sources.md` to `knowledge/<agent-id>/sources.md`. Apply this correction to both the draft and installed skill so they remain consistent.

Applied:
1. `.claude/skills/design-specification/SKILL.md` was created with the exact text of section D2. `design-specification` stays in the `skills:` lists of `sable.md` and `wren.md`. **Closed.**
2. In both `docs/agents/skill-drafts/source-recording/SKILL.md` and `.claude/skills/source-recording/SKILL.md`, the description now ends "Records the source in knowledge/<agent-id>/sources.md." **Closed.**

No open items remain. Ten skills are installed. Status stays **Implemented** until Orion's independent check and Forge's evidence.
