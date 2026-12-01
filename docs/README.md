# Documentation map

Start with the [project README](../README.md). This page only points to records; it does not repeat them. Status labels are the same as in the README: **Planned**, **Implemented**, **Tested** (with passed, failed or incomplete stated), **Verified** (none yet).

## Four levels

These are suggested reading paths through the existing folders.

| Level | Purpose | Go to |
|---|---|---|
| **1. Discover** | What Guardian Suite is and what it does | [README](../README.md), [use cases](use-cases.md) (Planned scenarios), [limitations](limitations.md) |
| **2. Understand** | How it is designed and built | [Architecture notes](architecture/), [UX and accessibility design](design/ux/README.md), [visual design](design/ui/warm-and-wise-visual-spec.md), [engineering philosophy](engineering-philosophy.md), [academic evaluation guide](assignment/README.md) |
| **3. Investigate** | Technical records | [Decision records](adr/), [storage](storage/inventory.md), [privacy wording record](privacy/d4-owner-decision-2026-11-25.md), [research notes](research/README.md), [agent roster](agents/roster.md), [governance](governance/), [milestone records](milestones/) |
| **4. Verify** | Source and evidence | [Verification overview](verification.md), [evidence reports](status/), source in `public/` and `tests/`, [CHANGELOG](../CHANGELOG.md) |

## By reader

| If you are... | Start here |
|---|---|
| A user | [Live site](https://guardian-suite.netlify.app), [README: what ScamShield does](../README.md#what-scamshield-does), [limitations](limitations.md) |
| An academic evaluator | [Academic evaluation guide](assignment/README.md) |
| A technical reviewer | [Architecture](architecture/), [ADRs](adr/), [storage](storage/inventory.md), [verification overview](verification.md) |
| A prospective employer or recruiter | [Engineering philosophy](engineering-philosophy.md), [verification overview](verification.md), [limitations](limitations.md) |
| Giving feedback | [CONTRIBUTING.md](../CONTRIBUTING.md) |
| Reporting a security issue | [SECURITY.md](../SECURITY.md) |

## Folders and pages

| Item | What is in it |
|---|---|
| [verification.md](verification.md) | Plain-language overview of manual hosted testing (including the owner-observed signed-out smoke test of the public site), automated testing, security review and what is still outstanding. |
| [limitations.md](limitations.md) | Recorded limitations, accepted risks and deferred items. |
| [engineering-philosophy.md](engineering-philosophy.md) | The human-led, AI-assisted approach, the team and how decisions are made. |
| [adr/](adr/) | Architecture decision records. ADR-0001 is Accepted. ADR-0002 (header and CSP design for OpenCV.js) is **Accepted with qualification (2026-11-30)**; the qualification is part of the status. |
| [architecture/](architecture/) | Plain-language architecture notes: analysis engine, extraction pipeline, folder structure. |
| [storage/](storage/inventory.md) | What the app stores, the saved-record schema and the Reset design. |
| [privacy/](privacy/) | The owner's wording decisions (D4) and the review table behind them. Held items P1b and P12 are listed there. |
| [design/](design/) | Visual specification in `ui/`, UX and accessibility specification in `ux/`, and owner design references. Specifications, not test results. |
| [research/](research/README.md) | Research notes, with sources. Background reading unless a note says it records a test. |
| [status/](status/) | Evidence reports and handoff summaries. Only Forge's recorded output can mark something Verified. Owner-performed hosted results are labeled owner-reported. |
| [assignment/](assignment/README.md) | Academic mapping, departures from the worked example and the manual accessibility walkthrough. |
| [agents/](agents/roster.md) | The agent roster, personalities and skills. |
| [governance/](governance/) | Approved governance changes. |
| [milestones/](milestones/) | Approved milestone briefs, with handoff logs recording who handed what to whom. |

## Related

- [knowledge/](../knowledge/README.md): one folder per agent with notes, sources and small examples. Reference material, not test evidence.
- [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md): licences of bundled components.
- [CONTRIBUTING.md](../CONTRIBUTING.md) and [SECURITY.md](../SECURITY.md).

## Reading tips

- A report that is a security review is a structured AI-assisted assessment. It is not a test result. Security reviews are kept private.
- If a document and the code disagree, please report it rather than assuming which one is right.
