# Reset app data: design proposal

Deferred by Natty on 2026-11-22; current Reset unchanged.

**Proposal — not implemented.** Owner: Nexus. Date: 2026-11-22. No storage code has changed. Nothing here is verified, and it needs a cipher-review pass and Forge's evidence before it ships. It responds to finding M3 and area 7 in `docs/status/2026-11-22-security-review-adr0002-opus-architecture.md` and to "Residual reach" in `docs/adr/0002-opencv-js-csp-strategy.md`.

## 1. Problem

`resetAppData()` (`public/js/storage/index.js`) deletes only the `scamshield` database. The OpenCV worker can reach same-origin IndexedDB, Cache Storage and OPFS, and CSP cannot stop that. If it wrote pixel copies there, they would survive "Reset app data". That breaks the rule that deletion clears every application-controlled copy.

## 2. Ownership

- **Ours by design:** the `scamshield` database (`savedResults`). Nothing else. The app uses no localStorage, sessionStorage, Cache Storage, OPFS, cookies or service workers today.
- **Anything else on the origin:** treated as "possibly written by third-party code" (the worker binary, and Tesseract.js later). We cannot tell it apart from ours, and by design we have no legitimate reason to keep it.
- **Assumption:** the whole origin belongs to ScamShield, so Reset may clear all of it. If another Guardian Suite module ever shares this origin (same host), a full-origin wipe would delete that module's data too. Options at that point: separate origins or subdomains per module (preferred, and it also limits worker reach), or a registry of owned names. This needs a decision before any second module is added.

## 3. What can be cleared, and how

| Area | Enumerate and clear | Caveats |
|---|---|---|
| IndexedDB | `await indexedDB.databases()`, then `deleteDatabase(name)` for each. | `databases()` is Baseline since May 2024 (MDN); older browsers lack it, so fall back to deleting `scamshield` only and say so. Order is undefined; result is a snapshot. MDN does not say whether databases pending deletion are listed (untested). May throw `SecurityError` or `UnknownError`. |
| Cache Storage | `for (k of await caches.keys()) await caches.delete(k)` | HTTPS only. Firefox private mode may not provide it. If Atlas later adds a static-asset cache, Reset would remove it too (harmless, it is refetched). |
| localStorage / sessionStorage | `localStorage.clear()`, `sessionStorage.clear()` | Not reachable from workers, so the hostile-worker path does not apply. Cleared for completeness. Access can throw when storage is blocked. |
| OPFS | `root = await navigator.storage.getDirectory()`; for each name from `root.keys()`, `root.removeEntry(name, { recursive: true })` | Baseline since March 2023. MDN's overview does not show `recursive` on `removeEntry`; confirm in the method reference and in Forge's test. Files held open by a sync access handle in a live worker may fail to delete (untested). |
| Cookies | Not used. Not clearable from JS if HttpOnly. | Out of scope unless something sets them; `Clear-Site-Data` would be the route. |
| Service workers | Not used. If found: `navigator.serviceWorker.getRegistrations()` then `unregister()`. | A registration on our origin would be new and unexpected; report it, do not silently ignore it. |

### Alternative: `Clear-Site-Data` on a dedicated path

A response such as `Clear-Site-Data: "storage", "cache"` on a path like `/reset` makes the browser itself clear IndexedDB, localStorage, sessionStorage, service worker registrations and FileSystem API data (MDN). It would also catch anything we forgot to enumerate. Costs:

- It needs a header rule in Netlify config and a navigation or fetch to that path. That is a header and architecture change, so it needs its own ADR and a cipher-review pass.
- Any request to our own origin is a same-origin GET the worker could also trigger. It is harmless here (it only clears), but it is a reachable endpoint that the "no `_redirects`/Functions" rule and test design must account for.
- `"storage"` includes Cache Storage per the spec **[UNCONFIRMED: the MDN page I read lists the other types but not Cache Storage by name]**. `"cache"` is the HTTP cache. `"cookies"` also affects subdomains; avoid it.
- Support is reported as widely available since September 2023, but per-directive and Safari details were not confirmed. It needs HTTPS and cannot report which parts succeeded.
- Because it clears an entire origin including a hostile worker's writes, it is the stronger fallback, not a replacement for the JS path's per-area reporting.

## 4. Ordering and UX

Order:
1. Stop in-flight work: terminate the worker so it cannot write mid-reset (ADR-0002 already terminates after each result). Release object URLs and buffers.
2. Close our own IndexedDB connection (`closeDb()`).
3. Clear each area independently, each in its own try/catch, so one failure does not skip the rest: IndexedDB (all databases), Cache Storage, OPFS, localStorage, sessionStorage.
4. Re-enumerate (`databases()`, `caches.keys()`, OPFS root keys) and check that nothing remains. This is a best-effort read-back, not proof.

