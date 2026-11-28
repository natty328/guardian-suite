# Frontend knowledge (Sage)

**Owner:** Sage, frontend and accessibility specialist ([agent file](../../.claude/agents/sage.md)).

**Purpose:** sourced notes and small examples for ScamShield's UI: an accessible screenshot upload, and a plain-language presentation of warning signs and processing previews. Everything is meant to run on the user's device with no network. That is a design goal, not a verified fact (CLAUDE.md).

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet. Accessibility wording follows the same rule: this material **targets WCAG 2.2 AA**; it does not claim to meet it.

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Each source with title, URL, version, date checked, what it supports |
| [docs/01-accessible-screenshot-upload.md](docs/01-accessible-screenshot-upload.md) | Native file input, drop zone, error messages, live regions, focus, target size |
| [docs/02-presenting-signs-and-previews.md](docs/02-presenting-signs-and-previews.md) | Headings and lists for signs, canvas text alternatives, reduced motion, plain-text rendering |
| [examples/01-upload-component/](examples/01-upload-component/README.md) | Upload widget: type and size checks, live-region status, focus after processing |
| [examples/02-signs-list/](examples/02-signs-list/README.md) | `renderSigns()`: builds the signs list with `textContent` only |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-upload-component | Untested (not yet run); unverified | none |
| 02-signs-list | Untested (not yet run); unverified | none |

Both are 2026-11-21 sketches. They do not follow the Warm & Wise design specifications that Sable and Wren are writing in `docs/design/` (2026-11-24 milestone). Use the specifications for look and flow, and the examples only for the plain-text and accessibility techniques.

## Skills Sage uses

From `.claude/agents/sage.md` (checked 2026-11-24). These skills are installed in `.claude/skills/`; nothing here changes them.

- `accessible-ui-workflows`: keyboard, visible focus, labels, focus management, live regions, text alternatives for canvases, reduced motion, partial-result clarity. Used by notes 01 and 02.
- `safe-plain-text-rendering`: OCR and QR text goes in with `textContent`, never `innerHTML`; links are not clickable. Used by example 02.
- `source-recording`: how [sources.md](sources.md) is kept.
- `approval-and-escalation-gate`: when to stop and ask Natty, through Orion.

## Related

- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted; `AnalysisResult` shape, checkpoints 5 and 9), [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) (Proposed)
- Use cases: [use-cases.md](../../docs/use-cases.md), especially 3b (phishing screenshot: wrong type, oversized file, decode failure and timeout each show a clear message) and 3d (partial results)
- Neighbouring knowledge: [vera](../vera/README.md) (what the pipeline returns), [nexus](../nexus/README.md)

## Rules that apply here

Describe signs, never verdicts (no "safe", no "fraud"). Calm wording, no alarm colors. Plain text only for OCR and QR content; detected links are not clickable. No external fonts, icon CDNs, embeds or UI libraries without Natty's approval. Any privacy statement shown to users needs Natty's approval of the exact wording, and none appears in these examples. Object URLs follow Nexus's lifecycle rules (the examples create none). Synthetic data only.
