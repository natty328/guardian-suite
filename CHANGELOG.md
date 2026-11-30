# Changelog

All notable changes to Guardian Suite are recorded here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), with one addition: a "Known limitations" heading, which is not one of the Keep a Changelog headings.

Four different version identities exist and are not the same thing: the release label (for example v1.0.0), the application's internal version string (`0.0.0-skeleton`), the storage schema version, and the frozen assessment engine. A release label does not change the other three.

Status of this file: v1.0.0 is **Planned**. Every line under it is a draft release note until the release exists.

## [Unreleased]

## [1.0.0] - YYYY-MM-DD (Computer Vision Edition) [DRAFT, Planned; date and revision are set at release]

First public edition. Revision: [exact commit, set at release].

### Added
- ScamShield: choose a screenshot, check it, and read warning signs, limits and next steps.
- OpenCV.js image preparation and QR detection in a Web Worker, Tesseract.js (English) text reading in a second worker, and a fixed, rule-based assessment engine.
- Save assessment (your choice only), My assessments, delete one, and Reset app data.
- Pages: Home, ScamShield, My assessments, About, How it works, Resources and a custom 404 page.
- Header and Content Security Policy rules in `netlify.toml`.
- Documentation: README, security policy, contributing guide, academic evaluation guide, decision records, verification overview, limitations and evidence reports.

### Security
- ADR-0002 (header and Content Security Policy design): **Accepted with qualification (2026-11-30)**. Progress review by 2027-02-28; expiry 2027-03-31, or earlier replacement with a validated self-built OpenCV artifact. The decision covers the header and CSP design only and is not a privacy verification.

### Known limitations
- See [docs/limitations.md](docs/limitations.md) and the [verification overview](docs/verification.md).
- The strict network verification result is FAIL as emitted.
- Hosted results are owner-reported. Nothing is marked Verified by Forge.

[Unreleased]: https://github.com/Natty328/guardian-suite/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Natty328/guardian-suite/releases/tag/v1.0.0
