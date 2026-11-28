# Research note: IndexedDB basics

Author: Quill. Date: 2026-11-24. Type: research note, not test evidence. Status of everything below: **background reading**, not a statement about how Guardian Suite behaves.

## Question

What is IndexedDB, and which of its rules matter for ScamShield's optional saved assessments?

## Method

One official page was read with the fetch tool (it returns a summary, not the raw text). Other points reuse sources already recorded by Nexus in [knowledge/nexus/sources.md](../../knowledge/nexus/sources.md) (S1 to S5). Claims taken from a summary are marked **[UNCONFIRMED]**. No project data was put in any request.

## Findings (what the sources say)

- IndexedDB is a low-level browser API for storing larger amounts of structured data on the user's device, including files and blobs. It is transactional and object-oriented, not SQL. [M1]
- It can store any object the structured clone algorithm supports. Each object is stored and found by a key. [M1]
- Operations are asynchronous. Results arrive as events on request objects. [M1]
- It follows the same-origin policy: a site reaches its own data and not another site's. [M1]
- Main parts: a database (opened with `indexedDB.open()`), object stores, transactions (which set scope and read-only or read-write access), requests, indexes, cursors, key ranges, and a version change event (`onupgradeneeded`). [M1]
- Schema changes happen only through a version change. Nexus's note records this and the `blocked` and `versionchange` events: see [knowledge/nexus/docs/01-indexeddb-versioning-and-migrations.md](../../knowledge/nexus/docs/01-indexeddb-versioning-and-migrations.md) and its sources S1, S2, S4.
- Storage limits and when the browser deletes data differ between browsers. The page gives no quota numbers and no persistence guarantee. [M1]

## Why this matters here (Planned or Implemented items are tracked elsewhere)

- Saved assessments are opt-in and minimized. The current design is in [docs/storage/inventory.md](../storage/inventory.md) and the proposal in [docs/storage/schema-v2-proposal.md](../storage/schema-v2-proposal.md). Schema v2 is a proposal that Natty approved with conditions (see the milestone record). It is not recorded as built.
- Because the browser may remove stored data at its own limit, the user guide should not promise that saved items last forever.
- Nothing here supports a privacy claim. Forge's evidence is needed for that.

## Unresolved

- Browser compatibility for the features Guardian Suite uses was not read on this page (it states none).
- Quota and eviction behavior for Chrome was not read.

## Sources

| ID | Title | URL | Version | Date checked | Confidence |
|---|---|---|---|---|---|
| M1 | MDN, "IndexedDB API" | `https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API` | MDN living page, no version | 2026-11-24 | Summary only **[UNCONFIRMED]** |

Also relied on (already recorded by Nexus, date checked 2026-11-21): MDN "Using IndexedDB", MDN `deleteDatabase()`, W3C "Indexed Database API 3.0", MDN `oldVersion`.
