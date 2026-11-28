# Research index

Research notes for Guardian Suite and its first module, ScamShield. Written by Quill from Forge's recorded evidence and the project's ADRs. Date: 2026-11-21.

## How to read these notes

- Each note follows the same order: question, method, findings (Observed / Interpretation / Unresolved), sources, links to evidence.
- Status labels: **Planned**, **Implemented**, **Tested** (always with pass/fail/incomplete stated), **Verified** (Forge-marked, with an evidence link). Nothing in this folder is Verified.
- Test verdicts (PASS / REVIEW / FAIL / ERROR) are copied as Forge recorded them. They are not upgraded.
- Security review findings from cipher-review are opinions from a read-only review. They are not test results.
- No note here supports a privacy claim. "Images stay on the device" is a design goal until Forge verifies it.

## Notes

| Note | What it covers | Current state |
|---|---|---|
| [opencv-js-feasibility.md](opencv-js-feasibility.md) | Can OpenCV.js 5.1.0 run in a Web Worker, decode QR codes, and release its memory? | Tested: latest no-CSP run REVIEW; earlier run FAIL |
| [csp-and-web-workers.md](csp-and-web-workers.md) | Why initialization failed under a strict CSP, and the options in ADR-0002 | Tested: FAILED under the candidate CSP; ADR-0002 Proposed |
| [network-monitoring-method.md](network-monitoring-method.md) | How the test harness watched network activity, and its known gaps | Tested: self-tests PASS; main network check REVIEW |
| [indexeddb-basics.md](indexeddb-basics.md) | What IndexedDB is and which rules matter for opt-in saved assessments (added 2026-11-24) | Background reading, not test evidence; sources summary-only |
| [netlify-static-hosting.md](netlify-static-hosting.md) | How Netlify publishes a static site and sets headers (added 2026-11-24) | Background reading, not test evidence; nothing deployed |
| [chrome-devtools-inspection.md](chrome-devtools-inspection.md) | How DevTools shows IndexedDB data and network requests (added 2026-11-24) | Background reading, not test evidence |

## Related project records

- [ADR-0001](../adr/0001-scamshield-mvp-architecture.md): MVP architecture (Accepted)
- [ADR-0002](../adr/0002-opencv-js-csp-strategy.md): OpenCV.js under a strict CSP (Proposed)
- [Use cases](../use-cases.md)
- Forge evidence: [feasibility evidence](../status/2026-11-21-opencv-feasibility-evidence.md), [process findings](../status/2026-11-21-process-findings.md)
- cipher-review (not test evidence): draft review (security review retained privately), follow-up (security review retained privately)

## Known gaps in this folder

- The test harness and raw run files are outside the repository in a temporary folder. Only hashes are recorded in the evidence file.
- Each note lists its own sources. The `knowledge/<area>/sources.md` files now exist (see [knowledge/README.md](../../knowledge/README.md)), but these notes have not been cross-checked against them.
