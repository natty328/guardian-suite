# Proposed changes to `.claude/agents/*.md`

> **Current status (2026-11-24), added by Quill. The text below is the historical 2026-11-21 proposal and is not rewritten.** It was written for a nine-agent team with draft skills. It is **superseded** in practice: 11 agent files and 10 installed skills now exist, and the knowledge folders were renamed to agent identifiers (for example `knowledge/vera/`, not `knowledge/vision/`). Whether each snippet below was applied, adapted or dropped is **not verified** by Quill; the installed `.claude/agents/` files are the authority. Evidence for the current state: `docs/agents/roster.md` and `docs/status/2026-11-24-governance-amendment-2-verification.md` (Quill read only its title). Governance changes are made only in a session Natty approves, so this file is a record, not a to-do list.

Author: Quill (documentation). Date: 2026-11-21. Status: **Planned** (proposal). Quill did not edit `.claude/`. These edits are for a separate session that Natty approves. Each is small and additive.

## Check first (governance session)

- **Skills field.** Confirm whether the installed Claude Code version supports a `skills:` field in subagent frontmatter. Not confirmed here, and no research was done. If supported, add the field. If not, use the "body text" version of each snippet below. Do not guess.
- **Folder text.** The nine knowledge folders now exist (see [knowledge/README.md](../../knowledge/README.md)), so the "(planned)" markers in the snippets below are out of date and should be dropped when the edits are applied.
- **Skill lists were reconciled on 2026-11-21** with each `knowledge/<area>/README.md` (see "Skill-list consistency" in [roster.md](roster.md)). Forge's list is still different (see below).
- **Skills must exist** in `.claude/skills/` before any agent file refers to them.

## Common snippet (all agents with a Documentation research section)

Before (Vera example, same idea in each file):
```
- Vision sources in knowledge/vision/sources.md.
```
After:
```
- Vision sources in knowledge/vera/sources.md, plus a short README.md and
  examples in knowledge/vera/. Label an example "untested" until it has run.
```