Blocked delete (another tab): `deleteDatabase` fires `blocked`. Deletion stays pending, and other tabs close on `versionchange`. For one blocked database, the result for that area is `pending`, not `done`. Do not retry in a loop.

Result shape, replacing today's single resolve/reject: a per-area list, each `done`, `pending` (blocked), `failed` (with the fixed error code), or `unavailable` (API missing or blocked), plus an overall state of `all-done` only if every area is `done` and the read-back found nothing.

Wording notes for Sage (the confirmation dialog and result):
- Before: "This clears everything ScamShield stored in this browser for this site: saved results and any other site data. It cannot be undone. Items in other tabs or browser-level caches may remain."
- After `all-done`: "ScamShield cleared the site data it could find in this browser." Never "all data erased" or "completely deleted".
- Any `pending`: "Not finished. Close other ScamShield tabs, then check again."
- Any `failed` or `unavailable`: name the area in plain words and say it may still be there. Do not say "reset complete".
- Also offer a "show what is stored" view (item counts per area) so users can see before deleting. That is a UI addition for Sage and Orion to schedule.

## 5. Limitations (state these in the UI help text and inventory)

- **Hostile worker still running or restarted:** it can write again after Reset. Reset is only meaningful with the worker terminated; the real fix is a sandboxed opaque-origin worker (future ADR).
- Other tabs and other windows running their own workers can write during or after the reset.
- Browser-internal caches, the HTTP cache, back-forward cache, and disk remnants are not under our control. No forensic-grade erasure claim.
- Memory: object URLs and buffers can be released, but garbage-collection timing is not ours to control. Wasm heap frees only on worker termination.
- Private mode: storage may be blocked or discarded when the window closes; some APIs throw. Report `unavailable`, do not pretend success.
- Safari quirks and older browsers: `databases()`, OPFS and `Clear-Site-Data` support differ; unconfirmed per browser. Fall back and say what was skipped.
- Read-back can race with a late write, and `databases()` may omit databases pending deletion.
- Browser site-settings "clear data" remains the user's stronger option.

## 6. Recommendation and test outline

**Recommended:** implement the JS enumerate-and-clear (all IndexedDB databases, Cache Storage, OPFS, localStorage, sessionStorage) with per-area reporting and read-back, terminating the worker first. Treat `Clear-Site-Data` as an optional second step, proposed in its own ADR only if Natty wants a catch-all. Document the origin-sharing assumption in the inventory.

**Forge test outline (ADR-0002 test 16, storage plus reset)**, synthetic data only:
1. Seed: save a synthetic result; create a second IndexedDB database `canary-db`, a Cache `canary-cache`, an OPFS file `canary.bin`, a localStorage and a sessionStorage key. The worker-written variants are made by a stub worker script that writes the same canaries, not by real images.
2. Run Reset; assert `all-done`; assert `databases()` is empty, `caches.keys()` is empty, OPFS root has no entries, both Storage objects are empty.
3. Blocked case: hold the database open in a second page that ignores `versionchange`; assert area state is `pending`, never `all-done`; then close it and assert the deletion finishes.
4. Partial failure: stub one area to throw; assert the others still cleared and the overall state is not `all-done`.
5. Missing API: remove `databases()` (and separately OPFS) from the environment; assert fallback and `unavailable` reporting.
6. Post-reset write: let the stub worker write after Reset; assert it is detected as outliving Reset (documents the limitation, not a pass criterion).
7. Run in Chromium, Firefox and WebKit if available; record the exact commands and output in `docs/status/`.

## 7. Decisions for Natty

1. Is the whole origin ScamShield's, so Reset may wipe all of it? And if another module is planned, separate origins per module or a registry of owned names?
2. JS enumerate-and-clear only, or also a `Clear-Site-Data` path (needs an ADR)?
3. Approve a per-area result type changing the storage contract (`public/js/contracts/storage.js`) and a "show what is stored" view.
4. Which browsers are supported, since this decides how much fallback is needed.

## Amendment 2026-11-24

Natty's decisions of 2026-11-24 change this proposal as follows. Nothing above has been edited, and nothing is implemented.

- `localStorage.clear()` must not be used to reset scan data ("Do not use localStorage.clear() for resetting scan data"). This overrides the localStorage step in sections 3 and 6. Any reset deletes only named scan-data stores and keys listed in the inventory.
- The appearance preference `guardian-suite.appearance` survives Reset. See `docs/storage/schema-v2-proposal.md` section 5.
- The user-facing label is "Reset app data". The confirmation must say saved scan data is deleted and appearance preferences are retained (DRAFT text in `schema-v2-proposal.md` section 6, not yet approved).
