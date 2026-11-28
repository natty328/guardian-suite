# Orchestration sources

Owner: Orion (written by Quill). Date checked for every entry: 2026-11-21.

**No outside research was done for this folder.** No page was fetched. Every source below is a project file, read in full or in part on 2026-11-21. Version is taken from the git status snapshot at the start of the task: `e152066` is the baseline commit ("project rules, agent team, and accepted ADR-0001"); files listed there as untracked have no version. "Committed in `e152066`" is **inferred** (the files are not listed as untracked); `git log` was not run.

| ID | Title | Path | Version | Used for |
|---|---|---|---|---|
| O1 | Guardian Suite project rules | [CLAUDE.md](../../CLAUDE.md) | committed in `e152066` | Approval list, "one action only", verification rules, working style, parallel agents |
| O2 | Orion agent file | [.claude/agents/orion.md](../../.claude/agents/orion.md) | committed in `e152066` | Orion's role, read-only limits, relaying approvals, escalation, reporting |
| O3 | Quill agent file (shared specialist policy) | [.claude/agents/quill.md](../../.claude/agents/quill.md) | committed in `e152066` | "Delegation is not approval", escalation from the specialist's side (the same policy text is in every agent file) |
| O4 | Draft skill `approval-and-escalation-gate` | [docs/agents/skill-drafts/approval-and-escalation-gate/SKILL.md](../../docs/agents/skill-drafts/approval-and-escalation-gate/SKILL.md) | untracked draft, not installed | Steps to follow, short report format |
| O5 | Draft skill `evidence-recording` | [docs/agents/skill-drafts/evidence-recording/SKILL.md](../../docs/agents/skill-drafts/evidence-recording/SKILL.md) | untracked draft, not installed | Verdict rules, evidence parts (Observed / Interpretation / Unresolved) |
| O6 | Agent file change proposal | [docs/agents/agent-file-change-proposal.md](../../docs/agents/agent-file-change-proposal.md) | untracked | Why this folder is not yet in orion.md; who writes it |
| O7 | Process findings, 2026-11-21 | [docs/status/2026-11-21-process-findings.md](../../docs/status/2026-11-21-process-findings.md) | untracked; status OPEN | The two process observations used in note 02 and example 02. These are process observations, not test results. |
| O8 | Agent roster | [docs/agents/roster.md](../../docs/agents/roster.md) | untracked | Who owns what |

## Added 2026-11-24 (Quill)

Internal files only; no outside research and no page fetched. Version: files are in the working tree on branch `feat/mvp-core` (baseline commit `555c66f`); the milestone files were not all committed when read.

| ID | Title | Path | Used for |
|---|---|---|---|
| O9 | CLAUDE.md, "Milestone mode (bounded autonomy)" | [CLAUDE.md](../../CLAUDE.md) | Note 03: what a "yes" covers, human gates, stop-and-report triggers, handoff log rules |
| O10 | Milestone record, 2026-11-24 | [docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md](../../docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md) | Example of a launch approval, gate table and handoff log |
| O11 | Handoff for the implementation session | [docs/status/2026-11-24-handoff-implementation-session.md](../../docs/status/2026-11-24-handoff-implementation-session.md) | First-wave file ownership table (a handoff, not test evidence) |

Items O1 to O8 above were checked on 2026-11-21. O1 and O2 probably changed since (later governance commits such as `4a41551` and `555c66f` touch the project rules and agent files; not re-diffed here); the "Version" cells there say `e152066` and are out of date.

## Not covered

- The process findings file's header mentions a "Source for item 3" but the file has no item 3. Not resolved here; reported to Orion.
- Claude Code's own permission system and how a per-run Opus request works (the change proposal lists this as an open question). Not researched.
- Outside guidance on incident reporting or escalation. None was read, so the example checklists are project conventions, not external standards.
