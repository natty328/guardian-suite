# Storage inventory

Owner: Nexus. Status of everything below: **implemented (schema v2), not tested, not verified**. No code in `public/js/storage/` has been run yet; Forge has not recorded evidence and cipher-review has not yet passed. Nothing here is a privacy claim until that happens. Design source: [schema-v2-proposal.md](schema-v2-proposal.md), approved by Natty 2026-11-24.

Code: `public/js/storage/` (`db.js`, `schema.js`, `index.js`, `errors.js`, `descriptions.js`, `appearance.js`), contract in `public/js/contracts/storage.js`.

## 1. What is stored

Two places, nothing else.

| Where | Key / name | Contents | Purpose | Retention | How a user deletes it |
|---|---|---|---|---|---|
| IndexedDB | database `scamshield`, version `2`, store `savedResults` (keyPath `id`, index `scannedAt`, not unique) | Saved assessments, 10 fields each (below) | A result the user explicitly chose to save, readable again on the same device | Until the user deletes it. No timer, no size limit, no cleanup | "Delete" on one item, or "Reset app data" (all) |
| localStorage | `guardian-suite.appearance` | exactly `light`, `dark` or `system` | The user's appearance choice | Until changed or cleared | Choose another value, or clear site data in the browser's settings. Reset app data does **not** remove it (by design) |

After "Reset app data" an empty `scamshield` database may exist again as soon as the app next opens storage (C6a). It holds no records.

### Saved assessment record (exactly 10 keys; an unknown key is rejected, not dropped)

| Field | Type | Allowed values |
|---|---|---|
| `id` | string | `crypto.randomUUID()` (lowercase) or 32 hex characters (fallback) |
| `scannedAt` | string | UTC ISO 8601 (`Date.toISOString()`): the time analysis completed, passed in by the app. Not later than 5 minutes ahead of the device clock when saved |
| `assessmentState` | string | `strong`, `closer`, `none`, `unable` |
| `summaryCode` | string | `S1`..`S7`, `W1`, `N1`, `U1`..`U3` (must agree with `assessmentState`) |
| `findingIds` | string[] | 0 to 25 unique, sorted ids from the fixed 25-id list; non-empty exactly for `strong` and `closer` |
| `schemaVersion` | integer | `2` |
| `qr` | string | `none`, `undecoded`, `unexamined`, `examined` |
| `qrKind` | string or null | `payment`, `authenticator`, `unsupported`, or `null`. Non-null only with `unexamined` or `undecoded`; always set with `unexamined` |
| `caveatCodes` | string[] | 0 to 5 unique, sorted: `LANG_UNCONFIRMED`, `PARTIAL_READ`, `LOW_CONFIDENCE`, `TRUNCATED`, `ADDRESS_UNREADABLE` |
| `appVersion` | string | `0.0.0-skeleton` or `0.1.0` (approved list). Storage enforces only this allow-list; the app is responsible for passing its actual current `APP_VERSION` (Forge checks that at app level, proposal test 18(d)) |

The record holds codes only. The text a person sees (state label, summary, warning-sign descriptions, QR line, caveats, limitations note) is looked up at display time from fixed approved wording in `descriptions.js`, never copied from the analysis.

`scannedAt` reveals when the user ran a check. Natty approved it as the time analysis completes.

### Never stored

- Images, screenshots, previews, thumbnails, canvases, pixel data (RGBA buffers), Blobs, object URLs, typed arrays.
- File names.
- OCR text, QR payloads, extracted links or domains, verbatim evidence, the engine's free-text summary, coverage, limitations or recommendations.
- Per-link counts, the engine's `handover` flag, the engine's `level`/`severity`/`category` fields.
- Any key not in the table above.

A record that fails any check on save is rejected with `INVALID_RECORD` and nothing is written (`schema.js`). A stored record that fails the checks when listed is not shown, and nothing from it is returned: `list()` only returns how many were skipped (a count). Such unreadable records cannot be deleted one by one, because they are not shown; they are removed only by "Reset app data". Whether the UI should offer another way is an open question for Natty (Q4).

