# Handoff: fresh implementation session, 2026-11-24

Type: HANDOFF. This is not test evidence and nothing here is marked Verified.

## State

- Branch `feat/mvp-core` at `555c66f`.
- Commits `21242f1`, `4a41551`, `ddb8ad4`, `7da6f73`, `555c66f` are local only. `main` is at `e152066`.
- Nothing has been pushed. The remote is empty and private.
- Uncommitted by design: the held-back row in `knowledge/quill/sources.md`, and `docs/assignment/` (superseded; to be rewritten by Quill).

## Team active

11 agents (Orion, Vera and Atlas on Opus; the others on Sonnet), 10 skills, and `knowledge/<agent-id>/`.

## Read first

1. `CLAUDE.md`
2. `docs/milestones/2026-11-24-guardian-suite-scamshield-implementation-brief.md`
3. `docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md`
4. `docs/storage/schema-v2-proposal.md` (approved wording, allow-list, carve-out)
5. `docs/architecture/analysis-engine.md` (headline table)
6. `docs/design/references/**`
7. `docs/status/2026-11-24-design-assets-intake-check.md`

## Launch

Natty says "yes" to the brief. Quill records it in the milestone record. Work starts after that.

## First parallel wave (file ownership)

| Agent | Owns / does |
|---|---|
| Sable | `docs/design/ui/` |
| Wren | `docs/design/ux/`. Sable and Wren both inspect the references and coordinate tokens and flows. |
| Quill | Academic docs: expert roster, agent brains, research notes for IndexedDB/Netlify/DevTools, requirements checklist rewrite, two stale wordings. No app files. |
| Forge | Early network test (C2) harness and reference baseline. Own `tests/` files only. |
| Vera + Atlas | Read-only first. Confirm how actual CV outputs (original, preprocessed image, OCR text, confidence, QR) can be exposed to the UI without frozen-file changes. |

## Second wave

- Sage implements the shell and ScamShield from the specs.
- Nexus implements schema v2 (D2 decided; see "Wave adjustments").

## Git rules

- Only one agent touches git at a time.
- Commits need Natty's "yes".
- The commit trailer names the committing agent's actual model.
- Conflicts escalate before committing.

## Decisions made (2026-11-24)

Quotes and conditions are in the milestone record, "Owner decisions (2026-11-24)". Natty's launch approval of the brief is still pending.

- D1 Approved: dedicated How it works and Resources pages, reached from About and the footer.
- D2 Approved, limited: delete only the legacy ScamShield assessment data the approved migration affects. No `localStorage.clear()`.
- D3 Approved, test-only: pinned axe-core; supplements manual checks, not proof of WCAG conformance.
- D4 Approved as a process: privacy wording is presented for approval before acceptance. Still open.
- D5 Accepted: no rename of the homepage reference image.

## Wave adjustments

- Nexus may implement schema v2 including the Option A migration, within D2's limits, using synthetic data.
- Forge may obtain the pinned axe-core for tests only (D3). Record version, source URL, license and SHA-256 in the milestone record. No global npm installs; keep it out of `public/`.
- Sage builds dedicated How it works and Resources pages (D1).
- Privacy wording is drafted and presented to Natty before acceptance (D4). No privacy claims until Forge verifies.

## Rules to keep

- The analysis engine stays frozen.
- No privacy claims before Forge verifies them.
- No "safe" or "fraud" wording except the four approved strings.
- Untrusted text is shown as plain text, and links are not clickable.
- Synthetic data only.
