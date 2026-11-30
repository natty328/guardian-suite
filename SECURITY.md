# Security policy

This policy covers Guardian Suite, a set of browser tools for noticing scam warning signs. The only working module is ScamShield. Status labels used below (Planned, Implemented, Tested) are explained in the [README](README.md) and the [verification overview](docs/verification.md). Nothing in this project is marked Verified.

## Scope

In scope:

- The application files in `public/` (pages, scripts, workers, styles, bundled samples).
- How the app handles untrusted input: text read from images (OCR), QR code contents and web addresses found in images.
- What the app saves in the browser (IndexedDB), and how Reset app data and deleting a saved assessment behave.
- The header and Content Security Policy rules in `netlify.toml`.
- The project's own tests and documentation, where they would mislead someone about a security property.

Out of scope:

- Vulnerabilities in third-party libraries themselves (OpenCV.js, Tesseract.js and their data files). Please report those to the upstream project. If you find that this project uses a library in an unsafe way, that is in scope.
- Netlify, GitHub, your browser or your operating system.
- Social engineering, physical access, or denial-of-service testing against any hosting service.
- The planned modules (QR Guardian, PrivacyLens, RedactRight). They do not exist yet.

**Versions.** The release label v1.0.0 (Computer Vision Edition) is **Planned** and not yet published. The application's internal version string is `0.0.0-skeleton`; please quote the repository revision you tested instead. A private test deployment (`main@60eedd8`) was checked by the project owner by hand on 2026-11-28 and 2026-11-30. Those results are owner-reported, not agent-executed, and nothing is marked Verified. See the [verification overview](docs/verification.md).

## How to report

**Private reporting channel: planned, not yet enabled.**

The intended channel is GitHub's private vulnerability reporting for this repository (the "Report a vulnerability" button under the Security tab).

> **Owner action needed before this is true.** Private vulnerability reporting is a repository setting. It has not been confirmed as enabled. Until the owner enables it and checks that it works, this section is a plan, not a working channel. No email address is published, on purpose.

Please do not open a public issue, pull request or discussion that describes an unfixed vulnerability. If the button is not available, please do not post the details publicly. There is no confirmed private channel until the notice above is removed.

A useful report includes:

1. The repository revision or file you tested, and your browser and operating system.
2. Steps to reproduce, using **synthetic data only** (made-up names, numbers and `.test` or `example.test` addresses). Do not send real screenshots, real messages, credentials or authentication codes.
3. What you expected, and what you saw.
4. The impact, as you understand it.
5. Any evidence, with personal information removed.

## Testing guidelines

Please test only on your own machine, with the files from this repository served locally, and only with data you made up. Do not access other people's data, disrupt any service, or test infrastructure you do not own or have permission to test. Do not open links that appear in suspicious images or QR codes.

## What to expect

Reports are reviewed as resources permit. The intended steps are: triage, reproduce, assess, fix, check the fix, coordinate disclosure, and, if you wish, credit you.

This policy does **not** offer a paid bounty, a guaranteed response time or a formal legal safe-harbor promise.

## Established security boundaries

These are the project's established design rules. They are not new claims, and they are not a promise that the app has no vulnerabilities. Whether the app meets a rule is shown only by the evidence linked next to it.

- **Untrusted text is shown as plain text.** The rule ([ADR-0001](docs/adr/0001-scamshield-mvp-architecture.md)) is that text from OCR and QR codes is set with `textContent`, never as HTML. Related recorded result: [combined verification, section 2.5](docs/status/2026-11-25-combined-verification.md) (Tested, passed: 13 of 13 plain-text cases in two headless Chrome runs).
- **Links found in images are not clickable.** Only curated links on the Resources page are clickable, and they open in a new tab. The related owner wording is **conditionally approved** and still depends on the checks recorded in the [wording record](docs/privacy/d4-owner-decision-2026-11-25.md); this policy does not treat it as finished.
- **Synthetic data only.** All tests and fixtures use fictional names, numbers and domains.
- **Saved assessments are a short summary.** A saved record has ten fixed fields and is stored only if the person chooses Save. See the [storage inventory](docs/storage/inventory.md).
- **Content Security Policy and headers.** The strategy ([ADR-0002](docs/adr/0002-opencv-js-csp-strategy.md)) is **Accepted with qualification (2026-11-30)**. It covers the header and CSP design only and is not a privacy verification. Progress review by 2027-02-28. Expiry 2027-03-31, or earlier replacement with a validated self-built OpenCV artifact. The worker that runs OpenCV.js needs a relaxed script policy, and that exception is scoped to the `/workers/opencv/` path.
- **Hosted header checks.** The project owner checked the headers on a private test deployment by hand (owner-reported; see the [owner-observed record](docs/status/2026-11-28-hosted-verification-owner-observed.md)). Coverage is limited to the tested paths. An unmatched missing-page address carries the host's own headers only, with no custom security headers; the owner accepted this as a documented residual risk. A missing file under a folder that has its own header rule appears to receive that folder's headers. This was observed for `/js/` and is inferred, untested, for `/workers/opencv/`, where it would include `'unsafe-eval'`. The risk is low because the missing-page content is static.
- **Per-deployment header check.** After every deployment the required response headers are checked again. A deployed header set is not assumed from the configuration file.
- **Named residual risks (owner-accepted, time-limited).** The OpenCV.js file had its identity checked earlier against the official upstream OpenCV.js 5.1.0 release; this record does not re-establish that, and its build provenance has not been independently established. Its internal behavior has not been independently audited by this project, and the hash of the copy the hosted site serves has not been observed. Whether third-party worker code could create browser storage outside the app's own database has not been tested. Details are in [ADR-0002](docs/adr/0002-opencv-js-csp-strategy.md) and the [limitations](docs/limitations.md).
- **Network behaviour.** The result is recorded in the [strict network rerun](docs/status/2026-11-26-c2-final-rerun.md); its overall verdict is FAIL as emitted. The approved wording: No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL.

## Limits you should know about

- Independent security reviews were conducted during development and are kept privately for v1. They were done by an AI reviewer and are not an external human security audit. The same applies to the 2026-11-30 review of the header design.
- Local recorded testing used one browser (Chrome 158) on one machine. The owner's hosted checks used Chrome 156 on macOS 26.3.
- Processing-location and network privacy wording (items P1b and P12) is on hold. This document makes no statement about it.
- Your browser may keep traces outside the app's control; browser site settings can clear more. Reset app data is not designed to securely erase all traces of activity from your device.
