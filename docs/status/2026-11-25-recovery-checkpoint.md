# Recovery checkpoint, 2026-11-25

**HANDOFF / checkpoint — not test evidence.** This file records where the work stands so it can be resumed after a usage interruption. It contains no test results of its own and marks nothing Verified. Written by Quill from facts Orion stated on 2026-11-25. Counts marked "about" are Orion's approximations, not a recount.

## 1. State on 2026-11-25

| Item | State |
|---|---|
| Branch | `feat/mvp-core` |
| HEAD | `8b951a6` (docs(design): add owner design references and ScamShield milestone brief) |
| Commits since milestone start | None. Nothing has been committed, pushed or deployed. |
| Uncommitted work | About 47 modified paths and about 52 new paths: application (`public/`), storage, tests, design, docs, evidence. The exact list is `git status`; Natty and Orion decide commit grouping later (section 4). |
| Frozen files (8) | Hashes unchanged. Recorded at the start of the combined run in frozen-start.txt (raw evidence retained privately) and rechecked read-only by Orion on 2026-11-25 (Orion's statement; Forge has not yet recorded a fresh end-of-milestone check). The hashes are in the [milestone record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md), section 3. |
| Milestone | Launched 2026-11-24. Natty's launch approval and five decision sets are quoted in the milestone record. Sixth set (2026-11-25) added today. |

## 2. What did not finish

- **Natty's 2026-11-24 checkpoint instruction was not completed before the usage limit.** No checkpoint file was written then. This file replaces it.
- **The combined Forge verification run (2026-11-24) was interrupted** after the start-of-run frozen-hash check only. It produced no results. The only file from it is frozen-start.txt (raw evidence retained privately). Status of everything the run was meant to cover: **not run**.

## 3. Open blocking review and pending decisions

### C2 network-check harness, revision 3

- Forge's evidence: [c2-harness-rev3](2026-11-24-c2-harness-rev3.md). Status as Forge emitted it: self-test 131 of 131, mutants 33 of 33 killed, browser-only baseline REVIEW, controls REVIEW. App scan not run. It supports no privacy claim.
- Independent review: security review of rev3 (security review retained privately). Security review by cipher-review, not test evidence. **Blocking: yes.**
  - **G1 (Medium):** Chrome made DNS diagnostic lookups (`google.com`, via the router and 8.8.8.8), triggered by failing navigation controls. The activity is missing from Forge's rev3 evidence.
  - **G2 (High):** UDP sends to 192.0.2.1:3478 (the synthetic WebRTC control) were missed by the analyzer.
- The other security review from the same batch, batch UI and storage changes (security review retained privately), is **Blocking: no** (one Low item needing a decision, the new Resources link). Also a security review, not test evidence.

### Natty's corrections, approved 2026-11-25

Quoted in the milestone record under "Owner decisions, sixth set (2026-11-25)". In short: Forge fixes G1 and G2 in one targeted task, retains Strict mode, documents G3, G4, G6, G7 and other residual limits, and restores T6 to Cipher's exact original test string; cleanup of identified temporary artifacts with evidence preserved first; documentation catch-up (this file, the milestone record, the D4 table, a README draft); then the combined verification once one targeted review of G1 and G2 is non-blocking.

### Decisions still pending (Natty)

- **D4:** exact privacy wording. Prepared table: [d4-wording-review.md](../privacy/d4-wording-review.md). Not approved wording.
- **Deployment items:** ADR-0002 and CSP / security headers; reproducible OpenCV.js and Tesseract provisioning and their licensing; worker file locations.
- **Repository:** commit grouping and public repository contents.
- **Gated actions, each needing its own "yes":** commit, push, Netlify connection, deployment.

## 4. Next steps, in order

1. Forge: G1 and G2 fix, T6 restore, harness checks once, cleanup of identified temporary files (pending).
2. cipher-review: one targeted review of G1 and G2.
3. Forge: combined verification, including the application network check (QR-containing scan with Save, DevTools evidence, accessibility, keyboard and focus, responsive layout, the 13 test strings, regression, frozen files). Honest PASS, FAIL, REVIEW or INCONCLUSIVE.
4. Natty: D4 decision.
5. Orion: one consolidated deployment-decision report.
6. Commit, push, Netlify connection, deployment: each gated.
7. Forge: deployed-site verification and final frozen-hash check.

## 5. Where the evidence is (all in `docs/status/`, files from 2026-11-24)

| File | What it is | Label |
|---|---|---|
| [milestone-start-frozen-hash-check](2026-11-24-milestone-start-frozen-hash-check.md) | Frozen hashes at milestone start | Forge evidence (as emitted: 8 of 8 match) |
| [c2-network-check-baseline](2026-11-24-c2-network-check-baseline.md) | First C2 baseline, old UI | Tested, REVIEW (Chrome-initiated lookups) |
| [c2-harness-revision-and-browser-baseline](2026-11-24-c2-harness-revision-and-browser-baseline.md) | Harness revision 2 and browser baseline | Forge evidence, as emitted in the file |
| [c2-harness-rev3](2026-11-24-c2-harness-rev3.md) | Harness revision 3 | Tested; self-test and mutants passed, baseline and controls REVIEW; not Verified |
| [storage-v2-runtime-verification](2026-11-24-storage-v2-runtime-verification.md) | Storage v2 runtime checks | Tested, mixed (79 PASS, 1 FAIL corrected, 6 REVIEW, 4 INCONCLUSIVE, 1 NOTRUN); not Verified |
| combined-verification-raw/frozen-start.txt (raw evidence retained privately) | Start hashes of the interrupted combined run | Raw output only; no results |
| security-review-storage-schema-v2 (security review retained privately) and follow-up (security review retained privately) | Storage reviews | Security review, not test evidence |
| security-review-ui-shell-scamshield (security review retained privately) and plaintext-pageshow follow-up (security review retained privately) | UI reviews | Security review, not test evidence |
| security-review-c2-harness-rev2 (security review retained privately) | Harness rev2 review | Security review, not test evidence |
| security-review-batch-ui-storage-changes (security review retained privately) | Batch review, Blocking: no | Security review, not test evidence |
| security-review-c2-harness-rev3 (security review retained privately) | Harness rev3 review, Blocking: yes (G1, G2) | Security review, not test evidence |

Files from 2026-11-25 (the Forge rev4 harness work) did not exist when this was written and are not linked.

## 6. Process notes (open)

- Forge used a glob `rm -f` in a scratch folder.
- Sage ran a harmless `rm -f /dev/null`.

Both are recorded in the milestone record as process notes, status Open. Neither is a decision.
