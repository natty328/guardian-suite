# ADR-0001: ScamShield MVP architecture

- **Status:** Accepted
- **Date:** 2026-11-21. Revised: 2026-11-21 (course requirements)
- **Accepted:** 2026-11-21 by Natty (decision owner)
- **Author:** Quill (draft for review by Natty and the owners named below)
- **Decision owner:** Natty

> This ADR is accepted, but nothing is built yet. Every unresolved item is marked **OPEN QUESTION (owner: X)**. Size and number estimates are **unverified**. Privacy statements are **design goals**, not facts, until Forge verifies them.

## Context

ScamShield is the first Guardian Suite module. A person uploads a screenshot, and the tool points out warning signs in plain language. The project rules (CLAUDE.md) require a static site with no backend, and image processing in the browser with OpenCV.js and Tesseract.js. The repo has no code and no commits yet. This ADR proposes the smallest first version (the MVP) so the team can agree on boundaries before building.

This MVP also serves as a **course final project**. The course requirements are:

- OpenCV.js performs visible computer vision.
- OpenCV.js/WebAssembly processing runs inside a Web Worker, with all `cv.Mat` objects released.
- IndexedDB persistence across refreshes, with a "Reset app data" button.
- A `docs/` folder containing research.
- The agent team in `.claude/agents`, shared skills in `.claude/skills`, and knowledge folders with documentation and examples for each agent.
- A Resources page with relevant links.
- An orchestrator-led workflow, and a README/repository summary of specialist contributions.
- A working Netlify deployment, tested in Chrome.
- Completed work pushed to `main`.
- Submission of the Netlify URL and the GitHub repo link.

Additions made for these requirements are kept to the minimum needed to meet them.

## Decision (proposed)

The MVP is a **static site deployed to Netlify**. There is no build command: the published folder is served as-is. It is **tested in Chrome (required)**. Firefox and Safari are best-effort. Each Netlify-GitHub connection, each deploy, and each push to `main` needs a separate approval from Natty.

It would include:

- Accessible screenshot upload (file picker and drag-and-drop) with an image preview.
- OpenCV.js preprocessing, for example grayscale, upscaling small images, and contrast/threshold steps.
- Tesseract.js OCR, English only.
- QR code extraction (an MVP requirement).
- Local, rule-based indicators described as "signs", never verdicts.
- OCR and QR text shown as plain text only (`textContent`). Extracted links are never clickable.
- Clear error and partial-result states: wrong file type, file too large, image decode failure, asset load failure, no text found, low OCR confidence, no QR found, timeout.
- A "Processing steps" panel (see Visible computer vision).
- Optional, explicit saving of a result (see Persistence).
- A static Resources page (see Resources page).

**OpenCV location. DECIDED:** OpenCV.js runs in a dedicated Web Worker. Every `cv.Mat` is released with `.delete()` inside `try/finally`, including on error paths. Tesseract keeps its own worker.
**OPEN QUESTION (owners: Atlas, Vera):** does the chosen OpenCV.js file load in a classic worker via `importScripts`? To be checked in the feasibility test.

**Visible computer vision.** A "Processing steps" panel shows: the original, the grayscale version, the enhanced/thresholded version (the image OCR actually receives), and a QR outline overlay when a QR code is found. Previews MUST come from the actual OpenCV pipeline output, returned from the worker as image data. They must not be separate imitation or CSS effects. Each canvas has a text alternative.

**Persistence.** Saving is optional and explicit. Nothing is saved automatically.
- The user clicks "Save this result" to store one record in IndexedDB.
- Saved results persist after a refresh and appear in a "Saved results" list.
- Each saved result can be deleted individually.
- Before saving, the Save action explains that extracted text may contain personal information. The wording needs Natty's approval.
- No screenshot or thumbnail is saved in the MVP.
- Tesseract.js stays configured with `cacheMethod: 'none'`, so it writes nothing to IndexedDB.

Proposed record shape (illustrative, not a final schema):

```jsonc
// SavedResult  (Nexus stores)
{ "id": "...", "savedAt": "...", "signs": [], "urls": [], "ocrText": "...", "qrValues": [], "appVersion": "..." }
```

Note: whether optional saving satisfies the professor's persistence requirement is not confirmed. Natty will seek the professor's confirmation if practical. Development is not blocked on it.

**Two controls.**
- **"Clear current scan"** releases application-controlled resources and references for the current scan (see Temporary data handling).
- **"Reset app data"** asks for confirmation, then deletes the app's IndexedDB database, including all saved results. A blocked delete (for example, another tab holds the database open) must be handled with a clear message.

**Resources page.** A static `resources.html` with curated links. Curated links may be clickable and open with `rel="noopener noreferrer"`. No embeds, prefetching, or remote fonts/images. Extracted OCR and QR links remain non-clickable.