Body-text skill reference (add under the scope section, or at the end of the agent's own rules):
```
## Skills
Shared skills you use: <list>. Follow them. If a skill and CLAUDE.md conflict,
CLAUDE.md wins.
```
Frontmatter alternative (only if supported):
```
skills: <skill-1>, <skill-2>
```
(The exact syntax, list or comma form, must be checked at that time.)

## Per agent

### Orion
Add the knowledge folder (not in the file today). Orion is read-only, so another agent writes it (for example Quill, as documentation).
Before: *(no knowledge reference)*
After (in Role): `- Workflow notes and examples live in knowledge/orion/. Another specialist writes them, through your assignment.` (Quill wrote the current copy under an approved task. Orion has not reviewed it.)
Skills: approval-and-escalation-gate, evidence-recording (citing only), static-deployment-verification. The third covers approvals and coordination only; `knowledge/orion/` has no note or example for it.
Model: keep `sonnet`.

### Vera
Before: `- Vision sources in knowledge/vision/sources.md.`
After: `- Vision sources in knowledge/vera/sources.md, with README.md and examples there.`
Skills: opencv-mat-lifecycle, safe-plain-text-rendering, network-guard-check, source-recording, evidence-recording (citing), approval-and-escalation-gate.
Model: keep `sonnet`.

### Atlas
Before: `- Runtime and build sources in knowledge/runtime/sources.md.`
After: `- Runtime and build sources in knowledge/atlas/sources.md, with README.md and examples there.`
Skills: static-deployment-verification, opencv-mat-lifecycle, network-guard-check, source-recording, approval-and-escalation-gate.
Model: keep `sonnet`.

### Nexus
Before: `- Storage sources in knowledge/storage/sources.md.`
After: `- Storage sources in knowledge/nexus/sources.md, with README.md and examples there.`
Skills: indexeddb-persistence-and-migrations, source-recording, approval-and-escalation-gate.
Model: keep `sonnet`.

### Cipher
Before: `...and security sources in knowledge/security/sources.md.`
After: `...and security sources in knowledge/cipher/sources.md, with README.md and examples there.`
Skills: safe-plain-text-rendering, network-guard-check, static-deployment-verification (header definitions), source-recording, approval-and-escalation-gate.
Model: keep `sonnet`. Opus for architecture ADRs only with Natty's per-run yes (already required by CLAUDE.md).

### cipher-review
Not in the file today. Add to "Your role" or "How to report":
Before: *(no knowledge reference)*
After: `- Your independent working notes and checklists are in knowledge/cipher-review/. Keep them separate from Cipher's knowledge/cipher/. You are read-only: Orion has another agent save to that folder.`
Skills: approval-and-escalation-gate, evidence-recording, network-guard-check. This is the list in `knowledge/cipher-review/README.md`, adopted here on 2026-11-21. An earlier version of this proposal listed safe-plain-text-rendering, network-guard-check, indexeddb-persistence-and-migrations, opencv-mat-lifecycle and approval-and-escalation-gate, and did not list evidence-recording.
Provenance of the folder: **Forge saved `knowledge/cipher-review/` verbatim from cipher-review's own draft. Quill did not write it.** An earlier version of this proposal suggested Quill as the writer. That suggestion is withdrawn for this folder.
Model: keep `sonnet`. Its file already says Orion asks Natty before using Opus.
Tools: unchanged (Read, Glob, Grep).

### Sage
Before: `- Frontend sources in knowledge/frontend/sources.md.`
After: `- Frontend sources in knowledge/sage/sources.md, with README.md and examples there.`
Skills: accessible-ui-workflows, safe-plain-text-rendering, source-recording, approval-and-escalation-gate.
Model: keep `sonnet`.

### Forge
Before: `- Testing sources in knowledge/testing/sources.md.`
After: `- Testing sources in knowledge/forge/sources.md, with README.md and examples there. Tested examples cite the evidence file.`
Skills: evidence-recording, network-guard-check, opencv-mat-lifecycle, indexeddb-persistence-and-migrations, accessible-ui-workflows, static-deployment-verification, safe-plain-text-rendering, source-recording, approval-and-escalation-gate.Model: keep `sonnet`.

### Quill
Before: `- Documentation sources in knowledge/docs/sources.md.`
After: `- Documentation sources in knowledge/quill/sources.md, with README.md and examples there. Also docs/agents/ (roster, skills proposal) as agent-team documentation.`
Skills: evidence-recording (citing), source-recording, safe-plain-text-rendering (wording only), accessible-ui-workflows (wording of claims), approval-and-escalation-gate.
Model: keep `sonnet`.

## Model changes

None proposed. All nine stay on `sonnet`. Opus remains available only for architecture, security, or hard problems, with Natty's yes for each run.

## Permission and tool decisions (separate, only if Natty wants them)

No tool changes are needed for the snippets above. These are flagged only as questions:

1. **Who writes `knowledge/orion/` and `knowledge/cipher-review/`?** Orion and cipher-review have no Write tool. What happened: Quill wrote `knowledge/orion/`, and Forge saved `knowledge/cipher-review/` verbatim from cipher-review's draft. Options for the future: (a) another agent writes or saves them, with content supplied through Orion (no permission change); (b) give them Write (not recommended: it weakens their read-only design).
2. **Quill's scope:** it covers documentation in `knowledge/quill/` and `docs/`. Writing into other agents' knowledge folders may need a one-line scope addition in `quill.md`. Otherwise, each folder owner writes its own.
3. **Per-run Opus:** confirm how Orion can request Opus for one run. If the agent tool does not allow a per-run model, Opus needs a temporary frontmatter edit in a governance session each time.
4. **Quill has no Bash.** That is fine for docs. No change proposed.

## Not done

Nothing was applied, tested, or checked against a running Claude Code. The `skills:` question is open.