### Tesseract.js cache

Configured: `public/js/extraction/ocr.js` passes `cacheMethod: 'none'` to `createWorker`, so Tesseract.js is set not to write to IndexedDB (ADR-0001). Status: **Tested, passed for the runs recorded** (not marked Verified). Forge's local OCR runs recorded the option reaching `createWorker` and an unchanged storage snapshot (check ST01 PASS): `docs/status/2026-11-22-ocr-local-smoke-test.md` and `docs/status/2026-11-22-ocr-lifecycle-reverification-2.md`. Local runs on synthetic data; they do not cover other browsers or the v2 schema.

## 2. Retention

- Nothing is saved automatically. A record is written only when the user explicitly saves (`save()`, called from the Save dialog). The appearance value is written only when the user picks one.
- Records are kept until the user deletes them.
- Nothing expires. There is no timer, size limit, or background cleanup.
- Nothing is synced, backed up, or sent anywhere.
- Unsaved analysis data (screenshots, OCR text, QR contents, results) stays in memory only and is released when the check is done. That is the vision and UI code's job, not this module's.

## 3. Deletion

### Delete one saved result

`deleteOne(id)` removes the single record with that `id` in one transaction.
- If the id does not exist, it rejects with `NOT_FOUND`.
- Other records are untouched.

### Reset app data

`resetAppData()` (alias `reset()`) closes this tab's connection, then calls `indexedDB.deleteDatabase('scamshield')`. This removes the whole database and every saved assessment. It deletes only that database: it never calls `localStorage.clear()` or `sessionStorage.clear()`, never enumerates and clears the origin, and does not touch `guardian-suite.appearance` (Natty's decision). The user-facing label and confirmation text are approved in the schema proposal, section 6.

Blocked behavior:
- If another tab of the app still has the database open, the browser fires `blocked`. The function rejects with `BLOCKED`.
- **While blocked, deletion is pending, not complete.** The browser keeps the delete request queued. Other open tabs receive `versionchange` and close their connections themselves (`db.js`), and the browser then finishes the deletion. If those tabs do not close, it finishes after they are closed.
- The UI must say this plainly: the data is not yet deleted, and closing other tabs of the app lets it finish. It must not say "deleted" on `BLOCKED`.
- Only a resolved `resetAppData()` means the deletion completed.
- `isResetPending()` (read-only, no storage access) is true only while a `deleteDatabase` request issued by THIS tab via `resetAppData()` has not finished. It says nothing about other tabs, other causes of `BLOCKED`, or a reset begun before this page loaded.
- If the user closes the Reset dialog while it is blocked, nothing is cancelled: the browser keeps the delete queued and finishes it when the other connections close. Other copies running this code close their connection on `versionchange`; a copy that ignores it (for example an older build, or a frozen tab) keeps it pending. While it is queued, this tab's other storage calls (`list`, `save`, ...) reject `BLOCKED` at once instead of waiting behind the delete. If this page is closed or reloaded before the delete finishes, whether the browser still completes it is **not confirmed (untested)**; the user should open the app again and run Reset again. The only confirmations are a resolved Reset or an empty list afterwards.

### Limits

- This clears the application-controlled copy in IndexedDB. It does not promise forensic-grade erasure; the browser or operating system may keep traces on disk for a time.
- Browser-level controls (clearing site data in browser settings) also remove the database.
- Private browsing modes may block or discard IndexedDB; see failure handling below.

## 4. Failure handling

Analysis does not depend on storage. If storage fails, only saving and viewing saved results are affected.

| Code | Meaning |
|---|---|
| `UNSUPPORTED` | IndexedDB is missing or blocked by the browser. |
| `BLOCKED` | Another tab holds the database open (open, upgrade or reset), or a Reset of this tab is still queued. |
| `QUOTA` | The browser has no space left for the app. |
| `NOT_FOUND` | `deleteOne` id does not exist. |
| `ABORTED` | The operation was cancelled, or the v1 to v2 upgrade was rolled back (the old data is unchanged and the upgrade is retried on the next open). |
| `INVALID_RECORD` | A record to save failed the whitelist or shape checks. Nothing was stored. |
| `UNKNOWN` | Anything else, such as a newer database version or a damaged database. |

