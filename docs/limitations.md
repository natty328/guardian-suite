# Known limitations

[Back to the README](../README.md) · [Verification overview](verification.md) · [Documentation map](README.md)

Status of this page: a plain-language list of recorded limitations, accepted risks and deferred items. It adds no test result. Evidence records are linked and are the authority. Status labels: **Planned**, **Implemented**, **Tested** (with passed, failed or incomplete stated), **Verified** (none yet).

## What was and was not tested

- **Every hosted result is owner-reported.** The project owner manually tested a private test deployment on 2026-11-28 and 2026-11-30. No agent ran a hosted test. Some original screenshots were not retained, limiting independent re-examination of those observations. See the [owner-observed record](status/2026-11-28-hosted-verification-owner-observed.md).
- **The public site was checked once, signed out, by the owner, on revision `ff29218`.** That revision is before the v1.0.0 release commit. Each deployment of the site, with its post-deployment header check, is recorded in [docs/status/](status/); results apply only to the revision named in each record. See [verification overview, section 1a](verification.md) and the [smoke-test record](status/2026-11-30-public-smoke-test-owner-observed.md). Private vulnerability reporting is enabled and its entry point was seen signed out, but no report was submitted, so end-to-end submission is not tested.
- **One browser, one machine.** Local tests ran in Chrome 158 on one Mac. The owner's hosted checks used Chrome 156 on macOS 26.3. Firefox, Safari, Edge and other devices are untested.
- **Results on synthetic test cases are not real-world accuracy.** The rule engine's 57 synthetic test cases ([run 5](status/2026-11-24-analysis-engine-fixtures-5.md)) show how the rules behave on those cases only.
- **Responsiveness was observed, not measured.** No benchmark exists. Memory clean-up has implementation evidence and some observed behavior, not a measured result.
- **Earlier failures remain on record.** These are historical results, kept alongside the later corrective checks rather than replaced by them. The [2026-11-25 combined verification](status/2026-11-25-combined-verification.md) records, as FAIL as emitted, one dialog focus-trap sub-assertion (`G-KEYBOARD-UPLOAD-SAVE`) and one 41 px-wide breadcrumb "Home" link (`G-TARGETS-STATIC`, `G-TARGETS-RESULTS`). Later correction checks in [part 2](status/2026-11-25-combined-verification-2.md) recorded PASS for the dialog focus loop (`R-FOCUS-SAVE`, `R-FOCUS-RESET`) and for 44 px targets (`R-TARGETS`), in the one Chrome run described there. Neither is marked Verified. Several older test cases no longer match the current app (see the [reconciliation](status/2026-11-28-legacy-reconciliation-and-academic-trace.md)).
- **Storage-failure messages were not run on the hosted site** (row 8.12, not run, deferred by the owner). The wording for those messages is unverified on the hosted site.
- **One non-recurring message.** A single `ASSET_LOAD_FAILED` message was seen once on the hosted site and did not recur in the 2026-11-30 scans. Further investigation was deferred because the issue did not recur during subsequent testing. The underlying cause remains undetermined. One non-recurrence does not show the cause is gone.

## Network and privacy wording

- **The strict network result is FAIL.** The approved sentence: No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL. The owner's manual hosted observation does not replace it and is not a privacy verification. See the [strict network rerun](status/2026-11-26-c2-final-rerun.md).
- **Held wording.** Statements about where images are processed, and about network traffic beyond that sentence, are on hold (items P1b and P12 in the [wording record](privacy/d4-owner-decision-2026-11-25.md)). No claim of that kind is made anywhere in this documentation.
- **Browser traces.** Your browser may keep traces outside the app's control; browser site settings can clear more. Guardian Suite manages its own saved assessments, but your browser and operating system may retain other information independently. Reset app data is not designed to securely erase all traces of activity from your device.
- **Wording shown to users.** Some user-facing privacy sentences are only conditionally approved by the owner, and their checks are still open. See the wording record.

## Security design, accepted risks and expiry

[ADR-0002](adr/0002-opencv-js-csp-strategy.md) (headers and Content Security Policy) is **Accepted with qualification (2026-11-30)**. The qualification is part of the status. It covers the header and CSP design only and is not a privacy verification. Progress review by 2027-02-28. Expiry 2027-03-31, or earlier replacement with an appropriately validated self-built OpenCV artifact. There is no automatic renewal. It does not transfer to v2.0.0. The owner accepted these named risks, within that scope and time:

