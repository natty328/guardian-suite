# Checkpoint 2, 2026-11-25

**HANDOFF / checkpoint — not test evidence.** This file records where the work stands before the next verification batch (usage is nearing Natty's 75% threshold). It has no test results of its own and marks nothing Verified. Written by Quill from facts Orion stated on 2026-11-25. Previous checkpoint: [recovery-checkpoint](2026-11-25-recovery-checkpoint.md). Milestone: [record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md), launched with Natty's "I launch the milestone: yes."

Status labels below: Implemented means built with no recorded test result. Tested always says passed, failed or incomplete. Nothing here is Verified.

## 1. Done since the recovery checkpoint

| Item | Status | Evidence or file |
|---|---|---|
| Harness rev4 (G1/G2 fix) | Tested: see Forge's file for results (not summarized here) | [c2-harness-rev4](2026-11-25-c2-harness-rev4.md). Targeted review, security review by cipher-review, not test evidence: Blocking no (review (security review retained privately)). |
| Combined verification, 2026-11-25 | Tested: partly passed, partly failed, partly not run (below) | [combined-verification](2026-11-25-combined-verification.md) |
| Routine batch (Sage): dialog focus loop, Home at least 44 px, QR note text, Res-intro tag | Implemented, not tested | Public files (Sage's). Forge rechecks in the next run. |
| D4 owner decision recorded | Decision recorded (Natty's chat message; not test evidence) | [d4-owner-decision-2026-11-25](../privacy/d4-owner-decision-2026-11-25.md) |
| D4 wording applied by Sage (approved-d4 / conditional-d4 markers) | Implemented, not tested | Public files (Sage's) |
| docs/design/ux/06 synced (Revision 3) by Wren | Planned (design spec) | docs/design/ux/06 |
| 404 page `public/404.html` (Sage) | Implemented, not tested | `public/404.html` |
| Provisioning (Atlas) | Implemented, not tested | `public/vendor/README.md`, THIRD-PARTY-NOTICES.md |
| Workers moved | Implemented, not tested | See section 4 |
| Headers: ADR-0002 Revision 4 and headers-spec (Cipher) | Planned (ADR status and header content await Natty) | docs/adr/0002-opencv-js-csp-strategy.md, docs/security/headers-spec.md |
| Headers applied to `netlify.toml` (Atlas), LOCAL TESTING ONLY | Implemented, not tested | `netlify.toml`, sha256 f8bea4ea… |

### Combined verification, as Forge recorded it

- PASS: storage, QR, DevTools, UI, plaintext, regression, contrast.
- C2 app check: OVERALL FAIL. The failures come from `chrome://` rows in the pre phase. Forge recorded no app-attributed external traffic. Read Forge's file for the exact rows; this is not a privacy claim.
- FAIL: keyboard dialog-trap and the 44 px Home target. Sage's routine batch above targets both; it is not yet retested.
- NOTRUN: axe-core and screen reader.

### D4 implementation

- Conditional items pending Forge: P3-where2, P14, P11-3, P9blocked, P4c, P9b, Res-intro.
- P1b and P12 are HELD.
- Open checks: the P9 / P9blocked / P9c mapping (Natty's five points); P14 appears only in the load-blocked state, which may differ from the blocked-Reset condition (possible discrepancy, not resolved); P5 stays visible after save; test MSG1 expects the old P9blocked text.
- No D4 privacy wording is Verified. Wording shown to users stays a design goal until Forge's evidence.

### Provisioning (Atlas)

- OpenCV.js 5.1.0 confirmed identical to the official release asset (Apache-2.0).
- `eng.traineddata` replaced with the official tesseract-ocr/tessdata 4.1.0 file (Apache-2.0). Size: 10.8 MB gzipped, against 2.95 MB before.
- The missing tesseract.js `*.LICENSE.txt` files need an approved fetch.
- `.gitignore` still ignores `public/vendor/opencv/opencv.js` and `public/vendor/tesseract/`.

### Headers (local testing only)

- 24 rules, no `/*` CSP.
- Deviations from the spec: OCR worker path, and a `/404.html` rule.
- Not covered: `/vendor/THIRD-PARTY-NOTICES.md` (Cipher to decide), `/.DS_Store`, extensionless `/index` and `/404`.
- Unconfirmed: Netlify wildcard depth and 404 header behaviour. Planned deploy-preview tests H2 and H3.

## 2. Frozen files

The 8 frozen hashes were last confirmed by Forge, at start and end, in [combined-verification](2026-11-25-combined-verification.md). Not rechecked since.

## 3. Next steps (exact)

1. **cipher-review** of: `netlify.toml`, ADR-0002 Revision 4, headers-spec, provisioning and worker move, D4 wording implementation, 404 page.
2. **One combined Forge run:**
   - blank-page browser init and one C2 app rerun (Strict);
   - local header runtime tests and a repeatable route-coverage check;
   - D4 conditional checks (the seven items) and the P9 / P9blocked / P9c five points;
   - targeted regressions: dialog focus loop, Home 44 px, OCR with the new language data and both workers under the headers;
   - update tests that reference old worker paths or the old MSG1 text, recording old and new;
   - frozen hashes at start and end.
3. **Consolidated report to Natty** with deployment decisions: header approval, ADR-0002 status, notices fetch, language-data size, commit inventory and `.gitignore`, repo visibility, Netlify connection, deploy preview for H2 and H3.

## 4. Worker paths (old tests affected)

Workers now live at `/workers/opencv/opencv-worker.js` and `/workers/tesseract/worker.min.js`. The tests `tier1_verification.py` and `opencv_local_smoke.py` still reference the old path, so they are expected to fail until updated (not run).

## 5. Repository state

Everything since `8b951a6` is uncommitted. No commits, pushes or deployments are authorized.
