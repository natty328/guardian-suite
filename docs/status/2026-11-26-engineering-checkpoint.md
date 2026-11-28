# HANDOFF / engineering checkpoint — not test evidence

Date: 2026-11-26. Written by Quill from the evidence files named below, which Quill read. Items stated by Orion that Quill did not see in a file are marked "as stated by Orion". This file adds no test results. Where it names a result, the result belongs to Forge's file, and Forge's file wins if the two differ.

Nothing here makes a privacy or accessibility claim. No wording for users is approved by this file. Nothing is called Verified: Forge's files report PASS, FAIL, REVIEW and similar results but do not mark any item "verified", so this file uses **Tested** and states passed, failed or incomplete each time.

## 1. State

- Branch `feat/mvp-core`, HEAD `8b951a6`. Everything since then is uncommitted. No commit, push, PR, deploy or hosting connection has been authorized.
- Frozen files: 8 of 8 hashes unchanged. Forge's start and end checks are in [targeted verification](2026-11-26-targeted-verification.md) (section 1, "IDENTICAL") and [C2 final rerun](2026-11-26-c2-final-rerun.md) ("frozen: identical start/end"). Orion's read-only check on 2026-11-26 is as stated by Orion; Quill has not seen its output.
- Scope of what follows: local testing only, one machine, Chrome 158.0.8127.89. No hosted (Netlify) behavior has been tested.

## 2. Evidence index for this batch

| File | What it is | Result as emitted |
|---|---|---|
| [2026-11-26-c2-prep-and-baseline.md](2026-11-26-c2-prep-and-baseline.md) | Launcher v2, probe redirection, new browser-only baseline, axe-core provenance | Dev run OVERALL FAIL (one `browser_ui` row in `pre`); probe batch PASS 10 / REVIEW 2 (third attempt); baseline OVERALL REVIEW. No application verdict. |
| [2026-11-26-targeted-verification.md](2026-11-26-targeted-verification.md) | Storage messages, P5, axe-core, legacy harness check, header route coverage | See sections 3 to 5 below |
| [2026-11-26-c2-final-rerun.md](2026-11-26-c2-final-rerun.md) | Strict application network rerun, launcher v3 (settle wait) | OVERALL FAIL (exit 1) |
| 2026-11-26-security-review-correction-batch.md (security review retained privately) | Security review by cipher-review, not test evidence | Blocking: no |

Earlier files (2026-11-25): [recovery checkpoint](2026-11-25-recovery-checkpoint.md), [checkpoint 2](2026-11-25-checkpoint-2.md), [C2 harness rev4](2026-11-25-c2-harness-rev4.md), [combined verification](2026-11-25-combined-verification.md), [combined verification 2](2026-11-25-combined-verification-2.md), and the security reviews C2 harness rev4 G1/G2 (security review retained privately), headers, deps, D4 (security review retained privately) and F3/F4 corrections (security review retained privately). Where the 2026-11-26 files reuse or replace a 2026-11-25 row, Forge says so in its own file; Quill does not restate it.

## 3. Network

