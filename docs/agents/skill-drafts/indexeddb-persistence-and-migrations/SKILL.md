---
name: indexeddb-persistence-and-migrations
description: Use when designing, building, reviewing, or testing the IndexedDB saved-results store, schema upgrades, delete-one, or "Reset app data". Keeps saving explicit, text-only, and deletable.
---

<!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->

# IndexedDB persistence and migrations

Owner: Nexus. Rules come from ADR-0001 (Accepted). The record shape there is illustrative, not final.

## Rules
1. Save only when the user clicks "Save this result". Never automatically.
2. Never store the screenshot, a thumbnail, or any image data. Store the text result only.
3. Before saving, the UI explains that extracted text may contain personal information. Wording needs Natty's approval.
4. Tesseract.js stays on `cacheMethod: 'none'` so it writes nothing to IndexedDB.
5. One database for the app, with a version number. List every store and key in docs/storage/inventory.md.
6. Users can delete one saved result, and can "Reset app data" (asks for confirmation, then deletes the whole database).
7. Do not promise forensic erasure. Document browser limits.

## Schema and migrations
- Open with `indexedDB.open(name, version)`. Change the schema only inside `onupgradeneeded`, comparing `oldVersion` to `newVersion` and applying each step in order.
- Each upgrade is small and tested from every older version (including a fresh install).
- Keep an `appVersion` in each record so old records can be recognized.

## Blocked and version-change handling
- On `versionchange` in an open connection: close it (`db.close()`) and tell the user to reload.
- On `onblocked` while opening or deleting (another tab holds the database): show a clear message and offer a retry. Do not hang silently.
- Handle `onerror`, quota errors, storage unavailable (private browsing), and a missing or corrupted database. Analysis must still work without storage. Say what is limited. Never claim success when saving failed.

## Clear current scan vs Reset app data
- Clear current scan: releases in-memory items (object URLs, canvases, Mats, workers, results). No database change.
- Reset app data: deletes the database and all saved results.

## Checklist
- [ ] Nothing is written during a scan without Save.
- [ ] Inventory matches what is actually stored.
- [ ] Upgrade path tested from old version.
- [ ] Blocked, versionchange, and error states have messages.
- [ ] Delete-one removes only that record. Reset returns storage to baseline.
- [ ] No image data anywhere, and no cache holds user data.

## Test idea for Forge (untested)
Capture a baseline of the browser's storage. Scan, save, reload, delete one, reset. After each step, compare with the baseline and record real output.

## Links
- ADR-0001 "Persistence" and storage checkpoint; knowledge/nexus/, knowledge/forge/, knowledge/cipher-review/
- Needs cipher-review and Forge verification before done.
