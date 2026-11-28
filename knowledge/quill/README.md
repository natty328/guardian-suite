# Documentation knowledge (Quill)

**Owner:** Quill, documentation specialist ([agent file](../../.claude/agents/quill.md)).

**Purpose:** sourced notes and two small examples for writing Guardian Suite documentation: plain-language wording that describes signs and not verdicts, status labels, and how to write ADRs and research notes. The examples are documents, not code. Each one comes with a checklist that a person (or Forge) can apply step by step.

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet. (The four labels for features and claims in project docs are Planned, Implemented, Tested, Verified. "Unverified" is only this folder's shorthand for "not yet Verified"; see note 01, section 4.)

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Each outside source with title, URL, version, date checked |
| [docs/01-signs-not-verdicts-and-plain-language.md](docs/01-signs-not-verdicts-and-plain-language.md) | Signs vs verdicts, plain-language rules, status labels, REVIEW/FAIL handling, privacy claims as design goals |
| [docs/02-adrs-and-research-notes.md](docs/02-adrs-and-research-notes.md) | ADR and research-note structure, status lifecycle, review history, citing sources |
| [docs/03-academic-requirements-checklist.md](docs/03-academic-requirements-checklist.md) | How the requirements checklist is kept: five source categories, status rules, what counts as evidence (added 2026-11-24) |
| [examples/01-adr-english-only-ocr/](examples/01-adr-english-only-ocr/README.md) | A filled ADR for a small synthetic decision, plus a checklist |
| [examples/02-sign-explanations/](examples/02-sign-explanations/README.md) | Three synthetic sign explanations in plain language, plus a banned-wording and readability checklist |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-adr-english-only-ocr | Untested (not yet run); unverified | none. The checklist has not been run by anyone. |
| 02-sign-explanations | Untested (not yet run); unverified | none. The checklist has not been run by anyone. |

The grep and ls commands in each example README are what Forge would run. **Running them requires Natty's approval.** This task ran nothing (Quill has no Bash tool).

## Skills Quill uses

From `.claude/agents/quill.md` (checked 2026-11-24): `evidence-recording` (citing only), `source-recording`, `safe-plain-text-rendering` (for wording only), `accessible-ui-workflows` (wording of accessibility claims), `approval-and-escalation-gate`. These are installed in `.claude/skills/`; nothing here changes them. See the [roster](../../docs/agents/roster.md).

## Related

- Project rules: [CLAUDE.md](../../CLAUDE.md)
- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted), [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) (Proposed)
- Research index: [docs/research/README.md](../../docs/research/README.md)
- Evidence: [process findings](../../docs/status/2026-11-21-process-findings.md), [feasibility evidence](../../docs/status/2026-11-21-opencv-feasibility-evidence.md)
- Agent team documents: [roster](../../docs/agents/roster.md), [skills proposal](../../docs/agents/skills-proposal.md)
- Template followed: [knowledge/vera/README.md](../vera/README.md)

## Rules that apply here

Signs, never verdicts. Every privacy or accessibility claim links to Forge's evidence, or is called a design goal. Never upgrade a recorded verdict. Don't change ADR content (owners do; Quill sends corrections through Orion). Synthetic data only. Wording for users needs Natty's approval for privacy statements, and must match in-app text (coordinate with Sage through Orion).