- **The OpenCV.js file.** It had its identity checked earlier against the official upstream OpenCV.js 5.1.0 release; this record does not re-establish that. Its build provenance, reproducibility and internal behavior have not been independently established or comprehensively audited by this project. It processes image pixels in a dedicated worker that permits dynamic code execution, and may reach browser storage available to that worker. Restrictive headers are an important control, but they are not proof of universal network isolation. The hash of the copy the hosted site actually serves has not been observed.
- **Worker storage.** Reset app data covers the app's defined storage. It does not establish removal of every kind of storage third-party worker code could create. Test 16 was not run. No comprehensive storage-erasure or secure-deletion claim is made. This is planned for the next security architecture milestone.
- **Deployed headers.** The required headers must be re-checked after every deployment.
- **Header coverage.** Wildcard header rules were observed on the tested nested paths only (depths two and three). An unmatched missing-page address carries the host's own headers only, with no custom security headers; this is an owner-accepted risk for the static fallback page, not evidence that every missing-page response gets the intended headers. A missing nested file shows an unstyled error page (cosmetic, owner-accepted). Other bundled Tesseract core files were not requested on the hosted site. A missing file under a folder that has its own header rule appears to receive that folder's headers. This was observed for `/js/` and is inferred, untested, for `/workers/opencv/`, where it would include `'unsafe-eval'`. The risk is low because the missing-page content is static.
- **Platform branding and HUD (owner-accepted for v1.0.0).** On the private deployment the host's private-preview toolbar produced two Content Security Policy messages for the signed-in owner; the owner accepted that, and no policy relaxation was made. In the owner's later signed-out check of the public site (revision `ff29218`, owner-observed), no Netlify editing toolbar was visible, but Netlify's platform HUD request (`app.netlify.com`) appeared. On pages that carry the app's policy, the HUD's inline style and script were blocked by that policy; the HUD resource itself may still load. This was not observed for the unmatched missing-page address, which shows the "Powered by Netlify" badge and does not carry the custom policy (the accepted residual risk above). The owner accepts the platform branding and HUD behaviour for v1.0.0 and the policy is not relaxed. Observed on revision `ff29218` only; later revisions are covered only by the records in [docs/status/](status/).
- **Independent review.** The reviewer was an AI. It is not an external human audit.

## Accessibility

- The design **targets** WCAG 2.2 AA. It is not claimed to meet it.
- Manual coverage is one tester using VoiceOver in Chrome 156 on macOS 26.3. Other screen readers, browsers, devices, switch and voice control, and user testing with people who use assistive technology are not covered.
- The keyboard walkthrough record does not describe zoom or small screens (A5), and the words the screen reader gave for the host's preview toolbar were not reported.
- The automated scan (0 violations in 40 runs) is not accessibility clearance.

## Product behavior

- **Reset waiting state (D-1, accepted as a v1 limitation).** If a Reset has to wait for another open copy of the app to close, the waiting message depends on in-memory state. After a full page reload, the app shows the general "may be preventing access" message instead. No additional persistent Reset state is planned. See [targeted verification](status/2026-11-26-targeted-verification.md).
- **Unreadable saved records.** In v1, Reset app data is the only way to remove them, and it deletes all saved assessments.
- **Duplicate-save risk.** If the app cannot confirm whether a save finished, it says so and asks you to check My assessments before saving again. Saving again anyway could create a second copy. Copies can be deleted one at a time.
- **English only.** The text reader reads English.
- **Signs, not verdicts.** ScamShield describes signs. It cannot tell you that a message is safe or that it is a scam.

## Planned and deferred items

All of these are **Planned** or deferred. None is built.

| Item | Condition |
|---|---|
| Removal of unreadable saved records without losing valid saved assessments (decision reference: Q4 Option B) | Required before a full product release (not v1.0.0). |
| Linking each finding to a region of the original image (decision reference: O6 Option B) | Deferred; not started; not authorized. |
| Worker storage coverage and Reset behavior (test 16) | Next security architecture milestone; progress review by 2027-02-28; expiry 2027-03-31. |
| A self-built, validated OpenCV artifact | Needed before 2027-03-31, or the owner must renew with new evidence; otherwise the affected public functionality must be suspended. |
| Hash observation of the served OpenCV.js file | Outstanding evidence. |
| Header check after each deployment | Required process. |
| Deployment records | Each deployment of the site, with its post-deployment header check, is recorded in [docs/status/](status/). Results apply only to the revision named in each record. |
| Application internal version string (`0.0.0-skeleton`) and storage compatibility | Kept for v1.0.0 by owner decision on 2026-11-30; the public release designation is v1.0.0. Internal versioning and storage compatibility improvements are deferred to future development. |
| Change to how the strict network check classifies start-up rows from Chrome itself | Deferred until after v1; needs the owner's approval. |
| Academic evidence gaps G1 to G3 (responsiveness not measured; `.delete()` not observed at runtime on the production worker; hostile-reply check not rerun on the current build) | Deferred as recorded. |
| A 2x2 desktop layout for the module cards | Deferred. |
| QR Guardian, PrivacyLens, RedactRight | Not started. These modules are planned for future development and are not included in this release. |