Error messages are fixed text and never include saved content.

## 5. Storage APIs the app does not use

- `localStorage`: used for exactly one key, `guardian-suite.appearance` (section 1). Nothing else. If the browser blocks it, the choice lasts for the page only and no error is shown.
- `sessionStorage`: not used.
- Cache API / service worker caches: not used by this module. If Atlas later adds a cache for bundled static assets, no user data may go into it.
- Cookies: not used by this module.

## 6. Schema changes

Any new kind of persistent user data needs Natty's approval first, and an entry in this file. Upgrade steps are described at the top of `public/js/storage/db.js`.

### Version 1 to 2 (Option A, approved by Natty as D2, limited)

- Natty's authorization covers only the legacy ScamShield assessment data affected by this migration. It does not cover other databases, other browser storage, appearance preferences or other app data.
- On first open at version 2, `db.js` `MIGRATIONS[2]` runs inside one versionchange transaction: it deletes the object store `savedResults` of the `scamshield` database (every v1 record, which held OCR text, QR values and links) and creates it again, empty, with the index `scannedAt`. Nothing else is deleted. `localStorage` is not touched by the migration.
- Atomic: if the step throws or the transaction aborts, nothing changes, the v1 data stays, `open` fails with `ABORTED` and the upgrade is retried on the next open. Analysis keeps working.
- Blocked: if another tab holds version 1 open and does not close, the upgrade waits (`BLOCKED` is reported; saving and listing are unavailable until it runs). Tabs running this code close on `versionchange`. When the other tab closes, the browser runs the upgrade.
- A fresh install runs step 1 then step 2. Step 1 creates an empty store, so nothing is deleted.
- A database at a version higher than 2 is not opened (`UNKNOWN`: created by a newer version of the app).
- A v1 record cannot be converted honestly (it never stored the assessment state), so it is deleted, not rewritten.
- Status: **implemented, not run**. Forge verifies with a synthetic v1 database (proposal section 8, test 14).

## 7. Known limitations of Reset (MVP)

Status: kept for MVP by Natty's decision on 2026-11-22; scope narrowed by his decision of 2026-11-24 (no `localStorage.clear()`, appearance kept). Whole-origin clearing is not done.

- Reset deletes only the `scamshield` IndexedDB database (saved assessments).
- It does not clear other IndexedDB databases on the origin, Cache Storage, OPFS, localStorage (including the appearance key) or sessionStorage. The app writes none of those except the appearance key, but third-party code running in the OpenCV worker could write to them (see Opus review M3 (security review retained privately) and [ADR-0002](../adr/0002-opencv-js-csp-strategy.md)).
- A blocked delete stays pending until other copies of the app close. Until then the data is not deleted.
- There is no forensic-grade erasure. Browser or OS traces may remain for a time. Browser site settings can clear more.
- MVP verification targets Chrome and Edge desktop only. Other browsers are neither claimed nor tested.
- See the [reset design proposal](reset-design-proposal.md) and its amendment.

### Browser-level data remanence (O5)

After Reset or delete-one, the deleted content may remain in the browser's own internal storage files until the browser compacts or overwrites them. The app does not do forensic secure erasure, and the UI and docs must not claim that Reset removes all browser-level traces. Reset clears the application-controlled copy only (the `scamshield` database and in-memory references). Natty decided this is documented as a browser-level limitation, not fixed (2026-11-24). Evidence: [storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md) (O5).

### Open timeout (D1)

If a page's open request is queued behind a blocked upgrade or delete in another tab, the browser sends no `blocked` event. `openDb()` now waits at most 5 s (`OPEN_TIMEOUT_MS` in `db.js`), then fails with the existing `BLOCKED` error. If the browser later completes that request, the connection is closed at once. No stored field, migration or Reset scope changed. Status: implemented, not run; Forge verifies in the next batch. Evidence of the issue: the same runtime verification file (D1).
