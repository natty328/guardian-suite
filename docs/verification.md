# Verification overview

[Back to the README](../README.md) · [Limitations](limitations.md) · [Documentation map](README.md)

Status of this page: a plain-language summary of existing records. It is not itself evidence and adds no new test result. Where this page and an evidence record differ, the linked evidence records are authoritative; please report the difference.

## How to read this page

Guardian Suite has four different kinds of checking. They are kept apart on purpose, because they do not mean the same thing.

| Kind | Who did it | What it can show | What it cannot show |
|---|---|---|---|
| **Manual hosted testing** | The project owner, manually tested in Chrome on a private test deployment, and later a signed-out smoke test of the public site | What a person saw on the hosted site | It was not run or reproduced by an agent. Some original screenshots were not retained, limiting independent re-examination of those observations. |
| **Automated testing** | Forge (the project's testing agent), scripted, against a local copy | Whether a scripted check passed or failed, with the exact command and output recorded | It does not test the hosted site. Results on synthetic test cases are not real-world accuracy. |
| **Security review** | cipher-review, an independent AI reviewer | A structured AI-assisted assessment of security risks, implementation gaps and residual risks | It is not a test result and not an external human audit. The review files are kept private. |
| **Outstanding requirements** | Not done yet | What is still needed | n/a |

Forge has not marked any item as **Verified**. Only Forge's recorded command and real output can do that. Every label below is the exact one used in the evidence record.

Status labels used in this project: **Planned** (decided or proposed, not built), **Implemented** (built, no recorded test results), **Tested** (Forge recorded results; passed, failed or incomplete is always stated), **Verified** (Forge marked it; none yet).

## 1. Manual hosted testing (owner-performed)

- **What was checked:** a private Netlify deployment of revision `main@60eedd8`, on 2026-11-28 and 2026-11-30.
- **Environment (as reported by the owner):** Google Chrome 156.0.8078.48, macOS 26.3, a clean Chrome Guest window, no extensions, DevTools open with cache disabled. VoiceOver for the screen-reader walkthrough. The 2026-11-30 session did not restate the browser build; it is presumed to match, not recorded as observed.
- **Procedure:** [owner checklist](status/2026-11-28-hosted-verification-owner-checklist.md) (a procedure, not evidence).
- **Record:** [owner-observed record](status/2026-11-28-hosted-verification-owner-observed.md) (sanitized public copy). Every pass in it is **owner-reported**. Forge ran no command, test or request against the hosted site and cannot verify the owner's report.

Final tally of the 91 checklist rows:

| Recorded status | Rows |
|---|---:|
| Owner-reported PASS | 80 |
| Owner observation (no pass or fail given) | 6 |
| Owner decision recorded | 4 |
| Not run (owner-deferred) | 1 |
| Discrepancy | 0 |
| Not addressed | 0 |
| **Total** | **91** |

- **The six observations:** 4.3 (an unmatched missing page), 5.1 (platform response headers), 5.8 (screen-reader announcement of the preview toolbar), the one-time `ASSET_LOAD_FAILED` message, keyboard walkthrough A (A5, zoom and small screens, not described) and one further summary row (row 11).
- **The four owner decisions:** 1.8, 5.4, 5.5 and 5.6. Rows 5.4 and 5.5 record the owner accepting the host's private-preview toolbar for this deployment. Each decision is quoted in the owner-observed record.
- **The one not run:** 8.12, storage-failure messages (blocked storage, private browsing, quota). The wording for those messages is therefore unverified on the hosted site.
- Agent-executed hosted verification: **0 rows**.

What the owner's results do and do not show:

- **Header rules on tested paths.** The expected header sets were observed on the tested pages, scripts, both workers and assets. Coverage for nested paths was observed at depths two and three on the tested paths only; it is not extended to untested paths.
- **Signed-in versus signed-out.** In the private deployment sessions the host's private-preview toolbar appeared for the signed-in owner (rows 5.4 and 5.5). In the later signed-out check of the public site no Netlify editing toolbar was visible (section 1a).
- **Missing pages.** An unmatched missing-page address carried the host's own headers only, with no custom security headers (owner-accepted risk). A missing nested file showed an unstyled error page (cosmetic, owner-accepted). This does not show that every missing-page response gets the intended headers.
- **Network.** The owner's manual network observation on the hosted site is recorded in the [owner-observed record](status/2026-11-28-hosted-verification-owner-observed.md). It is not a rerun of the strict network check and not a privacy verification. The approved network sentence is in section 2.
- **Accessibility.** One tester, VoiceOver, Chrome 156, macOS 26.3. Not a WCAG conformance statement. Other screen readers, browsers, devices and user testing were out of scope.
- **Responsiveness.** Observed (no perceptible freeze during a cancel), not measured.
- **Evidence retention.** Some original screenshots were not retained, limiting independent re-examination of those observations. The owner recorded each observation as the tests were done. No row was downgraded for this.

### 1a. Signed-out smoke test of the public site (owner-observed, 2026-11-30)

- **What was checked:** the public site at https://guardian-suite.netlify.app, signed out of Netlify, serving revision `main@ff29218` (before the v1.0.0 release commit). The release revision (the v1.0.0 commit) was **not** part of this check. Each deployment of the site, with its post-deployment header check, is recorded in [docs/status/](status/); results apply only to the revision named in each record.
- **Record:** [public smoke test, owner-observed](status/2026-11-30-public-smoke-test-owner-observed.md). These are owner observations. Forge ran no command, test or request against the hosted site and cannot verify them. Nothing here is marked Verified.
- **What the owner observed:**
  - The pages load publicly.
  - The practice example completes, with the headline "Strong warning signs".
  - The application's requests were limited to the site itself and `blob:` addresses.
  - Netlify's platform HUD request (`app.netlify.com`) also appears.
  - On pages that carry the app's Content Security Policy, the HUD's inline style and script were blocked by that policy. The HUD resource itself may still load.
  - No Netlify editing toolbar is visible.
  - The unmatched missing-page address shows the "Powered by Netlify" badge and does not get the custom Content Security Policy (the accepted F2 residual risk). The HUD blocking above was not observed or claimed for this address.
- **Owner decision:** the owner accepts the platform branding and HUD behaviour for v1.0.0. The Content Security Policy was not relaxed.
- **What this does not show:** it is not a rerun of the strict network check, not a privacy verification and not a header check of the release revision. The approved network sentence in section 2 and the hold on items P1b and P12 are unchanged.
- **Private vulnerability reporting:** the owner confirmed that it is enabled and that the "Report a vulnerability" entry point is visible signed out. No report was submitted, so end-to-end submission is not tested. See [SECURITY.md](../SECURITY.md).

## 2. Automated testing (agent-executed, local)

Forge ran these against a local copy, mostly in headless Chrome 158 on one Mac. Failures stay recorded.

| Area | Recorded classification | What it shows | Record |
|---|---|---|---|
| Application behaviour (upload, results, QR view, saving, keyboard, touch targets) | **Tested, mixed** | Many checks passed. Some rows failed or were inconclusive. One dialog focus-trap sub-assertion (`G-KEYBOARD-UPLOAD-SAVE`) and one 41 px-wide breadcrumb link (`G-TARGETS-STATIC`, `G-TARGETS-RESULTS`) are recorded as FAIL. A later correction run recorded PASS for the focus loops (`R-FOCUS-SAVE`, `R-FOCUS-RESET`) and for 44 px targets (`R-TARGETS`). The earlier FAIL results are kept as historical records; the later runs are separate corrective tests, not a rewrite of them. | [Combined verification](status/2026-11-25-combined-verification.md), [part 2](status/2026-11-25-combined-verification-2.md), [targeted verification](status/2026-11-26-targeted-verification.md) |
| Rule-based assessment engine | **Tested, passed on fixtures** | Run 5: 57 synthetic test cases, "FAIL list: none". Results on synthetic test cases are not real-world detection accuracy. The eight frozen files had identical hashes at the start and end of the targeted verification. | [Fixture run 5](status/2026-11-24-analysis-engine-fixtures-5.md) |
| Saved assessments (IndexedDB) | **Tested, passed for the checks listed** | Chrome only; Edge not run. Some rows were REVIEW or INCONCLUSIVE. | [Storage runtime verification](status/2026-11-24-storage-v2-runtime-verification.md) |
| Accessibility (automated) | **Tested, incomplete** | An automated scan found 0 violations in 40 page, state and theme runs, with a planted-fault control. That is not accessibility clearance. Manual coverage is the owner-reported VoiceOver walkthrough in section 1. | [Targeted verification](status/2026-11-26-targeted-verification.md) |
| Network behaviour (strict check) | **Tested, FAIL as emitted** | See the sentence below. | [Strict network rerun](status/2026-11-26-c2-final-rerun.md) |
| Agent team files | **Tested, passed (structural only)** | Files, models and skills exist. Runtime loading was not observed. | [Governance verification](status/2026-11-24-governance-amendment-2-verification.md) |
| Older tests against the current app | Reconciled | Of 11 items: 4 superseded, 7 test defects, 0 regressions. Three academic evidence gaps are named (G1 responsiveness not measured, G2 `.delete()` not observed at runtime on the production worker, G3 hostile-reply check not rerun on the current build). | [Reconciliation and trace](status/2026-11-28-legacy-reconciliation-and-academic-trace.md) |

**Network result, in the approved wording:**

No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL.

The owner's hosted manual network observation does not replace the strict check. Wording about where images are processed, and about network traffic beyond the sentence above, is on hold.

## 3. Security review

- An independent AI reviewer (cipher-review) reviewed the application during development and reviewed the header and Content Security Policy design on 2026-11-30. These are structured AI-assisted assessments, not test results, and not an external human audit. The review files are kept private and are not linked.
- The risks the owner accepted after that review are written in the public decision record: [ADR-0002](adr/0002-opencv-js-csp-strategy.md), status **Accepted with qualification (2026-11-30)**. Review by 2027-02-28. Expiry 2027-03-31, or earlier replacement with a validated self-built OpenCV artifact. The decision covers the header and CSP design only. It is not a privacy verification.
- The reviewer has not marked any of its own findings as resolved.

## 4. Outstanding verification requirements

| Requirement | Why it matters |
|---|---|
| Observe the hash of the OpenCV.js file as actually served by the hosted site | The upstream file was checked earlier; the deployed copy's hash was not observed. |
| Re-check the deployed security headers after every deployment | Required by the owner's decision. A header set is not assumed from the configuration file. |
| Check the site as an unauthenticated public visitor | Done once, as an owner-observed smoke test on revision `ff29218` (section 1a). Not an agent test. That record covers revision `ff29218` only. |
| Record each deployment and check it | Each deployment of the site, with its post-deployment header check, is recorded in [docs/status/](status/). Results apply only to the revision named in each record. The headers must be re-checked after every deployment. |
| Strict network check | Still FAIL as emitted. Any change to how start-up rows from Chrome itself are classified is deferred until after v1 and needs the owner's approval. |
| Worker storage coverage and Reset behavior (test 16) | Test 16 was not run. No comprehensive storage-erasure claim is made. Planned for the next security architecture milestone. |
| Storage-failure messages on the hosted site (8.12) | Not run. Local evidence is a local model, not hosted. |
| Other bundled Tesseract core files | Not requested on the hosted site; their headers are not observed. |
| Accessibility beyond one tester | Other screen readers, browsers, devices and user testing are not covered. |
| Wording on processing location and network traffic (P1b, P12) | On hold. Needs more evidence, independent review and a separate owner decision. |

## 5. What this overview does not say

- Nothing here marks the application or any privacy or accessibility property as verified.
- Nothing here is a claim about detection accuracy on real messages.
- Counts are copied from the evidence records, not recomputed here.
