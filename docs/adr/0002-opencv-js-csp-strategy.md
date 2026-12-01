# ADR-0002: Running OpenCV.js under a strict CSP

- **Status:** Accepted with qualification (Natty, 2026-11-30). The qualification is the section "Acceptance and qualification (2026-11-30)" below and is part of the status: the acceptance cannot be quoted without it. The history sections keep the statuses they had when written (for example "Proposed" in Revisions 4 and 4.1); they are not rewritten.
- **Date:** 2026-11-21 (amended 2026-11-22; revised again 2026-11-22 after the Opus architecture review, see Review history item 8; Revision 4 on 2026-11-25, item 9; Revision 4.1, a documentation reconciliation, on 2026-11-25, item 10; Revision 5, the acceptance qualification, on 2026-11-30, item 11; Revision 6, public-deployment observations, on 2026-11-30, item 12)
- **Author:** Cipher. **Review status (corrected 2026-11-30):** cipher-review reviewed Revision 4 (2026-11-25, findings F1 to F4), the Revision 4.1 corrections (Blocking: no), a 2026-11-26 correction batch for the header rules, and on 2026-11-30 the acceptance criteria of this ADR (Blocking: yes on two owner decisions, CR-1 and CR-2, since decided by Natty; see the qualification section). The 4.1 review did not cover the ADR body below "Revision 4.1". **Revision 5 (item 11) and Revision 6 (item 12) have not had their own cipher-review pass.** cipher-review has not marked any of its own findings resolved.
- **Decision owner:** Natty

> Nothing here is "verified." Only Forge's recorded evidence in docs/status/ can verify. This ADR is a security-architecture decision record, **not a privacy verification**, and no privacy claim may be made publicly because of it. Policy strings below are the proposed design; the hosted and local observations that bear on them are listed, with their evidence type, in the qualification section. Items still unconfirmed are labeled **[UNCONFIRMED]**.

**Private files.** Files named in code style and not present in this repository are retained privately.

## Review history

1. Draft (Cipher, 2026-11-21): the pre-revision text was kept only in session scratch space and may disappear. The durable records are the review findings in `docs/status/2026-11-21-security-review-adr0002-draft.md` and, for the revision reviewed next, the SHA-256 in `docs/status/2026-11-21-security-review-adr0002-followup.md`.
2. cipher-review, 2026-11-21: eight findings, saved verbatim at `docs/status/2026-11-21-security-review-adr0002-draft.md`.
3. Revision (Cipher, 2026-11-21): addressed all eight findings.
4. Follow-up cipher-review, 2026-11-21 (`docs/status/2026-11-21-security-review-adr0002-followup.md`): no blockers; five Low wording fixes applied.
5. Wording-only fixes after item 4; no further review was requested at that time.
6. Amendment (Cipher, 2026-11-22): added the nested-worker and `data:` Wasm concerns, raised as findings #1 and #2 in `docs/status/2026-11-22-security-review-extraction-pipeline.md` (smoke-test evidence: `docs/status/2026-11-22-opencv-local-smoke-test.md`, row 7), plus tests 12 and 13.
7. Opus architecture review, 2026-11-22: saved verbatim at `docs/status/2026-11-22-security-review-adr0002-opus-architecture.md`. Verdict: not ready to move toward acceptance. Findings H1, H2, M1-M5, L1-L4, I1-I3.
8. **This revision (Cipher, 2026-11-22), still Proposed:** addresses all nine items of that review's "Required ADR edits". Replaces superseded text (old Concern A and B, old mandatory design 1-2, old tests 6, 12, 13). It needs a new cipher-review pass and Forge's evidence before anyone is asked to accept it. Finding-to-section map: H1 -> "Page CSP and companion headers"; H2 -> Concern A and "Worker policies"; M1 -> Concern B and test 6; M2 -> "Residual reach"; M3 -> "Residual reach" (storage); M4, M5 -> "Netlify rules"; L1 -> "Risk acceptance"; L2 -> tests 12, 15; L3 -> "Worker policies" and "Reporting"; L4 -> "Companion headers"; I1 -> "Where each test runs"; I2 -> "Future Tesseract worker"; item 9 -> `knowledge/security/sources.md`.

9. **Revision 4 (Cipher, 2026-11-25), still Proposed:** records Natty's choice of Option 2 with safeguards and rewrites the header architecture (partitioned per-path rules, separate OCR worker policy, new directory layout). Where Revision 4 conflicts with text below, **Revision 4 wins**; the older text is kept as history and marked "superseded" where it matters. Numbering used here: revision 1 = item 3 (2026-11-21), revision 2 = item 6 (2026-11-22 amendment), revision 3 = item 8 (2026-11-22), revision 4 = this one. It needs a new cipher-review pass and Forge's runtime evidence.

10. **Revision 4.1 (Cipher, 2026-11-25), still Proposed:** reconciles Revision 4 with the implementation after cipher-review findings F3 and F4. Documentation only. It corrects counts, paths and the language-data note and records limitations. It is not architectural acceptance and not deployment authorization. See "Revision 4.1" below.

11. **Revision 5 (Cipher, 2026-11-30), under Natty's Gate 2 authorization:** records Natty's 2026-11-30 owner decisions (CR-1 and CR-2 risk acceptances, the Option 2 scope and expiry, F1, F2, and the change of status to "Accepted with qualification"). It adds the section "Acceptance and qualification (2026-11-30)", corrects stale review-status and "unconfirmed" statements in place (each marked "Revision 5"), and updates the "Approvals needed" list. It changes no policy string, rule or code. The original decision history and cipher-review's findings are preserved; no unmet, untested or partly tested criterion is marked as passed. It needs its own cipher-review pass.

12. **Revision 6 (Cipher, 2026-11-30), under Natty's Step 5 authorization:** reconciles this ADR with the owner's public-deployment observations (signed-out, after Netlify "Make public", `main@ff29218`) and the previously accepted residual risks. It updates "production and public-visitor state not observed" to "observed by the owner on 2026-11-30 (scoped)" in the places that said so, records the Netlify platform HUD as a hosting-platform behaviour, and lists remaining owner decisions. It changes no policy string, rule, code, review date (2027-02-28), expiry (2027-03-31) or status, and upgrades no criterion. It needs its own cipher-review pass. See "Revision 6" after section 8.

## Acceptance and qualification (2026-11-30)

**Status: Accepted with qualification (Natty, 2026-11-30).** Natty's decision, quoted from her chat message of 2026-11-30 as recorded by Orion: "I approve changing ADR-0002 from Proposed to Accepted with qualification." She added: "Preserve the original decision history and cipher-review's findings. Do not retrospectively mark unmet or untested criteria as passed."

