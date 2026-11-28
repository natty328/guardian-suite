# Example 01: saved-results store with a v1 to v2 migration

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. It was written from the sources in [sources.md](../../sources.md), not by running it.

## What it shows

[saved-results-store.js](saved-results-store.js) is a browser ES module with:

- `openDb(name, version = 2)`: stepwise `onupgradeneeded` (`oldVersion < 1` creates store `savedResults`; `oldVersion < 2` deletes and recreates it empty with index `scannedAt`, as the real `db.js` does), `onblocked` callback, and `db.onversionchange` that closes the connection;
- `saveResult`, `deleteResult`: resolve only at the transaction `complete` event; reject on error or abort;
- `listResults`: newest first (index `scannedAt`, cursor `prev`); `countAll`;
- `runScenario()`: a scripted sequence that returns output lines.

Records use the schema v2 shape: exactly 10 keys, codes only (no image, OCR text, QR content or link). This example does not validate them; the real whitelist is `public/js/storage/schema.js`. The v1 records in the scenario use the old shape only to show that the migration deletes them. No network. See [note 01](../../docs/01-indexeddb-versioning-and-migrations.md) and [note 03](../../docs/03-schema-v2-and-migration-limits.md).

## Inputs

Two synthetic v1 records (`old-001`, `old-002`), then three synthetic v2 records with fake ids ending in 1, 2, 3 (scannedAt `2026-01-01T10:00:00.000Z`, `2026-01-02...`, `2026-01-03...`). Database name `nexus-example-01`, in a fresh browser profile.

## Expected output (exact)

`runScenario()` should return these 8 lines, in order:

```
v1 opened: version=1
v1 count: 2
v2 opened: version=2 indexes=[scannedAt]
v2 count after migration: 0
after 3 saves: 3,2,1
after delete 2: 3,1
record keys: appVersion,assessmentState,caveatCodes,findingIds,id,qr,qrKind,scannedAt,schemaVersion,summaryCode
cleanup: deleted
```

Lines 2 and 4 show the migration: the v1 records are dropped (they cannot be converted) and the new index exists. These are expected values, not observed ones.

## How Forge could verify it

Use the existing approach: a Python static server plus headless Chrome driver on loopback. The old harness lives outside the repo in a temporary folder and may be gone. Forge would need to:

1. Serve this folder and a small page that does `import {runScenario} from './saved-results-store.js'`, awaits it, and writes the lines to the page (new harness code, itself untested).
2. Launch headless Chrome with a fresh temporary profile and read the lines.
3. Compare them to the block above, and check no request left loopback (NetLog method in the old harness).

**Requires Natty's approval to run.** This task ran nothing.

## Known gaps

- `oldVersion` and the `deleteDatabase` flow are not confirmed against fetched sources (see "Not covered" in sources.md).
- Quota, blocked storage, private browsing and a corrupted database are not exercised.
- A v1 to v2 test only: no older versions exist yet.
- Refreshed to the v2 shape on 2026-11-24; still **untested**.
- Needs a cipher-review pass before it counts as done.
