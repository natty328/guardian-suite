<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/banner-dark.svg">
  <img src="docs/assets/readme/banner-light.svg" alt="Banner with the Guardian Suite shield-and-G mark" width="100%">
</picture>

# Guardian Suite

A little more confidence in your digital world.

<p align="center"><strong>Guardian Suite — Computer Vision Edition</strong> · v1.0.0 · Initial public academic MVP</p>

<p align="center">
  <img src="docs/assets/readme/badges/opencv-js.svg" alt="OpenCV.js" height="28">
  <img src="docs/assets/readme/badges/tesseract-js.svg" alt="Tesseract.js" height="28">
  <img src="docs/assets/readme/badges/indexeddb.svg" alt="IndexedDB" height="28">
  <img src="docs/assets/readme/badges/static-site.svg" alt="Static site" height="28">
  <img src="docs/assets/readme/badges/wcag-target.svg" alt="WCAG 2.2 AA target" height="28">
</p>

<p align="center">
  <a href="#start-here">Start here</a> ·
  <a href="docs/assignment/README.md">Academic evaluation guide</a> ·
  <a href="docs/verification.md">Verification overview</a> ·
  <a href="docs/README.md">Documentation</a><br>
  Live site: <a href="https://guardian-suite.netlify.app">guardian-suite.netlify.app</a>
</p>

**Release and availability.** Version v1.0.0, Guardian Suite — Computer Vision Edition, an initial public academic MVP. The site is publicly available at https://guardian-suite.netlify.app and the repository at https://github.com/natty328/guardian-suite. Each deployment of the site, with its post-deployment header check, is recorded in [docs/status/](docs/status/). Results apply only to the revision named in each record. Release tags are listed on the repository's [releases page](https://github.com/natty328/guardian-suite/releases). The application's internal version string (`0.0.0-skeleton`) is kept for v1.0.0 by owner decision on 2026-11-30; the public release designation is v1.0.0. Internal versioning and storage compatibility improvements are deferred to future development. See the [CHANGELOG](CHANGELOG.md).

Guardian Suite is a growing set of browser-based digital safety tools. Its mission:

> Guardian Suite exists to help people navigate digital risks with greater confidence, understanding, privacy, and independence.
>
> Its purpose is not to control users, but to empower them to make safer, more informed decisions.

Privacy is a guiding value of Guardian Suite, alongside accessibility, transparency and user independence. Our approach to [security](SECURITY.md) and privacy is documented openly, including the safeguards we have implemented, the [limitations](docs/limitations.md) we have identified and the areas that require [further verification](docs/verification.md).

The first module is **ScamShield**. ScamShield reads the screenshot you choose and lists the warning signs it noticed. It also says what it could not read or check, and suggests what you could do next. It describes signs. It does not tell you that something is safe or that it is a scam.

QR Guardian, PrivacyLens and RedactRight are **Planned** modules. These modules are planned for future development and are not included in this release.