Characterization (Natty's wording): "No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL."

- Result as emitted in the [final rerun](2026-11-26-c2-final-rerun.md): `pre` FAIL; `p1-load`, `p1b-idle`, `p2-scan`, `p2b-idle`, `p3-actions`, `p4-resources`, `p5-pageclose`, `post` REVIEW. OVERALL FAIL.
- Cause of the FAIL: one start-up `browser_ui` row, `GET Stylesheet chrome://theme/colors.css`, on the `chrome://omnibox-popup.top-chrome/` target, in phase `pre`, before any app page was loaded. Forge reports 0 rows attributed to the app, and 0 requests reached its second test server.
- All later phases are REVIEW from Chrome background activity only (failed Google-host lookups and unattributed no-data connects, also present in the browser-only baseline).
- No further reruns are authorized. Any reclassification of a start-up `browser_ui` row needs Natty's "yes". Forge did not change it.
- This is not a privacy claim. P1b and P12 stay held. Local loopback only; real-host behavior is not covered.

## 4. Items Forge ran: results and what is still conditional

All rows below are **Tested**, with the outcome stated. Source: [targeted verification](2026-11-26-targeted-verification.md). Forge notes it cannot verify its own test code and that the new test code has had no independent review.

| Item | Status | Outcome (Forge's rows) | Still conditional |
|---|---|---|---|
| Storage-message points 1 to 6 (P14, P14b, P9 mapping, P9b, P4c, "deletion waiting" text sweep) | Tested, passed (34 PASS, 0 other in run A) | P14 in the Reset dialog for a Reset pending in this tab; P14b for blocked access without a pending Reset; recovery by Try again | Wording markers stay `conditional-d4` until Natty releases them. Not tested: a real bfcache restore, Firefox, Safari, a UNKNOWN-code load error in the UI. |
| P5 (result-not-saved note) | Tested, passed | Hidden after a confirmed Save and after a failed Undo; visible again after a confirmed Undo; absent on the practice result | An "uncertain" Undo other than an injected delete rejection was not tested. |
| D-A revised mapping (BLOCKED shows P9 + P9blocked, no link) | Tested, passed | `P9-MAP` and the `P9-E2E-*` and `P9-RECOVER-*` rows PASS | Injected faults approximate real browser errors; `P9-DUP` is artificial. |
| P14 and P14b | Tested, passed for the scenarios run; one result needs a decision | `P14X-USER-PATHS` is **REVIEW** (see D-1 below) | P14 on My assessments appeared only after a synthetic `pageshow`. |
| axe-core 4.14.1, automated only | Tested, passed (0 violations, 0 "incomplete", 40 page/state/theme runs) | Planted-fault control caught seven rule ids | **Not accessibility clearance.** Screen-reader and manual keyboard checks are NOTRUN, so accessibility verification is **INCOMPLETE**. |
| Header route coverage (`header_coverage_check.py`) | Tested, incomplete (REVIEW, exit 1) | Only the 3 documented known gaps remain: `/.DS_Store`, `/404`, `/index` | Local, documented-glob assumption; says nothing about Netlify's real behavior. |
| Legacy Tier-1 and OpenCV smoke cases after the worker-path change | Tested, mixed (FAIL and INCONCLUSIVE rows) | Path works (preflight, direct-worker cases PASS) | See D-3 below. |

## 5. Open findings and decisions for Natty

From Forge's targeted report (section 10):

- **D-1.** P14 on My assessments is reached only after a back/forward-cache restore (tested with a synthetic `pageshow`). A real reload of the same tab shows P14b, because the pending flag is held in memory. Needs a decision (Natty, Wren, Sage).
- **D-3.** Stale legacy Tier-1 and smoke cases: `T1-A02`, `C12`, `C18` FAIL; `T1-NEW5`, `C07`, `C09`, `C13`, `C15`, `C16` INCONCLUSIVE; smoke `C7a` FAIL. Forge reports these as not path errors (the old harnesses no longer match the current app). Options: update, replace or retire. Not fixed.
- **D-4.** `storage_v2_runtime_check.py` `T8-static` FAIL: a substring search that also matches comments. Changing a security check needs Natty's "yes".
- **D-6.** `netlify.toml` changed since the 2026-11-25 header runtime evidence (`cebe9a2e…` to `2821c17e…`), comment-only per Atlas (as stated by Orion; cipher-review could not confirm it without a diff, see its finding F2). The header runtime rows of the 2026-11-25 file were not rerun.

Not in Forge's list but open: D-2 (a closed dialog's hidden element still holds the P14 text; Info, Sage) and D-5 (accessibility incomplete).

## 6. Hosted verification still required (not authorized)

A Netlify preview is needed for: F1 (wildcard depth), F2 (404 headers) and real response headers. After that: ADR-0002 status and final header approval by Natty. ADR-0002 stays Proposed. No preview, connection or deployment is authorized.

## 7. Publication-clearance items (Natty, 2026-11-26, as relayed by Orion)

- `is-url`: preserve the upstream MIT text. No copyright holder has been identified. Do not invent an attribution.
- Build-toolchain system-library notices: open.
- Whether giflib and openlibm are included: open.
- Public redistribution clearance: pending.
- `public/vendor/README.md` contains internal project information (the owner's name, scratch-folder references, commit notes). It is served at `/vendor/README.md` (cipher-review F4, Info). Treat as a publication-inventory and deployment-content review item. Do not move or trim it yet.
- `.gitignore` still excludes the vendored OpenCV and Tesseract files.
- P1b and P12 are held. ADR-0002 is Proposed. The README draft and the publication specification wait for Workstream A.

## 8. Process notes (Open)

- Forge created and then removed a stray `scratchpad/` folder in the repo root on 2026-11-26. Orion confirmed it is gone.
- Earlier: Forge used a glob `rm -f` in its scratch folder; Sage ran a harmless `rm -f /dev/null`.
- Scratch folders left for Natty to delete: `forge-c2`, `forge-c2b`, `forge-c2c`, `forge-c2d`, `forge-storage`, `forge-combined`, `forge-combined2`, `forge-combined3`, `forge-prep4`, `forge-targeted`, `forge-c2-final`, `sage`, `vera`, `atlas` (the session scratchpad).

## 9. Next (every step is gated)

1. Owner review of this checkpoint.
2. Workstream A: read-only publication inventory per Publication Specification v1.0.
3. Commit grouping.
4. Push and repository visibility.
5. Netlify preview.
6. Deployed verification.

Each step needs Natty's own "yes". A passing network result is not a prerequisite for the first two (see the eleventh decision set in the [milestone record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md)).
