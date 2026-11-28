# ADR-EX-01: Use English-only text recognition for the MVP

- **Status:** Proposed (teaching example only)
- **Date:** 2026-11-21
- **Author:** Quill (example)
- **Decision owner:** Natty

> This is a synthetic teaching example. It is not a project decision. The real scope statement is already in [ADR-0001](../../../../docs/adr/0001-scamshield-mvp-architecture.md) (Accepted). This file only shows the form. Nothing here is built, tested, or checked by Forge. Size figures are not known and are marked **OPEN QUESTION**.

## Review history

1. Draft (Quill, 2026-11-21): written as a model for the form.
2. cipher-review: **pending** (not requested). This example has no security impact, so it is listed only to show where the entry goes.
3. Natty's decision: **pending**.

## Context and Problem Statement

ScamShield reads text from a screenshot with Tesseract.js. Each language needs its own data file. Question: which languages does the first version read?

ADR-0001 says OCR is English only and lists other languages as out of scope. This example asks the question again as if it were open, so the layout of an ADR is clear.

## Decision Drivers

- Keep the first version small, so the team can finish and test it.
- Each added language adds one more file to host and update (inferred from the Tesseract.js local-install page, see Sources).
- The people reading the results should not get wrong text from a language the tool was not set up for.

## Considered Options

1. **English only (`eng`).** One data file. Other languages may give poor text.
2. **English plus one more language, chosen later.** Two files. Needs a decision about which language and who tests it.
3. **Many languages at once.** Largest download. Not researched here.

## Decision Outcome

Chosen option (proposed): **Option 1, English only.**

Reason: it is the smallest option that still covers the first version. Options 2 and 3 can be added later with a new ADR.

This does not decide which English data model ("fast" or "best") to use. That stays an **OPEN QUESTION (owner: Atlas)**.

## Consequences

- Planned: the first version reads English text only. No part of this is built.
- Screenshots in other languages may produce poor or empty text. The result page should say that the check is limited.
- Adding a language later needs a new ADR, a new data file, and new tests.

## Confirmation

How Forge could check this later (not run, not approved to run):

- A synthetic English screenshot returns text.
- A synthetic screenshot in another language returns the limited-check message and not an error.
- The language setting in the code is `eng` and no other language file is requested.

## Approvals needed

- [ ] Natty accepts or rejects this example ADR (moves it from Proposed). Not needed for the real project, because ADR-0001 is already Accepted.

## More Information

### Sources

| Title | URL | Version | Date checked |
|---|---|---|---|
| Tesseract.js docs, "Local Installation" (entry V4 in [knowledge/vera/sources.md](../../../vera/sources.md)) | `https://raw.githubusercontent.com/naptha/tesseract.js/master/docs/local-installation.md` | master branch; page examples use tesseract.js v5.0.0 | 2026-11-21 |

Used for: the `langPath` setting points to local data files, one per language code. Source entries are kept in [knowledge/quill/sources.md](../../sources.md) for outside research done by Quill; this one was recorded by Vera.

### Open questions

1. **OPEN QUESTION (owner: Atlas):** "fast" or "best" English data, and the file size.
2. **OPEN QUESTION (owner: Natty):** which second language, if any, comes next.