**What is accepted.** The header and CSP architecture only: partitioned per-path rules, no `/*` rule, `'unsafe-eval'` scoped to `/workers/opencv/*`, a separate OCR worker policy, as deployed from `main@60eedd8` on a private (access-controlled) Netlify deployment. The hosted evidence in sections 4 to 6 comes from that private deployment. **Revision 6:** the production and public-visitor state was observed by the owner on 2026-11-30 (scoped), signed-out, at `main@ff29218`, a different revision from `main@60eedd8`; the scope and limits are in "Revision 6" after section 8. It rests on two kinds of evidence that must not be merged: owner-reported hosted observations (not agent-executed, not reproduced by the project's test tooling) and agent-executed local tests against a local model of Netlify. Neither is a Forge verification of the hosted site.

**Review record.** The acceptance review is `2026-11-30-security-review-adr0002-acceptance.md` (security review by cipher-review, Sonnet, not test evidence; private, class C, referenced by name only and not linked). Its findings CR-1 to CR-9 are preserved unchanged in that file. It was "Blocking: yes" because of two owner decisions (CR-1, CR-2). Natty has made those decisions (sections 1 and 3). cipher-review has not re-run since, and nothing here marks a finding "resolved".

### 1. CR-1: accepted risk, OpenCV artifact

Natty's decision, quoted:

> "I accept the underlying risk identified in CR-1, with the following clarification:
> Guardian Suite v1.0.0 uses the official upstream OpenCV.js 5.1.0 release artifact. Its identity has previously been checked against the upstream release, but its build provenance, reproducibility and internal behavior have not been independently established or comprehensively audited by this project.
> The artifact processes image pixels, executes within a dedicated worker that permits dynamic code execution, and may access browser storage APIs available to that worker.
> Restrictive response headers are an important security control, but they do not constitute proof of universal network isolation or eliminate the risks associated with executing third-party code.
> I accept these residual risks within the explicitly limited scope and duration defined below.
> Forge must confirm the required deployed security headers following each application deployment. Preserve the distinction between the previously established upstream artifact identity and the outstanding hosted artifact hash verification."

Two different things are kept apart:

| Item | State |
|---|---|
| Upstream artifact identity (the file as published upstream, SHA-256 in "Artifact provenance" below) | Checked earlier, as stated by Natty. This ADR does not re-establish it. Its build provenance, reproducibility and behavior remain unestablished. |
| Hosted artifact hash (the bytes actually served by the deployed site) | **Not observed. Outstanding.** No evidence compares the deployed `opencv.js` SHA-256 with the pinned hash (criterion 13 below: Unmet). |

The wording proposed under "Risk acceptance wording for Natty" below is kept as history. Natty accepted the underlying risk with her clarification above, within the scope in section 2.

### 2. Option 2: scope, duration and review

Natty's decision: Option 2 is authorized under these conditions.

| Condition | Decision |
|---|---|
| Scope | Guardian Suite v1.0.0 (Computer Vision Edition), including maintenance releases that do not materially alter the accepted security architecture or risk profile |
| Environment | The production deployment and its associated development and verification environments |
| Effective date | 2026-11-30 |
| Progress review | No later than 2027-02-28 |
| Expiry | 2027-03-31, or replacement with an appropriately validated self-built OpenCV artifact, whichever occurs first |
| Renewal | None automatic. If the underlying risks remain unresolved at expiry, continued public operation needs a new explicit owner decision supported by updated evidence |
| Transfer | Does not automatically transfer to Guardian Suite v2.0.0 (Capstone Edition) |
| If not renewed or replaced | The affected public functionality must be suspended |
| Material change | Any material change to the OpenCV artifact, the worker architecture, the CSP configuration or the associated risk profile requires reassessment before deployment |

Option 1 (a validated self-built OpenCV) remains the route that replaces this exception. Installing a toolchain still needs Natty's separate approval.

### 3. CR-2: worker storage residual (named, time-limited)

Natty's decision, quoted verbatim from her chat message of 2026-11-30 (as recorded in the milestone brief, "Owner decisions, 2026-11-30"):

> "I accept CR-2 as a named, time-limited residual risk for the Computer Vision Edition.
> The current Reset app data implementation addresses the application's defined storage lifecycle but does not establish comprehensive removal of every form of storage that third-party worker code could potentially create.
> Test 16 remains NOT RUN. This decision does not imply that the test passed or that such additional storage was observed.
> No comprehensive storage-erasure or secure-deletion claim is authorized.
> Address worker storage coverage, Reset behavior and the associated verification requirements as part of the next security architecture milestone, subject to the same March 31, 2027 expiration and February 28 progress review.
> No implementation changes are authorized for CR-2 during the current release preparation."

**Revision 5 note (2026-11-30):** the scope of the erasure-claim rule is applied by this project to the UI, the README and all docs. Those words are Cipher's application of her sentence, not part of her quote.

For the code facts behind this, see "Residual reach of the worker" (storage row) and the Reset requirement below. As of the 2026-11-30 review, the reset code deletes only the `scamshield` database.

### 4. F1 and F2

- **F1 (wildcard depth): accepted for tested paths only.** The owner observed the expected header set on hosted responses at depths 2 and 3 for six paths: three nested script paths under `/js/`, `/vendor/opencv/opencv.js`, one `relaxedsimd-lstm` Tesseract core under `/vendor/tesseract/core/`, and `/vendor/tesseract/lang/eng.traineddata.gz`. This is not extrapolated. The `simd-lstm` and plain `lstm` cores were not requested, and other nested paths were not tested.
- **F2 (404 coverage): closed by owner risk acceptance, not by coverage.** Natty accepted the confirmed absence of custom security headers on unmatched 404 paths as a documented residual risk for the current static fallback page, and accepted the unstyled nested 404 that the restrictive path-specific CSP produces. Her wording: "These F2 decisions must not be interpreted as confirmation that all 404 responses receive the intended custom security headers." **This does not establish that all 404 responses receive the intended custom security headers.** One observation points the other way: a missing file under `/js/` returned that directory's script headers. A 404 under another directory rule, for example `/workers/opencv/*` (where the response would carry `'unsafe-eval'`), is inferred and untested. The 404 page is static and does not echo the URL.

### 5. Evidence gaps carried forward

All are Low or Info in the review and stay open. No retest is requested by this ADR.

- The deployed `opencv.js` SHA-256 was not observed (see section 1).
- For the page, scan, OpenCV-worker and OCR-worker responses only the CSP line was reported. Absence of the companion headers on the worker responses, the header count and the separator were not reported. One pasted block covered ten URLs.
- The `simd-lstm` and plain `lstm` cores were not requested. H4 and H11 were not run. Firefox and Safari are not covered (Chrome is the required browser).
- The hosted session ran with Netlify's authenticated private-preview toolbar present. The ADR's own rule says the privacy verification must not run on a page with the toolbar injected. The owner reported these observations as not a privacy verification, and the toolbar and Drawer configuration remain accepted by Natty with no CSP relaxation authorized. The public-visitor state is to be re-checked in the unauthenticated smoke test. **Revision 6:** observed by the owner on 2026-11-30 (scoped): no editing toolbar was visible, but Netlify's platform HUD is injected on public pages (see "Revision 6"). The rule above is therefore still not met for public pages. Natty (2026-11-30): "I accept the observed Netlify platform branding and HUD behaviour for v1.0.0. Do not weaken our CSP to accommodate it."
- **Docs conflict (CR-9, to refresh):** this ADR (see "Background") and an independent reviewer's source notes read Netlify's documentation as saying a wildcard matches within a path segment. The owner's hosted observation shows a match at depths 2 and 3. The observation controls for the tested paths only. Cipher is to refresh the unconfirmed list in `knowledge/cipher/sources.md` (S20). Netlify's page was not re-read for Revision 5.

### 6. Criterion status

Taken from the 2026-11-30 acceptance review, adapted. Nothing is upgraded. Evidence types: **owner-reported hosted** (not agent-executed, not reproduced); **agent-executed local** (a local model, not Netlify; run against an earlier header-rule hash and not rerun on the current one); **config-derived** (read from `netlify.toml`, not byte-compared with the deployed commit); **owner-accepted risk** (a decision, not evidence); **none**.

| # | Criterion | Evidence type | Status |
|---|---|---|---|
| 1 | Strict page CSP; no `'unsafe-eval'`, `'wasm-unsafe-eval'` or `'unsafe-inline'` on any page | config-derived; owner-reported hosted; agent-executed local | Met |
| 2 | `'unsafe-eval'` scoped exclusively to the OpenCV worker | config-derived; owner-reported hosted; agent-executed local | Met for tested responses (see F2, 404 inference) |
| 3 | Separate policy for the OCR worker | config-derived; owner-reported hosted; agent-executed local | Met |
| 4 | Worker files in separate directories | config-derived; owner-reported hosted | Met |
| 5 | Route-coverage check Part A | agent-executed local | Partially met (3 known gaps; self-test not rerun) |
| 6 | Raw headers on a hosted deployment: exactly one CSP header, no combined values | owner-reported hosted | Partially met (CSP lines only; count and separator unreported) |
| 7 | F1, wildcard depth | owner-reported hosted | Met for tested paths only |
| 8 | F2, 404 coverage | owner-reported hosted; owner-accepted risk | Closed by risk acceptance only, not by coverage |
| 9 | No unintended public route or worker resource without its policy | owner-reported hosted; agent-executed local | Met for tested paths; untested aliases remain fail-open |
| 10 | Test 6 / H5: OpenCV initializes under the strict worker CSP; probes blocked | agent-executed local; owner-reported hosted | Met |
| 11 | Test 12 / H8: nested workers blocked; test shown able to fail | agent-executed local (Chrome) | Met locally; hosted not run |
| 12 | Test 14 / H1: no page violations in normal use | agent-executed local; owner-reported hosted | Met |
| 13 | Deployed `opencv.js` SHA-256 equals the pinned hash | none | Unmet (no evidence) |
| 14 | H8b / S16: a CSP header on a script response does not break loading | agent-executed local; owner-reported hosted | Met |
| 15 | Drawer / private-preview toolbar absent for the privacy verification (rule: no injected platform code during the privacy verification) | owner-reported hosted; owner-accepted risk | **Revision 6:** observed by the owner on 2026-11-30 (scoped). No editing toolbar visible. **Two separate points.** (1) The verification itself remains **Not run / Held** (status unchanged). (2) Its precondition (no injected platform code during a privacy verification) is **not met on public pages**, because Netlify's platform HUD is injected there (owner-observed 2026-11-30, scoped). Any later verification must record the injection. Natty's exact words (2026-11-30): "I accept the observed Netlify platform branding and HUD behaviour for v1.0.0. Do not weaken our CSP to accommodate it." That is a decision, not evidence. This is not a new verification result, acceptance decision or criterion upgrade. |
| 16 | A cipher-review of the revision is recorded | prior reviews | Partially met (this Revision 5 text is not yet reviewed) |
| 17 | H12 / network guard: zero external observations | agent-executed local; owner-reported hosted | Unmet as emitted: the Strict network FAIL continues. **Revision 6:** the owner's public-state observation (application requests limited to the site and `blob:` URLs) is manual and is not a rerun; it does not cover the platform HUD's external resource. Not upgraded |
| 18 | Test 16: worker storage reach and Reset | config-derived; owner-reported hosted (app database removal only) | Not run (test 16 NOT RUN); residual accepted by Natty (section 3) |
| 19 | Natty accepts the risk (CR-1) | owner-accepted risk | Unmet at review time; decided by Natty on 2026-11-30, accepted in her own words (CR-1 clarification), not the reworded text (a decision, not evidence) |
| 20 | Scope of Option 2 | owner-accepted risk | Unmet at review time; decided by Natty on 2026-11-30 (a decision, not evidence) |
| 21 | Other bundled cores, H4, H11, non-Chrome browsers | agent-executed local | Not run (accepted or optional) |

### 7. What this acceptance does not do

- **The Strict network FAIL continues.** The last agent-executed network-guard rerun reported OVERALL FAIL as emitted. It had zero app-attributed rows; the FAIL came from one `chrome://` browser-UI row in the first phase. It is not reinterpreted here, and the hosted manual observation is not a rerun.
- **P1b and P12 stay held.** No public privacy claim may rest on this ADR.
- **This ADR is not a privacy verification.** Nothing here is Forge-verified.
- **No storage-erasure claim** (section 3). **No claim of universal network isolation**: response headers are a control, not a proof (section 1).
- **Header confirmation after each deployment.** Forge must confirm the required deployed security headers following every application deployment. Until Forge records that for a given deployment, the header state of that deployment is not confirmed.
- **Reassessment** is required before deployment on any material change (section 2).

### 8. Still needed

A cipher-review pass of this Revision 5 text; Forge's per-deployment header confirmation; the unauthenticated production smoke test; refresh of the Netlify-wildcard entry in Cipher's sources (CR-9); the next security-architecture milestone for CR-2; the 2027-02-28 progress review; a replacement or new owner decision by 2027-03-31. **Revision 6 status (2026-11-30):** the unauthenticated production smoke test was observed by the owner (scoped, see "Revision 6"). That is an owner observation, not a Forge run: Forge's per-deployment header confirmation, the hosted `opencv.js` hash (criterion 13) and a full-line header comparison are still needed. Everything else in this list is unchanged.

## Revision 6 (2026-11-30): public-deployment observations

Authorized by Natty on 2026-11-30 (Step 5, as relayed by Orion): reconcile this ADR with the completed hosted observations and the previously accepted risks, name any remaining owner decision, preserve the review deadline and the Option 2 expiry, and introduce no new architectural change. Nothing here is a Forge verification, a privacy verification, or a review.

### What was observed (owner-observed, 2026-11-30, signed-out, after Netlify "Make public", `main@ff29218`)

Not agent-executed and not reproduced by the project's tooling. The owner reported the CSP values as expected; the full lines were not pasted, so there was **no character-level comparison** with the spec.

- The production URL and the permalink are public (HTTP 200, expected CSP).
- The OpenCV worker carries the expected CSP including `'unsafe-eval'`; its console is empty.
- COOP and CORP are `same-origin`.
- The practice example completes.
- Application requests are limited to the site and `blob:` URLs.
- No editing toolbar is visible.
- Netlify's platform HUD (`hud?variant=public`, host `app.netlify.com`) is injected on public pages (see below).
- The unmatched 404 route shows the "Powered by Netlify" badge and has no custom CSP. This is the already accepted F2 risk (section 4), not a new finding.

### The platform HUD: a hosting-platform behaviour

The HUD is injected by Netlify's platform, not by application code and not by anything in `netlify.toml` or `public/`. It is recorded as a hosting-platform behaviour, distinct from the application.

- **On CSP-protected pages** its inline style and inline script were blocked by the app CSP (`style-src 'self'`, `script-src 'self'`). That is the CSP doing what it was designed to do. **The external HUD resource (host `app.netlify.com`) may still load; this was not established either way.**
- **Not generalized.** The blocking was observed on CSP-protected pages. It is **not** extended to the unmatched 404 route, which has no custom CSP (accepted F2 risk), and it is not claimed for any other path that has no rule.
- No CSP relaxation is authorized or proposed. Natty's exact words (2026-11-30): "I accept the observed Netlify platform branding and HUD behaviour for v1.0.0. Do not weaken our CSP to accommodate it." That acceptance is a decision, not evidence, and it does not make the HUD part of the application.

### What this changes and what it does not

| Item | Effect |
|---|---|
| "Production and public-visitor state not observed" (qualification intro, section 5, section 8) | Updated to "observed by the owner on 2026-11-30 (scoped)". Scope: the bullets above, one revision (`main@ff29218`), signed-out, one owner session. |
| Criterion 15 (no injected platform code for the privacy verification) | The verification itself remains **Not run / Held**. Its precondition is **not met on public pages** because of the HUD. Not a new verification result, acceptance decision or criterion upgrade. See the table row. |
| Criteria 1 to 4, 6, 10, 12, 14 | Unchanged. The public observation is consistent with them but is owner-reported, covers CSP lines only without a character comparison, and is at a different revision than the one named in "What is accepted". No row is moved to a higher status. |
| Criterion 13 (hosted `opencv.js` hash) | Still **Unmet (no evidence)**. |
| Criterion 17 and the Strict network FAIL | Unchanged. A manual "site and `blob:` only" observation is not a network-guard rerun, and it excludes the HUD resource by attribution, not by measurement. |
| Criterion 18, test 16, CR-2 | Unchanged: NOT RUN, accepted residual, no erasure claim. |
| Review date 2027-02-28; expiry 2027-03-31 | Unchanged. |
| Status | Unchanged: Accepted with qualification. |

**Revision difference.** "What is accepted" names `main@60eedd8`; the public observations were at `main@ff29218`. This ADR did not compare the header configuration of the two revisions. If `netlify.toml` or the worker layout differ, the "Material change" rule in section 2 applies. Forge's per-deployment header confirmation (section 7) is the control; until it is recorded for `ff29218`, that deployment's header state is not confirmed.

**Public claims.** Nothing here supports a public privacy claim. P1b and P12 stay held.

### Remaining owner decisions

1. **Privacy verification under the HUD (criterion 15, and criterion 17 attribution).** Natty accepted the HUD for v1.0.0 (her exact words are quoted above), but no recorded decision says how a future privacy or network verification may treat it: (a) keep the rule (no injected platform code), which cannot be met on the public Netlify deployment, so P1b and P12 stay held; or (b) allow Forge to run it with the HUD present and record any request to the platform host separately, labelled as platform-attributed and never counted as a pass. Natty's choice.
2. **Past approvals not recorded in her words** (Approvals needed list, still unticked): Atlas adding the header rules to the deployed configuration, vendoring the binary, and the deploy or Netlify connection. Natty either confirms each in her own words for the record, or they stay unticked as history. They do not change the Accepted with qualification status.

Not owner decisions, listed so they are not lost: a cipher-review pass of Revisions 5 and 6; Forge's header confirmation for `ff29218`; the hosted `opencv.js` hash; the Netlify-wildcard source refresh (CR-9); the next security-architecture milestone for CR-2; the 2027-02-28 progress review. The status stays "Accepted with qualification" until 2027-03-31 or a validated self-built OpenCV, by Natty's own conditions in section 2.

## Revision 4 (2026-11-25): Option 2 with safeguards

> **Corrected by Revision 4.1 below:** the rule count (23, now 25), the OCR worker path, the layout paragraph and the W-OCR table row in this section are out of date. They are kept unchanged as history.

### Natty's direction (2026-11-25, quoted from chat as relayed by Orion; Natty's own words)

> "2. Security headers — Option 2 approved with safeguards
> * Strict CSP for application pages.
> * Scope the necessary unsafe-eval exception exclusively to the OpenCV worker.
> * Include an appropriate separate policy for the OCR worker.
> * Approve moving worker files into separate directories to isolate header policies.
> * Revise ADR-0002 to accurately document the architecture, trade-offs and residual risks.
> * Investigate restrictive default coverage without conflicting CSP headers. If this is not feasible, document the limitation and implement a route-coverage check.
> * Verify that no unintended public routes or worker resources are left without their intended security policies.
> * Independent security review and runtime testing remain required."

Natty also approved the milestone ("I launch the milestone: yes."). This is a direction to build and test, not acceptance of the ADR: status stays Proposed, the risk-acceptance wording below is not yet accepted, and nothing here is verified. The exact headers are in `docs/security/headers-spec.md` (not published) (23 `[[headers]]` blocks when this was written; the spec now has 25, see Corrections to Revision 4); this section is the reasoning.

### Final architecture

- **Option 2:** the vendored, self-hosted `opencv.js` (never loaded from docs.opencv.org at runtime) runs only inside a dedicated worker whose entry script carries `'unsafe-eval'`. Option 1 (custom build) stays the recommended route for a public release (see Recommendation).
- **Layout (planned by Atlas, reconcile at build):** OpenCV worker entry `/workers/opencv/opencv-worker.js` (alone in its directory), which `importScripts('/vendor/opencv/opencv.js')`. The OCR worker entry stays `/vendor/tesseract/worker.min.js`, with `/vendor/tesseract/{tesseract.min.js,core/,lang/}` as separate non-overlapping paths. As of 2026-11-25 the repository still has the old layout (`public/js/extraction/opencv-worker.js`, no `public/workers/`). This replaces the earlier proposal to move the entry worker "to avoid a `/js/*` glob" (decision 6, now approved by Natty).
- **Page CSP stays strict.** No `'unsafe-eval'`, no `'wasm-unsafe-eval'`, no `'unsafe-inline'` on any page. Never widen it to make a worker work.

### Per-path policies

| Class | Applies to | CSP (proposed, untested) |
|---|---|---|
| P-STATIC | index, about, how-it-works, assessments, resources | `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'` |
| P-SCAN | scamshield | same, but `img-src 'self' blob:; connect-src 'self'; worker-src 'self'` |
| W-OPENCV | `/workers/opencv/*` | `default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; worker-src 'none'` |
| W-OCR | `/workers/tesseract/worker.min.js` (moved from `/vendor/tesseract/`; see Corrections to Revision 4) | `default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; worker-src 'none'` |
| INERT-SCRIPT | every other script file | `default-src 'none'; frame-ancestors 'none'` |
| INERT-ASSET | CSS, SVG, PNG, data and README files | `default-src 'none'; frame-ancestors 'none'; sandbox` |

Corrections to earlier text, from reading the current pages (2026-11-25): pages load same-origin SVGs, so `img-src 'self'` is needed (the earlier `img-src blob:` alone was wrong); the scan page fetches `samples/demo-message.png`, so it needs same-origin `connect-src` (other pages have no fetch and keep `'none'`); the OCR worker is started with `workerBlobURL: false`, so no `blob:` worker source is needed; `theme-early.js` is an external classic script, so it runs under `script-src 'self'` with no hash or `'unsafe-inline'` and must stay external. No inline `<script>`, `<style>`, `style=` attribute or JS style write was found in the pages or `public/js`.

**What Tesseract.js 7.0.0 needs (static reading of the vendored files, nothing run; mark for Forge tests H6, H7):** the worker `importScripts` the core (`script-src 'self'`); the core `*.wasm.js` files embed the Wasm as base64 text and decode it in script, then `WebAssembly.instantiate` (`'wasm-unsafe-eval'`, no `data:` fetch seen, no `.wasm` file); the worker `fetch`es `eng.traineddata.gz` (`connect-src 'self'`); no `eval(` anywhere, and one `new Function("return this")` in a webpack global-object shim that returns `globalThis` first (so `'unsafe-eval'` is not requested); no `new Worker` or `pthread` strings in the cores (so `worker-src 'none'`). Not run, so every point is **unconfirmed** until Forge.

### Companion headers

All rules carry `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` and `Cross-Origin-Resource-Policy: same-origin`. HTML rules add `X-Frame-Options: DENY` (in addition to `frame-ancestors 'none'`), `Cross-Origin-Opener-Policy: same-origin` (documents only; harmless here because outbound curated links use `rel="noopener noreferrer"`) and a `Permissions-Policy` that denies camera, microphone, geolocation, payment, usb, serial, hid, bluetooth, display-capture and browsing-topics (names confirmed against MDN, read 2026-11-25, summary only; MDN marks the header experimental). **No `Cross-Origin-Embedder-Policy`**: not required by anything, and COOP plus COEP would make the origin cross-origin isolated (stronger timers for hostile worker code). No reporting header (network behavior). HSTS is not set by us; record what Netlify sends.

### Netlify rules: partition, not default (investigation result)

Question from Natty: can a strict `/*` CSP coexist with the worker exception without conflicting headers?

- Netlify's Headers and File-based-configuration pages (read 2026-11-25, summaries) say same-name values **within one rule** are concatenated with commas. They say **nothing** about overlapping rules from different paths (replace, merge, first match, most specific), about `_headers` versus `netlify.toml`, about `*` crossing `/` mid-path, or about pretty URLs, trailing slashes and the 404 page.
- If a strict `/*` and a worker rule were concatenated, the browser would enforce both and the intersection would remove `'unsafe-eval'` (the OpenCV worker fails closed). If a specific rule replaced the general one, it would work. Documentation cannot tell which, and a security default must not rest on undocumented behavior.
- A `<meta>` CSP cannot set a worker's policy. Edge Functions or Functions would be server code (needs its own ADR, and the no-proxy rule below). A separate origin for the worker is an external service. None is proposed.

**Conclusion:** a restrictive, conflict-free **default** is **not feasible on documented behavior**. Adopted design: **partition**. Every response path matches exactly one `[[headers]]` rule, each rule carries the complete header set, and no `/*` rule exists, so nothing depends on merge behavior. Limitation, stated plainly: any path no rule names gets **no CSP** (fail-open). Control: the route-coverage check in `headers-spec.md` (offline Part A on every change to `netlify.toml` or `public/`, plus Part B on a deploy preview), which fails on any uncovered, doubly covered or dead rule and on any `'unsafe-eval'` outside `/workers/opencv/*`. An optional observation test (H4) can show real Netlify precedence; even a favorable result does not by itself justify switching to a `/*` default.

Unintended public routes found in the tree today: `public/vendor/README.md` and `public/samples/README.md` would be served (both given rules); `public/.DS_Store` exists locally (git-ignored, but a folder deploy could publish it). Orion to decide whether to move or exclude them.

### Trade-offs and residual risks (new or restated)

1. **Fail-open on unlisted paths** (above). A new top-level file, directory or HTML page has no CSP until a rule is added.
2. **`'unsafe-eval'` plus an unverified 15.9 MB binary** in the OpenCV worker. Risk acceptance wording (unchanged, not yet accepted by Natty) is below. **Revision 5 note: see section 1.** The exception is limited to one response path, and the worker is held from the network by `connect-src 'none'` and from nesting by `worker-src 'none'`, but only if Netlify applies the header to that path (covered by the route check and H2).
3. **INERT-SCRIPT and "ignored as a script" behavior is unverified** (S16). The design assumes a CSP header on a response loaded by `<script>`, a module import or `importScripts` has no effect on that load, and that the same file started as a worker is held to `default-src 'none'`. Tests H5, H6, H8b, H10 decide. If a browser applies the header to the load, the app fails closed (visible), not open.
4. **OCR worker keeps `connect-src 'self'`** (language data). Residual: a same-origin GET channel (data in a query string reaches Netlify logs). It cannot be path-limited without the deploy host. The scan page also has `connect-src 'self'` for the sample image fetch. Both are the "same-origin reach" class in the table below, and the no-proxy rule keeps it from becoming third-party reach. Possible later tightening: the page fetches the language data and hands it to the worker (needs Vera and a Tesseract option, unconfirmed), and drop the sample `fetch`.
5. **Worker storage access** (Concern M3) is unchanged by this revision; the OCR worker has the same same-origin storage reach as the OpenCV worker. Nexus's reset design must clear all origin storage; test 16 stays.
6. **Browser differences:** Chrome is the required browser; Firefox and Safari behavior for worker CSP enforcement is untested.
7. **Netlify behavior unknown or undocumented:** precedence, `*` depth, pretty URLs, trailing slash, 404 headers, deploy-preview drawer script, HSTS. All are tested only on a deploy preview (needs Natty's approval).
8. **Cipher's changes are unreviewed and unverified.** Per CLAUDE.md, a separate cipher-review pass and Forge's runtime evidence are required before anything is called done.

### Test list

Superseded by `headers-spec.md` tests H1-H12 for the header work (page CSP, route coverage Part A and B, OpenCV init and probes, `'unsafe-eval'` confinement, OCR under W-OCR and its probes, nested workers, inert-header side effects, `crossOriginIsolated`). Tests 1-18 below remain for the questions they cover (for example 12, 16, 17) and are not removed.

## Revision 4.1 (2026-11-25): reconciliation with the implementation

**Status stays "Proposed, pending Natty".** This is a documentation correction. It is not architectural acceptance, not a risk acceptance and not deployment authorization. Nothing here is verified; it needs a new cipher-review pass and Forge's evidence.

### Authorization (Natty, 2026-11-25, quoted from chat as relayed by Orion)

> "* F3: Add the appropriate security header rule for the license notices file, consistent with the existing scoped-header strategy.
> * F4: Update ADR-0002 to accurately reflect the current implementation, including the actual rule count, worker paths, 404 rule, language-data artifact and applicable limitations.
> * Preserve ADR-0002's Proposed status. Documentation reconciliation is not architectural acceptance or deployment authorization.
> * Reconcile the headers specification with the actual implementation where necessary."

Source: `docs/status/2026-11-25-security-review-headers-deps-d4.md` (findings F1 to F4; a security review by cipher-review, not test evidence).

### Corrections to Revision 4 (the Revision 4 text above is kept as history)

| Item | Revision 4 said | As implemented (2026-11-25) |
|---|---|---|
| Rule count | 23 `[[headers]]` blocks | **25** with the F3 rule: 13 HTML (11 P-STATIC including `/404.html`, 2 P-SCAN), 2 worker entries, 4 inert-script, 6 inert-asset. `netlify.toml` had 24 before F3 (Atlas's parallel edit adds the 25th). No `/*` rule, no `_headers` file. |
| OpenCV worker | `/workers/opencv/opencv-worker.js`, "planned"; repo "still has the old layout" | Implemented: `/workers/opencv/opencv-worker.js`, alone in its directory, rule `/workers/opencv/*` (W-OPENCV). `public/workers/` exists. It still `importScripts('/vendor/opencv/opencv.js')`. |
| OCR worker | `/vendor/tesseract/worker.min.js` (stays) | Moved to **`/workers/tesseract/worker.min.js`** (`ocr.js` `WORKER_PATH`), exact-path rule with W-OCR unchanged. The old path no longer exists. Other `/vendor/tesseract/` rules (`tesseract.min.js`, `core/*`, `lang/*`) are unchanged. |
| 404 page | not mentioned | `public/404.html` exists (Natty approved it) with an exact `/404.html` rule carrying the P-STATIC set. No `/404` alias rule. |
| Notices file | not mentioned | `public/vendor/THIRD-PARTY-NOTICES.md` (about 100 KB) gets an exact rule with the **existing INERT-ASSET** header set, identical to the `/vendor/README.md` rule. No new directive. (F3) |
| Language data | not mentioned | `/vendor/tesseract/lang/eng.traineddata.gz` is now the official tesseract-ocr/tessdata `eng.traineddata` at tag 4.1.0 (git blob `f4744c20...`, same blob at 4.0.0 and `main`), Apache-2.0, 23,466,654 bytes raw, **10,838,384 bytes gzipped (about 10.8 MB)**, roughly 3.7 times the earlier `4.0.0_best_int` file it replaces. Provenance and hashes are in `public/vendor/README.md` (Atlas's record; Cipher did not recompute them). Served under `/vendor/tesseract/lang/*` (INERT-ASSET). It contains extra legacy-engine data that `oem` 1 should not use; whether it loads under the LSTM-only cores is untested (Forge H6). Size affects first-load time only; it adds no new policy. |

The policy strings (P-STATIC, P-SCAN, W-OPENCV, W-OCR, INERT-SCRIPT, INERT-ASSET) and companion headers are **unchanged**. Only paths, the two added exact rules and the counts changed. `docs/security/headers-spec.md` was reconciled the same day (paste block, path tables, counts, and a "Reconciliation history" section).

### Limitations (as written 2026-11-25, all then unconfirmed; Revision 5 status notes added 2026-11-30)

The original text below is kept as history. Where a hosted observation has since been reported by the owner, a "Revision 5 status" note says what it covers and what it does not. See "Acceptance and qualification (2026-11-30)".

1. **F1, wildcard depth.** Rules `/js/*`, `/workers/opencv/*`, `/vendor/opencv/*`, `/vendor/tesseract/core/*`, `/vendor/tesseract/lang/*`, `/css/*`, `/assets/*`, `/samples/*` assume `*` matches at any depth. Netlify's docs, as read, say a wildcard matches within a path segment. If it does not cross `/`, nested files (for example `/js/ui/dom.js`) get no CSP, and a failed match on `/workers/opencv/*` would be invisible because the worker still runs. Offline Part A uses our assumed glob and cannot settle this. Part B (raw headers on a preview for a nested path, both worker paths, `core/*.wasm.js` and `lang/eng.traineddata.gz`) can. If `*` is not recursive, add per-directory rules; never add `/*`. **Revision 5 status (2026-11-30):** no longer "unconfirmed" for the tested paths. The owner reported a hosted match with the expected header set at depths 2 and 3 for six paths (see qualification section 4). Confirmed for those paths only; other nested paths and the `simd-lstm` and plain `lstm` cores were not tested, and nothing is extrapolated. Docs conflict with Netlify's wording, to refresh: see qualification section 5.
2. **F2, 404.** A real 404 response is probably **not** covered by the `/404.html` rule: Netlify most likely matches header rules against the requested path, not the served file. Only a direct request for `/404.html` is then covered. Impact is low (static page, no inline code, no URL echo). To be recorded by Forge on a preview (H3); acceptance of any residual gap is Natty's. **Revision 5 status (2026-11-30):** the owner reported that an unmatched path returns only Netlify's own headers, with no custom headers. Natty closed F2 by explicit risk acceptance, not by coverage (qualification section 4). This does not establish that all 404 responses receive the intended custom security headers.
3. **Uncovered paths (F3).** `/.DS_Store` (local, git-ignored; a folder-based deploy could publish it; Natty decides whether to exclude it), `/index` and `/404` aliases, and trailing-slash, case-variant and `//` forms of page paths and worker paths. Add alias rules only if Part B shows they are reachable.
4. **Fail-open, in general.** Any path no rule names, or that a rule fails to match for the reasons above, is served with no CSP and no companion headers, and nothing in normal use shows it. The control is the route-coverage check (Part A offline on every change, Part B on a preview), which Forge runs. Cipher does not run or verify it.
5. **Other residuals from Revision 4 are unchanged:** same-origin `connect-src 'self'` on the scan page and the OCR worker (F5, a same-origin GET channel), the unverified OpenCV binary running with `'unsafe-eval'`, unconfirmed behavior of a CSP header on script responses (S16), worker storage reach, and Chrome-only coverage.

Still required before anything is called done (as written 2026-11-25; Revision 5 note: the review, the Part A run and Natty's status and risk decisions have since happened, with the results and gaps recorded in the qualification section, and none of them is a Forge verification of the hosted site): a cipher-review of this reconciliation and the F3 rule, Forge's Part A run (it will also byte-compare the spec and `netlify.toml`), and Natty's decision on status, risk acceptance and any deploy preview.

## Context

ADR-0001 runs OpenCV.js in a dedicated Web Worker on a static Netlify site with a strict CSP and no `'unsafe-eval'`.

Scratch runs (Chrome 157 headless, classic worker via `importScripts`; recorded as Forge evidence in `docs/status/2026-11-21-opencv-feasibility-evidence.md`; verdicts as recorded: CSP run FAIL, main rerun REVIEW):

- No CSP: init about 170 ms, `QRCodeDetector` decodes synthetic fixtures, no external connections.
- Page and worker under `default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self'; ...`: init fails with `EvalError`. No `securitypolicyviolation` events were captured. That is a harness gap, not proof none fire.
- Static inspection: the dynamic code is Emscripten embind glue (`new Function` in function-builder helpers), not OpenCV algorithm code. No `eval(` found. **[UNCONFIRMED]** (came via summaries).

**Forge's Tier 1 evidence does not test any header.** `docs/status/2026-11-22-tier1-verification-evidence.md` is a local run and uses no CSP. It says nothing about the page CSP, the worker CSP, Netlify, or any policy in this ADR. Do not cite it as support for them.

**Artifact provenance.** The candidate is a file served from `https://docs.opencv.org/5.1.0/opencv.js` (SHA-256 `efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64`, 15,855,937 bytes, Wasm base64-embedded) that self-reports OpenCV 5.1.0. Its build provenance is unverified. Its Emscripten glue is older than OpenCV 5.1.0's documented toolchain: that release's `modules/js/CMakeLists.txt` branches on Emscripten 3.1.54 (line 128) and 4.0.20 (lines 77-79) [OpenCV 5.1.0, fetched 2026-11-21]. A hash is a pin, not proof of legitimacy.

Question: how can ScamShield run OpenCV.js without weakening the page CSP?

## Background (with sources)

- `DYNAMIC_EXECUTION=0` means "we do not emit eval() and new Function()"; default is 1. The comment lists RELOCATABLE, `emscripten_run_script*` and `dlopen` as unavailable and does not mention embind (Emscripten `src/settings.js`, main branch, lines 1351-1379).
- Emscripten 1.38.30 `src/embind/embind.js` has `#if DYNAMIC_EXECUTION == 0` branches at lines 197, 850, 916, 1045. Whether the toolchain OpenCV 5.1.0 needs (3.1.54+ / 4.0.20+) still does so is **[UNCONFIRMED]**.
- `'wasm-unsafe-eval'` allows only Wasm compilation. `'unsafe-eval'` allows JS eval and Wasm and overrides it (MDN script-src; **[UNCONFIRMED]**, summary only). Both options need at least `'wasm-unsafe-eval'` in the worker.
- A worker's policy comes from its own script response. WHATWG "run a worker" builds the worker global scope's policy container from the response, then runs CSP initialization; "Blocked" becomes a network error (workers.html, lines 1573-1577). The creator's policy governs only whether the worker may be created (`worker-src`). Local schemes (`blob:`, `data:`) copy the creator's policy. The cited text does not state the no-header case, so a worker response with no CSP header **appears not to be covered by the page's CSP**; test 3 decides, per browser. **[UNCONFIRMED]** for the creator-versus-response split (reviewer's understanding, not read by Cipher).
- A CSP header on a response that is only used through `<script>`, a module import or `importScripts` is, to the reviewer's understanding, ignored by the browser. **[UNCONFIRMED]**. The "if run as a worker" policy below relies on this; tests 8 and 14 must show the app still works.
- Netlify `_headers`: wildcards match within a path segment, placeholders exclude `/` (docs lines 261-264). Same-name headers are "concatenated into a single header" (line 275). Unconfirmed: the separator (`,` or `;`), precedence between overlapping rules, whether `_headers` and `netlify.toml` combine, and whether query strings, case variants, `//` or percent-encoded paths still match. See "Netlify rules". **Revision 5 note (2026-11-30, docs conflict to refresh):** the owner's hosted observation shows a rule with `*` matching nested paths at depths 2 and 3. That observation controls for the tested paths only; it does not settle the documentation question, and Netlify's page was not re-read.
- `worker-src` fallback: when absent, the browser falls back to `child-src`, then `script-src`, then `default-src` (MDN `worker-src`; CSP3 1.3). So a worker policy without `worker-src` lets same-origin worker scripts start via `script-src 'self'`. Whether a worker's own policy governs workers it starts is suggested by CSP3 4.2 / 4.2.6 but **[UNCONFIRMED]** until test 12 runs. Only the first 100,000 of about 317,000 characters of CSP3 were read.
- CSP3 directive parsing: the reviewer's understanding is that a repeated directive within one policy string is ignored and the first wins. **[UNCONFIRMED]**; matters if Netlify joins same-name headers with `;` (see M5 under "Netlify rules").

## Page CSP and companion headers (H1)

Proposed, untested. Sent as an HTTP header, never a `<meta>` tag (a meta tag cannot set `frame-ancestors` and loads after earlier content).

**Page CSP (HTML responses):**

`default-src 'none'; script-src 'self'; style-src 'self'; img-src blob:; worker-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`

| Directive | Why |
|---|---|
| `default-src 'none'` | Deny anything not listed. |
| `script-src 'self'` | Same-origin module scripts only; no inline script, no eval, no `'wasm-unsafe-eval'` (no Wasm on the page). |
| `style-src 'self'` | One stylesheet; no `style=` attributes or JS `.style` use were found in a code read by the reviewer. |
| `img-src blob:` | The `blob:` preview `<img>`. Canvas `putImageData` needs no directive. Add `'self'` only if a same-origin image is added (it is a same-origin GET channel, see "Residual reach"). |
| `worker-src 'self'` | Lets the page start the one same-origin classic worker. It also lets the page start `opencv.js` as a worker; the "if run as a worker" policy covers that (H2). |
| `connect-src 'none'` | No fetch, XHR or WebSocket is used in `public/js` (reviewer's grep). |
| `object-src 'none'` | No plugins. Also implied by `default-src`; stated explicitly. |
| `base-uri 'none'`, `form-action 'none'`, `frame-ancestors 'none'` | These do not fall back to `default-src`, so they must be listed. `frame-ancestors` stops framing. |

`resources.html` may use the same string, or a stricter one without `script-src`, `worker-src` and `blob:` if it needs none. Optional later step: `require-trusted-types-for 'script'` (Chromium only; `new Worker(url)` would then need a Trusted Types policy, so it needs code and a test). Not proposed now.

**Companion headers (all paths; different header names, so no CSP joining issue):**

| Header | Why |
|---|---|
| `X-Content-Type-Options: nosniff` | Stops mis-typed files being run as scripts or workers. |
| `Referrer-Policy: no-referrer` | No URL leaks through the Referer header. |
| `Permissions-Policy` denying camera, microphone, geolocation, payment, usb, serial, hid, bluetooth, display-capture, browsing-topics | The app uses none; a compromised script cannot request them. Exact feature names **[UNCONFIRMED]**; confirm against current docs before writing. |
| `Cross-Origin-Opener-Policy: same-origin` | Isolates the browsing context group. |
| `Cross-Origin-Resource-Policy: same-origin` | Other sites cannot embed our files. |
| `X-Frame-Options: DENY` (HTML) | Fallback for browsers without `frame-ancestors`. |
| **No `Cross-Origin-Embedder-Policy`** (L4) | COEP plus COOP makes the page cross-origin isolated (`SharedArrayBuffer`, finer timers), which strengthens timing side channels for hostile worker code. Excluded unless a later ADR needs it (for example, multithreaded Tesseract). Test 17 checks `crossOriginIsolated === false`. |

HSTS: record what Netlify already sends. **[UNCONFIRMED]**.

**Reporting (L3):** production has **no** `report-uri`, no `report-to` and no `Reporting-Endpoints` header. A reporting endpoint is new network behavior, would need Natty's approval, and could leak URLs. Test 7 uses a local synthetic sink only, never in a production header.

## Concern A: a hostile `opencv.js` can nest itself as a worker (H2)

Under Option 2 the unverified binary already sits at a same-origin URL (`/vendor/opencv/opencv.js`). If it runs `new Worker('/vendor/opencv/opencv.js', {name: 'probe'})` (or starts a copy of the entry worker), the nested worker gets the policy of **its own response**. Today that response has no CSP, so the nested copy could tell it is nested, receive pixels by `postMessage`, and `fetch` them anywhere. The page's `worker-src 'self'` allows the same start from the page side. Starting a file such as `/js/app.js` is not the realistic path (it is a module; a classic worker would fail to parse it).

**Proposed controls (proposed, untested), in layers:**

1. `worker-src 'none'` in the worker CSP: blocks nested `new Worker(...)` from the entry worker if browsers enforce it. **[UNCONFIRMED]** until test 12.
2. An "if run as a worker" policy on **every `.js` response**, at minimum `/vendor/*` and `/js/*` (see "Worker policies"): if any script is started as a worker instead of loaded as a script, it gets `connect-src 'none'` and `worker-src 'none'`. This removes the single point of failure on one directive.
3. Keep the page CSP strict (a weak page CSP defeats the worker controls).

**Limitations, stated plainly:**

- Nothing has been run under CSP. The block must be shown to be able to fail first (test 12 runs the same attempt without the directive).
- Chrome, Firefox and Safari may differ on nested-worker enforcement. Chrome alone does not cover the others.
- Not covered by any CSP directive: `postMessage` to the page, same-origin `importScripts` GETs, and same-origin storage (see "Residual reach").
- Depends on Netlify applying the right header to the right path (see "Netlify rules"). A missing header leaves the gap open.
- `SharedWorker` and `navigator.serviceWorker` are, to the reviewer's knowledge, usually not exposed in dedicated workers. **[UNCONFIRMED]**. If undefined in the test, record "not exposed (N/A)", not a pass.

## Concern B: `data:` Wasm loading and `connect-src 'none'` (M1)

**Static evidence (Cipher's edit used the reviewer's reading of `public/vendor/opencv/opencv.js` line 30; Forge or Cipher should re-read to confirm):** `getBinaryPromise` first tries `fetch(wasmBinaryFile, {credentials: "same-origin"})` when `fetch` exists, and on failure falls back to `getBinary()`. `getBinary()` decodes the `data:` URL in script (`tryParseAsDataURI`). `wasmBinaryFile` is a `data:application/octet-stream;base64,...` URL. `instantiateAsync` skips streaming for `data:` URLs.

**Likely outcome under `connect-src 'none'` (runtime still unconfirmed):** one blocked `fetch(data:)` and one `connect-src` violation (blocked URI `data`) per init, then a successful in-script decode. That matches the 22 `data:` requests in smoke-test row 7. So OpenCV is expected to start, with one violation per init. Test 6 still decides the runtime outcome.

- **Never add `data:` to `connect-src`.** Not needed, and it widens the exfiltration surface.
- **Non-`SINGLE_FILE` build with `connect-src 'self'`: demoted.** Not needed unless test 6 contradicts the static reading. It would reopen a same-origin request path from the worker and needs the Option 1 toolchain.
- The in-script decode of about 15.6 MB is a performance cost, not a security one; test 6 records init time against the no-CSP run.
- Option 1: test 10 records whether a modern Emscripten `SINGLE_FILE` build still calls `fetch(data:)`. **[UNCONFIRMED]**.

## Options

### Option 1: Custom build with `-sDYNAMIC_EXECUTION=0`

Build via `platforms/js/build_js.py --build_flags="-sDYNAMIC_EXECUTION=0"`, self-host the output, keep `script-src 'self' 'wasm-unsafe-eval'` in the worker.

- **Flag plumbing:** `--build_flags` is appended to the flags string (build_js.py lines 197-198), passed as `CMAKE_C_FLAGS`/`CMAKE_CXX_FLAGS` (lines 171-174). The module sets `LINK_FLAGS` from `EMSCRIPTEN_LINK_FLAGS` (CMakeLists line 132). `-s SINGLE_FILE=1` is appended the same way (line 188). **That the flag reaches the link step is inferred, not proven.** Check the final link command in a real build.
- **Feasibility:** embind's behavior with `DYNAMIC_EXECUTION=0` in Emscripten 3.1.x-4.0.x is **[UNCONFIRMED]**. Pin an exact SDK version, then test. If embind still emits `new Function`, this option fails.
- **Cost:** high. Needs emsdk, Python, CMake and OpenCV source, all pinned, and either committed artifacts or a build step (which conflicts with ADR-0001's no-build MVP). **Installing emsdk needs Natty's explicit approval.**
- **Provenance:** removes the question of where the binary came from; output is rebuildable and auditable with recorded hashes.
- **Headers:** allows a fail-closed `/*` baseline (see "Netlify rules").
- **Acceptance test:** built output contains no `new Function` or `eval(`, initializes under the full strict worker CSP (no `'unsafe-eval'`), and `QRCodeDetector` decodes fixtures.

### Option 2: Vendored prebuilt file, self-hosted, worker-only `'unsafe-eval'`

Vendor the file above, serve it from our origin (never load from docs.opencv.org at runtime). The worker entry script response carries a CSP that adds `'unsafe-eval'`. `opencv.js`, loaded by `importScripts` from the entry script, runs under the worker's policy. As a **response**, `opencv.js` carries the "if run as a worker" policy (H2); that policy is meant to be ignored when the file is loaded by `importScripts` **[UNCONFIRMED]**. The page keeps the strict CSP.

- **Cost:** low, no toolchain. Atlas adds path-scoped headers (via Orion).
- **Size:** 15.86 MB (base64 overhead), costly on first load and mobile.
- **Licence:** Apache-2.0 expected **[UNCONFIRMED]**; confirm and record notices before vendoring.
- **Structural weakness:** the `'unsafe-eval'` exception forces non-overlapping header rules, which means no CSP on `/*` and a rule set that fails open (see "Netlify rules").
- **Risk acceptance:** see the dedicated section below.

## Worker policies (mandatory design; applies to either option)

> **Superseded in part by Revision 4:** the "if run as a worker" string below is replaced by INERT-SCRIPT (`default-src 'none'; frame-ancestors 'none'`), the `/js/*` layout caveat is resolved by the approved `/workers/opencv/` directory, and the OCR worker now has its own policy. Kept as history.

**Worker CSP**, on the entry worker response only (proposed, untested):

- Option 1: `default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'none'; worker-src 'none'`
- Option 2: `default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; worker-src 'none'`

Changes from the 2026-11-22 amendment: `child-src`, `frame-src`, `base-uri` and `form-action` are **dropped** because they do nothing here (L3). `child-src` is ignored once `worker-src` is present; `frame-src` has no effect in a dedicated worker, and neither do `base-uri` or `form-action`. Keeping them would give false assurance. `default-src 'none'` stays as a catch-all. `'self'` cannot be narrowed to one path without naming the host, which changes on each deploy preview.

**"If run as a worker" CSP**, on every `.js` response other than the entry worker, at minimum `/vendor/*` and `/js/*` (proposed, untested):

`default-src 'none'; script-src 'self'; connect-src 'none'; worker-src 'none'`

Purpose: a file loaded normally as a script, module or `importScripts` target should ignore this header **[UNCONFIRMED]**; a file started as a worker (H2) is held to no network and no nesting. It has no `'wasm-unsafe-eval'`, so such a worker also cannot compile Wasm.

**Layout caveat (historical; the entry worker has since moved to `/workers/opencv/opencv-worker.js`):** the entry worker was then `/js/extraction/opencv-worker.js`, which `/js/*` would match. If both rules match one response and Netlify joins them, the browser enforces both policies (if `,`) and the intersection blocks Wasm or `eval` in the entry worker. That breaks the feature (fails closed, test 6 would show it). Proposed fix: move the entry worker to its own directory, for example `/workers/opencv-worker.js`, so no glob covers it. That is a code change for Vera and needs Natty's decision (decision 6).

These strings are not adopted. Whether they behave as intended in any browser, and whether `opencv.js` still initializes under them, is unknown until tests 6, 12 and 8 are recorded.

## Netlify rules (M4, M5)

> **Superseded in part by Revision 4:** the proposed layout table below (a `/*` companion-header rule plus overlapping `/js/*` and `/vendor/*` rules) is replaced by the partition design in Revision 4 and `docs/security/headers-spec.md`: no `/*` rule, one rule per path, full header set in each. The "unconfirmed mechanics" list is still accurate (Netlify's docs remain silent on them, re-read 2026-11-25).

**Source of truth:** one config source only, `netlify.toml` (Atlas owns it). Do not also use `_headers`. How the two combine is **[UNCONFIRMED]**. Cipher proposes strings; Atlas applies them via Orion. Today `netlify.toml` has only `[build]`, with no `_headers`, `_redirects` or `netlify/` directory.

**Proposed layout:**

| Rule | Headers |
|---|---|
| `/*` | companion headers only (no CSP under Option 2) |
| Each HTML alias | page CSP |
| `/js/*` and `/vendor/*` | "if run as a worker" CSP |
| Entry worker path (own directory after the move) | worker CSP |

**HTML addresses that must each be listed:** `/`, `/index.html`, `/resources.html`, `/resources` (Netlify "pretty URLs", **[UNCONFIRMED]**), and the Netlify default 404 page (path and behavior **[UNCONFIRMED]**; record how it is served). Any HTML file added later gets no CSP unless a rule is added; test 8 walks every file under `public/` to catch that.

**Fail-open versus fail-closed, by option:**

- **Option 1** can put a strict baseline CSP on `/*` and tighter per-path rules. If Netlify joins same-name headers with `,`, the browser enforces both and overlap only tightens, so it fails closed. The entry worker still must not be matched by a rule whose `script-src` lacks `'wasm-unsafe-eval'` (see layout caveat).
- **Option 2** cannot put any CSP on `/*`: the `'unsafe-eval'` exception forces non-overlapping rules. Any path not listed gets no CSP, so it **fails open**. Weigh this in the decision.

**Unconfirmed Netlify mechanics (test 8 must capture the raw header bytes):**

- *Joining.* If same-name headers are joined with `,` the browser sees two policies and enforces both (stricter wins). If joined with `;` the result is one policy, and under the reviewer's reading of CSP3 a repeated directive is ignored with the first winning, which could be the looser one.
- *Path variants.* Query strings, case variants, `//` and percent-encoded forms of the worker path: does the rule still match?
- *Precedence* between overlapping rules: undocumented.
- *Deploy-preview drawer.* To the reviewer's knowledge Netlify injects a review-toolbar script (the Netlify Drawer) into deploy-preview HTML. **[UNCONFIRMED]**. Preview pages may then differ from production and make third-party requests or violations. Tests 8 and 14 must record whether it is present, and **the privacy verification must not run on a page with the drawer injected.**

**No proxies or server code (M2 rule):** no `_redirects`, proxy or rewrite rules, Netlify Functions or Edge Functions on this site without a new ADR. See "Residual reach".

## Residual reach of the worker (M2, M3)

With the worker CSP the worker cannot use the network directly or nest workers. It can still do these, and CSP cannot stop them:

| Channel | Reach | CSP control | Compensating control |
|---|---|---|---|
| `postMessage` to the page | Yes | None | Page rebuilds every field from allow-lists (`index.js:513-577`, `689-721`, reviewer's line refs); text rendered with `textContent` only; worker terminated after each result (`index.js:677`). Never build URLs or `src` attributes from worker data. |
| `importScripts` to own origin (M2) | Yes | `script-src 'self'` allows it | `importScripts('/x.js?d=<data>')` is a same-origin GET that carries data in the URL and lands in Netlify request logs. **Residual risk.** If a proxy, rewrite, Function or Edge Function were ever added, `'self'` becomes a channel to third parties, because CSP only sees the URL before the server forwards it. Hence the no-proxy rule above. Page `img-src 'self'`, if added, has the same property. |
| IndexedDB, Cache API, OPFS (M3) | Yes | None | The worker can read the `scamshield` database (saved text and QR contents) and write pixel copies into another database, Cache API storage or OPFS (`navigator.storage.getDirectory()`, available to dedicated workers). Those copies would survive a check and "Reset app data". The artifact contains `IDBFS` / `FS.indexedDB` code. Today `storage/index.js:95` deletes only `DB_NAME` and `docs/storage/inventory.md:71` says the same. |
| Timing | Local only | None | No COEP, no cross-origin isolation (test 17); page timeouts exist. |
| Wasm heap | Holds pixels until the worker is terminated | None | Terminate after a result (done). After a cooperative cancel the reused worker keeps its heap; consider terminating on cancel too (re-review finding 6). |

**Storage requirement (Nexus):** reset must clear all storage on the origin, not only the app database: enumerate `indexedDB.databases()`, `caches.keys()` and the OPFS root. Nexus's design is in `docs/storage/reset-design-proposal.md` (being written; this ADR does not depend on its content and has not read it). An alternative, a `Clear-Site-Data` response on a dedicated path, is a header and architecture change and needs its own ADR. A longer-term option is hosting the worker in an opaque-origin sandboxed iframe so it has no storage access; that is a significant architecture change and also needs an ADR. Test 16 checks what remains after reset.

**Other implications:**

- **`'unsafe-eval'` in the worker:** any string reaching `eval`/`new Function` there runs as code. Known callers are embind glue building functions from fixed signatures **[UNCONFIRMED]**. OCR/QR text and pixels are data and must never build names or code strings. Forge to confirm with a static check and a canary.
- **Blast radius of Option 2:** `'unsafe-eval'` adds only a narrow risk (data-derived strings reaching `new Function`). The main exposure is below.

## Risk acceptance wording for Natty (L1)

The earlier framing (an unsigned binary with `'unsafe-eval'`) pointed at the wrong risk: a malicious binary needs no `eval`, because it already is code. Proposed wording (not accepted). **Revision 5 note: see section 1.**

> I accept that, until replaced by a self-built OpenCV, every screenshot's pixels are processed by a 15.9 MB file of unverified build origin that we cannot audit. It runs with dynamic code allowed, and it can read and write this site's browser storage. It is held back from the network only by response headers whose correct application on Netlify must be confirmed by Forge on each deploy.

## Future Tesseract worker (I2)

> **Update (Revision 4):** Tesseract.js 7.0.0 is now vendored locally and has its own policy W-OCR. The text below is history. Multithreaded Tesseract (SharedArrayBuffer, COEP) is still not approved and would need a new revision.

The planned Tesseract worker (ADR-0001) will need its own worker rule and header path, probably with some `connect-src` for language data (or self-hosted data with `'self'`), possibly `'wasm-unsafe-eval'`, and maybe multithreading, which would revisit the COEP exclusion. That requires another revision of this architecture and its own review. Nothing here approves it.

## Where each test runs (I1)

`scripts/dev-server.py` sends no headers, so it cannot test any policy. Tests need one of:

- **Local header harness:** a server that serves the exact header strings byte for byte (to be built by Forge; not Cipher). Used for tests 1-7, 9, 11, 12, 15-18, and the local half of 14.
- **Netlify deploy preview (needs Natty's approval, including any test-only fixtures deployed there):** tests 8 and 14 (Netlify half), and 18 on Netlify. The no-CSP fixture for test 12 must exist only on a test deploy or preview, never in production.
- **Local build (Option 1 only):** test 10, after emsdk approval.

## Tests before adoption (Forge; Chrome required, others best effort; synthetic data only)

**Prerequisite:** fix the harness gap. The earlier CSP run captured no `securitypolicyviolation` events, so absence of events means nothing until a deliberately blocked request is shown to fire one. Test code must not bypass the header under test (DevTools-protocol injection may not follow CSP `eval` rules): serve a test copy of the entry worker at the same path with the exact header.

Run order: test 6 first (if the strict worker CSP cannot initialize OpenCV, the rest is moot), then 12, then the rest.

| # | Test | Expected |
|---|------|----------|
| 6 (revised, run first) | **Strict worker CSP init with the `data:`-embedded Wasm.** Serve the entry worker with the Option 2 worker CSP, page strict, real init with the vendored `opencv.js`. Log all requests (including `data:`) and all `securitypolicyviolation` events. In the worker also try `fetch`, XHR, `importScripts` of a non-self URL, `sendBeacon`. Record init time against the no-CSP run. | Init succeeds and `QRCodeDetector` decodes a synthetic fixture. Exactly one violation per init with blocked URI `data` and directive `connect-src`. Each deliberate probe produces its own violation, told apart by blocked URI. If init fails, record the exact violation, do not change `connect-src`, report to Cipher. |
| 12 (extended) | **Nested workers.** From inside the worker (test copy of the entry worker with the exact header): (a) `new Worker('/vendor/opencv/opencv.js', {name: 'probe'})`; (b) a copy of the entry worker; (c) `new Worker('/<fixture>')` for a same-origin fixture with **no CSP** that `fetch`es a synthetic loopback sink and posts its result; (d) `SharedWorker` and service worker registration. **Proof it can fail:** first run against the 2026-11-21 baseline string (no `worker-src`); record which policy the nested worker really gets, by having it try `fetch`. Run with both the Option 1 and Option 2 strings. Also run (a) from the **page** with the "if run as a worker" header on `opencv.js`. | Baseline: nested worker starts and the sink may receive the request; if not, the test has not shown it can fail and the rest means nothing. Proposed: nested creation blocked with a violation event, sink receives nothing; page-started `opencv.js` cannot reach the sink. If `SharedWorker` or `serviceWorker` is undefined, record "not exposed (N/A)", not a pass. Record Chrome, and Firefox/Safari if available. |
| 8 (merged with old 13) | **Netlify headers on a deploy preview.** For every file under `public/`, every HTML alias and the 404 page, capture raw headers including repeat count and separator. Also: query, case, `//` and percent-encoded variants of the worker path; whether the drawer script is present; deployed `opencv.js` SHA-256 equals the pinned hash. | HTML has the page CSP; only the entry worker has the worker CSP; no other path has `'unsafe-eval'`; `.js` files have the "if run as a worker" CSP; no duplicated or combined CSP surprises; companion headers on all paths; every `public/` file and alias covered; hash matches; drawer presence recorded. The app still works with the "if run as a worker" header on `.js` files. |
| 1 | Worker response with its own CSP (with `'unsafe-eval'`), page strict | Worker may use `new Function`; page may not. |
| 2 | Worker response strict, page has `'unsafe-eval'` | Worker still blocks `new Function`. |
| 3 | Worker response with **no CSP header**, page strict | Record whether the page's CSP applies. Expect it does not. |
| 4 | Worker from `blob:` / `data:` URL under strict page CSP | Blocked by `worker-src 'self'`; if allowed, record the inherited policy. |
| 5 | `worker-src` omitted | Falls back child-src, script-src, default-src. |
| 7 | Violation reporting: listen in the worker and the page; local synthetic `report-to` sink only | Record which context sees worker violations. Production sends no reporting header. |
| 9 | Wasm compile with only `'wasm-unsafe-eval'` | Succeeds; with neither keyword it fails. |
| 10 | Option 1: custom build under full strict CSP | Per Option 1 acceptance test; also whether a `SINGLE_FILE` build calls `fetch(data:)`. |
| 11 | No-CSP baseline vs CSP run | Same decoded text, clean Mat disposal. |
| 14 (was A) | **Page CSP:** every HTML alias, normal use, local harness and Netlify | No violations in normal use; violations do fire for a deliberate inline script, an off-origin image and a `fetch`. |
| 15 (was D) | From the worker under the worker CSP: `importScripts('/x.js?probe=synthetic')` | Record whether the server log shows it (expected to). |
| 16 (was E) | From the worker: read the `scamshield` database, create a new database, write to the Cache API, write to OPFS; then run `resetAppData()` | Record what remains. Expected to expose the gap until Nexus's reset covers all origin storage. |
| 17 (was G) | `crossOriginIsolated` in page and worker | `false` in both. |
| 18 (was H) | After a header change, a returning browser with a cached worker script | Gets the new CSP. |

Test delta against the previous list: 6 revised; 12 extended (realistic attack paths, both option strings, header-faithful injection, N/A rule, no-CSP fixture only on test deploys); 8 and 13 merged and extended; 14-18 new (review tests A, D, E, G, H; B is the revised 6, C the extended 12, F the extended 8); 1-5, 7, 9-11 unchanged except test 7 and 10 notes.

## Open questions

1. Does embind under Emscripten 3.1.54+/4.0.20+ build free of `new Function` with `DYNAMIC_EXECUTION=0`? Does the flag reach the link step?
2. Will Natty accept the Option 2 risk (wording above), and for which scope and duration? *(Revision 5: answered 2026-11-30 by Natty's decisions in the qualification section; the question is kept as history.)*
3. How does Netlify join same-name headers, handle overlapping rules, and combine `_headers` with `netlify.toml`? Test 8.
4. Is a 15.86 MB first load acceptable?
5. Licence and notice requirements for vendoring.
6. Does `opencv.js` start under the worker CSP with exactly one `data` violation per init? Test 6.
7. Does `worker-src 'none'` block nested workers (and SharedWorker or service worker registration) in Chrome, Firefox and Safari? Test 12.
8. Is a CSP header on a `.js` response really ignored when loaded by `<script>`, module import or `importScripts`? Tests 8 and 14.
9. Is same-origin storage access from the worker acceptable until an ADR isolates the worker, given Nexus's Reset design (`docs/storage/reset-design-proposal.md`)? Test 16.
10. Do Netlify's pretty URLs, 404 page and deploy-preview drawer behave as assumed?

## Recommendation (proposed, not a decision)

> **Revision 5 note (2026-11-30):** Natty has since authorized Option 2 for the Computer Vision Edition with the scope, review date and expiry in the qualification section (production included, which differs from "development and preview only" in item 1). The test conditions in item 1 were not all met: see the criterion table (unmet, partly met and not-run items remain). The recommendation text below is kept as history.

> **Revision 4 note:** Natty chose Option 2 with safeguards on 2026-11-25 and approved moving worker files into separate directories and Atlas adding the rules. The ADR is still Proposed; the "development and preview only until..." gate in item 1 and the risk-acceptance wording remain for Natty. Item 5 now points to `docs/security/headers-spec.md` (the narrative `docs/security/headers.md` is still not written).

1. **Option 2 for development and preview only** until Forge records tests 1-9, 11, 12 and 14-18 with local harness and Netlify evidence, a new cipher-review of this revision is recorded, and Natty accepts the reworded risk. If tests 1, 3, 6, 8, 12 or 14 fail, do not proceed.
2. **For a public release,** Option 1 (if test 10 passes), or a time-limited Option 2 explicitly accepted by Natty. The choice is Natty's.
3. **In parallel:** an Option 1 spike after Natty approves installing and pinning the toolchain.
4. **Never widen the page CSP.**
5. Record final headers and reasons in `docs/security/headers.md` (does not exist yet). Atlas applies them via Orion.

## Approvals needed (Natty)

Revision 5 (2026-11-30): ticked only where Natty's own decision is recorded in the qualification section. Unticked items have no such recorded decision in this ADR; each note says what is known.

- [ ] New cipher-review pass of this revision (note: the 2026-11-30 acceptance review is not a review of Revision 5 or of this list; a pass of Revision 5 is still needed)
- [x] Accept this ADR (move from Proposed): "Accepted with qualification", Natty, 2026-11-30
- [x] Risk acceptance: Natty accepted the underlying CR-1 risk with her clarification (qualification section 1), not as the verbatim wording above, 2026-11-30
- [x] Scope of Option 2: v1.0.0 Computer Vision Edition and its production, development and verification environments; effective 2026-11-30; progress review by 2027-02-28; expiry 2027-03-31 or a validated self-built OpenCV, whichever is first (qualification section 2)
- [ ] Approval for a deploy preview or Netlify connection for tests 8 and 14, including test-only fixtures there (note: the owner performed hosted observations on a private deployment; this ADR records no separate approval of fixtures or previews, and that is not an approval)
- [ ] Approval to install emsdk / pinned toolchain for the Option 1 spike (not given; replacement of Option 2 still needs it)
- [x] Whether residual same-origin storage access is acceptable under Option 2, or waits for a worker-isolation ADR: accepted for v1 as the named, time-limited CR-2 residual; Test 16 NOT RUN; no erasure claim; the next security-architecture milestone addresses it (qualification section 3)
- [x] Moving the worker entry to its own directory (Vera's code) to simplify the Netlify rules (approved 2026-11-25 per milestone record (owner decision recorded at the time); ticked 2026-11-30 during reconciliation, not a new approval. Recorded words, quoted in Revision 4 above: "Approve moving worker files into separate directories to isolate header policies." The layout exists.)
- [ ] Approval for Atlas to add header rules (reconciliation 2026-11-30: no approval of this exact action is recorded in Natty's words, so it stays unticked. Revision 4 quotes her direction for the header design ("Option 2 approved with safeguards"), and the milestone record notes a header local-testing approval of 2026-11-25 as relayed by Orion, with her exact wording not quoted there. That covers local testing only, not a recorded approval for rules in the deployed configuration)
- [ ] Approval to vendor the binary into the repo (after licence check) (note: not recorded in this ADR)

## Sources (checked 2026-11-21 unless noted; also listed in `knowledge/security/sources.md`)

- Emscripten `src/settings.js`, main branch (no version pinned): https://raw.githubusercontent.com/emscripten-core/emscripten/main/src/settings.js
- Emscripten 1.38.30 `src/embind/embind.js`: https://raw.githubusercontent.com/emscripten-core/emscripten/1.38.30/src/embind/embind.js
- OpenCV 5.1.0 `platforms/js/build_js.py`: https://raw.githubusercontent.com/opencv/opencv/5.1.0/platforms/js/build_js.py
- OpenCV 5.1.0 `modules/js/CMakeLists.txt`: https://raw.githubusercontent.com/opencv/opencv/5.1.0/modules/js/CMakeLists.txt
- WHATWG HTML Living Standard, Web workers: https://html.spec.whatwg.org/multipage/workers.html
- W3C Content Security Policy Level 3 (Working Draft): https://www.w3.org/TR/CSP3/
- Netlify, Headers: https://docs.netlify.com/manage/routing/headers/
- MDN, CSP script-src (**[UNCONFIRMED]** against raw text) and worker-src (2026-11-22).
- Project evidence: `docs/status/2026-11-22-security-review-extraction-pipeline.md`, `docs/status/2026-11-22-opencv-local-smoke-test.md` (row 7), `docs/status/2026-11-22-security-review-adr0002-opus-architecture.md`.
- Revision 4 (2026-11-25), read-only lookups, summaries only: Netlify Headers and File-based configuration (precedence, `_headers` interaction, `*` depth, 404 and pretty URLs: not stated), MDN Permissions-Policy, MDN Cross-Origin-Opener-Policy. Recorded as S20-S23 in `knowledge/cipher/sources.md`. Tesseract findings come from reading the vendored files, not from a source page.
- No new web lookups were made in the 2026-11-22 revision. Claims that rest on the Opus review's own understanding are marked **[UNCONFIRMED]** above.
