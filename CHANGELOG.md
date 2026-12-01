# Changelog

All notable changes to Guardian Suite are recorded here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), with two additions that are not Keep a Changelog headings: "Known limitations" and "Planned, not included".

Four different version identities exist and are not the same thing: the release label (for example v1.0.0), the application's internal version string (`0.0.0-skeleton`), the storage schema version, and the frozen assessment engine. A release label does not change the other three. The internal version string (`0.0.0-skeleton`) is kept for v1.0.0 by owner decision on 2026-11-30. The public release designation is v1.0.0. Internal versioning and storage compatibility improvements are deferred to future development.

Status of this file: the v1.0.0 entry below describes the release as prepared. This file does not state which revision the public site at https://guardian-suite.netlify.app serves. Each deployment of the site, with its post-deployment header check, is recorded in [docs/status/](docs/status/). Results apply only to the revision named in each record.

## [Unreleased]

## [1.0.0] - 2026-11-30

**Guardian Suite — Computer Vision Edition.** Initial public academic MVP. Revision: the commit tagged `v1.0.0` in this repository.

### Added
- ScamShield: choose a screenshot, check it, and read warning signs, limits and next steps. A bundled synthetic practice example is included (it cannot be saved).
- OpenCV.js image preparation and QR detection in a Web Worker, Tesseract.js (English) text reading in a second worker, and a fixed, rule-based assessment engine (not generative AI).
- Save assessment (your choice only), My assessments, delete one, and Reset app data.
- Pages: Home, ScamShield, My assessments, About, How it works, Resources and a custom 404 page.
- Header and Content Security Policy rules in `netlify.toml`.
- Public availability: the site at https://guardian-suite.netlify.app and the repository at https://github.com/natty328/guardian-suite. GitHub private vulnerability reporting is enabled for the repository (its entry point was seen signed out; a full report submission was not tested).
- Documentation: README, security policy, contributing guide, academic evaluation guide, decision records, verification overview, limitations and evidence reports.

### Security
- ADR-0002 (header and Content Security Policy design): **Accepted with qualification (2026-11-30)**. See [the decision record](docs/adr/0002-opencv-js-csp-strategy.md) for its current status and conditions. The decision covers the header and CSP design only and is not a privacy verification.
- Hosting platform branding and HUD accepted for v1.0.0, with no Content Security Policy relaxation. In the owner's signed-out check of revision `ff29218`, Netlify's platform HUD request appeared, and on pages carrying the app's policy the HUD's inline style and script were blocked by it. The unmatched missing-page address shows the "Powered by Netlify" badge and does not carry the custom policy (accepted residual risk). Details: [verification overview](docs/verification.md).

### Known limitations
- See [docs/limitations.md](docs/limitations.md) and the [verification overview](docs/verification.md).
- The strict network verification result is FAIL as emitted. Wording on where images are processed and on network traffic beyond the approved sentence is on hold (items P1b and P12).
- Hosted results are owner-reported (a private test deployment, and a signed-out smoke test of the public site on revision `ff29218`). Nothing is marked Verified by Forge.
- Deployments and post-deployment header checks are recorded per revision in [docs/status/](docs/status/). The owner's signed-out check covers revision `ff29218` only (before the v1.0.0 release commit).
- Chrome only was tested. English only.

### Planned, not included
- QR Guardian, PrivacyLens and RedactRight modules. Not started.
- Removal of unreadable saved records without losing valid saved assessments (decision reference: Q4 Option B). Required before a full product release; not part of v1.0.0.
- Linking each finding to a region of the original image (decision reference: O6 Option B). Deferred.
- A self-built, validated OpenCV artifact and worker storage coverage (test 16), within the ADR-0002 time limit.
- v2.0.0, Capstone Edition.

[Unreleased]: https://github.com/natty328/guardian-suite/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/natty328/guardian-suite/releases/tag/v1.0.0
