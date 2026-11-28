# Note 02: deletion and "Reset app data"

Owner: Nexus. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md).

## 1. Delete one record

`store.delete(id)` inside a `readwrite` transaction; done at the transaction's `complete` (S3). Deleting an id that does not exist is expected to succeed quietly; the example checks this, no source was read for it. Update the visible list only after `complete`.

## 2. Reset app data

`indexedDB.deleteDatabase(name)` returns a request immediately; events are `success`, `error`, `blocked` (S2).

- Other connections get `versionchange`. If each closes (`db.close()`), deletion goes ahead and `success` fires (S2).
- If one stays open, `blocked` fires and `success` waits until it closes. Open connections keep working meanwhile, and later `open()` or `deleteDatabase()` calls queue behind the pending deletion (S2). So "blocked" is not "failed": the delete may still finish later.
- Plan: every connection closes itself on `versionchange`; the reset helper reports `deleted`, `blocked` or `error` and the UI says which. Wording is Sage's job and needs Natty's approval where it concerns personal data. Confirmation before reset is ADR-0001.

## 3. What Reset does and does not guarantee

Does (once `success` fires): the app's IndexedDB database and every saved result in it are deleted from the browser's storage as the browser reports it.

Does not:
- clear what is in memory for the current scan (that is "Clear current scan": object URLs, buffers, results);
- promise forensic erasure. The browser, OS and disk may keep remnants or backups. Nothing here says otherwise;
- finish while another tab holds the database open (`blocked`);
- touch other sites' data, or the static asset caches Atlas manages (those must hold no user data; checking that is a joint Atlas, Forge, cipher-review task);
- delete stored items not yet in the inventory. `docs/storage/inventory.md` is not written yet; when it exists, Reset must cover every item in it that holds user data (preferences too, if any are added).

## 4. Storage baseline for Forge's storage test

"Baseline" = what a fresh browser profile shows for the app's origin before any save. Proposed checks, all untested:

1. Fresh profile: no application database, empty `localStorage` and `sessionStorage`, no app-created Cache API entries.
2. Run a full check (upload, OCR, QR) without clicking Save: nothing above has changed. This also confirms Tesseract's `cacheMethod: 'none'` leaves no database (ADR-0001).
3. Save one synthetic result: exactly one database with one record; no image fields.
4. Reset app data: back to the step 1 state.
5. Repeat step 4 with a second open connection (blocked case) and record what the user sees.

Listing databases needs `indexedDB.databases()`, whose support is **[UNCONFIRMED]** (not read). Examples 01 and 02 show the shape of these checks.