Guardian Suite is also a cybersecurity and engineering portfolio project. It was designed and directed by one person and built with a team of AI specialists, with recorded evidence and stated limits. See [Human-led, AI-assisted engineering](#human-led-ai-assisted-engineering).

## Start here

| If you are... | Start with | Then |
|---|---|---|
| **Someone who wants to check a screenshot** | [What ScamShield does](#what-scamshield-does), then the [live site](https://guardian-suite.netlify.app). | [How ScamShield works](#how-scamshield-works), [known limitations](#known-limitations) |
| **A technical reviewer** | [How ScamShield works](#how-scamshield-works) and the [architecture notes](docs/architecture/) | [Decision records](docs/adr/), [security policy](SECURITY.md), [verification overview](docs/verification.md) |
| **A prospective employer or recruiter** | [Human-led, AI-assisted engineering](#human-led-ai-assisted-engineering) and the [engineering philosophy](docs/engineering-philosophy.md) | [Verification at a glance](#verification-at-a-glance), [limitations](docs/limitations.md), [the creator](#creator--project-lead) |
| **An academic evaluator** | [Academic evaluation guide](docs/assignment/README.md) | [Requirements checklist](docs/assignment/requirements-checklist.md), [grader walkthrough](docs/assignment/README.md#grader-walkthrough-about-10-minutes-desktop-chrome), [verification overview](docs/verification.md) |

## What ScamShield does

You choose a screenshot, for example a text message, an email or a QR code. ScamShield lists the warning signs it noticed, says what it could not read or check, and suggests next steps.

- It describes **signs**. It does not give verdicts about whether something is trustworthy or harmful.
- By design, text and web addresses found in an image are shown as plain text and are not clickable. This is a design rule; the related recorded results and their limits are in the [verification overview](docs/verification.md).
- Saving is your choice, through **Save assessment**. The approved user-facing wording for this is: "Assessments are not saved automatically." What a saved record holds is listed in the [storage inventory](docs/storage/inventory.md).
- A **practice example** (a synthetic image) is included. Practice assessments cannot be saved.
- **My assessments** lists what you saved, lets you delete one, and has **Reset app data** to delete all of them.

## See it

Both appearances are complete designs, chosen with the Appearance menu or by your device setting.

| Light appearance | Dark appearance |
| :---: | :---: |
| <img src="docs/assets/readme/screenshots/home-light.png" width="410" alt="Guardian Suite home page in the light appearance. A pale green panel holds the heading 'A little more confidence in your digital world.', a short line about ScamShield, a 'Check something suspicious' button and the shield-and-G mark. The navigation shows Home, My assessments, About and an Appearance menu."> | <img src="docs/assets/readme/screenshots/home-dark.png" width="410" alt="Guardian Suite home page in the dark appearance. A dark green panel holds the heading 'A little more confidence in your digital world.', a short line about ScamShield, a 'Check something suspicious' button and the shield-and-G mark. The navigation shows Home, My assessments, About and an Appearance menu."> |

<img src="docs/assets/readme/screenshots/scamshield-upload.png" width="800" alt="ScamShield upload page. A dashed area invites you to choose an image or try a practice example, and says PNG, JPEG or WebP up to 10 MB are supported. A line below says assessments are not saved automatically.">

<sub>The upload page. All screenshots here use synthetic content.</sub>

<img src="docs/assets/readme/screenshots/a1-processing.png" width="800" alt="ScamShield processing screen, part-way through a run. Three steps are marked Done, 'Reading the text' is marked In progress and 'Checking for warning signs' is marked Waiting.">

<sub>Processing, mid-run. The input here was a synthetic QR code image made by the project owner (see below), not the practice example.</sub>

<img src="docs/assets/readme/screenshots/a2-practice-result.png" width="800" alt="ScamShield result for the bundled practice example, with the headline 'Strong warning signs'. A short plain-language summary and the first warning sign noticed follow.">

<sub>The result for the bundled practice example (a synthetic image).</sub>

<img src="docs/assets/readme/screenshots/a3-technical-details.png" width="800" alt="The 'How we looked at your image' section of the technical details, showing three images labelled Original, Grayscale and What the text reader saw.">

<sub>Technical details. The input image in this run was a screenshot of the app's own processing screen, not the practice example.</sub>

<img src="docs/assets/readme/screenshots/a4-qr-outline.png" width="800" alt="Technical details for a synthetic QR code image. An outline drawn by OpenCV.js marks where the QR code was found. The decoded web address is shown below it as plain text, not as a link.">

<sub>The QR outline drawn by OpenCV.js. The decoded address is shown as plain text and is not clickable.</sub>

<img src="docs/assets/readme/screenshots/synthetic-qr-example.png" width="300" alt="A synthetic QR code, made by the project owner for demonstration. It encodes the made-up address https://example.test/synthetic.">

<sub>The synthetic QR code used as input for the processing and QR outline screenshots. It was created by the project owner for demonstration and encodes https://example.test/synthetic.</sub>

<img src="docs/assets/readme/screenshots/assessments.png" width="800" alt="My assessments page with one saved synthetic assessment, listed with a test timestamp and a Delete button. A Reset app data button is also shown.">

<sub>My assessments, with one saved synthetic assessment.</sub>

## The toolkit

| Module | What it is | Status |
|---|---|---|
| **ScamShield** | Reads a screenshot, lists warning signs, limits and next steps. | **Tested**; results are mixed (passed and failed checks are both recorded). See [verification at a glance](#verification-at-a-glance). |
| QR Guardian | Planned module. | **Planned**. Not started. |
| PrivacyLens | Planned module. | **Planned**. Not started. |
| RedactRight | Planned module. | **Planned**. Not started. |

## How ScamShield works

Three different parts do three different jobs:

- **OpenCV.js** (computer vision, designed to run in a Web Worker, away from the main page) prepares the image and looks for a QR code.
- **Tesseract.js** (OCR, in a second Web Worker) reads the words.
- **A fixed set of written rules** (a deterministic assessment engine, not generative AI) looks for warning signs in that text and gives no verdict.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#D3EADD","primaryTextColor":"#1E201E","primaryBorderColor":"#1B4D3E","lineColor":"#6B7770","clusterBkg":"#F2F7F4","clusterBorder":"#6B7770","edgeLabelBackground":"#FAF8F5"}}}%%
flowchart LR
  accTitle: How ScamShield looks at an image
  accDescr: Five steps in order. The main page prepares the image. An OpenCV.js worker improves it for reading and looks for a QR code. A Tesseract.js worker reads the text. The main page then checks the text with fixed rules and shows the signs it noticed.
  IN(["Image you choose"]) --> S1
  subgraph M1["Main page (the browser)"]
    S1["1. Preparing the image"]
  end
  subgraph W1["Worker: OpenCV.js"]
    S2["2. Improving the image for reading"] --> S3["3. Looking for a QR code"]
  end
  subgraph W2["Worker: Tesseract.js"]
    S4["4. Reading the text"]
  end
  subgraph M2["Main page (the browser)"]
    S5["5. Checking for warning signs<br/>fixed rules, not AI, no verdict"]
  end
  S1 -->|"pixels handed to the worker"| S2
  S3 -->|"prepared image, via the main page"| S4
  S4 -->|"text"| S5
  S3 -.->|"QR text, if read"| S5
  S5 --> OUT(["Signs noticed, shown as plain text"])
```

The same five steps as a list:

1. The main page prepares the image you chose.
2. An OpenCV.js worker improves the image for reading.
3. The OpenCV.js worker looks for a QR code.
4. A Tesseract.js worker reads the text (English).
5. The main page checks the text, and any QR text, with fixed rules and shows the signs it noticed as plain text.

Status: **Tested**; results are mixed. The diagram shows the design. It makes no claim about accuracy or privacy. For recorded results see the [verification overview](docs/verification.md). More detail: [extraction pipeline](docs/architecture/extraction-pipeline.md), [assessment engine](docs/architecture/analysis-engine.md).

Other implementation notes:

- A static site with no backend ([ADR-0001](docs/adr/0001-scamshield-mvp-architecture.md), Accepted). Hosted on Netlify at https://guardian-suite.netlify.app.
- OpenCV.js tracks every `cv.Mat` it creates and deletes it in a `finally` path. This is from reading the code, not a measured memory result.
- Saved assessments go to the browser's IndexedDB (database `scamshield`, store `savedResults`) only when you choose Save. Reset removes saved assessments and keeps the appearance preference.
- The assessment engine (`public/js/analysis/`) is frozen: eight files whose SHA-256 hashes are checked at the start and end of each milestone.

**Languages in this repository.** Guardian Suite's deployed application is built with JavaScript, HTML and CSS. The repository also contains Python-based engineering and verification tooling (test harnesses and a local-only development server), along with Swift tooling used to generate synthetic demonstration and test images. GitHub's language breakdown reflects the repository as a whole, rather than only the deployed application.

## Safeguards and limits

These are design rules and recorded results, not guarantees.

- Text found in images is shown as plain text, not as markup. Web addresses found in images are not clickable. The approved wording for this statement is only conditional (see the [wording record](docs/privacy/d4-owner-decision-2026-11-25.md)).
- Saving is your choice. "Assessments are not saved automatically."
- Your browser may keep traces outside the app's control; browser site settings can clear more. Guardian Suite manages its own saved assessments, but your browser and operating system may retain other information independently. Reset app data is not designed to securely erase all traces of activity from your device.
- Network result, from the strict network check ([report](docs/status/2026-11-26-c2-final-rerun.md)):

  No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL.

- Statements about where images are processed, or about network traffic beyond the sentence above, are **on hold** (items P1b and P12 in the [wording record](docs/privacy/d4-owner-decision-2026-11-25.md)). They need further evidence, independent review and a separate owner decision.
- The header and Content Security Policy design ([ADR-0002](docs/adr/0002-opencv-js-csp-strategy.md)) is **Accepted with qualification (2026-11-30)**. The qualification is part of the status. Progress review by 2027-02-28; expiry 2027-03-31, or earlier replacement with a validated self-built OpenCV artifact. It covers the header and CSP design only. It is not a privacy verification.

## Verification at a glance

Detail, classifications and links: [verification overview](docs/verification.md).

- **Manual hosted testing (owner-performed).** On 2026-11-28 and 2026-11-30 the project owner manually tested a private test deployment in Chrome (revision `main@60eedd8`). Of 91 checklist rows, 80 are recorded as owner-reported passes, 6 as observations, 4 as owner decisions and 1 as not run. No agent ran a hosted test, and these results were not independently reproduced.
- **Signed-out check of the public site (owner-observed).** On 2026-11-30 the project owner checked the public site, signed out of Netlify, at revision `ff29218` (before the v1.0.0 release commit). The pages loaded publicly. The practice example completed with "Strong warning signs". The application's own requests were limited to the site and `blob:` addresses. Netlify's platform HUD request (to `app.netlify.com`) also appeared. On the pages that carry the app's Content Security Policy, the HUD's inline style and script were blocked by that policy (the HUD file itself may still load). No Netlify editing toolbar was visible. The unmatched missing-page address showed Netlify's "Powered by Netlify" badge and does not carry the custom policy (an accepted residual risk). This is an owner observation, not an agent test, and not a privacy verification. Record: [owner-observed smoke test](docs/status/2026-11-30-public-smoke-test-owner-observed.md).
- **Automated testing (agent-executed, local).** Forge, the project's testing agent, ran scripted checks against a local copy. Results are mixed, and the failures are recorded. Some earlier failures were followed by separate corrective checks that recorded passes; the earlier results are kept as historical records. Rule-engine run 5 used 57 synthetic test cases with "FAIL list: none"; that is not real-world detection accuracy. An automated accessibility scan found 0 violations in 40 runs; that is not accessibility clearance.
- **Security review.** An independent AI reviewer (not an external human audit) reviewed the header design. The result is a structured AI-assisted assessment of security risks, implementation gaps and residual risks. It is not a test result, and the review files are kept private. The risks the owner accepted are described in [ADR-0002](docs/adr/0002-opencv-js-csp-strategy.md).
- **Still outstanding.** The strict network check is FAIL. The file hash of the OpenCV.js copy actually served has not been observed. Headers must be re-checked after every deployment. The signed-out check above covers revision `ff29218` only. Each deployment, with its post-deployment header check, is recorded in [docs/status/](docs/status/); results apply only to the revision named in each record. Induced storage-failure messages were not run on the hosted site.

Forge has not marked any item as verified. The linked evidence records use the exact classifications shown there.

## Known limitations

The full list, with links, is in [docs/limitations.md](docs/limitations.md). In summary:

- Every hosted result is owner-reported. Chrome only, on one Mac; other browsers and devices are untested.
- The strict network check result is FAIL, and the hosted manual network observation is not a privacy verification.
- Reset app data deletes the app's own saved assessments. It is not designed to securely erase all traces. Whether third-party worker code could create other browser storage is **not tested** (test 16 was not run; the owner accepted this as a time-limited risk).
- The OpenCV.js file had its identity checked earlier against the official upstream OpenCV.js 5.1.0 release; this record does not re-establish that. Its build provenance has not been independently established, and its internal behavior has not been independently audited by this project.
- An unmatched missing-page address carries the host's own headers only, with no custom security headers (owner-accepted). On the public site it also shows Netlify's "Powered by Netlify" badge. Wildcard header coverage was observed only for the tested paths.
- Hosting platform branding and HUD (owner-accepted for v1.0.0; no policy relaxation). The host adds a small platform HUD request (`app.netlify.com`) on the public site. On pages that carry the app's Content Security Policy, the owner observed its inline style and script blocked by that policy; this was not observed for the unmatched missing-page address, which does not carry the policy. This was observed on revision `ff29218` only; later revisions are covered only by the records in [docs/status/](docs/status/).
- Accessibility: one tester, VoiceOver, Chrome 156, macOS 26.3. This is not a WCAG conformance statement. The design **targets** WCAG 2.2 AA.
- Unreadable saved records can be removed only by Reset app data in v1. Removal of unreadable saved records without losing valid saved assessments (decision reference: Q4 Option B) is required before a full product release.
- Results on synthetic test cases are not real-world accuracy.

## Human-led, AI-assisted engineering

Technology should extend what people are capable of, not diminish who they are. Curiosity and collaboration matter more than knowing everything in advance. AI can extend learning, creativity and productivity, but productivity without verification is dangerous, especially in cybersecurity. So this project is built around human accountability, approval boundaries, independent review, recorded evidence and honest limitations. The same idea applies to the product: it tries to help people understand and decide for themselves, not to decide for them.

AI agents contributed substantially to research, architecture, implementation, testing and documentation. Product direction, priorities, approval decisions and project oversight remained human-led. The assessment engine is a fixed rule set, not generative AI.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#D3EADD","primaryTextColor":"#1E201E","primaryBorderColor":"#1B4D3E","lineColor":"#6B7770","clusterBkg":"#F2F7F4","clusterBorder":"#6B7770","edgeLabelBackground":"#FAF8F5"}}}%%
flowchart TB
  accTitle: Human-led, AI-assisted engineering
  accDescr: Natty Martinez, the project lead, sets direction and makes the decisions. Orion, the lead orchestrator, plans the work and coordinates ten specialist AI agents in four groups. Forge records test evidence and cipher-review gives independent security opinions, and both go back to the project lead.
  N["Natty Martinez, project lead<br/>sets direction and makes the decisions"]
  O["Orion, lead orchestrator<br/>plans, coordinates, reports back"]
  N -->|"direction"| O
  subgraph D["Design"]
    Sable["Sable: visual design"]
    Wren["Wren: UX and accessibility design"]
  end
  subgraph B["Build"]
    Vera["Vera: computer vision"]
    Atlas["Atlas: WebAssembly, runtime, build"]
    Nexus["Nexus: storage"]
    Sage["Sage: frontend and accessibility"]
  end
  subgraph S["Security"]
    Cipher["Cipher: security rules"]
    CR["cipher-review: independent security review"]
  end
  subgraph Q["Quality and documentation"]
    Forge["Forge: testing and recorded evidence"]
    Quill["Quill: documentation"]
  end
  O --> D
  O --> B
  O --> S
  O --> Q
  Forge -.->|"test evidence"| N
  CR -.->|"security opinions"| N
  O -->|"reports"| N
```

The team members are AI agents. Only the owner's own explicit approval counts, and an agent's message never does.

The same team as a list:

- **Natty Martinez** (human): project lead. Sets direction and makes the decisions.
- **Orion**: lead orchestrator. Plans and coordinates the work and reports back.
- **Design:** Sable (visual design), Wren (UX and accessibility design).
- **Build:** Vera (computer vision), Atlas (WebAssembly, runtime, build), Nexus (storage), Sage (frontend and accessibility).
- **Security:** Cipher (security rules), cipher-review (independent security review).
- **Quality and documentation:** Forge (testing and recorded evidence), Quill (documentation).

Two clarifications. Independent AI review is not an external human audit. And acknowledgment of a teacher or course is not endorsement. Read more in the [engineering philosophy](docs/engineering-philosophy.md) and the [agent roster](docs/agents/roster.md).

## Documentation

Four levels, from the product to the evidence. These are suggested reading paths through the existing folders.

| Level | Purpose | Go to |
|---|---|---|
| **1. Discover** | What it is and what it does | This README, [use cases](docs/use-cases.md), [limitations](docs/limitations.md) |
| **2. Understand** | How it is designed and built | [Architecture notes](docs/architecture/), [UX and accessibility design](docs/design/ux/README.md), [visual design](docs/design/ui/warm-and-wise-visual-spec.md), [engineering philosophy](docs/engineering-philosophy.md), [academic evaluation guide](docs/assignment/README.md) |
| **3. Investigate** | Technical records | [Decision records](docs/adr/), [storage](docs/storage/inventory.md), [privacy wording record](docs/privacy/d4-owner-decision-2026-11-25.md), [research notes](docs/research/README.md), [agent roster](docs/agents/roster.md), [milestone records](docs/milestones/) |
| **4. Verify** | Source and evidence | [Verification overview](docs/verification.md), [evidence reports](docs/status/), source in `public/` and `tests/`, [CHANGELOG](CHANGELOG.md) |

The full map is in [docs/README.md](docs/README.md).

### Run it locally

There is no build step and no package manager. The app is the static files in `public/`.

1. Serve the `public/` folder over HTTP from your own machine. The app uses Web Workers, so opening the HTML files directly from disk is not expected to work. For example (**untested** for this project; Forge's harnesses use their own loopback servers):
   ```
   python3 -m http.server 8080 --bind 127.0.0.1 --directory public
   ```
2. Open `http://127.0.0.1:8080/index.html` in a current desktop Chrome. Chrome 158 is the browser the recorded local tests used. No other browser has been tested.
3. A plain static server does not apply the header rules in `netlify.toml`, so it does not reproduce the hosted setup.

The OpenCV.js and Tesseract.js files the app needs are under `public/vendor/`. Their licences are in the [third-party notices](THIRD-PARTY-NOTICES.md).

## Roadmap

| Version | Name | Status |
|---|---|---|
| v1.0.0 | Computer Vision Edition (initial public academic MVP) | Dated record: on 2026-11-30 the owner checked the public site, signed out, at revision `ff29218` (before the v1.0.0 release commit): **Implemented** (owner-observed, not Verified). Each deployment and its post-deployment header check: recorded in [docs/status/](docs/status/). Release tags: see the [releases page](https://github.com/natty328/guardian-suite/releases). |
| v1.x | Compatible improvements and maintenance releases | **Planned**. |
| v2.0.0 | Capstone Edition | **Planned**. The time-limited exception for the OpenCV.js file does not transfer to it. |

Also **Planned**: the QR Guardian, PrivacyLens and RedactRight modules; removal of unreadable saved records without losing valid saved assessments (decision reference: Q4 Option B; required before a full product release); and linking each finding to a region of the original image (decision reference: O6 Option B; deferred and not started). Release labels, the app's internal version string, the storage schema version and the frozen engine are four different things; see the [CHANGELOG](CHANGELOG.md).

## Creator & Project Lead

**Natty Martinez**<br>
Cybersecurity Student | AI Security | Networking<br>
AI-Assisted Engineering<br>
Miami Dade College<br>
Creator & Project Lead — Guardian Suite<br>
Product vision, requirements, engineering governance, security and privacy direction, design decisions, human oversight and project evaluation.<br>
GitHub: https://github.com/Natty328<br>
LinkedIn: https://www.linkedin.com/in/nastassia-m-08757b340

## Academic origins and acknowledgments

Guardian Suite was conceived and directed by Natty Martinez, a cybersecurity student at Miami Dade College with a focus on AI and network security. It was originally developed as part of a Computer Vision course taught by Dr. Ernesto Lee, building on an academic framework that incorporates specialized AI agents into computer vision and software development. This project extends that foundation into a structured, human-led workflow using Claude's multi-agent capabilities, with defined responsibilities, approval boundaries, independent security reviews, human-in-the-loop validation and evidence-based verification.

Professor: Dr. Ernesto Lee. Acknowledgment of a teacher or course is not endorsement. For evaluators, start at the [academic evaluation guide](docs/assignment/README.md), which maps the course requirements to the project and links the evidence.

## Contributing and security

Feedback and issues are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). To report a vulnerability, see [SECURITY.md](SECURITY.md); GitHub private vulnerability reporting is enabled (a full report submission has not been tested). Do not describe an unfixed vulnerability in a public issue.

## Rights and notices

© 2026 Natty Martinez. All rights reserved with respect to applicable original project contributions.
Guardian Suite is publicly available for educational use, evaluation and feedback. Public availability of the source code does not constitute a general open-source license or permission to redistribute, modify or commercially exploit protected original project materials.
Third-party software and other materials remain subject to their respective licenses and attribution requirements. See [THIRD-PARTY-NOTICES.md](./THIRD-PARTY-NOTICES.md) for applicable notices.
Guardian Suite was originally developed as a Computer Vision course project at Miami Dade College under the instruction of Dr. Ernesto Lee. It is an independent student project and is not an official product of, or endorsed by, Miami Dade College.
Development incorporates AI-assisted engineering under human direction, oversight and validation.