**Repository and process deliverables.**
- `docs/research/`: research notes (for example, Atlas's findings). Also `docs/adr/` and `docs/status/`.
- `knowledge/<agent>/` for each specialist, starting with sourced documentation (`README.md`, `sources.md`). Tested examples are added as implementation progresses. Untested examples are labeled "untested".
- `.claude/agents/` already exists.
- `.claude/skills/` is governance-controlled. The minimum required shared skills will be created separately, with Natty's explicit approval, not by the agent team.
- `README.md` (Quill) summarizes the project, the orchestrator-led workflow, and specialist contributions, based on git history and `docs/status/`.

**Build approach (proposed):** plain HTML, CSS, and JavaScript modules with minimal tooling.
**OPEN QUESTION (owner: Atlas):** is a lightweight build or asset-preparation step needed, for example copying pinned vendor files (WASM, worker, language data) into a `vendor/` folder? Note that Tesseract.js loads its worker, core, and language data from a CDN by default. Local paths must be configured explicitly. Atlas to confirm the exact configuration. (Netlify itself would still run no build command.)

**QR detection.** QR extraction is an MVP requirement. Do not assume the chosen OpenCV.js build exposes usable QR APIs (such as `QRCodeDetector`). The OpenCV source configuration documents QR exposure, but this is unverified until tested.
**OPEN QUESTION (owners: Vera, verified with Atlas):** options are:
- (a) OpenCV.js QR API, if verified present and working in the chosen build.
- (b) A small dedicated QR library. This is an added dependency and needs Natty's approval.

Decide only after verification. If the chosen OpenCV.js build does not support QR extraction, the team must propose an alternative for Natty's approval rather than silently dropping the feature.

## Component boundaries and data interface

| Component | Owner | Responsibility |
|---|---|---|
| Extraction | Vera | Image preprocessing, OCR, QR extraction |
| Analysis | Cipher | Indicator rules on extracted text and URLs |
| Presentation | Sage | UI, accessibility, plain-text rendering |
| Storage | Nexus | IndexedDB module: save, list, delete one, reset app data, error/blocked handling |

Components pass simple structured data. Prefer pure functions. No component sends data over the network.

**Proposed, subject to owner review** (illustrative shapes, not a final schema; `jsonc` = JSON with comments):

```jsonc
// ExtractionResult  (Vera produces)
{
  "status": "complete | partial | failed",
  "ocr": { "text": "...", "confidence": 0.0, "language": "eng" },
  "qr": { "status": "found | none | failed", "items": [ { "value": "..." } ] },
  "errors": [ { "code": "...", "message": "..." } ],
  "warnings": [ { "code": "...", "message": "..." } ],
  "timings": { "preprocessMs": 0, "ocrMs": 0, "qrMs": 0 }
}

// AnalysisResult  (Cipher produces from an ExtractionResult)
{
  "signs": [
    {
      "id": "...",
      "category": "...",
      "level": "OPEN: scale not decided",
      "explanation": "plain-language text",
      "evidence": "plain-text snippet",
      "source": "ocr | qr"
    }
  ],
  "urls": [ { "raw": "...", "scheme": "...", "host": "...", "path": "..." } ],
  "limitations": [ "what this check cannot tell you" ]
}
```

Sage renders both results as plain text. Text-indicator ownership is proposed as Cipher (see Approvals).

## Temporary data handling

- The image is held in memory only.
- Object URLs are revoked when no longer needed.
- Canvases are released. OpenCV `Mat` objects must be freed explicitly with `.delete()` (in `try/finally`, including on error paths).
- The Tesseract worker is terminated or reused deliberately (choice is part of Atlas's config).
- "Clear current scan" releases application-controlled resources and references: object URLs, canvases, OpenCV Mats, workers, and in-memory results. It cannot guarantee immediate erasure from browser or device memory (for example, garbage collection timing is controlled by the browser).
- Nexus owns the storage module and also does the **limited MVP review** of temporary-data handling (object URLs, workers, cleanup, storage).

## Privacy goals

These are **design goals, not verified facts**:
- Images and extracted text are processed only in the browser and never sent anywhere.
- Images are never saved.
- Extracted results are saved only when the user explicitly chooses, and can be deleted individually or through "Reset app data".

This does not promise immediate erasure from browser or device memory. Public wording must not claim any of this until Forge records verifying evidence in `docs/status/`, and user-facing wording needs Natty's approval.

## Dependencies

Each install or download needs a **separate explicit yes from Natty**. Nothing is installed by this ADR.

- `tesseract.js` and `tesseract.js-core`: pinned, with a lockfile.
- OpenCV.js. **OPEN QUESTION (owner: Natty, artifact choice pending):** candidates are
  1. `@techstark/opencv-js` 5.0.0-release.1, `dist/opencv.js`: a third-party repack of OpenCV 5.0.0. jsDelivr publishes a base64 SHA-256 for it.
  2. `https://docs.opencv.org/5.1.0/opencv.js`: the official source. No published checksum was found.

  Either way, we record our own SHA-256 at download. QR exposure is documented in OpenCV's source config but is unverified until tested.
- English language data. **OPEN QUESTION (owner: Atlas):** "fast" or "best" model. Sizes are unverified.
- Dev-only test tooling candidates: Playwright (network-guard end-to-end test), optionally axe-core (accessibility checks).
- Node's built-in test runner for unit tests (no install needed).
- A QR library, only if QR option (b) is chosen (or if an alternative is approved by Natty, per the QR section).
- A synthetic QR test image source is still pending Natty's decision.

**CSP proposal** (Cipher to define, cipher-review to review; still only a proposal): allow only same-origin (`'self'`), `'wasm-unsafe-eval'` for WebAssembly, and `worker-src 'self'` for the OpenCV worker. Keep `blob:` for image previews only if needed. Atlas found that the Tesseract option `workerBlobURL: false` avoids needing `blob:` for workers. This is pending Cipher's review.

## Out of scope for the MVP

Automatic saving, saving screenshots or thumbnails, languages other than English, camera capture, online reputation lookups, analytics, and any app network behavior beyond loading the site's own files.

## Other open questions

- **OPEN QUESTION (owner: Cipher):** the indicator level scale (for example "notable" / "strong"), without verdict wording.
- **DECIDED (Natty):** supported browsers. Chrome is required. Firefox and Safari are best-effort.
- **OPEN QUESTION (owners: Vera, Atlas):** image size and dimension limits, and timeout values.

## Verification checkpoints

Only Forge's saved evidence (exact command and real output) in `docs/status/` can mark anything verified.

1. **Network guard test** (Forge): covers initial page loading, worker and asset initialization, screenshot processing, save, delete, reset, and the Resources page (no requests on load). It fails on any request that is not to the site's own origin. Built early and run after every step. Also run against the deployed Netlify site in Chrome.
2. **Storage test** (Forge), against a baseline captured first:
   - Scan without saving: no change.
   - Save: only the expected record appears, in the app's own database.
   - The record survives a reload.
   - Deleting one result removes only that record.
   - "Reset app data" returns storage to the baseline.
   - Tesseract writes nothing.
3. **Mat cleanup check. OPEN QUESTION (owners: Vera, Forge):** determine a practical way to verify every `cv.Mat` is released. Do not assume perfect instrumentation exists. Options to evaluate: a test-only tracking wrapper around Mat creation and deletion, or observing WASM heap usage across repeated runs. Must include error paths.
4. **Worker check:** OpenCV is loaded and run only inside the worker.
5. **Visible-CV check:** previews are produced from the actual pipeline output.
6. **Plain-text rendering test:** planted `<script>` and `javascript:` strings must appear as inert text.
7. **Unit tests:** URL parser and indicator rules.
8. **Error-case tests:** each state listed in the Decision section.
9. **Keyboard and accessibility checks.**
10. **Deployed check:** Forge tests the Netlify URL in Chrome and records evidence.
11. **cipher-review A:** dependencies, asset paths, CSP, rendering helper, URL parser.
12. **cipher-review B:** full pipeline, rendering, sign wording, leaks, saved data, deletion paths, Resources page links.

Forge saves review findings unchanged in `docs/status/`. Medium or higher findings block "done". Review findings are not test results.

## Consequences

- Plain files and few tools keep the project easy to learn, but may need manual vendor-file handling.
- Local-only assets mean a larger project folder (size unverified) but no CDN dependency.
- English-only keeps the MVP small, but limits usefulness. Optional saving adds a storage surface and needs a privacy notice.
- Deployment and the worker architecture add some complexity.
- IndexedDB data is browser-local and can be cleared by the user or the browser.
- QR extraction is an MVP requirement, not optional. Whether the chosen OpenCV.js build supports it is a check not yet done. If it does not, the team must propose an alternative (which may be an added dependency) for Natty's approval.
- Signs-not-verdicts wording means results will say what was noticed, not what to conclude.

## Approvals needed (each from Natty, one action each)

- [x] Accept this ADR (2026-11-21, Natty).
- [ ] OpenCV.js artifact choice.
- [ ] QR test image source.
- [ ] Each dependency download or install.
- [ ] Test tooling (Playwright, axe-core).
- [ ] CSP.
- [ ] Save notice wording.
- [ ] Confirm Cipher owns text-indicator analysis.
- [ ] Initial commit and feature branch (separate approvals, not required to draft this ADR).
- [ ] Each merge and each push to `main`.
- [ ] Netlify-GitHub connection, and each deploy.
- [ ] Creation of shared skills in `.claude/skills` (governance-controlled, handled separately).
