# README draft (not published; does not replace README.md)

**DRAFT, 2026-11-25. Written by Quill from existing project files and evidence. Nothing here is approved for publication.** Placeholders in square brackets must be filled or removed by the owner. Every privacy statement is a placeholder until Natty approves the exact wording (D4, see [the review table](../privacy/d4-wording-review.md)). Nothing in this draft is marked Verified, because Forge has not marked anything in this project Verified.

---

# Guardian Suite

Guardian Suite is a set of browser tools that help people notice warning signs of scams. The first tool is **ScamShield**.

**Status:** Implemented, not Verified. Combined Forge verification has not run yet. [Deployment status: placeholder. Not deployed.]

## ScamShield: what it does

You choose an image, such as a screenshot of a message. ScamShield reads the text in it, looks for a QR code, and lists **warning signs** it noticed, in plain language.

It describes signs. It never says a message is "safe" or "fraud", and it does not give a verdict. A result with no warning signs does not mean a message is safe. When it cannot read enough, it says so. The tool also reminds you to check anything doubtful with the organization through a number or website you already know.

## How it works

Three separate parts do the work. The app names each one on screen.

| Part | What it does |
|---|---|
| **OpenCV.js** | Image processing. Turns the picture grey, finds and outlines a QR code, enlarges small images, raises contrast, makes the picture black and white. It only does the steps that are needed. |
| **Tesseract.js** | Text reading (OCR). Turns the words in the picture into text. It reads English. |
| **Rule-based assessment** | A fixed set of rules that looks at the text for common warning signs. **No AI is used.** The rules are in `public/js/analysis/`. |

Outlining a QR code only shows that a code was found and read. It is not a warning by itself. Web addresses read from a QR code are checked as text for the same signs as other links. This does not check where they lead. Links found in your image are shown as plain text and are never clickable.

Design documents: [analysis engine](../architecture/analysis-engine.md), [extraction pipeline](../architecture/extraction-pipeline.md), [ADR-0001](../adr/0001-scamshield-mvp-architecture.md) (Accepted), [ADR-0002](../adr/0002-opencv-js-csp-strategy.md) (Proposed; CSP and security headers undecided).

## What is stored

