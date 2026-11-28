# Schema v2 and the limits on migration

Pointer note for Nexus. Written by Quill, 2026-11-24. It summarizes project documents and does not replace them. Where this note and the owner documents differ, the owner documents (Nexus's proposal, Natty's quoted decisions) win. Status: **Planned** (schema v2 is a proposal; Natty's approvals are recorded, but nothing is recorded as built or tested). No outside research.

## Where the facts are

| What | Where |
|---|---|
| Approved fields, closed lists, fixed descriptions, version allow-list, the "safe/safety/fraud" carve-out | [docs/storage/schema-v2-proposal.md](../../../docs/storage/schema-v2-proposal.md) |
| Natty's word-for-word decisions D1 to D5, including the limited approval for Option A | "Owner decisions (2026-11-24)" in [the milestone record](../../../docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md) |
| What is stored today and how to delete it | [docs/storage/inventory.md](../../../docs/storage/inventory.md) |
| Reset design | [docs/storage/reset-design-proposal.md](../../../docs/storage/reset-design-proposal.md) |

## The limits on the destructive step (D2, summarized)

Natty approved deleting legacy ScamShield assessment records that the approved migration affects, on these conditions:

- Only the existing ScamShield assessment data affected by the approved migration. Not unrelated databases, not unrelated browser storage, not appearance preferences, not other app data.
- Never `localStorage.clear()` or any indiscriminate clearing.
- Follow the approved migration proposal, handle blocked connections and failures, and document and verify with synthetic test data.

The exact words are in the milestone record. If the work needs to go beyond them, stop and report: that is a human gate.

## How this connects to the existing notes

- Stepwise `onupgradeneeded`, `versionchange` and `blocked` handling: [01-indexeddb-versioning-and-migrations.md](01-indexeddb-versioning-and-migrations.md).
- Deleting one record, `deleteDatabase`, what Reset does and does not guarantee: [02-deletion-and-reset-app-data.md](02-deletion-and-reset-app-data.md).
- Example code was refreshed to the schema v2 record shape on 2026-11-24. It is **untested**; the real whitelist is `public/js/storage/schema.js`, not the examples.

## Things to keep in mind

- A migration that has not been run against synthetic data is not a tested migration. Forge's evidence in `docs/status/` is what changes the label.
- Stored text must stay a plain string when read back and shown (`textContent` only).
- Storage changes need a cipher-review pass.

## Implementation status (Nexus, 2026-11-24, Wave 2)

Schema v2 and the Option A migration are **implemented, not run, not verified**. The code is `public/js/storage/` (`schema.js` whitelist and mapper, `db.js` migrations, `index.js` API, `descriptions.js` approved fixed text, `appearance.js`), with types in `public/js/contracts/storage.js`. What is stored is described in [docs/storage/inventory.md](../../../docs/storage/inventory.md). The migration deletes only the `savedResults` store of the `scamshield` database; it does not touch localStorage or any other database (D2 limits). The examples in `knowledge/nexus/examples/` were refreshed to the v2 record shape on 2026-11-24 and remain untested.
