# Third-party notices

This repository includes third-party software and data, served by the site from `public/vendor/` and `public/workers/tesseract/`: OpenCV.js 5.1.0, tesseract.js 7.0.0, tesseract.js-core 7.0.0, and the Tesseract English language data (tesseract-ocr/tessdata 4.1.0), with the components bundled inside them.

- Full licence texts and notices: [public/vendor/THIRD-PARTY-NOTICES.md](public/vendor/THIRD-PARTY-NOTICES.md). This file is also deployed next to the assets.
- Versions, official sources and file hashes: [public/vendor/README.md](public/vendor/README.md).

For two components, compiler-rt and openlibm, inclusion in the shipped files could not be shown; their notices are included as a precaution (see "Open items" in the full notices file). This pointer is not legal advice.

## Test-only components (not deployed)

These files are in the repository for automated testing only. They are not part of the deployed site: nothing under `tests/` is in the publish folder (`public/`), and they are not covered by `public/vendor/THIRD-PARTY-NOTICES.md`, which lists the deployed assets.

### axe-core 4.14.1

| Field | Value |
|---|---|
| Name and version | axe-core 4.14.1 (accessibility testing engine) |
| Licence | Mozilla Public License 2.0 (MPL-2.0), as stated in its `package.json` |
| Copyright | "Copyright (c) 2015 - 2026 Deque Systems, Inc.", as stated in the header of `axe.min.js`. The `LICENSE` file carries no separate copyright line. |
| Location | `tests/vendor/axe-core/4.14.1/` |
| Use | Test-only; not part of the deployed site. Injected into test pages by the test harness. The application does not depend on it at runtime. |
| Licence text | `tests/vendor/axe-core/4.14.1/LICENSE` (MPL-2.0 text). Licences of the third-party code bundled inside axe-core: `tests/vendor/axe-core/4.14.1/LICENSE-3RD-PARTY.txt`. Upstream ships no separate NOTICE file. |
| Modification | None. `axe.min.js` and `LICENSE` have the same SHA-256 as the files in the upstream npm tarball (`package/axe.min.js`, `package/LICENSE`); the tarball is kept in the same folder. |
| Source code (MPL-2.0 section 3.2) | The Source Code Form is available from the upstream repository named in its `package.json`, https://github.com/dequelabs/axe-core, and from the npm tarball https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz. A copy of that tarball, which includes the unminified `axe.js`, is in `tests/vendor/axe-core/4.14.1/axe-core-4.14.1.tgz`. |
| Hashes | `tests/vendor/axe-core/4.14.1/SHA256SUMS.txt` (tarball `e6b0ce02...139745`; `axe.min.js` `29348999...9ed95c`) |

Origin and approval record: "axe-core provenance" in `docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md`. The registry's npm signature and provenance attestation were not verified. This section is not legal advice.