- Nothing is saved automatically. [pending D4: exact wording, see P1a]
- If you choose **Save locally**, the app keeps a short structured assessment in your browser's IndexedDB (database `scamshield`, store `savedResults`). It has **10 fields**: `id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion`. Source: [storage inventory](../storage/inventory.md). Status: Implemented; storage checks recorded as Tested, mixed results (see the evidence index). Not Verified.
- It does not keep your image, its file name, the text read from it, or links or QR code contents by design. Forge's storage test looked for planted strings in the browser's storage APIs and recorded what it found ([storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md); Tested, mixed; not Verified). [pending D4: public wording]
- **Reset app data** deletes all saved assessments, including any that could not be read, and keeps your light, dark or system appearance choice. Browser files can still hold traces of deleted data (limitation O5, observed once in Forge's evidence). [pending D4: public wording]
- Where images are processed, and whether anything is sent over the network: **[pending D4 and the network verification]**. This is a design goal until Forge verifies it. Do not state it publicly yet.

## Limitations

From [analysis-engine.md](../architecture/analysis-engine.md), the milestone record and the evidence:

- English text only. Reading can make mistakes; the app shows what it could and could not read.
- The rules look only for certain patterns. They do not know every scam and they cannot check where a link leads or who sent a message.
- Fixture pass rates measure whether the rules do what their authors wrote. They are not real-world detection accuracy.
- Low text-recognition confidence has no test fixture yet (the fixture runner fixes confidence at 0.9).
- A saved assessment that can no longer be read is hidden from the history, counted and disclosed. Reset app data is the only way to remove it in this version. Natty has set a way to remove such records one by one as mandatory before a full release.
- Practice examples cannot be saved. Only assessments of your own images can.
- Offline reopening and service workers are not part of this version.
- Findings are not linked to regions of the image (only a QR outline is drawn). That is a possible later enhancement, not authorized.
- The network-check harness has residual coverage limits that Forge is documenting (G3, G4, G6, G7 and others). See the evidence index.
- Accessibility: the target is WCAG 2.2 AA. It has not been verified. [pending Forge accessibility evidence]

## The agent team

The project was built by a team of AI agents, coordinated by an orchestrator, under rules that only Natty (the owner) can approve actions such as commits, pushes and deployment. The full roster is in [docs/agents/roster.md](../agents/roster.md).

| Agent | Role |
|---|---|
| Orion | Lead orchestrator; assigns work and asks Natty for approvals; does not edit files |
| Vera | Computer vision and OpenCV.js |
| Atlas | WebAssembly, runtime, build and performance |
| Nexus | Storage and IndexedDB |
| Cipher | Security implementation (safe text handling, URL analysis, headers) |
| cipher-review | Independent, read-only security reviewer |
| Sage | Frontend and accessibility implementation |
| Sable | UI design specifications |
| Wren | UX and accessibility specifications |
| Forge | Testing and evidence; the only agent that can mark work Verified |
| Quill | Documentation |

How it is organized: Orion assigns each task; every agent works only in its own area; specialists hand work back with evidence links; milestone approvals and "human gates" need Natty's own "yes". The milestone and its handoff log are in the [milestone record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md). [Model and effort settings used: see the checklist note; no setting is claimed for earlier sessions that cannot be substantiated.]

## Evidence index

Labels are as recorded in the files. Security reviews are opinions of an independent reviewer, **not test results**. Nothing is Verified.

| File | What it shows | Label |
|---|---|---|
| [milestone-start frozen-hash check](../status/2026-11-24-milestone-start-frozen-hash-check.md) | The 8 frozen engine files matched at milestone start | Forge evidence: 8 of 8 match |
| [storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md) | Storage behaviour in Chrome 158 headless, synthetic data | Tested, mixed: 79 PASS, 1 FAIL (test defect, corrected), 6 REVIEW, 4 INCONCLUSIVE, 1 NOTRUN. Not Verified |
| [C2 network baseline](../status/2026-11-24-c2-network-check-baseline.md) | Early network check of the old UI | Tested, REVIEW |
| [C2 harness rev3](../status/2026-11-24-c2-harness-rev3.md) | Network-check harness: self-test 131/131, mutants 33/33, baseline and controls | Tested; baseline and controls REVIEW; app scan not run. Not Verified. Supports no privacy claim |
| [C2 harness rev4](../status/) | G1/G2 corrections and checks | [placeholder: Forge's file, pending] |
| Security review: C2 harness rev3 (security review retained privately) | G1 (Medium), G2 (High) | Security review, Blocking: yes |
| Security review: batch UI and storage (security review retained privately) | Changed UI and storage files | Security review, Blocking: no |
| Security reviews: storage schema v2 (security review retained privately), follow-up (security review retained privately), UI shell (security review retained privately), plaintext follow-up (security review retained privately) | Earlier reviews | Security review, not test evidence |
| [Combined Forge verification](../status/) | QR-containing scan with Save, DevTools, accessibility, keyboard, responsive layout, the 13 test strings, regression, frozen files | [placeholder: not run yet] |
| [Recovery checkpoint](../status/2026-11-25-recovery-checkpoint.md) | Where the work stands | Handoff, not test evidence |
| [Wording review for privacy statements](../privacy/d4-wording-review.md) | Exact proposed wording for Natty | Not approved wording |
| [Assignment requirements checklist](../assignment/requirements-checklist.md) | Requirements and their status | Documentation |

## Grader quick check

Everything stays [pending D4] in how it is described. This is a how-to, not a verification.

1. Open the site: **[Netlify URL — placeholder; not deployed]**.
2. Get a synthetic test image. Download [`public/samples/demo-message.png`](../../public/samples/demo-message.png) from the repository **[GitHub repository URL — placeholder]**. All its content is fictional (a made-up bank, a `.test` web address).
3. Choose that downloaded file with the upload control, **as your own image**. Do not use the built-in "Practice example": practice examples cannot be saved (an open question from the requirements checklist: Natty to confirm this is how graders should be told).
4. Wait for the check to finish and read the result. Warning signs are shown as plain text; the web address is not clickable.
5. Press **Save assessment**, then **Save locally** in the dialog. Saving is never automatic.
6. Refresh the page. Open **My assessments**. Your saved assessment should still be listed.
7. Open Chrome DevTools, then Application, then IndexedDB, then `scamshield`, then `savedResults`. You should see a record with 10 fields: `id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion`. It should contain no image, no file name, no extracted text and no web address or QR contents.
8. On My assessments, choose **Reset app data** and confirm. Check that `savedResults` is now empty and that the Appearance choice is still what you set.

Expected results are from the design and Forge's recorded tests on a local copy, not a check of the deployed site. [placeholder: Forge deployed verification pending]

## Repository and deployment

- Repository: **[GitHub repository URL — placeholder]**
- Live site: **[Netlify URL — placeholder]**
- Deployment status: **[placeholder: not deployed; commit, push, Netlify connection and deployment each need Natty's "yes"]**
- Open deployment decisions: ADR-0002 and CSP and security headers; reproducible provisioning and licensing of OpenCV.js and Tesseract; worker file locations. [pending]

## Run it locally

[placeholder: the exact preview command has not been confirmed in this draft. It is a static site in `public/`; see [knowledge/atlas/examples/02-local-static-server](../../knowledge/atlas/examples/02-local-static-server/README.md) for the approach. Mark any command here "untested" until someone runs it.]

## Licenses and credits

[placeholder: licenses of OpenCV.js, Tesseract.js and language data, and the AI-assisted logo origin, to be filled after the licensing decision.]
