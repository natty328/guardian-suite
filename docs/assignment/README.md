# Academic evaluation guide

For the Computer Vision final project (Dr. Ernesto Lee's course, Computer Vision course, Miami Dade College). This page maps the six rubric areas to the project, gives a short walkthrough for a grader, and links the evidence. It claims no grade.

Status labels: **Planned** (not built) · **Implemented** (built, no recorded tests) · **Tested** (Forge recorded results, not marked verified; passed, failed or incomplete is stated) · **Verified** (Forge marked it; none yet). Where unsure, the lower label is used. For a plain-language summary of all checking, see the [verification overview](../verification.md).

**Submission links**

- Live Netlify site: **https://guardian-suite.netlify.app** (publicly available, no sign-in needed). Each deployment of the site, with its post-deployment header check, is recorded in [docs/status/](../status/); results apply only to the revision named in each record. This guide does not state which revision is deployed or tested. On 2026-11-30 the owner checked the public site signed out, at revision `ff29218` (before the v1.0.0 release commit) (owner-observed; see the [smoke-test record](../status/2026-11-30-public-smoke-test-owner-observed.md)). Earlier, a private test deployment was manually tested on 2026-11-28 and 2026-11-30 (owner-reported).
- GitHub repository: https://github.com/natty328/guardian-suite (public).
- Release: v1.0.0, Guardian Suite — Computer Vision Edition, an initial public academic MVP. The application's internal version string (`0.0.0-skeleton`) is kept for v1.0.0 by owner decision on 2026-11-30; the public release designation is v1.0.0. Internal versioning and storage compatibility improvements are deferred to future development. Release tags are listed on the repository's [releases page](https://github.com/natty328/guardian-suite/releases).
- The professor's public guide: [cvfinal-doc-scanner.netlify.app/guide](https://cvfinal-doc-scanner.netlify.app/guide/). It is linked, not copied.
- The project's own requirement tracking: [requirements checklist](requirements-checklist.md) and [departures from the worked example](departures.md). The checklist is a planning document, not evidence.
- Forge's trace from rubric rows to existing evidence, and its legacy test reconciliation: [2026-11-28 report](../status/2026-11-28-legacy-reconciliation-and-academic-trace.md).

## Rubric mapping (100 points; no score is claimed)

| Area (points) | What is in the project | Evidence | Status |
|---|---|---|---|
| **Live application (20)** | A static site (`public/`, `netlify.toml`) with Home, ScamShield, My assessments, About, How it works, Resources and a custom 404 page. | Local runs by Forge: [combined verification](../status/2026-11-25-combined-verification.md), [targeted verification](../status/2026-11-26-targeted-verification.md) (Chrome 158, loopback). Hosted: owner-performed manual checks on a private deployment, owner-reported (80 of 91 rows owner-reported PASS; see the [owner-observed record](../status/2026-11-28-hosted-verification-owner-observed.md) and the [verification overview](../verification.md)). No agent ran a hosted test. | **Tested, mixed** locally. The public site is **Implemented**; the owner-observed signed-out smoke test of 2026-11-30 was at revision `ff29218` (owner-reported, not marked Verified). Each deployment and its header check are recorded in [docs/status/](../status/). |
| **OpenCV.js (20)** | OpenCV.js is designed to run in a Web Worker, away from the main UI thread: image preparation (grayscale, and upscale, contrast or threshold when the plan calls for them) and QR detection. The results screen can show the real processed images and the QR outline drawn by OpenCV.js. Code: `public/workers/opencv/opencv-worker.js`, `public/js/extraction/index.js`. | QR view checks (D-QR-VIEW, D-QR-NONE) in [combined verification, section 2.4](../status/2026-11-25-combined-verification.md): PASS. Worker handshake and smoke cases in [targeted verification, section 6](../status/2026-11-26-targeted-verification.md): some PASS, some stale legacy cases FAIL or INCONCLUSIVE (see the trace file). Early feasibility work: [feasibility evidence](../status/2026-11-21-opencv-feasibility-evidence.md) and the [research index](../research/README.md). | **Tested, mixed** |
| **WebAssembly (15)** | OpenCV.js and Tesseract.js both run their WebAssembly inside Web Workers, a design meant to keep this work off the main UI thread. OpenCV.js loads once with a start-up time limit. Every `cv.Mat` the worker creates is tracked and deleted in a `finally` path. | *Implementation evidence (code reading):* the tracked-allocation helper and `finally` paths in `opencv-worker.js`; the worker is created in `public/js/extraction/index.js`. *Observed behavior:* Cancel during stages 1 to 4 worked (F-CANCEL-STAGE, PASS) and a new scan released its canvases (F-NEW-SCAN-RELEASE, PASS), both in [combined verification, section 2.6](../status/2026-11-25-combined-verification.md). On the hosted site the owner reported no perceptible freeze while cancelling and re-running (owner-reported, rows 10.1 and 10.2). **Not recorded:** a measured page-responsiveness result, and a comprehensive memory-leak result. This guide makes no performance or leak-free claim. | **Implemented** for the worker and cleanup code. **Tested, incomplete** for observed behavior. |
| **IndexedDB (15)** | A database `scamshield`, store `savedResults`. A result is saved only after the person chooses Save and confirms. A saved record has exactly ten fields. Records persist after reload. Reset app data removes them and keeps the appearance preference. | [Storage runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md) (Chrome only; Edge not run; some rows REVIEW or INCONCLUSIVE). DevTools capture, scripted: [combined verification, section 2.3](../status/2026-11-25-combined-verification.md): PASS. Hosted: owner-reported checks of the saved record and Reset (rows 8.1 to 8.11). Manual steps below. | **Tested, passed for the checks listed** |
| **Agent team (20)** | Eleven AI agents (one orchestrator and ten specialists), directed by one human project lead. The four required roles: Orion (orchestrator), Vera (OpenCV.js), Atlas (WebAssembly), Nexus (IndexedDB). Seven more cover security, review, frontend, UI design, UX design, QA and documentation. Models, personalities and skills are in each agent file. | [Engineering philosophy](../engineering-philosophy.md); [roster](../agents/roster.md); agent definitions in `.claude/agents/`; skills in `.claude/skills/`; who handed what to whom in the [milestone records](../milestones/). Structural check (files, models, skills present): [governance amendment verification](../status/2026-11-24-governance-amendment-2-verification.md): passed; Forge notes runtime loading was not observed. | **Tested, passed (structural only)** |
| **Knowledge and research (10)** | A knowledge folder per agent with notes, small examples and recorded sources, plus research notes. | [knowledge/](../../knowledge/README.md), [research index](../research/README.md). Structural check: [knowledge migration verification](../status/2026-11-24-knowledge-migration-verification.md). Sources are mostly read through a summarizing tool and are marked UNCONFIRMED where that applies. Examples are labeled untested unless run. | **Implemented** (content). Structure **Tested, passed**; content accuracy not tested. |

Other items the course asks for: a Resources page (`public/resources.html`, **Implemented**), and the code and documentation on the public GitHub repository's main branch (**Implemented**; public as observed by the owner on 2026-11-30).

## Network and privacy statements

The final strict network rerun is recorded in [its report](../status/2026-11-26-c2-final-rerun.md). Its result, in the approved wording:

No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL.

Processing-location and network privacy wording (P1b, P12) is held by the owner. This guide makes no further statement about it.

## Security design status

The header and Content Security Policy design ([ADR-0002](../adr/0002-opencv-js-csp-strategy.md)) is **Accepted with qualification (2026-11-30)**, with a progress review by 2027-02-28 and expiry on 2027-03-31 (or earlier replacement with a validated self-built OpenCV artifact). It covers the header and CSP design only and is not a privacy verification. The deployed headers must be re-checked after every deployment. Details and the accepted residual risks are in the ADR and in the [limitations](../limitations.md).

## Grader walkthrough (about 10 minutes, desktop Chrome)

Use a clean browser profile or a private window if you can. **Reset app data deletes every saved assessment in that browser.** Use an image of your own, made up for the test (for example, a screenshot of a text you wrote yourself). Do not use a real message.

**Important:** the built-in "Try a practice example" result **cannot be saved**. It says "This is a practice assessment. Only assessments of your own images can be saved." To see persistence in DevTools you must check an image you choose yourself.

**Where to run it.** Open the live site, https://guardian-suite.netlify.app, in desktop Chrome (the only browser tested). No account is needed. Or serve the `public/` folder locally as described in the [README](../../README.md#run-it-locally) and open `http://127.0.0.1:8080/index.html` (untested server command; Forge's recorded runs used their own loopback servers). Which revision the live site serves is recorded per deployment in [docs/status/](../status/).
**What you may see on the live site.** These are known and accepted for v1.0.0, and are not signs of a problem with your steps:

- In DevTools, a request to `app.netlify.com` (Netlify's platform HUD) can appear, and the app's Content Security Policy can block the HUD's inline style and script on the app's pages (owner-observed on `ff29218`). The app's own requests were observed to be limited to the site and `blob:` addresses. This is an observation, not a privacy verification.
- The missing-page address (an unmatched path) shows a "Powered by Netlify" badge and does not carry the app's custom security headers (an accepted residual risk).
- The strict network check result remains FAIL, as recorded above.

1. Open DevTools (F12, or Cmd+Option+I) > **Application** > **Storage** > expand **IndexedDB**. Expected before any save: no `scamshield` entry. Under **Local storage** for the site, only `guardian-suite.appearance` may appear, and only after you have chosen an appearance.
2. Go to **ScamShield**, choose your image, press **Check this image**, and wait for the result. Read the findings, the limits, and the next steps. Open "How we looked at your image" to see the real processed images and, if a QR code was found, the outline. In DevTools, refresh **IndexedDB**: still no `scamshield` (nothing is stored before Save).
3. Press **Save assessment**, then **Save locally**. Refresh **IndexedDB**. Expand **scamshield** > **savedResults**. Expected: one row. Click it. The value shows exactly ten properties: `id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion`. There should be no text from the image, no web address, no file name and no image data.
4. Reload the page (Cmd+R). Refresh **IndexedDB**: the same row, with the same `id`. Open **My assessments** to see it listed.
5. On **My assessments**, press **Reset app data**, then confirm. Refresh **IndexedDB**: `scamshield` is gone or empty. **Local storage** still shows `guardian-suite.appearance` if you had chosen an appearance.
6. Record the Chrome version, the steps, and a screenshot of the row (step 3) and of the empty state (step 5).

These steps were written from Forge's [combined verification, section 2.3](../status/2026-11-25-combined-verification.md). Forge drove the same browser interfaces by script (CDP); **the DevTools window itself was not driven**, so these manual steps have not been performed by Forge.

## Known gaps relevant to grading

- The owner's signed-out check of the public site covers revision `ff29218` only (before the v1.0.0 release commit). Each deployment, with its post-deployment header check, is recorded in [docs/status/](../status/); results apply only to the revision named in each record. Hosted checks were performed manually by the project owner (a private deployment, then a signed-out smoke test of the public site) and are owner-reported, not agent-executed. Some original screenshots were not retained, limiting independent re-examination of those observations; see the [verification overview](../verification.md).
- Responsiveness and memory cleanup have implementation evidence and some observed behavior, but no measured result.
- Accessibility: automated scan only from Forge (0 violations in 40 runs, not accessibility clearance), plus one owner VoiceOver walkthrough (VoiceOver, Chrome 156, macOS 26.3; scoped, owner-reported, not a WCAG conformance statement). The keyboard walkthrough record does not describe zoom or small screens. A [walkthrough](manual-accessibility-walkthrough.md) is available.
- Edge and other browsers were not tested.
- Several older test cases are stale against the current app; the trace file lists which.
- Earlier FAIL results (a dialog focus-trap sub-assertion and a 41 px Home breadcrumb link in [combined verification](../status/2026-11-25-combined-verification.md)) stay recorded as historical results. Later correction checks in [part 2](../status/2026-11-25-combined-verification-2.md) recorded PASS for `R-FOCUS-SAVE`, `R-FOCUS-RESET` and `R-TARGETS`; none is marked Verified.
- The network result remains FAIL as emitted. A possible change to how start-up Chrome rows are classified is deferred until after v1. Linking each finding to a region of the original image (decision reference: O6 Option B) is also deferred.
- Removal of unreadable saved records without losing valid saved assessments (decision reference: Q4 Option B) is deferred; it is required before a full product release.
- Worker storage coverage and Reset behavior (test 16 not run) is deferred to the next security architecture milestone, within the ADR-0002 time limit.

## Acknowledgments

Guardian Suite was conceived and directed by Natty Martinez. It was originally developed as part of a Computer Vision course taught by Dr. Ernesto Lee. AI agents contributed substantially to research, architecture, implementation, testing and documentation; direction and approvals were human-led. See the [README](../../README.md#human-led-ai-assisted-engineering) and the [engineering philosophy](../engineering-philosophy.md). Acknowledgment of a teacher or course is not endorsement.
