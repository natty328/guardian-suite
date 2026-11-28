# Orchestration knowledge (Orion)

**Owner:** Orion, lead orchestrator ([agent file](../../.claude/agents/orion.md)). **Written by Quill.** Orion is read-only and has no Write tool, so another specialist writes this folder when Orion assigns it. This copy was written by Quill under an approved documentation task. Orion has not reviewed it.

**Update 2026-11-24 (Quill).** `.claude/agents/orion.md` now has a "Read knowledge/orion/ first" step (line 19), and the folder keeps the agent id as its name. The older "not yet referenced" note and the question of who writes this folder are therefore out of date. The agent file wins on any conflict. Nothing here changes `.claude/`.

**Purpose:** plain-language notes and two model documents for how Orion hands work to specialists and asks Natty for decisions: approval gates, one-task-at-a-time sequencing, stop-and-ask triggers, and reporting style. The rules come from [CLAUDE.md](../../CLAUDE.md); where a note here and CLAUDE.md differ, CLAUDE.md wins.

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet. These are process documents, so "verified" would need a recorded check, such as Forge applying the example checklists.

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Internal sources used (no outside research was done) |
| [docs/01-approval-gates-and-delegation.md](docs/01-approval-gates-and-delegation.md) | What needs Natty's yes, one approval = one action, delegation is not approval, relaying exact scope |
| [docs/02-sequencing-and-escalation.md](docs/02-sequencing-and-escalation.md) | One bounded task at a time, stop-and-ask triggers, reporting style, lessons from 2026-11-21 |
| [docs/03-milestone-mode-and-handoff-log.md](docs/03-milestone-mode-and-handoff-log.md) | Milestone briefs, what a "yes" covers, stop-and-report triggers, the handoff log (added 2026-11-24) |
| [examples/01-delegation-brief/](examples/01-delegation-brief/README.md) | A model brief from Orion to a specialist, plus a checklist |
| [examples/02-escalation-report/](examples/02-escalation-report/README.md) | A model report to Natty about an unexpected finding, plus a checklist |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-delegation-brief | Untested (not yet run); unverified | none. The checklist has not been run by anyone. |
| 02-escalation-report | Untested (not yet run); unverified | none. The checklist has not been run by anyone. |

The grep and awk commands in each example README are what Forge would run. **Running them requires Natty's approval.** This task ran nothing.

Both examples are **synthetic**. No approval, finding, file, or tool in them is real. Nobody should act on them.

## Skills Orion uses

From `.claude/agents/orion.md` and the [roster](../../docs/agents/roster.md): `approval-and-escalation-gate`, `evidence-recording` (citing only), `static-deployment-verification` (approvals and coordination only: deploying needs Natty's yes, and Orion relays it. This folder has no note or example for it). The skills are installed in `.claude/skills/` (they were drafts on 2026-11-21). Nothing here changes them.

## Related

- Project rules: [CLAUDE.md](../../CLAUDE.md)
- Agent team: [roster](../../docs/agents/roster.md), [skills proposal](../../docs/agents/skills-proposal.md), [agent-file-change-proposal](../../docs/agents/agent-file-change-proposal.md)
- Evidence: [process findings, 2026-11-21](../../docs/status/2026-11-21-process-findings.md)
- Template followed: [knowledge/vera/README.md](../vera/README.md)

## Rules that apply here

Only Natty's own explicit yes in chat counts as approval. One approval covers one action. Delegation is not approval. Report signs, never verdicts. Say "implemented", never "verified", unless Forge's evidence is cited. Synthetic data only.
