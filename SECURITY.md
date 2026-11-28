# Security policy

This policy covers Guardian Suite, a set of browser tools for noticing scam warning signs. The only working module is ScamShield. Status labels used below (Planned, Implemented, Tested) are explained in the [README](README.md#status). Nothing in this project is marked Verified.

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

No version has been deployed, and there is no released version number for the application. The application's internal version string is `0.0.0-skeleton`; please quote the repository revision you tested instead.

## How to report

**Use GitHub's private vulnerability reporting** for this repository (the "Report a vulnerability" button under the Security tab).

> **Owner action needed before this is true.** Private vulnerability reporting is a repository setting. It has not been confirmed as enabled. Until the owner enables it and checks that it works, this section is a plan, not a working channel. No email address is published, on purpose.

Please do not open a public issue, pull request or discussion that describes an unfixed vulnerability.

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

- **Untrusted text is shown as plain text.** The rule (ADR-0001, `CLAUDE.md`) is that text from OCR and QR codes is set with `textContent`, never as HTML. Related recorded results: [combined verification, section 2.5](docs/status/2026-11-25-combined-verification.md) (Tested, passed: 13 of 13 plain-text cases in two headless Chrome runs).
- **Links found in images are not clickable.** Only curated links on the Resources page are clickable, and they open in a new tab. The related D4 wording is **conditionally approved** and still depends on the checks recorded in the [D4 decision](docs/privacy/d4-owner-decision-2026-11-25.md); this policy does not treat it as finished.
- **Synthetic data only.** All tests and fixtures use fictional names, numbers and domains.
- **Saved assessments are a short summary.** A saved record has ten fixed fields and is stored only if the person chooses Save. See the [storage inventory](docs/storage/inventory.md).
- **Content Security Policy and headers.** The rules in `netlify.toml` are marked "local testing only, not approved for deployment". The strategy ([ADR-0002](docs/adr/0002-opencv-js-csp-strategy.md)) is **Proposed**, not accepted. The worker that runs OpenCV.js needs a relaxed script policy, and that exception is scoped to the `/workers/opencv/` path, which currently holds one file. Hosted behaviour has not been tested.
- **Network behaviour.** The result is recorded in the [strict network rerun](docs/status/2026-11-26-c2-final-rerun.md); its overall verdict is FAIL as emitted. The README states the approved wording.

## Limits you should know about

- Independent security reviews were conducted during development and are kept privately for v1. They were done by an AI reviewer and are not an external human security audit.
- Only one browser (Chrome 158) on one machine was used in recorded testing.
- Processing-location and network privacy wording (items P1b and P12) is on hold. This document makes no statement about it.
- Your browser may keep traces outside the app's control; browser site settings can clear more. Reset app data is not designed to securely erase all traces of activity from your device. (Owner-approved D4 wording, P11-4.)
