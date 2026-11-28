# Note 01: IndexedDB versioning and migrations

Owner: Nexus. Date: 2026-11-21. Status: **Unverified**. Source IDs (S1 to S3) are in [sources.md](../sources.md). Applies to the `SavedResult` record in ADR-0001 (`id`, `savedAt`, `signs`, `urls`, `ocrText`, `qrValues`, `appVersion`), which is illustrative, not final.

## 1. Open with a version

`indexedDB.open(name, version)` takes an integer. A missing database is created and `onupgradeneeded` fires; a higher requested version also fires it; a lower requested version than stored fails with `VersionError` (S1). Handle that error: old app code must not crash or delete data. Plan: one constant `DB_VERSION`, raised by one for each schema change, never lowered.

## 2. Stepwise migrations in `onupgradeneeded`

Schema changes (stores, indexes) are only allowed in `onupgradeneeded` (S1). Use the event's `oldVersion` and run each step the user has not had yet:

```js
if (oldVersion < 1) { /* create store 'results', keyPath 'id' */ }
if (oldVersion < 2) { /* add index 'savedAt' */ }
```

A fresh install has `oldVersion` 0 and runs every step; a v1 user runs only step 2. Never edit an old step, only add one. `createObjectStore` throws if the name exists (S1), so steps must not repeat. To change a keyPath, the store must be deleted and recreated, which loses its data unless copied first (S1). `oldVersion` itself is **[UNCONFIRMED]** against the pages read (see sources "Not covered"). Add an index or field with the open request's own `transaction` (`request.transaction.objectStore(...)`); data fixes also belong inside that upgrade transaction.

## 3. `versionchange` and `blocked`

- Every open connection should set `db.onversionchange = () => db.close()` so a newer tab, or a reset, is not stuck waiting (S1, S2).
- `onblocked` on the open request means another connection is still open; the upgrade waits until it closes (S1). It is a waiting state, not a failure: show "close other tabs of this app", do not treat it as an error. Whether to show a message is Sage's call.

## 4. Transactions and errors

- Use the shortest transaction that fits: one `readwrite` for a save, `readonly` for a list.
- Treat an operation as done only at the transaction's `complete` event, not at the request's `success`. `complete` follows a successful atomic commit; `abort` means everything rolled back (S3).
- Errors bubble request to transaction to database; an unhandled error aborts and rolls back (S1). Listen for `error` and `abort` and reject the promise with the error `name` only. Never put OCR text in an error message.
- Multi-step changes go in one transaction so an early close cannot leave a half-written state (S1). Firefox may report `complete` before data is flushed to disk (S1), so "saved" means "accepted by the browser".
- Quota errors, blocked storage and private browsing are not covered by the pages read. The app must still analyze without storage (Nexus storage rules); saving then shows a clear failure message.

## 5. Test obligation

The skill's acceptance rule: test an upgrade from each older version, and that data saved in v1 survives. Example 01 does this for v1 to v2.
