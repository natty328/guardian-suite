# Storage knowledge (Nexus)

**Owner:** Nexus, storage specialist ([agent file](../../.claude/agents/nexus.md)).

**Purpose:** sourced notes and small examples for ScamShield's optional, explicit, text-only saved results in IndexedDB: versioned schema, migrations, deleting one record, and "Reset app data". No screenshots or thumbnails are stored (ADR-0001). Everything is local to the user's device by design; that is a design goal, not a verified fact (CLAUDE.md).

**Status words.** *Verified* means Forge recorded the exact command and real output in `docs/status/`. *Unverified* means anything else. Nothing here is verified yet.

## Contents

| File | What it is |
|---|---|
| [sources.md](sources.md) | Each source with title, URL, version, date checked, what it supports |
| [docs/01-indexeddb-versioning-and-migrations.md](docs/01-indexeddb-versioning-and-migrations.md) | open with a version, stepwise `onupgradeneeded`, `versionchange`/`blocked`, transactions and errors |
| [docs/02-deletion-and-reset-app-data.md](docs/02-deletion-and-reset-app-data.md) | delete one record, `deleteDatabase`, what Reset does and does not guarantee, storage baseline |
| [docs/03-schema-v2-and-migration-limits.md](docs/03-schema-v2-and-migration-limits.md) | Where the approved schema v2 decisions and D2 deletion limits live (added 2026-11-24) |
| [examples/01-saved-results-store/](examples/01-saved-results-store/README.md) | Promise-based store: v1 to v2 migration, save, list newest first, delete |
| [examples/02-reset-app-data/](examples/02-reset-app-data/README.md) | `resetAppData()` with blocked handling and a scripted scenario |

## Example status

| Example | Status | Evidence |
|---|---|---|
| 01-saved-results-store | Untested (not yet run); unverified | none |
| 02-reset-app-data | Untested (not yet run); unverified | none |

## Skills Nexus uses

From [docs/agents/skills-proposal.md](../../docs/agents/skills-proposal.md): `indexeddb-persistence-and-migrations` (main skill), `source-recording`, `approval-and-escalation-gate`. These skills are installed in `.claude/skills/` (checked 2026-11-24 against `.claude/agents/nexus.md`); nothing here changes them.

## Related

- Decision: [ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md), section "Persistence" (explicit save, no images, delete one, Reset app data, Tesseract `cacheMethod: 'none'`). The `SavedResult` shape there is illustrative, not final.
- [docs/storage/inventory.md](../../docs/storage/inventory.md) now exists (every stored item, retention, how to delete). Any real storage change must update it. Other storage documents: [schema-v2-proposal.md](../../docs/storage/schema-v2-proposal.md) and [reset-design-proposal.md](../../docs/storage/reset-design-proposal.md).
- Open: the wording of the "extracted text may contain personal information" notice needs Natty's approval; whether optional saving meets the course persistence requirement is unconfirmed (ADR-0001).

## Rules that apply here

Save only on an explicit click. No images, no automatic sync, no network. Synthetic data only. Every storage change needs a cipher-review pass and Forge's verification. Stored OCR and QR text stays a plain string when read back and shown (`textContent` only).
