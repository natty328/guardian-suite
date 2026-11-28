# Documentation index

Start with the [project README](../README.md). This page only points to records; it does not repeat them. Status labels are the same as in the README: Planned, Implemented, Tested (with passed, failed or incomplete stated), Verified (none yet).

## By reader

| If you are... | Start here |
|---|---|
| A user | [README: what ScamShield does](../README.md#what-scamshield-does), [use cases](use-cases.md) (Planned scenarios) |
| An academic evaluator | [Academic evaluation guide](assignment/README.md) |
| A technical reviewer | [Architecture](architecture/), [ADRs](adr/), [storage](storage/), security (not published), [evidence](status/) |
| Reporting a security issue | [SECURITY.md](../SECURITY.md) |

## Folders

| Folder | What is in it |
|---|---|
| [adr/](adr/) | Architecture decision records. ADR-0001 is Accepted. ADR-0002 (CSP strategy for OpenCV.js) is **Proposed**. |
| [architecture/](architecture/) | Plain-language architecture notes: analysis engine, extraction pipeline, folder structure. |
| [storage/](storage/) | What the app stores, the saved-record schema and the Reset design. |
| security/ (not published) | Security notes (the header specification is kept privately; effective headers are in `netlify.toml`). |
| [privacy/](privacy/) | The owner's wording decisions (D4) and the review table behind them. Held items P1b and P12 are listed there. |
| [design/](design/) | Visual specification (Sable) in `ui/`, UX and accessibility specification (Wren) in `ux/`, and owner design references. Specifications, not test results. |
| [research/](research/README.md) | Research notes, with sources. Background reading unless a note says it records a test. |
| [status/](status/) | Forge's evidence reports and handoff summaries. Only these can mark something Verified. |
| [assignment/](assignment/README.md) | Academic mapping, departures from the worked example, and the manual accessibility walkthrough. |
| [agents/](agents/roster.md) | The eleven-agent roster, personalities and skills. |
| [governance/](governance/) | Approved governance changes. |
| [milestones/](milestones/) | Approved milestone briefs, with handoff logs recording who handed what to whom. |

## Related

- [knowledge/](../knowledge/README.md): one folder per agent with notes, sources and small examples. Reference material, not test evidence.
- [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md): licences of bundled components.

## Reading tips

- A report in `status/` that says "Security review by cipher-review, not test evidence" is an opinion from a read-only review. It is not a test result.
- If a document and the code disagree, please report it rather than assuming which one is right.
