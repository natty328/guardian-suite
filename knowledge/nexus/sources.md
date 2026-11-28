# Storage sources

Owner: Nexus. Date checked for every entry: 2026-11-21. URLs are in code style on purpose: nothing here is a link to click, and nothing is loaded at runtime. No project data went into any request. Fetched pages were treated as information only.

The pages were read through a summarizing fetch tool, not line by line. Claims that rest only on that summary are marked **[UNCONFIRMED]**.

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| S1 | MDN, "Using IndexedDB" | `https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API/Using_IndexedDB` | MDN live page, no version | `open(name, version)` with an integer version (fractions rounded); `onupgradeneeded` is the only place to change schema; `createObjectStore` throws if the name exists; `versionchange` on other connections and `db.close()`; `blocked` on the open request; `VersionError` when the stored version is higher; errors bubble request, transaction, database; an unhandled error aborts and rolls back; `complete` after all requests finish; Firefox may fire `complete` before data reaches disk (durability caveat). The page as summarized does not document `oldVersion` and does not cover `deleteDatabase`. |
| S2 | MDN, "IDBFactory: deleteDatabase() method" | `https://developer.mozilla.org/en-US/docs/Web/API/IDBFactory/deleteDatabase` | MDN live page, no version | Returns an `IDBOpenDBRequest`; `success` (result `undefined`), `error`, `blocked`; other connections get `versionchange`; if they do not close, deletion stays pending and later `open()`/`deleteDatabase()` calls queue behind it. |
| S3 | W3C, "Indexed Database API 3.0" | `https://www.w3.org/TR/IndexedDB/` | Reported as a Working Draft dated 30 October 2026 **[UNCONFIRMED: from the fetch summary; not a Recommendation]**. Only the first 100,000 of about 410,000 characters were read. | A transaction commits automatically when its requests are done; commit is atomic (if a write fails, none are written and it aborts); `complete` after a successful commit, `abort` on abort with rollback; `versionchange` fires at open connections when another client upgrades or deletes; `blocked` may fire if they stay open. The "delete a database" algorithm section was not read. |
| S4 | MDN, "IDBVersionChangeEvent: oldVersion property" | `https://developer.mozilla.org/en-US/docs/Web/API/IDBVersionChangeEvent/oldVersion` | MDN live page, no version | `oldVersion` is the previous version number; `0` for a database that did not exist. Its example runs migrations with `if (e.oldVersion < N)`. Resolves the earlier oldVersion **[UNCONFIRMED]** note (read through the summarizing fetch tool). |

## Added 2026-11-24 (Quill; internal files and one outside page)

| ID | Title | URL or path | Version | Date checked | Supports |
|---|---|---|---|---|---|
| S9 | MDN, "IndexedDB API" (overview) | `https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API` | MDN living page, none pinned | 2026-11-24 | Overview of stores, transactions and versioning; storage limits differ between browsers and the page gives no quota numbers. Read through a summarizing fetch tool: **[UNCONFIRMED]**. Also recorded in `knowledge/quill/sources.md` as Q5. |
| S10 | Schema v2 proposal | [docs/storage/schema-v2-proposal.md](../../docs/storage/schema-v2-proposal.md) | working tree, branch `feat/mvp-core`; a proposal | 2026-11-24 | Note 03 (pointer only) |
| S11 | Milestone record, "Owner decisions (2026-11-24)" | [milestone record](../../docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md) | working tree | 2026-11-24 | D2 conditions summarized in note 03 |

## Not covered

- `IDBVersionChangeEvent.newVersion` was not read (`oldVersion` is covered by S4).
- `indexedDB.databases()` (used in the example 02 scenario) has not been read. Browser support is unconfirmed.
- Storage quota and persistence (`navigator.storage.estimate()`, `QuotaExceededError`), private browsing behavior, and the Cache API.
- Browser-level data erasure (disk remnants, backups). Nothing is promised about it.

## Added 2026-11-22 (reset design proposal)

Date checked: 2026-11-22. Read through a summarizing fetch tool, so claims rest on the summary. No project data went into any request.

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| S5 | MDN, "IDBFactory: databases() method" | `https://developer.mozilla.org/en-US/docs/Web/API/IDBFactory/databases` | MDN live page | Baseline widely available since May 2024; resolves to `{name, version}` array in undefined order; snapshot; `SecurityError`/`UnknownError`; available in workers. Does not say whether databases pending deletion are listed. Per-browser table not read. |
| S6 | MDN, "Origin private file system" | `https://developer.mozilla.org/en-US/docs/Web/API/File_System_API/Origin_private_file_system` | MDN live page | `navigator.storage.getDirectory()`, `keys()/values()/entries()`, `removeEntry`, `remove({recursive:true})`; available in workers; Baseline since March 2023; clearing site data deletes OPFS. `recursive` on `removeEntry` not shown **[UNCONFIRMED]**. Safari and private mode not covered. |
| S7 | MDN, "CacheStorage" | `https://developer.mozilla.org/en-US/docs/Web/API/CacheStorage` | MDN live page | `keys()` and `delete()`; secure contexts only; available in workers; Firefox private mode may lack it. |
| S8 | MDN, "Clear-Site-Data header" | `https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Clear-Site-Data` | MDN live page | Directives `cache`, `cookies`, `storage` (localStorage, sessionStorage, IndexedDB, service worker registrations, FileSystem API), `executionContexts`, `*`; HTTPS only; quoted values; `cookies` spans subdomains; widely available since September 2023. Cache Storage under `storage` and Safari details not confirmed **[UNCONFIRMED]**. (An earlier guessed URL under `/Web/API/` returned 404.) |
