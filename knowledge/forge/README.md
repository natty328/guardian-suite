# Testing knowledge (Forge)

**Owner:** Forge, QA and verification specialist ([agent file](../../.claude/agents/forge.md)).

**Purpose:** sourced notes and small examples for how Guardian Suite tests are designed and how results are recorded: evidence discipline, network monitoring for a static privacy-first app, and Mat-leak checks. Everything here supports a design goal (images stay on the device). Nothing here proves it (CLAUDE.md).

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet.

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Each source with title, location, version, date checked |
| [docs/01-evidence-discipline.md](docs/01-evidence-discipline.md) | What counts as evidence; Observed / Interpretation / Unresolved; verdicts never upgraded; raw evidence preservation |
| [docs/02-network-monitoring-method.md](docs/02-network-monitoring-method.md) | Loopback server, headless Chrome flags, NetLog tiers, verdict rule, self-tests, known gaps |
| [examples/01-netlog-tier-classifier/](examples/01-netlog-tier-classifier/README.md) | Python stdlib tier classifier over a synthetic NetLog-shaped fixture |
| [examples/02-mat-tracker-leak-control/](examples/02-mat-tracker-leak-control/README.md) | JS Mat tracker with a planted-leak control, against a fake `cv` stub |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-netlog-tier-classifier | Unverified (not yet executed) | none |
| 02-mat-tracker-leak-control | Unverified, not yet executed. Planned path: headless Chrome via the existing Python + Chrome method (minimal page loading `mat-tracker.js`); running it needs Natty's approval. No Node. | none. Related old-harness runs (T6a to T6c) are in [the feasibility evidence](../../docs/status/2026-11-21-opencv-feasibility-evidence.md) but ran different code. |

## Skills Forge uses

From [docs/agents/skills-proposal.md](../../docs/agents/skills-proposal.md). These are **drafts pending governance**: `.claude/skills` is controlled separately, and nothing here creates or installs them.

- `evidence-recording` (skill 3): one format for `docs/status/`. See note 01.
- `network-guard-check` (skill 6): show whether anything leaves the site's origin. See note 02 and example 01.
- `opencv-mat-lifecycle` (skill 2): `.delete()` in `finally`, tracker, planted-leak control. See example 02.
- `indexeddb-persistence-and-migrations`: **No note or example in this folder.** Storage checks are not yet covered here.
- `accessible-ui-workflows`: **No note or example in this folder.** Accessibility testing is not yet covered here.
- `static-deployment-verification` (skill 9): Netlify headers and deploy-preview checks. **No note or example yet**: nothing in this folder covers it, and no deploy preview exists.
- `safe-plain-text-rendering`: **No note or example in this folder.** Rendering checks are not yet covered here.
- `source-recording`: **No dedicated note or example.** The only related file is [sources.md](sources.md), the record itself.
- `approval-and-escalation-gate`: **No dedicated note or example.** The rule is stated only in "Rules that apply here" below.

This list matches the Forge row of the "Knowledge folders and skills" table in [docs/agents/roster.md](../../docs/agents/roster.md). All examples referenced above are Unverified.

## Related

- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted), [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) (Proposed)
- Research: [network-monitoring-method.md](../../docs/research/network-monitoring-method.md), [opencv-js-feasibility.md](../../docs/research/opencv-js-feasibility.md), [csp-and-web-workers.md](../../docs/research/csp-and-web-workers.md)
- Evidence: [2026-11-21-opencv-feasibility-evidence.md](../../docs/status/2026-11-21-opencv-feasibility-evidence.md), [2026-11-21-process-findings.md](../../docs/status/2026-11-21-process-findings.md)
- Reviews (not test evidence): ADR-0002 draft review (security review retained privately), follow-up (security review retained privately)
- Sibling area: [knowledge/vera](../vera/README.md) (Mat lifecycle from Vera's side)

## Rules that apply here

Tests must not contact external services. Synthetic data only (fictional names, `.test` domains, documentation-range IPs). No new tool, browser or dependency without Natty's approval. Never describe a result as "safe" or "fraud".
