# Vision knowledge (Vera)

**Owner:** Vera, computer vision specialist ([agent file](../../.claude/agents/vera.md)).

**Purpose:** sourced notes and small examples for ScamShield's in-browser image pipeline: loading OpenCV.js in a worker, Mat cleanup, QR decoding, OCR preprocessing, and local-only Tesseract.js setup. Everything runs on the user's device by design; that is a design goal, not a verified fact (CLAUDE.md).

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet.

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Each source with title, URL, version, date checked |
| [docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md](docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md) | Worker loading, Mat delete, tracker pattern, heap lesson, CSP caveat |
| [docs/02-qr-detection-and-ocr-preprocessing.md](docs/02-qr-detection-and-ocr-preprocessing.md) | QR decode, preprocessing, local Tesseract.js config, output shape |
| [examples/01-worker-qr-decode/](examples/01-worker-qr-decode/README.md) | Worker that decodes a QR code from RGBA pixels |
| [examples/02-preprocess-preview/](examples/02-preprocess-preview/README.md) | Worker that produces grayscale and thresholded previews |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-worker-qr-decode | Unverified (not yet executed) | none. Related old harness runs are in [the feasibility evidence](../../docs/status/2026-11-21-opencv-feasibility-evidence.md) but ran different code. |
| 02-preprocess-preview | Unverified (not yet executed) | none |

## Skills Vera uses

From [docs/agents/skills-proposal.md](../../docs/agents/skills-proposal.md): `opencv-mat-lifecycle`, `safe-plain-text-rendering`, `source-recording`, `evidence-recording` (citing only), `network-guard-check`, `approval-and-escalation-gate`. These skills are **drafts pending governance**; `.claude/skills` is controlled separately and nothing here creates them.

## Related

- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted), [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) (Proposed)
- Research: [OpenCV.js feasibility](../../docs/research/opencv-js-feasibility.md); also [csp-and-web-workers.md](../../docs/research/csp-and-web-workers.md)
- Use cases: [use-cases.md](../../docs/use-cases.md) (shared pipeline and QR inspection)
- Practice sample: [public/samples/README.md](../../public/samples/README.md) (synthetic demo image, generator `tests/gen_demo_sample.swift`; expected behaviour only, not verified)
- Evidence: [2026-11-21-opencv-feasibility-evidence.md](../../docs/status/2026-11-21-opencv-feasibility-evidence.md)

## Rules that apply here

Local files only (no CDN defaults for OpenCV.js or Tesseract.js). No new dependency without Natty's approval. OCR and QR text stay plain strings: no HTML from them, no clickable links. Report signs and confidence, never verdicts. Synthetic data only.
