# Security knowledge (Cipher)

**Owner:** Cipher, security implementation specialist ([agent file](../../.claude/agents/cipher.md)).

**Purpose:** sourced notes and small examples for ScamShield's handling of untrusted OCR and QR text, and for local-only URL analysis. Everything runs on the user's device by design; that is a design goal, not a verified fact (CLAUDE.md).

**Not the same folder as `knowledge/cipher-review/`.** That folder belongs to cipher-review, the separate, read-only, independent auditor. Cipher implements controls and does not review or approve its own work. Nothing here counts as a review.

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet.

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Each source with title, URL, version, date checked, what it supports |
| [docs/01-untrusted-ocr-qr-text-plain-rendering.md](docs/01-untrusted-ocr-qr-text-plain-rendering.md) | Plain-text rendering, no clickable links, length limits, control and bidi characters, CSP as defense in depth |
| [docs/02-url-warning-signs-with-whatwg-url.md](docs/02-url-warning-signs-with-whatwg-url.md) | Local URL parsing for warning signs (not verdicts), failure handling |
| [examples/01-render-plain-text/](examples/01-render-plain-text/README.md) | `renderPlainText(container, value)` helper and hostile test strings |
| [examples/02-extract-url-signs/](examples/02-extract-url-signs/README.md) | `extractUrlSigns(rawString)` and a table of synthetic inputs |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-render-plain-text | Revised 2026-11-24 (F1/F2). Pure functions run once in `jsc` by Cipher (developer check); DOM part untested; unverified | none |
| 02-extract-url-signs | Untested (not yet run); unverified | none |

These are 2026-11-21 sketches. The real code is in `public/js/` and Forge's evidence is in `docs/status/` (for example the analysis engine runs). The sketches were not updated against it; do not treat them as the production helper.

## Skills Cipher uses

From `.claude/agents/cipher.md` (checked 2026-11-24). All are installed in `.claude/skills/`; nothing here changes them.

- `safe-plain-text-rendering` (Cipher owns the helper; this folder's example 01 is its code sketch)
- `source-recording`
- `network-guard-check`
- `approval-and-escalation-gate`
- `static-deployment-verification`

## Related

- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted), [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) (Proposed)
- Research: [csp-and-web-workers.md](../../docs/research/csp-and-web-workers.md), [network-monitoring-method.md](../../docs/research/network-monitoring-method.md)
- Use cases: [use-cases.md](../../docs/use-cases.md)
- Reviews (read-only record by cipher-review): ADR-0002 draft review (security review retained privately), follow-up (security review retained privately)
- Written 2026-11-25 (proposed, unreviewed, unverified): headers-spec.md (not published), the per-path header rules and Forge test list from ADR-0002 Revision 4. Reconciled the same day with `netlify.toml` (25 rules, OCR worker at `/workers/tesseract/worker.min.js`, `/404.html` and `/vendor/THIRD-PARTY-NOTICES.md` rules); ADR-0002 Revision 4.1 records it. ADR status still Proposed. Open and unconfirmed until a hosted preview (not authorized): wildcard depth (F1) and 404 coverage (F2)
- Not yet written: `docs/security/threat-model.md` and the narrative `docs/security/headers.md` (Cipher's other deliverables)

## Rules that apply here

OCR and QR text stay plain strings: `textContent` only, no HTML from them, no clickable links. URL analysis is local parsing only: never open, fetch, resolve or look up a link, and no reputation or blocklist services. Report signs, never "safe" or "fraud". No new dependency without Natty's approval. Synthetic data only (`example.test`, fictional names).
