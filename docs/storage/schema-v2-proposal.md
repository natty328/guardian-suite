# Storage schema v2: saved assessment record

**PROPOSAL — decisions recorded, not implemented.** Owner: Nexus. Date: 2026-11-24 (updated after Natty's decisions the same day). No code, contract or inventory file has been changed. Nothing here is verified. Section 7 wording, the version allow-list, the `url-nonhttps-scheme` text, the safe/safety/fraud carve-out and the Q9 direction are now decided by Natty (decisions 7 and 10 to 15 below); the Q9 QR lines are DRAFT for the UX pass. Still open: the Option A condition (section 4, currently ESCALATE), a cipher-review pass and Forge's evidence. Implementation is not authorized.

**Implementation status (2026-11-24, Nexus, Wave 2):** schema v2 is **implemented, not run, not verified** in `public/js/storage/` and `public/js/contracts/storage.js`, following this document. D2 (Natty, quoted in the milestone record) authorizes the Option A destructive step within its limits, which resolves the section 4 condition. Choices made while implementing, none of which change what is stored: (1) `save(analysis, { scannedAt, appVersion })` rejects an analysis object with any top-level key other than `signs`, `urls`, `limitations`, `assessment`; unknown-key rejection on the record itself is in `validateRecord`; (2) the "5 minutes in the future" rule for `scannedAt` is applied on write only, so a later device-clock change cannot make a saved record unreadable (format and calendar checks apply on read); (3) `qr: unexamined` requires a non-null `qrKind` (the engine always sets it); (4) `list()` returns `{ items, skipped }` and scans all records, so unreadable ones are counted; (5) Q4 stays open: skipped records are counted only, never auto-deleted; (6) Q5: the appearance module is `public/js/storage/appearance.js`; (7) the "equals APP_VERSION" check compares the record with the `appVersion` the caller passed, because storage has no second copy of the constant. The inventory ([inventory.md](inventory.md)) is the current description of what is stored.

Basis: Natty's decisions of 2026-11-24 (saving stays opt-in; approved fields: unique assessment ID, scan timestamp, overall engine-defined assessment state, privacy-conscious summary from fixed approved descriptions, applicable finding identifiers, schema version; strict whitelist; no OCR text, images, filenames, extracted URLs, raw QR payloads, verbatim evidence or sensitive user-derived content; appearance preference separate in localStorage and kept across Reset; blocked-database recovery kept; empty-DB recreation after Reset allowed).

Engine files read (frozen, read-only): `public/js/contracts/analysis.js`, `public/js/analysis/assess.js`, `signs.js`, `index.js`, `rules.js` and `url.js` (ids only), `docs/architecture/analysis-engine.md`.

## Decisions (Natty, 2026-11-24)

Quoted from chat, with how this document applies each one.

1. "scannedAt means the time analysis completes." Applied in section 2 (field table, "How scannedAt is captured").
2. "Use guardian-suite.appearance." Applied in section 5; the old key name is replaced everywhere.
3. "Approve qr, qrKind, caveatCodes and appVersion only as controlled, non-sensitive metadata. No raw QR values or user-derived content may be persisted." Applied in section 2 ("Validation of the four metadata fields") and section 3.
4. "Migration Option A is approved only if inspection confirms that no meaningful user assessment records would be lost. Otherwise escalate." The inspection is in section 4. **Result: cannot confirm, so ESCALATE.** Option A is not implemented and stays conditional.
5. "Do not use localStorage.clear() for resetting scan data." Applied in section 6 and in the amendment at the end of `reset-design-proposal.md`.
6. "Use Reset app data as the user-facing label, with a confirmation explaining that saved scan data is deleted and appearance preferences are retained." Applied in section 6 (confirmation text is DRAFT for Natty).
7. "Present the proposed fixed summary descriptions for review." Section 7 is that table. Approved on 2026-11-24 with revisions (decision 10).
8. "Restrict appVersion to an approved list of application versions, including the current development version." Applied in section 2 (`appVersion` row and validation table), section 3 and section 8: a closed, frozen allow-list with strict equality replaces the regex pattern.
9. "Retain the approved Reset app data confirmation and appearance-preference behavior." Applied in sections 5 and 6, both marked "Approved by Natty 2026-11-24" with wording unchanged.
10. Fixed descriptions (quoted 2026-11-24): "I approve the proposed closed-list storage architecture and the general direction of the fixed descriptions, subject to the following wording revisions." The seven revised texts are quoted exactly in section 7 (W1, N1, U1, Strong result disclaimer, QR disclaimer, url-nonhttps-scheme, url-userinfo). Natty also wrote: "Nexus should confirm that these descriptions accurately represent their corresponding engine outputs and do not introduce unsupported interpretations. If any wording materially changes the meaning of the corresponding engine output, report it for review. These are stored assessment descriptions. Do not modify the frozen analysis engine. All remaining proposed descriptions are approved, subject to the existing privacy and accuracy requirements." The accuracy check is in section 7, "Accuracy and policy check (Nexus, 2026-11-24)". The engine is not modified.
11. Version (quoted 2026-11-24): "I approve 0.1.0 as the intended first functional ScamShield MVP release version. The approved version allow-list may include: 0.0.0-skeleton, 0.1.0. The application must only write its actual current version. Do not change the running application's version to 0.1.0 until the integration milestone has been completed and verified." Applied in section 2 (`appVersion`, validation table and rules), section 8 (tests 4 and 18) and Q8 (closed).
12. `url-nonhttps-scheme` (quoted 2026-11-24): "Use "The link does not use HTTPS." for the url-nonhttps-scheme description." Applied in section 7 (finding table and accuracy check). The text is exactly `The link does not use HTTPS.`
13. Policy carve-out (quoted 2026-11-24): "Approve narrowly scoped exceptions for the four previously reviewed disclaimer phrases containing safe, safety or fraud in a negated or limitation-explaining context. Do not permit unsupported assurances of safety or definitive declarations of fraud." Applied in section 7 (policy check), section 8 (test 19) and Q6. **Carve-out:** the only allowed occurrences of "safe", "safety" or "fraud" anywhere in stored or displayed assessment text are inside these four exact strings (exact, character-for-character match); any other occurrence fails.
    - W1: `One or more warning signs were identified. These are reasons to investigate further, not confirmation of fraud.`
    - N1: `No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe.`
    - Strong disclaimer: `This assessment reflects the severity of observed warning signs, not confirmation of fraud.`
    - QR disclaimer: `Reading a QR code does not verify its safety or legitimacy.`
14. Q9 (quoted 2026-11-24): "Q9: include an appropriate limitation for examined QR codes as well, distinguishing examined, unsupported and unexamined codes. Examination must not imply verification of safety." Applied in section 7 (QR status table, lines DRAFT) and Q9 (closed).
15. U1 voice (quoted 2026-11-24): "U1's voice inconsistency is nonblocking. Record it for the UX refinement pass if necessary." Recorded in section 7 ("UX refinement pass" note). U1 text unchanged.

## 1. Current state (v1) and what is now prohibited

Database `scamshield`, version 1 (`public/js/storage/db.js:20-22`), store `savedResults`, keyPath `id`, index `savedAt` (`db.js:26-29`). Record built by `buildRecord` (`public/js/storage/schema.js:51-62`); contract `public/js/contracts/storage.js:5-13`. The whitelist copies listed fields and silently drops any other property (`schema.js:1-5`, `buildRecord` builds a new object).

| v1 field | Defined at | Status under the new policy |
|---|---|---|
| `id` | schema.js:54, index.js:15-22 | Allowed (kept). |
| `savedAt` | schema.js:55, index.js:31 | Allowed in concept; becomes `scannedAt` (see section 2 and Q1). |
| `signs[].id` | schema.js:29 | Allowed, becomes `findingIds` (allow-list checked). |
| `signs[].category`, `.level` | schema.js:30-31 | Not approved. Derivable from the id at display time. Drop. |
| `signs[].explanation` | schema.js:32 | Not approved (engine free text). Drop. |
| `signs[].evidence` | schema.js:33 | **Prohibited** (verbatim user-derived text). |
| `signs[].source` | schema.js:34 | Not approved. Drop. |
| `urls[].raw/.scheme/.host/.path` | schema.js:41 | **Prohibited** (extracted URLs). |
| `ocrText` | schema.js:58 | **Prohibited** (raw OCR text). |
| `qrValues` | schema.js:59 | **Prohibited** (raw QR payloads). |
| `appVersion` | schema.js:60 | Allowed only as a value on the closed allow-list (section 2). |

Other current facts:
- The caller `public/js/app.js:165-170` passes `ocrText`, `qrValues`, `signs`, `urls` and `appVersion` (`APP_VERSION = '0.0.0-skeleton'`, app.js:16). It must be changed in the implementing task (Sage/Orion area, not Nexus).
- Save is currently disabled in the UI (`app.js:99-106`), so a normal user has no v1 records. Development or test browsers might (section 4).
- Read path `readRecord` (schema.js:70-77) re-runs `buildRecord`, so it validates shape only and passes the prohibited fields to the UI.
- The v1 comment at `index.js:1-4` and `inventory.md` section 5 say localStorage is not used; both change when the appearance preference is added.

## 2. Proposed v2 record

Strict whitelist: exactly these keys, nothing else. All values are enums, fixed-format strings, or arrays of enums. No field holds a string that came from the screenshot, the QR code or the engine's free text.

| Field | Type | Allowed values / format | Engine source | Why needed | Why non-sensitive |
|---|---|---|---|---|---|
| `id` | string | `crypto.randomUUID()` (lowercase UUID) or the existing 32-hex fallback (`index.js:15-22`). Regex `^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$` or `^[0-9a-f]{32}$`. | None (storage-generated) | Unique key; delete-one. | Random, derived from nothing. |
| `scannedAt` | string | UTC ISO 8601 from `Date.toISOString()`: `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$`, parses to a valid date, not more than 5 minutes in the future. | None (app clock, captured by the UI layer when analysis completes) | Approved field; lists newest first. | A timestamp reveals when the user checked something. Approved by Natty as the time analysis completes; shown to the user. |
| `assessmentState` | string enum | `strong` \| `closer` \| `none` \| `unable` | `assessment.state` (`assess.js:6-11`, fixed constants) mapped to a stable code | The "severity" Natty defined (overall state, not per finding). Storing a code instead of the display string keeps old records valid if wording changes. | Four fixed categories. |
| `summaryCode` | string enum | `S1` `S2` `S3` `S4` `S5` `S6` `S7` `W1` `N1` `U1` `U2` `U3` | `assessment.rule` (fixed code, `analysis.js:38`) | Key into the fixed-description table (section 7). The record never stores `assessment.summary`. | Fixed code; no input text. |
| `findingIds` | string[] | 0 to 25 items, unique, sorted, each in the allow-list below. | `signs[].id` (fixed rule ids, `analysis.js:18`) | Approved field: applicable findings. | Ids are rule names. The matched text (`evidence`) is not stored. |
| `schemaVersion` | integer | exactly `2` | None | Approved field; lets later versions recognise the shape. | Constant. |
| `qr` | string enum | `none` \| `undecoded` \| `unexamined` \| `examined` | `assessment.qr` (`analysis.js:42`, `assess.js:37-46`, fixed) | Preserves QR assessment status. Without it "No specific warning signs identified" could be misread as "the QR code was checked" (engine doc, QR handling). | Four fixed values. Says nothing about the QR content. |
| `qrKind` | string enum or `null` | `payment` \| `authenticator` \| `unsupported` \| `null`. Non-null only when `qr` is `unexamined` or `undecoded` (the engine sets it whenever a decoded payload was not examined, even if `undecoded` wins, `assess.js:44`). | `assessment.qrKind` (fixed) | Distinguishes "payment QR not assessed" from "unsupported format". | Fixed category, derived from the scheme only, no payload. |
| `caveatCodes` | string[] | 0 to 5 unique, sorted, from: `LANG_UNCONFIRMED` `PARTIAL_READ` `LOW_CONFIDENCE` `TRUNCATED` `ADDRESS_UNREADABLE` | `assessment.caveats` (**free text in the contract, but fixed literals in the code; no codes**, see open issue O1) | Preserves important limitations that change what a result means (U3 and "partly read" results). | Fixed list; never stores the engine string itself. |
| `appVersion` | string | Closed allow-list: exactly one entry of the frozen array in section 2 (`['0.0.0-skeleton', '0.1.0']`), and equal to the app's actual current `APP_VERSION`. | App constant (`app.js:16`, currently `'0.0.0-skeleton'`) | Compatibility with future engine/rule versions (the engine exposes no version, see O2). | Build label from an approved list; never user input. |

Count: 10 fields (the 6 Natty approved first, plus `qr`, `qrKind`, `caveatCodes`, `appVersion`, which Natty approved on 2026-11-24 only as controlled, non-sensitive metadata).

### How scannedAt is captured (no engine change)

The frozen engine returns no time (`analyze(extraction)` gives signs, urls and assessment only). So the time is taken by the UI layer, not by the engine and not by storage at save time:

- In `handleFiles` (`public/js/app.js:92-95`), immediately after `analyze(extraction)` returns and before the results are rendered, the app does `const analyzedAt = new Date().toISOString()` and keeps it with the result: `current = { extraction, analysis, analyzedAt }`. This is the moment analysis completes.
- The Save handler passes `analyzedAt` to the storage mapper: `toSavedAssessment(analysis, analyzedAt)`. Storage validates it (regex, valid date, not more than 5 minutes in the future) and rejects the save with `INVALID_RECORD` if it fails. It is never defaulted to the save time.
- A new scan or Clear drops `current`, so a stale time cannot be attached to another result.
- The time can be minutes before the user presses Save. That is intended; the saved list should label it "Checked" and not "Saved" (wording for Sage).
- The time comes from the device clock, so a wrong clock gives a wrong time. Storage cannot detect that beyond the future check.
- This needs a small change in Sage/Orion's `app.js`, not an engine change. Nexus does not edit it.

### Validation of the four metadata fields

The rule for all four: the value is never copied from input. It is either looked up from a frozen constant or compared by exact equality to a frozen constant, and anything else is rejected. Validation runs on write and again on read (section 3).

| Field | Closed set or fixed format | How it is checked | Why raw QR or user-derived content cannot enter |
|---|---|---|---|
| `qr` | Closed enum of 4: `none`, `undecoded`, `unexamined`, `examined`. | `Set.has` on a frozen set, strict string equality, no trimming, no case folding, non-strings rejected. | The engine sets it from a fixed branch (`assess.js:37-46`). Storage never reads `qrValues` or any QR item. A decoded string is not one of the 4 values, so it is rejected. |
| `qrKind` | Closed enum of 3 plus `null`: `payment`, `authenticator`, `unsupported`, `null`. | `Set.has` on a frozen set (or strict `=== null`). Cross-check: non-null only with `qr` of `unexamined` or `undecoded`. | The mapper reads only `assessment.qrKind`, a fixed category derived from the scheme. A scheme name or payload text is not in the set and is rejected. The value is never a decoded string. |
| `caveatCodes` | Array of at most 5 unique, sorted items from a closed enum of 5: `LANG_UNCONFIRMED`, `PARTIAL_READ`, `LOW_CONFIDENCE`, `TRUNCATED`, `ADDRESS_UNREADABLE`. | The mapper compares each engine caveat string by exact equality to the five known literals and emits only the code; an unmatched string is dropped, never stored. On write and read, each item is checked with `Set.has`; duplicates, wrong order or length over 5 are rejected. | The engine string is never stored, only a code chosen by storage. Caveat strings that could contain input (if the engine ever produced one) fail the equality test and are dropped. See O1. |
| `appVersion` | Closed allow-list: a frozen array in the storage module, `['0.0.0-skeleton', '0.1.0']` (approved by Natty 2026-11-24). | Strict equality (`===`) against each entry; no trimming, no case folding; non-strings rejected. Written by storage from the app constant passed by the caller (the app's actual current `APP_VERSION`), not from any form, file, OCR or QR value. On write the value must be on the list **and** equal `APP_VERSION`. On read the value must be on the list (an older record may carry an older allowed value). A value not on the list is rejected on write, and on read the record is treated as unreadable (section 3). | The value is a build constant fixed in code and the Save dialog has no input for it. Values such as a QR-like payload, a filename or `canary7` are not on the list and are rejected. |

Rules (Natty, 2026-11-24):
- A new released version is added to the list only with Natty's approval, as part of that release's change.
- `'0.1.0'` is on the list as the intended first functional MVP release version. Being on the list only makes it an accepted value; it is never written unless it is the app's actual current version.
- The application writes only its actual current `APP_VERSION`. Storage never picks a version from the list, never defaults one, and rejects a save whose `appVersion` differs from the `APP_VERSION` passed in.
- `APP_VERSION` stays `'0.0.0-skeleton'` until the integration milestone is completed and verified (by Forge's recorded evidence). Changing it to `'0.1.0'` is a separate step after that, in `app.js` (not Nexus's file) and not part of this proposal.

Additional guards for all four: unknown keys are rejected (section 3), so no extra property can carry data; the mapper has no code path that reads `ocr`, `qr.items`, `urls`, `evidence` or `summary`; and Forge's canary test (section 8, tests 1 to 4) checks the stored record for the canary strings.

The allow-list must be updated for each released version (with Natty's approval).

### Finding id allow-list (25, from the frozen engine)

`url-ip-host`, `url-punycode`, `url-userinfo`, `url-userinfo-lookalike`, `url-keyword-subdomain`, `url-lookalike-chars`, `url-many-subdomains`, `url-shortener`, `url-unusual-port`, `url-nonhttps-scheme`, `url-active-scheme`, `url-text-mismatch`, `url-qr-text-mismatch`, `urgency-time-limit`, `urgency-expiry`, `urgency-threat`, `cred-secret`, `cred-password-prompt`, `cred-account-details`, `pay-untraceable`, `pay-fee-request`, `impersonation-bank`, `impersonation-delivery`, `impersonation-government`, `impersonation-tech-support`.

Sources: `url.js:120-146`, `rules.js:54-149`, engine doc "Rules" table. Notes:
- URL rules can produce the same id once per link (`analysis.js:21`), so ids are de-duplicated. How many links triggered a rule is not stored.
- The per-sign `handover` flag is not stored; rule S7 in `summaryCode` already carries that meaning.
- The list is kept in a storage-owned frozen constant, checked by a Forge test against the engine's ids (so an engine change cannot silently drop findings).

### How the summary is built

The record stores only `summaryCode` (the engine's `assessment.rule`, one of 12 fixed codes). The displayed summary is looked up at render time in a fixed table owned by storage (section 7) from: `summaryCode`, plus the `qr`/`qrKind` line, plus `caveatCodes` descriptions, plus a fixed limitations note. It is never a copy of `assessment.summary`, `assessment.coverage`, `limitations` or `sign.explanation`, because those can embed gap strings, W1 driver text, counts such as "3 web address(es)", or QR status text assembled from input-dependent branches. Reading a code and looking up text also means a stored record cannot inject text into the page: if a record is edited in DevTools to a value outside the enum, validation rejects it.

Trade-off: if Natty later revises a description, old records display the new wording. That is intended (one place to correct wording).

### How a record is created (write path)

A storage-owned mapper `toSavedAssessment(analysisResult)` reads only `assessment.state`, `assessment.rule`, `assessment.qr`, `assessment.qrKind`, `assessment.caveats` (matched by exact string equality to the five fixed literals in `assess.js:60`, `index.js:131,135,150,154`; any unmatched string is dropped and never stored) and `signs[].id`. It never reads `evidence`, `evidenceParts`, `urls`, `summary`, OCR or QR data. `save()` takes this output only, so the Save dialog passes the analysis result and nothing else.

### Items the frozen engine does not expose as codes (no engine change proposed)

- Caveats and limitations: free-text strings only (O1).
- Engine/rules version: not exposed (O2).
- W1 "main driver" phrase: not exposed as a code. Not stored; the W1 description is generic.

## 3. Validation rules

On write (`buildRecord`) and again on read (`readRecord`):

1. Input must be a plain object. **Unknown key anywhere: reject with `INVALID_RECORD`** (changed from v1, which silently dropped extras). A regression that passes `ocrText` then fails loudly in tests instead of being dropped unseen. Keys are compared with `Object.keys` against the exact 10-name set; no prototype or inherited keys.
2. Required keys all present; no missing field is defaulted.
3. `id`, `scannedAt`: regex checks in section 2. Max length checks run before regex. `appVersion`: strict equality against the closed allow-list in section 2, and on write also equal to the app's actual `APP_VERSION`; a value not on the list (or, on write, not equal to `APP_VERSION`) is `INVALID_RECORD`, and on read a value not on the list is an unreadable record.
4. Enums (`assessmentState`, `summaryCode`, `qr`, `qrKind`, each `caveatCodes` item): compared with `Set.has` against frozen constants. No coercion; a non-string is rejected.
5. `findingIds`: must be an array, length at most 25, each item a string present in the frozen 25-item allow-list, no duplicates, sorted. An id not on the list is rejected; the record is not stored with it removed.
6. `schemaVersion` must be the integer 2.
7. Cross-checks (catch bugs and tampering): `summaryCode` agrees with `assessmentState` (`S*` = strong, `W1` = closer, `N1` = none, `U*` = unable); `findingIds` is non-empty exactly for strong and closer; `qrKind` is null unless `qr` is `unexamined` or `undecoded`; `qr: none` or `examined` is never combined with a non-null `qrKind`.
8. Total serialized size is naturally small (under about 1.5 KB); no free-text field exists to bound.

Rejected records:
- On save: nothing is written; error `INVALID_RECORD` with the existing fixed message. No record content appears in any message (`errors.js:2`).
- On read/list: the record is skipped (not shown, not passed to the UI), as today. Because it can still contain prohibited fields on disk, list() also returns a count of skipped records so the UI can say "N saved items could not be read" with a way to delete (Q4: whether to auto-delete them).

## 4. Migration and legacy records

Current: database `scamshield`, version 1, `MIGRATIONS` has only step 1 (`db.js:25-30`). `readRecord` would fail every v1 record under the v2 rules (unknown keys), so v1 records would become invisible but would stay on disk with prohibited data. That is the "hide, don't remove" outcome Natty ruled out, so a migration is required.

Can v1 records exist? The Save button is disabled in the current build (`app.js:99-106`), so ordinary users have none. A development or test browser that ran an earlier skeleton build may have some. This cannot be checked from here (untested); no browser was inspected.

A v1 record cannot be converted faithfully: it has no assessment state or rule code (the engine's `assessment` field was never stored), so `assessmentState`, `summaryCode`, `qr` cannot be derived reliably.

| Option | What it does | Destructive? | Notes |
|---|---|---|---|
| A. Bump to version 2; in `MIGRATIONS[2]` delete store `savedResults` and recreate it with the v2 index (`scannedAt`). | Removes every v1 record in one versionchange transaction (atomic: if it aborts, v1 data stays and the upgrade is retried). | **DESTRUCTIVE** (deletes any v1 saved results). Needs Natty's approval. | Simple, one code path, nothing prohibited survives. A fresh install runs step 1 then step 2, harmless. |
| B. Bump to version 2; keep the store and each record's `id`/`savedAt`, rewrite it to v2 using `findingIds` from `signs[].id` and `assessmentState: 'unable'`-style placeholder. | Keeps ids/dates and finding ids; drops the rest. | **DESTRUCTIVE** (drops fields, and invents a state the engine never gave). Needs approval. | Not recommended: a made-up state would present a false assessment. A new `legacy` state would need its own approval. |
| C. New database name `scamshield-v2`; leave `scamshield` untouched. | Non-destructive at first. | Not destructive by itself, but leaves prohibited data on disk, which defeats the purpose. A later delete of the old DB is **DESTRUCTIVE** and needs approval. | Reset would have to delete both names. Not recommended. |
| D. Do nothing; hide v1 records in the UI. | None. | Not destructive. | **Rejected by Natty's decision** (prohibited data would remain on disk). |

### Option A condition: inspection (2026-11-24, code and existing evidence only)

Natty approved Option A "only if inspection confirms that no meaningful user assessment records would be lost. Otherwise escalate." Method: read code and Forge's recorded evidence. No browser was opened and no test was run.

**Is Save reachable in the UI today? No.**
- `public/index.html:58` renders `<button id="save-btn" ... disabled>`; the hint at line 61 says "Saving will be available once scam analysis is added."
- `public/js/app.js:101` (after a successful scan) and `app.js:106` (after an error) set `saveBtn.disabled = true`; `app.js:60` and `app.js:200` do too. No line sets it to `false`. The click handler (`app.js:196`) is also guarded by `if (current)`.

**Code paths that can write a record.** Only `storage.save()` (`public/js/storage/index.js`, called at `app.js:165`) writes to `savedResults`. Its single caller is the Save dialog `run` callback, reachable only from the disabled button. A user could re-enable the button by editing the page in DevTools, or call the module from the console; neither happens in normal use.

**Which Forge runs wrote records, and in what profiles.** Only runs that called the storage module directly, never the UI:
- `docs/status/2026-11-21-mvp-ui-storage-verification.md`: C5a/C5c/C5d/C5e/C6a saved records through the module (lines 50-54, 216-281, 303-306). Profile stated at line 14 ("fresh profile per run") and line 94 (`.../run3/profile`). Final state after C6a: 0 records (line 306).
- `docs/status/2026-11-22-tier1-verification-evidence.md`: re-run of the same checks (lines 959, 1129-1136; raw dump after reset shows count 0 at line 1171); fresh `--user-data-dir` per line 20. Real scans left 0 records (T1-B02, lines 89, 773-774).
- Other 2026-11-22 and 2026-11-24 runs (OCR, OpenCV, analysis-engine) report Save disabled and an empty store (for example `ocr-local-smoke-test.md:24, 79`; `ocr-lifecycle-reverification.md:123, 316`; `opencv-local-smoke-test.md:511`). Their records were synthetic anyway. All used fresh profiles per their ENV lines.
- Test records were synthetic strings (for example `"ocrText":"extra-fields-record"`, line 270). No real user data was involved.

**Conclusion: (b) cannot confirm. ESCALATE.** The evidence strongly suggests no meaningful records exist, but the condition says "confirms", and these gaps remain:
1. **Natty's own browser profile was not inspected.** If Natty opened the app in a regular browser at the same origin (same scheme, host and port), a `scamshield` v1 database could hold records. Code and Forge's throwaway profiles cannot show that.
2. **Earlier builds are not reconstructable.** `public/` is untracked in git (`?? public/`), so the history of when Save was enabled is not available. The 2026-11-21 evidence says Save was reachable once extraction returned `complete` (line 74), which the stub never did; I could not confirm that no intermediate build let it through.
3. **DevTools or console use** could have enabled the button or called `save()`. Not detectable from code.
4. Other origins (other ports, `file://`, a Netlify deploy) have separate databases; none were inspected. No deploy has been recorded, as far as the status files show.
5. "Meaningful" is a judgment: v1 records hold no assessment state or rule code (section 4), so even a surviving v1 record could not show an honest assessment. That is a reason Option A loses little, but it is for Natty to weigh, not for Nexus to decide.

Ways to close the gap (Natty's choice): open the app in the browser(s) Natty has used, DevTools, Application, IndexedDB, and check whether `scamshield` > `savedResults` has any entries (or none); or tell Orion explicitly that any v1 records may be deleted. Until then the implementing task must not include the destructive step. Nothing was deleted or changed in this inspection.

**Recommendation: Option A, subject to the condition above.** Given Save is disabled, it most likely deletes nothing; where something exists it is data the policy now forbids keeping and cannot be converted honestly. It is **destructive, so it still needs the condition resolved** before it is written. Failure handling: if the upgrade aborts (`ABORTED`) or is blocked by another tab holding v1 open (`BLOCKED`, existing `db.js:103-107` behavior), saving and listing report the existing fixed errors and analysis continues to work; Reset still deletes the database. A user of an older tab gets `versionchange` and that tab closes its connection (`db.js:89-95`), as now. A database from a newer version maps to the existing `VersionError` message (`errors.js:38-40`).

## 5. Appearance preference (localStorage)

Approved by Natty 2026-11-24 (behavior below, wording unchanged).

| Item | Proposal |
|---|---|
| Key | `guardian-suite.appearance` |
| Value | exactly `light`, `dark` or `system`; nothing else is written |
| Default (key absent) | `system` (follow `prefers-color-scheme`) |
| Invalid value found | Treated as `system` for this page load and the bad key is removed (best effort, errors ignored). No error shown. |
| Storage blocked or throws (private mode, `SecurityError`) | Preference works for the current page only (in memory), falls back to `system` next load. No error dialog; it is cosmetic. |
| Reset scan data | Does **not** touch this key. `resetAppData()` deletes only the IndexedDB database. |
| Other use | None. No image, OCR or assessment data, no identifiers. |

Conflicts to flag:
- `docs/storage/reset-design-proposal.md` section 3 plans `localStorage.clear()` in a whole-origin reset. Natty decided: "Do not use localStorage.clear() for resetting scan data." Any future reset must delete only named scan-data stores and keep this key. An amendment to that effect is appended to that file (nothing else in it changed).
- Name check: the key is `guardian-suite.appearance`, shared by the suite rather than ScamShield alone. The inventory must list it with owner, values and how to delete it (browser site settings, or a future explicit "reset appearance" control, which is not proposed here).
- Inventory section 5 ("localStorage: not used") and the `index.js` header comment must be updated by the implementing task, not now.
- Reading the preference is Sage's UI code; Nexus owns the key, the allowed values and the inventory entry. Whether the module lives in `public/js/storage/` is Q5.

## 6. Reset, delete-one and blocked recovery

All kept as today (`index.js:64-117`, `db.js`):
- **Delete one:** `deleteOne(id)` removes one record in one transaction; `NOT_FOUND` if absent. Also works for a record that fails read validation (it needs only the key).
- **Reset app data:** the user-facing label is exactly "Reset app data" (Natty's decision). `resetAppData()` closes this tab's connection, then `deleteDatabase('scamshield')`. It deletes only the `scamshield` database plus any app keys later listed in the inventory as scan data. It **never calls `localStorage.clear()`** (or `sessionStorage.clear()` or enumerate-and-clear of the origin), and it does not touch `guardian-suite.appearance`. Natty's wording: "Do not use localStorage.clear() for resetting scan data." Because the label says "app data" while the appearance preference is kept, the confirmation must say so plainly.
- **Reset confirmation text (Approved by Natty 2026-11-24; Sage places it in the dialog):**
  - Title: "Reset app data?"
  - Body: "This permanently deletes all saved scan data stored by this app in this browser, including every saved result. Your appearance setting (light, dark or system) is kept. This cannot be undone. It does not affect anything outside this browser."
  - Buttons: "Reset app data" (confirm) and "Cancel".
  - Result lines: success "Saved scan data was deleted. Your appearance setting was kept."; blocked "Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet."
  - Limit note shown with it or in help text: "Your browser may keep traces outside the app's control; browser site settings can clear more."
- **Blocked recovery:** `BLOCKED` from `onblocked`; the deletion stays pending until other tabs close (they receive `versionchange` and close). The UI must not say "deleted" on `BLOCKED`. Unchanged. Same for a blocked v2 upgrade.
- **C6a (empty DB recreation):** after Reset, the next `openDb()` (for example `refreshSaved()` right after reset, `app.js:189-190`) recreates an empty v2 database. Accepted by Natty. Inventory should say a database may exist but be empty.
- Limits as in inventory section 3 (no forensic-grade erasure; browser-level controls clear it too).

## 7. Fixed-description lookup (Approved by Natty 2026-11-24, with the revisions above)

> **Approved by Natty 2026-11-24 (with the revisions above).** The seven texts revised by Natty (W1, N1, U1, Strong result disclaimer, QR disclaimer, `url-nonhttps-scheme`, `url-userinfo`) are copied exactly from his message, including punctuation and capitalization; do not reword them. Natty also approved all remaining proposed descriptions, subject to the existing privacy and accuracy requirements. The main table is the 12 summary codes; state labels, QR lines, caveats, limitations note and findings follow. Plain language, signs not verdicts. Four approved texts contain "fraud", "safe" or "safety" only in negated form and are covered by Natty's narrow carve-out (decision 13); see "Accuracy and policy check" at the end of this section.

Owned by storage as a frozen table; looked up by code only. The first group re-uses engine meaning but is written independently so no engine free text is copied. These are stored assessment descriptions; the frozen analysis engine is not modified.

**State labels** (the engine's four fixed labels, `assess.js:6-11`; DRAFT mapping):
`strong` = "Strong warning signs" / `closer` = "Worth a closer look" / `none` = "No specific warning signs identified" / `unable` = "Unable to assess".

**Summary by `summaryCode`:**

| Code | DRAFT description |
|---|---|
| S1 | A request for sensitive information or payment appeared together with a link that has unusual features. |
| S2 | A request for payment by a hard-to-reverse method appeared together with pressure or a link that has unusual features. |
| S3 | A link with a very unusual form appeared together with other warning signs. |
| S4 | A request for a password, code or similar secret appeared together with pressure and a claim to be from an organization. |
| S5 | A request for a password, code or similar secret appeared together with a threat or a demand to act right away. |
| S6 | A request to pay a fee appeared together with a link that has unusual features and either a time limit or a claim to be from an organization. |
| S7 | The text appeared to ask for a password, PIN or verification code to be handed to another person. |
| W1 | One or more warning signs were identified. These are reasons to investigate further, not confirmation of fraud. |
| N1 | No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe. |
| U1 | We couldn't read or assess the screenshot. This does not establish whether the message contains warning signs. |
| U2 | English could not be confirmed for the text, so nothing was assessed. This is not a finding that the message has no warning signs. |
| U3 | The input was not fully read or checked, so nothing was assessed. This is not a finding that the message has no warning signs. |

Appended to every Strong, as the engine does: "This assessment reflects the severity of observed warning signs, not confirmation of fraud." Appended to every U1 to U3: "Check independently through an official channel you already know before sharing sensitive information."

**QR status** (`qr`, `qrKind`):

**DRAFT per Natty's Q9 direction — for confirmation in the UX pass.** The `examined` line is new; the other lines are unchanged from the earlier draft.

| Value | DRAFT line |
|---|---|
| `none` | (no line; no QR code was present) |
| `examined` | "Web addresses read from a QR code were checked as text for the same warning signs as links in the text. This does not verify where they lead." |
| `undecoded` (any `qrKind`; undecoded wins) | "A QR code could not be read." |
| `unexamined` + `payment` | "A payment QR code was detected and not assessed." |
| `unexamined` + `authenticator` | "An authenticator QR code was detected and not assessed." |
| `unexamined` + `unsupported` | "A QR code was read, but its format is not supported, so it was not assessed." |

Shared note (approved QR disclaimer, exact): "Reading a QR code does not verify its safety or legitimacy." Shown with `undecoded` and `unexamined`. For `examined` the line above carries its own limitation ("does not verify where they lead"), so the shared note is not added, to avoid saying the same thing twice. Whether to show both for `examined` is a UX-pass choice.

Engine check (read-only, `assess.js:32, 43`; `analysis-engine.md`): `examined` means decoded QR payloads that were web addresses and were run through the URL rules as text. Nothing is opened or fetched. Hence "checked as text", plural "addresses" (a QR can yield more than one), and no wording of "scanned", "checked the site" or "looks fine". "The same warning signs as links in the text" is accurate: the same URL rules apply, and the QR-only rule `url-qr-text-mismatch` is also part of the check. An `examined` result with no QR finding still means only "no warning signs found by these rules", never "verified". The `unexamined`/`unsupported` line says "not assessed", which keeps the three non-examined states distinct from `examined`.

**Caveats** (`caveatCodes`):

| Code | DRAFT description |
|---|---|
| LANG_UNCONFIRMED | English could not be confirmed, and the rules read English only. |
| PARTIAL_READ | The screenshot was only partly read. |
| LOW_CONFIDENCE | Text recognition was uncertain, so words may have been misread. |
| TRUNCATED | Only the first part of a long input was checked. |
| ADDRESS_UNREADABLE | Some web addresses could not be inspected. |

**Fixed limitations note** (shown with every saved assessment, not stored per record): "This check looks only for certain common warning signs, in English text. It cannot confirm who sent a message or whether a link or QR code is genuine, and it can miss signs or point out genuine messages."

**Finding descriptions** (25, DRAFT; short, no evidence text):

| Id | DRAFT |
|---|---|
| url-ip-host | A link uses a numeric address instead of a name. |
| url-punycode | A link uses an encoded form of an international name. |
| url-userinfo | The link contains extra information before the website's address, which may make its destination harder to recognize. |
| url-userinfo-lookalike | A link has extra text before the site name that itself looks like a site name. |
| url-keyword-subdomain | A link's name contains several account-type words. |
| url-lookalike-chars | A link's name uses digits in place of letters. |
| url-many-subdomains | A link has many name parts before its main site. |
| url-shortener | A link uses a link-shortening service. |
| url-unusual-port | A link names an unusual connection port. |
| url-nonhttps-scheme | The link does not use HTTPS. |
| url-active-scheme | A link uses a form that can run code or open local content. |
| url-text-mismatch | The text shown for a link names a different site than its destination. |
| url-qr-text-mismatch | A QR code address differs from the addresses written in the text. |
| urgency-time-limit | The text pushes for immediate action. |
| urgency-expiry | The text mentions a time limit or expiry. |
| urgency-threat | The text warns of a lock, suspension or penalty. |
| cred-secret | The text appears to ask for a password, PIN, code or similar secret. |
| cred-password-prompt | The text asks to confirm, enter or update a password or PIN. |
| cred-account-details | The text asks for bank, account or login details. |
| pay-untraceable | The text asks for payment by gift card, cryptocurrency or transfer. |
| pay-fee-request | The text mentions a fee, fine or unpaid balance. |
| impersonation-bank | The text refers to a bank. |
| impersonation-delivery | The text refers to a delivery service. |
| impersonation-government | The text refers to a government body. |
| impersonation-tech-support | The text refers to technical support. |

Note: the impersonation entries are deliberately weak ("refers to"), because the engine only reports them next to another sign and does not establish who sent anything.

### Accuracy and policy check (Nexus, 2026-11-24)

Method: read-only comparison of the seven revised texts with the frozen engine (`public/js/analysis/assess.js`, `url.js`, `index.js`, `docs/architecture/analysis-engine.md`). Nothing was run; the engine was not changed. This is Nexus's reading, not verification.

**Accuracy (engine output or condition, accurate or not, change in meaning)**

| Text | Engine output / condition | Result |
|---|---|---|
| W1 | Rule W1, `assess.js:105`: "One or more warning signs were found. The main one: ... The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion." W1 can arise from minor signs only (`assess.js:129`). | **Accurate, no material change.** "Reasons to investigate further" matches "a reason to check". Dropped on purpose: the driver phrase (O3) and "not the strongest combination". "Not confirmation of fraud" is narrower than "not a conclusion" but consistent with it. |
| N1 | Rule N1, `assess.js:114`: no signs, no gaps, English supported. Engine: "No specific warning signs were identified [in the text] by these rules ... This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful." | **Accurate, no material change.** "Some warning signs may not be recognized" matches the rules' limited coverage (`coverage`, limitations note). "By this check" for "by these rules" is the same meaning. The engine's "in the text" qualifier (QR not examined) is carried by the separate QR line, which must still be shown with N1. |
| U1 | Rule U1 via `unable()` (`index.js:38-39`, `assess.js:132-136`). Three triggers: (1) any exception inside `analyze` (`index.js:50`); (2) extraction missing, not an object, or `status === 'failed'` (`index.js:56`); (3) extraction ran but no usable text and no QR content (`index.js:82`). | **Accurate, no material change.** (a) U1 is not only for unreadable images: it also covers an internal analysis failure (1) and a screenshot that was read but held no usable text (3). "Couldn't read or assess" fits all three because "or assess" covers (1) and (3); "read" is loose for (3), which is a nuance, not a change of meaning. The second sentence is true for all three: nothing was assessed, so no statement about warning signs follows. U2 and U3 are separate codes (English not confirmed; partial read) and keep their own draft text. |
| Strong disclaimer | `STRONG_NOTE`, `assess.js:28`: "This rates the severity of the signs observed in the text, not certainty about the sender or the content." Appended to S1 to S7. | **Accurate, minor narrowing, no material change.** "Severity of observed warning signs" matches. "Not confirmation of fraud" covers one half of "not certainty about the sender or the content" (a Strong rating is not a confirmation) and does not mention "in the text" or the sender. It does not contradict the engine or add an unsupported claim. Flagged only so Natty knows the "sender or content" wording is no longer shown. |
| QR disclaimer | `QR_CAVEAT_UNEXAMINED`, `assess.js:19`: "Decoding only reads the content; it does not assess it, and neither step verifies it. To verify a QR code, check independently through an official channel." Also `qrStatus` lines for undecoded/unexamined QR. | **Accurate, no material change.** "Does not verify its safety or legitimacy" is a plain restatement of "neither step verifies it". It is a general statement, so it stays true for an examined QR too. Shown with `undecoded` and `unexamined`; `examined` gets its own limitation line (decision 14, Q9). |
| url-nonhttps-scheme | `url.js:179-183`, `SPEC.http` (`url.js:138`, minor) and `SPEC.otherScheme` (`url.js:140`, notable). Fires only when the link is written with a scheme and the scheme is not `https` and not in `ACTIVE_SCHEMES` (`javascript`, `data`, `vbscript`, `file`; those give `url-active-scheme`). Scheme-less links never fire it. Triggering schemes: `http`, plus any other parseable scheme, for example `ftp`, `ftps`, `sftp`, `ws`, `wss` (`url.js:20`). | **Superseded by Natty's decision 12 (2026-11-24): the text is now exactly "The link does not use HTTPS."** That is accurate for every trigger (`http`, `ftp`, `ftps`, `sftp`, `ws`, `wss` and other parseable non-https schemes) and states only the fact, with no protection explanation, so the earlier concern (a clause beyond the engine, looser for non-http schemes) no longer applies. It does not carry the engine's "this alone does not say who runs the site"; that is a nuance, not a change of meaning. |
| url-userinfo | `url.js:186-188`, `SPEC.userinfo` (`url.js:124`, notable). Fires when the parsed URL has a non-empty `username` or `password` (text before the `@`, including `user:password@`), and the userinfo does not look like a domain. If it does look like a domain, `url-userinfo-lookalike` fires instead (`url.js:188`). Scheme-less link-shaped text with an `@` is also parsed (`url.js:64-71`). A plain email address is ignored. | **Accurate, no material change.** The rule fires specifically on text before the `@`. "Extra information before the website's address" covers a username, a password, or look-alike text, and "may make its destination harder to recognize" matches the engine ("a familiar-looking name can be placed in front of a different destination"). This text applies to `url-userinfo` only; `url-userinfo-lookalike` keeps its own approved description. |

No text materially changes the meaning of its engine output. Remaining note (not blocking): the Strong disclaimer narrowing. The url-nonhttps-scheme and Q9 items are resolved (decisions 12 and 14).

**Policy check (report only; Natty's wording is unchanged)**

CLAUDE.md: "Never describe a result as 'safe' or 'fraud'." Handoff criterion A8: "No UI string says 'safe', 'fraud' or 'scam confirmed' ... finds no affirmative 'safe'".

| Text | Word | Negation, not a verdict? |
|---|---|---|
| W1 | "fraud" in "not confirmation of fraud" | Yes. It says the result is not a confirmation; it does not call anything fraud. |
| N1 | "safe" in "does not establish that the message is safe" | Yes. It denies a safe verdict; it does not give one. |
| Strong disclaimer | "fraud" in "not confirmation of fraud" | Yes. It says the rating is not a confirmation. |
| QR disclaimer | "safety" in "does not verify its safety or legitimacy" | Yes. It says reading does not verify; no verdict. |

- All four are negations, not verdicts, in the sense of CLAUDE.md. The engine already uses the same pattern (`assess.js:48, 114`: "not a conclusion about safety").
- **Carve-out APPROVED by Natty 2026-11-24 (decision 13), narrowly scoped.** The only allowed occurrences of "safe", "safety" or "fraud" in stored or displayed assessment text are inside these four exact strings, matched character for character:
  1. W1: `One or more warning signs were identified. These are reasons to investigate further, not confirmation of fraud.`
  2. N1: `No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe.`
  3. Strong disclaimer: `This assessment reflects the severity of observed warning signs, not confirmation of fraud.`
  4. QR disclaimer: `Reading a QR code does not verify its safety or legitimacy.`
- Any other occurrence fails, including a near-copy or a reworded version of these four, and any unsupported assurance of safety or definitive declaration of fraud (for example "safe", "not a scam", "fraud detected", "this is fraud"). The carve-out is not a general permission for the words. A8's literal wording and Forge's word search must apply it as an exact-match allow-list; Nexus does not edit A8.
- Section 7's earlier draft sentence "None of it says safe or fraud" is removed because it is no longer true; the former "scam confirmed" wording still does not appear. The Q9 `examined` line and the new `url-nonhttps-scheme` text contain none of the three words.

**UX refinement pass (note, nonblocking).** U1 is the only text in the first person ("We couldn't"); the other approved texts are impersonal. Natty (decision 15): nonblocking, recorded for the UX refinement pass if necessary. U1 stays exactly as approved. The Q9 QR lines (examined, undecoded, unexamined) are also DRAFT for confirmation in that pass.

## 8. Forge test list

Synthetic data only. Canary strings (fictional): PIN `PIN 482913`, password `Passw0rd-Example-77`, URL `https://login.example.test/verify?t=canary-url-91`, filename `canary-statement-2099.png`, QR payload `otpauth://totp/Example:canary-qr-55?secret=EXAMPLECANARY`, OCR phrase `canary-ocr-phrase-203`.

1. **Save a record:** run analysis on a synthetic extraction containing all canaries, save, assert stored record has exactly the 10 keys and each value matches its format/enum.
2. **Prohibited data absent:** open every IndexedDB database from `indexedDB.databases()` (all stores, all records, keys and index data via `getAll`/cursor), serialize, and assert none of the canaries (nor fragments such as `482913`, `Passw0rd`, `example.test`, `canary-`, `otpauth`, `.png`) appears. Repeat for `localStorage` and `sessionStorage` (all keys and values), and list `caches.keys()` (expect none from us). Include the storage key names.
3. **Unknown-field rejection:** call `save()` with an extra `ocrText`, `evidence`, `fileName` key; assert `INVALID_RECORD` and the store is still empty. `urls` is one of the engine's four top-level result keys, so `save()` accepts it on the analysis object and never stores it; assert it never appears in the stored record, and that `validateRecord` rejects `urls` as a key of the stored record itself. (Corrected 2026-11-24, see the note after test 20.)
4. **Enum/allow-list rejection:** bad `assessmentState`, `summaryCode`, `qr`, `qrKind`, an unknown or duplicated finding id, 26 ids, a non-string id, wrong `schemaVersion`, bad `scannedAt`/`id` formats, `appVersion` values not on the allow-list (note `'0.1.0'` is an allowed value, so it is tested separately in test 18), and the cross-check cases (state/code mismatch, findings with `N1`, `qrKind` with `none`); assert each rejected and nothing stored. For `appVersion`, expect rejection of every value not on the list, including `0.0.0-SKELETON`, a QR-like payload (`otpauth://totp/Example:canary-qr-55?secret=EXAMPLECANARY`), a filename (`canary-statement-2099.png`) and `canary7`, both on write and on read.
5. **Mapper:** feed engine outputs for the fixture groups (strong, W1, N1, U1 to U3, payment/authenticator/unsupported/undecoded QR); assert the mapped record never contains any string from `summary`, `coverage`, `evidence`, `urls` or `limitations`, and that every caveat string the engine can emit maps to a code or is dropped.
6. **Engine drift guard:** assert the 25 allow-listed ids equal the set of ids the engine emits (collected across all fixtures and from the source constants), and that the 12 summary codes and 4 states match `assess.js`.
7. **Retrieval after refresh:** save, reload the page, `list()` returns the record with the same fields; the rendered description comes from the fixed table; tampered record (value edited via DevTools or direct IDB write) is skipped and counted, not rendered.
8. **Fixed-text rendering:** the saved view shows no text outside the lookup table; rendering uses `textContent`; a record with a hostile string in any field is rejected rather than shown.
9. **Delete one:** save two, delete one, assert the other remains and the deleted id is gone from IndexedDB; deleting an unknown id gives `NOT_FOUND`.
10. **Reset:** save records, run Reset, assert the `scamshield` database is gone from `indexedDB.databases()`; reopening via the app creates an empty database (C6a) with zero records.
11. **Blocked reset:** keep a second page connected that ignores `versionchange`; assert `BLOCKED`, UI wording says not yet deleted; close the second page and assert the deletion finishes.
12. **Appearance persistence:** set `dark`, reload (still `dark`), run Reset, reload (still `dark`); check `guardian-suite.appearance` is the only localStorage key and holds only an allowed value.
13. **Appearance invalid/blocked:** write `purple` into the key, reload, assert `system` behavior and the key removed; stub `localStorage` to throw, assert the page works and shows no error.
14. **Migration (only if Option A is approved):** create a v1 database seeded with a synthetic v1 record (including canary `ocrText`/`qrValues`/`urls`), open the v2 app, assert version is 2, the store is empty, no canary remains anywhere; seed an abort (stub) and assert prior state and `ABORTED` handling; hold v1 open in another page and assert `BLOCKED` then success after it closes.
15. **Failure handling:** `indexedDB` missing/throwing, quota error on `add`, damaged DB; assert analysis still runs and errors use the fixed messages with no saved content.
16. **No network:** assert zero third-party requests during save, list, delete and reset.
17. Run in Chrome and Edge desktop (the stated MVP targets); record exact commands and output in `docs/status/`.
18. **appVersion rules (Natty, 2026-11-24):** (a) a record with `appVersion: '0.1.0'` is accepted by validation as an allowed value (on read, and on write when the app is built with `APP_VERSION` `'0.1.0'`); (b) a record with `'0.0.0-skeleton'` is accepted likewise; (c) the value written by a save equals the `APP_VERSION` the app passed in, in both a `'0.0.0-skeleton'` build and a `'0.1.0'` build; (d) in a `'0.0.0-skeleton'` build, the app never passes `'0.1.0'` (or any value other than its own current `APP_VERSION`) to `save()`. This holds at app level. At the storage module, `save()` enforces only the allow-list, so a skeleton-build call that passes `'0.1.0'` is accepted (it is an allowed value); storage has no copy of `APP_VERSION` (see `schema.js`, review F1 and implementation note 7). (Corrected 2026-11-24, see the note after test 20.) (e) values not on the list stay rejected (test 4); (f) the shipped `APP_VERSION` constant is `'0.0.0-skeleton'` until the integration milestone is verified, so a pre-integration build never writes `'0.1.0'`.
19. **Fixed-text exactness:** the lookup table strings for W1, N1, U1, the Strong disclaimer, the QR disclaimer, `url-nonhttps-scheme` and `url-userinfo` equal Natty's quoted text character for character (including the apostrophe in "couldn't" and the straight quotes used here). `url-nonhttps-scheme` must equal `The link does not use HTTPS.` exactly.
20. **Word search with exact-match carve-out (Natty, 2026-11-24):** search every stored description, state label, QR line, caveat, limitations note and finding description (and the rendered saved view) for "safe", "safety" and "fraud" (case-insensitive, including inside longer words). The search must allow exactly four strings (exact match, character for character): the W1 text, the N1 text, the Strong disclaimer and the QR disclaimer as listed in section 7. Fail on any other occurrence, including a modified copy of one of the four, and on any occurrence outside those strings. Add a negative check: a table with an altered W1 (for example "not fraud") or an extra "safe" in any other row must fail. Also assert the Q9 QR lines are present for `examined`, `undecoded` and each `unexamined` kind, and that no QR line contains "verified" or "safe" outside the QR disclaimer.

**Note, 2026-11-24 (Quill, wording correction approved by Natty in his fourth decision set).** Tests 3 and 18(d) were reworded to match what the code does. Source: Forge's observations O3 (test 3) and O2 (test 18(d)) in [docs/status/2026-11-24-storage-v2-runtime-verification.md](../status/2026-11-24-storage-v2-runtime-verification.md), section 7.3, with checks T3b, T3c (both PASS) and T18f (PASS) and T18d-module (INCONCLUSIVE). Old wording of test 3: "call `save()` with an extra `ocrText`, `evidence`, `urls`, `fileName` key; assert `INVALID_RECORD`". Old wording of 18(d): "in a `'0.0.0-skeleton'` build, a save whose `appVersion` is `'0.1.0'` ... is rejected with `INVALID_RECORD` and nothing is stored". Only the wording changed; no storage code, allow-list or approved decision was changed. A storage-side guard for 18(d) would be a code change and would need its own review; it is not proposed here. Other sections are unchanged.

Not tested by anyone yet: everything above is a plan. (Original line, left as written. Forge has since recorded runtime results for most of these tests: see the evidence file above. Test 17 (Edge) was NOTRUN.)

## 9. Open questions and issues

**Q4 decision (2026-11-24).** Status note added by Quill; the Q4 bullet below is left as originally written. Natty decided Q4 in chat (quoted exactly, as relayed by Orion):

> 3. Storage Q4 — Unreadable records
> Option A is approved for the MVP.
> Unreadable records must be excluded from displayed assessment history, counted accurately and disclosed to the user. Reset app data may remain the only interface mechanism for removing them.
> Clearly explain that Reset removes both readable and unreadable saved assessments while preserving the appearance preference.
> Do not introduce a separate deletion path during this milestone. Do not automatically delete unreadable records.
> This is an intentional, temporary MVP limitation to avoid additional schema and storage edge cases, UI confirmation states, privacy wording reviews and expanded testing during the current integration milestone.
> Full-release requirement: Option B is mandatory before Guardian Suite's full product release. Users must be able to explicitly remove unreadable records without sacrificing valid saved assessments.
> This is a non-negotiable future release requirement, not an optional enhancement. Requiring users to delete valid assessments to remove a corrupted record is inconsistent with our principles of user autonomy and transparent control over personal data.
> Option C, automatic deletion without explicit consent, is rejected.
> Quill should record this decision. Nexus should retain the current MVP implementation, and Forge should verify its behavior within the existing storage test plan.

Q4 status: Option A approved for the MVP (skip and count). Option B mandatory before full release. Option C rejected. Not tested by anyone yet.

Needs Natty's decision:
- **Q1 scannedAt:** DECIDED (time analysis completes; captured by the UI layer, section 2). Remaining: Sage/Orion must make the small `app.js` change, and the saved list should say "Checked", not "Saved".
- **Q2 Migration:** Option A approved only if inspection confirms no meaningful user assessment records would be lost. Inspection (section 4) could not confirm, so **ESCALATE**: Natty to check his own browser profile(s), or to state explicitly that any v1 records may be deleted.
- **Q3 Additional fields:** DECIDED (approved as controlled, non-sensitive metadata; validation in section 2). `appVersion` is a closed allow-list (Natty, 2026-11-24, decision 8).
- **Q4 Unreadable records:** when a record fails validation on read (for example v1 leftovers or tampering), skip and count only, or offer a "remove unreadable items" action (destructive, per item)?
- **Q5 Appearance module location:** inside `public/js/storage/` (Nexus-owned) or a Sage-owned UI module that follows Nexus's key and values?
- **Q6 Description wording:** DECIDED. Approved by Natty 2026-11-24 with the seven revisions quoted in the Decisions section (decision 10); remaining descriptions approved subject to the existing privacy and accuracy requirements. The `url-nonhttps-scheme` text is set (decision 12). The policy carve-out for the four negated phrases is approved (decision 13, exact strings; section 7 and test 20). CLOSED. Nothing remains but the U1 voice note for the UX refinement pass (decision 15).
- **Q7 Reset design conflict:** DECIDED (no `localStorage.clear()`; appearance kept). The confirmation text in section 6 is approved by Natty (2026-11-24, decision 9).
- **Q8 MVP version string:** CLOSED (Natty, 2026-11-24, decision 11). Allow-list is `['0.0.0-skeleton', '0.1.0']`; the app writes only its actual current `APP_VERSION`; `APP_VERSION` stays `'0.0.0-skeleton'` until the integration milestone is completed and verified; the change to `'0.1.0'` is made later in `app.js` and is not part of this proposal.
- **Q9 QR limitation scope:** CLOSED (Natty, 2026-11-24, decision 14). An examined QR gets its own limitation line, and examined, undecoded and unexamined (payment, authenticator, unsupported) are distinguished in section 7. The new lines are DRAFT per Natty's Q9 direction, for confirmation in the UX pass.

Open issues in the frozen engine (no engine change proposed here):
- **O1:** `assessment.caveats` and `limitations` are free-text strings with no codes. This proposal maps five fixed literals by exact string equality. That ties storage to engine wording; a wording change would silently drop a code (caught by test 5 and 6). An additive code field would be cleaner but needs an engine change under its own approval.
- **O2:** the engine exposes no rules or engine version. `appVersion` (currently `'0.0.0-skeleton'`) is the only compatibility marker, and it is an app constant, not an engine one.
- **O3:** the W1 driver sentence is not exposed as a code, so a W1 record's description is generic.

Needs cipher-review before it is done: the whole schema (user data, storage), the exact-match caveat mapping, the reject-unknown-key behavior, render-from-lookup, the migration, the localStorage key, and that the Save dialog passes only the analysis result. Also needs Forge's evidence. Follow-up outside Nexus scope: Sage (Save dialog, saved list rendering, appearance control), Orion/app wiring (`app.js:165-170`), docs updates (`inventory.md`, `contracts/storage.js`) at implementation time.
