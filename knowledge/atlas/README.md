# Runtime knowledge (Atlas)

**Owner:** Atlas, runtime, build and performance specialist ([agent file](../../.claude/agents/atlas.md)).

**Purpose:** sourced notes and small examples for how ScamShield's static site serves its own library assets (OpenCV.js, Tesseract.js, WASM, language data), loads them lazily, and gets per-path headers on Netlify. Local-only serving is a design goal, not a verified fact (CLAUDE.md).

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet, and nothing here was executed when it was written.

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Each source with title, URL, version, date checked, what it supports |
| [docs/01-serving-library-assets-locally.md](docs/01-serving-library-assets-locally.md) | Self-hosting OpenCV.js and Tesseract.js, why CDN defaults count as network behavior, single-file vs separate `.wasm`, size and lazy loading |
| [docs/02-netlify-static-deploy-and-headers.md](docs/02-netlify-static-deploy-and-headers.md) | Static deploy, `_headers` syntax, header concatenation, non-overlapping CSP rules, deploy-preview checks |
| [examples/01-worker-opencv-loader/](examples/01-worker-opencv-loader/README.md) | Worker loader with robust readiness detection and a timeout |
| [examples/02-local-static-server/](examples/02-local-static-server/README.md) | Loopback-only Python server with a path allowlist, MIME types and per-path CSP map |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-worker-opencv-loader | Unverified (not yet executed) | none |
| 02-local-static-server | Unverified (not yet executed) | none |

## Skills Atlas uses

From [docs/agents/skills-proposal.md](../../docs/agents/skills-proposal.md): `opencv-mat-lifecycle`, `source-recording`, `approval-and-escalation-gate`, `network-guard-check`, `static-deployment-verification`. These skills are **drafts pending governance**; `.claude/skills` is controlled separately and nothing here creates them.

## Related

- Decisions: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted), [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) (Proposed)
- Research: [OpenCV.js feasibility](../../docs/research/opencv-js-feasibility.md), [csp-and-web-workers.md](../../docs/research/csp-and-web-workers.md), [network-monitoring-method.md](../../docs/research/network-monitoring-method.md)
- Evidence: [2026-11-21-opencv-feasibility-evidence.md](../../docs/status/2026-11-21-opencv-feasibility-evidence.md)
- Sibling area: [knowledge/vera](../vera/README.md) (Vera: what runs inside the worker)

## Rules that apply here

No external runtime requests (no CDN, remote fonts, analytics). No dependency installed or chosen without Natty's approval. No deploy, Netlify CLI or GitHub connection without Natty's approval. CSP rules belong to Cipher; Atlas wires them in only as Cipher specifies, and any change needs a cipher-review pass. Synthetic data only.
