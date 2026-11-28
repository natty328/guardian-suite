# Guardian Suite

**A little more confidence in your digital world.**

Guardian Suite is a set of browser tools that help people notice warning signs in suspicious messages, and understand what they could do next. Its first and only working module is **ScamShield**. QR Guardian, PrivacyLens and RedactRight are **Planned** modules; none of them exists yet.

This repository was initialized from a reviewed development snapshot. Earlier private development history is not part of it.

**Where things stand today**

- **Status as of 2026-11-28: the live site is not yet deployed.** There is no public address to give. This README will be updated when one exists and has been checked.
- **Rights notice.** No licence file is included. See [Rights and notices](#rights-and-notices).
- **Status as of 2026-11-28: nothing in this project is marked Verified.** Forge, the project's QA agent, has recorded test results, but has not marked any item verified. Every status below is one of Planned, Implemented or Tested, and every Tested row says whether the recorded tests passed, failed or were incomplete.

## Contents

[What ScamShield does](#what-scamshield-does) · [Status](#status) · [Run it locally](#run-it-locally) · [Architecture](#architecture-in-brief) · [Engineering philosophy and AI attribution](#engineering-philosophy-and-ai-attribution) · [The agent team](#the-agent-team) · [Evidence](#evidence) · [Known limitations](#known-limitations) · [Rights and notices](#rights-and-notices) · [Creator](#creator-and-academic-context) · [Documentation](docs/README.md)

## What ScamShield does

You choose a screenshot (for example a text message, an email or a QR code). ScamShield reads the screenshot you choose and lists the warning signs it noticed. It also says what it could not read or check, and suggests next steps.

- It describes **signs**. It does not give verdicts about whether something is trustworthy or harmful.
- Three different parts do three different jobs. **OpenCV.js** (computer vision, designed to run in a Web Worker, away from the main UI thread) prepares the image and looks for a QR code. **Tesseract.js** (OCR) reads the words. **A fixed set of rules** (a deterministic assessment engine, not generative AI) then looks for warning signs in that text.
- Text and web addresses found in an image are shown as plain text. They are not clickable.
- Saving is your choice, through **Save assessment**. Wording approved by the owner for this ([D4 decision](docs/privacy/d4-owner-decision-2026-11-25.md)): "Assessments are not saved automatically." A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents.
- A **practice example** (a made-up image) is included. Practice assessments cannot be saved.
- **My assessments** lists what you saved, lets you delete one, and has **Reset app data** to delete all of them.

Statements about where images are processed, or about network traffic, are **on hold** (items P1b and P12 in the D4 record). They need further evidence, independent review and a separate owner decision before they appear here.

## Status

Labels: **Planned** (decided or proposed, not built) · **Implemented** (built, no recorded test results) · **Tested** (Forge recorded results, not marked verified; passed, failed or incomplete is always stated) · **Verified** (Forge marked it, with a link to its evidence; none yet).

| Area | Status | What that means |
|---|---|---|
| ScamShield: upload, preview, check, results, QR | **Tested, mixed** | Many checks passed in headless Chrome; some recorded rows failed or were inconclusive. See [combined verification](docs/status/2026-11-25-combined-verification.md) and [targeted verification](docs/status/2026-11-26-targeted-verification.md). |
| Rule-based assessment engine (8 frozen files) | **Tested, passed on fixtures** | Run 5 used 57 synthetic fixture cases, "FAIL list: none" ([report](docs/status/2026-11-24-analysis-engine-fixtures-5.md)). Fixture results are not real-world detection accuracy. Frozen-file hashes were identical at the start and end of the [targeted verification](docs/status/2026-11-26-targeted-verification.md). |
| Saving, reload, delete one, Reset (IndexedDB) | **Tested, passed for the checks listed** | Chrome only; Edge was not run. Some other rows were REVIEW or INCONCLUSIVE. See [storage runtime verification](docs/status/2026-11-24-storage-v2-runtime-verification.md) and [combined verification](docs/status/2026-11-25-combined-verification.md). |
| Accessibility | **Tested, incomplete** | Automated axe-core scan: 0 violations in 40 page, state and theme runs, with a planted-fault control ([targeted verification](docs/status/2026-11-26-targeted-verification.md)). That is not accessibility clearance. The screen-reader and manual keyboard checks have not been done. The design **targets** WCAG 2.2 AA; it is not claimed to meet it. |
| Network behaviour | **Tested, FAIL as emitted** | See the sentence below. |
| Security headers and Content Security Policy | **Implemented**, local testing only | Not approved for deployment. Local route coverage: REVIEW. Hosted behaviour has not been tested. [ADR-0002](docs/adr/0002-opencv-js-csp-strategy.md) is **Proposed**. |
| Deployment | **Planned** | Status as of 2026-11-28: not deployed. |
| QR Guardian, PrivacyLens, RedactRight | **Planned** | Not started. |

**Network result, from the final rerun ([report](docs/status/2026-11-26-c2-final-rerun.md)):**

No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL.

## Run it locally

There is no build step and no package manager. The app is the static files in `public/` (see `netlify.toml`: publish directory `public`, no build command).

1. Serve the `public/` folder over HTTP from your own machine. The app uses Web Workers, so opening the HTML files directly from disk is not expected to work. For example, with Python's standard library (**untested** for this project; Forge's harnesses use their own loopback servers):
   ```
   python3 -m http.server 8080 --bind 127.0.0.1 --directory public
   ```
2. Open `http://127.0.0.1:8080/index.html` in a current desktop Chrome. Chrome 158 is the browser the recorded tests used. No other browser has been tested.
3. A plain static server does not apply the header rules in `netlify.toml`, so it does not reproduce the planned hosting setup.

The OpenCV.js and Tesseract.js files the app needs are under `public/vendor/`. Their licences are in the [third-party notices](THIRD-PARTY-NOTICES.md).

## Architecture in brief

- **A static site with no backend** ([ADR-0001](docs/adr/0001-scamshield-mvp-architecture.md), Accepted). It is planned to be hosted on Netlify.
- **Browser pages** handle upload, preview, progress and results.
- **OpenCV.js in a Web Worker** (`public/workers/opencv/`) does the image preparation and QR detection. This is designed to keep computer vision work off the main UI thread; page responsiveness has not been measured. The worker tracks every `cv.Mat` it creates and deletes it in a `finally` path. This is implementation evidence from reading the code; it is not a measured memory result.
- **Tesseract.js in a second worker** reads English text. The language data is a local file.
- **The assessment engine** (`public/js/analysis/`) is deterministic rules. It is frozen: eight files whose SHA-256 hashes are checked at the start and end of each milestone.
- **IndexedDB** holds saved assessments in a database named `scamshield`, store `savedResults`. A saved record has exactly ten fields. Reset removes the saved assessments and keeps the appearance preference.
- **Header and CSP rules** for the host are in `netlify.toml`. They are for local testing only and not approved for deployment.

More: [architecture notes](docs/architecture/), [how the pages are laid out](docs/architecture/folder-structure.md), [storage inventory](docs/storage/inventory.md).

## Engineering philosophy and AI attribution

Technology should extend what people are capable of, not diminish who they are. Curiosity and collaboration matter more than knowing everything in advance. AI can extend learning, creativity and productivity, but productivity without verification is dangerous, especially in cybersecurity. So this project is built around human accountability, approval boundaries, independent review, recorded evidence and honest limitations. The same idea applies to the product: it tries to help people understand and decide for themselves, not to decide for them.

Guardian Suite was conceived and directed by Natty Martinez, a cybersecurity student at Miami Dade College with a focus on AI and network security. It was originally developed as part of a Computer Vision course taught by Dr. Ernesto Lee, building on an academic framework that incorporates specialized AI agents into computer vision and software development. This project extends that foundation into a structured, human-led workflow using Claude's multi-agent capabilities, with defined responsibilities, approval boundaries, independent security reviews, human-in-the-loop validation and evidence-based verification.

AI agents contributed substantially to research, architecture, implementation, testing and documentation. Product direction, priorities, approval decisions and project oversight remained human-led. The original logo and several of the design reference images were produced with AI-assisted tools (the owner will confirm the details). The assessment engine is a fixed rule set, not generative AI.

Two clarifications. Independent AI review (the `cipher-review` agent) is not an external human audit. And acknowledgment of a teacher or course is not endorsement. This README makes no claim about which model ran in any earlier working session; the models named below are what the agent files configure.

## The agent team

Eleven agents, each limited to its own areas. **Orion**, the lead orchestrator, assigns all work and relays every approval request to the owner. Only the owner's own explicit "yes" counts as approval. Only Forge's recorded test output can mark work verified. The rules are in [CLAUDE.md](CLAUDE.md); the full roster, personalities and skills are in [docs/agents/roster.md](docs/agents/roster.md).

| Agent | Role | Configured model |
|---|---|---|
| Orion | Orchestrator | Opus |
| Vera | Computer vision (OpenCV.js) | Opus |
| Atlas | WebAssembly, runtime, build, licences | Opus |
| Nexus | Storage (IndexedDB) | Sonnet |
| Cipher | Security rules and implementation | Sonnet |
| cipher-review | Independent read-only security review | Sonnet |
| Sage | Frontend and accessibility implementation | Sonnet |
| Sable | Visual design specifications | Sonnet |
| Wren | UX and accessibility specifications | Sonnet |
| Forge | QA and evidence | Sonnet |
| Quill | Documentation | Sonnet |

Who handed what to whom is recorded in the handoff logs of the [milestone records](docs/milestones/). Each agent has a knowledge folder with notes, sources and examples: [knowledge/](knowledge/README.md). Those are reference material, not test evidence.

## Evidence

Individual reports (each states its own verdicts and limits; read the file, not this summary):

- [Storage runtime verification, 2026-11-24](docs/status/2026-11-24-storage-v2-runtime-verification.md)
- [Combined application verification, 2026-11-25](docs/status/2026-11-25-combined-verification.md) and [part 2](docs/status/2026-11-25-combined-verification-2.md)
- [Targeted verification, 2026-11-26](docs/status/2026-11-26-targeted-verification.md)
- [Strict network rerun, 2026-11-26](docs/status/2026-11-26-c2-final-rerun.md)
- [Engineering checkpoint, 2026-11-26](docs/status/2026-11-26-engineering-checkpoint.md) (a handoff summary, not test evidence)
- [Legacy test reconciliation and academic evidence trace, 2026-11-28](docs/status/2026-11-28-legacy-reconciliation-and-academic-trace.md)

Independent security reviews were conducted during development and are kept privately for v1. They are opinions from a read-only AI reviewer, not test results.

## Known limitations

- **Reset waiting state (D-1, accepted as a v1 limitation).** If a Reset has to wait for another open copy of the app to close, the waiting message depends on in-memory state. After a full page reload, the app shows the general "may be preventing access" message instead. The owner accepted this for v1; no additional persistent Reset state is planned. See [targeted verification](docs/status/2026-11-26-targeted-verification.md).
- **Unreadable saved records cannot be removed one by one yet.** In v1, Reset app data is the only way to remove them, and it deletes all saved assessments. Removing unreadable records without losing valid saved assessments is required before a full product release.
- **Duplicate-save risk.** If the app cannot confirm whether a save finished, it says so and asks you to check My assessments before saving again. Saving again anyway could create a second copy. Copies can be deleted one at a time.
- **Screen-reader check (status as of 2026-11-28: not done yet).** Accessibility verification is incomplete. A manual keyboard and screen-reader walkthrough is [prepared](docs/assignment/manual-accessibility-walkthrough.md) and has not been performed.
- **Network result is FAIL.** See the sentence in Status. A possible change to how the network check classifies start-up rows that Chrome itself makes (not the app) is **deferred until after v1** and needs the owner's "yes"; no reruns are planned.
- **Hosted checks (status as of 2026-11-28: pending).** Real response headers, wildcard-path behaviour and the custom 404 on the host have not been tested, because nothing is deployed.
- **Recorded failures remain in the reports.** The [2026-11-25 combined verification](docs/status/2026-11-25-combined-verification.md) records, as FAIL as emitted, one dialog focus-trap sub-assertion (`G-KEYBOARD-UPLOAD-SAVE`) and one 41 px-wide breadcrumb "Home" link (`G-TARGETS-STATIC` / `G-TARGETS-RESULTS`). Those results are kept as recorded. Later correction checks in [combined verification, part 2](docs/status/2026-11-25-combined-verification-2.md) recorded PASS for the dialog focus loop (`R-FOCUS-SAVE`, `R-FOCUS-RESET`; the report notes the strict assertion is unchanged) and for 44 px targets including the Home link (`R-TARGETS`), in the one Chrome run described there. Neither is marked Verified. Several older test cases also no longer match the current app (see the [trace file](docs/status/2026-11-28-legacy-reconciliation-and-academic-trace.md)).
- **Browser traces.** Your browser may keep traces outside the app's control; browser site settings can clear more. Guardian Suite manages its own saved assessments, but your browser and operating system may retain other information independently. Reset app data is not designed to securely erase all traces of activity from your device. (Owner-approved D4 wording, P11-4.)
- **One browser, one machine.** Tests ran in Chrome 158 on one Mac. Other browsers and devices are untested.
- **Fixture results are not real-world accuracy.**
- **Held items.** P1b and P12 (processing-location and network wording) remain held. ADR-0002 remains Proposed.
- **Image annotation of individual findings** (linking each finding to a region of the original image; recorded as O6 in the requirements checklist) is **Planned**, not started, and deferred until after v1. This is separate from the deferred network-check classification change above.

## Rights and notices

© 2026 Natty Martinez. All rights reserved with respect to applicable original project contributions.
Guardian Suite is publicly available for educational use, evaluation and feedback. Public availability of the source code does not constitute a general open-source license or permission to redistribute, modify or commercially exploit protected original project materials.
Third-party software and other materials remain subject to their respective licenses and attribution requirements. See [THIRD-PARTY-NOTICES.md](./THIRD-PARTY-NOTICES.md) for applicable notices.
Guardian Suite was originally developed as a Computer Vision course project at Miami Dade College under the instruction of Dr. Ernesto Lee. It is an independent student project and is not an official product of, or endorsed by, Miami Dade College.
Development incorporates AI-assisted engineering under human direction, oversight and validation.

## Creator and academic context

**Natty Martinez**
Cybersecurity Student | AI Security | Networking
AI-Assisted Engineering
Miami Dade College
Creator & Project Lead — Guardian Suite

GitHub: [Natty328](https://github.com/Natty328) · LinkedIn: [www.linkedin.com/in/nastassia-m-08757b340](https://www.linkedin.com/in/nastassia-m-08757b340)

Professor: Dr. Ernesto Lee. For evaluators, start at the [academic evaluation guide](docs/assignment/README.md).

Security reports: see [SECURITY.md](SECURITY.md).
