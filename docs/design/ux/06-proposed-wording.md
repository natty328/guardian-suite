# 06 Wording

Status: Planned. **Revision 3 (2026-11-25): synchronized with Natty's consolidated owner decision** (`docs/privacy/d4-owner-decision-2026-11-25.md`; see section 8 for the authoritative status table and the old-to-new log). Revision 2 (2026-11-24) narrowed storage statements after Natty's review (section 6 change log, kept as history). Classes: **E** frozen engine output (verbatim, never reworded). **A** already approved by Natty (verbatim). **P** privacy or storage wording. After Revision 3 each P item carries one of three statuses: **Approved**, **Conditionally approved (verification pending)** or **Held**. Approved is owner approval of the wording only. It is not "Verified" and not release-ready; only Forge's evidence in docs/status/ can verify anything. **T** ordinary interface copy for Sage; it makes no privacy claim.

**Reading order after Revision 3.** Where an older table cell or section 6 row in this file differs from section 8, section 8 wins. Older text is kept below for history and is marked "Revision 2" or "superseded" where it differs.

**[REQ]** Wording of class P must not ship until Natty approves the exact text, and any sentence about where processing happens or about network traffic must not ship until Forge's network verification (fail on any third-party request) has passed. Nothing in this file says that images stay on the device. Mockup phrases "not sent to any server", "processed in this browser and isn't saved automatically" and "Nothing is saved automatically" are not used as final text.

**Four kinds of data, never blurred (rule for every P item).** Natty asked that storage statements distinguish these. Each P item names only the kind it is about.

| Kind | What it is in the implemented storage | Where |
|---|---|---|
| 1. Saved assessment data | Up to 10 closed-set fields per record in the IndexedDB database "scamshield". Only after "Save locally". | `public/js/storage/schema.js`, `index.js` |
| 2. Appearance preference | One localStorage key `guardian-suite.appearance`, value "light", "dark" or "system". Separate from kind 1. Reset keeps it. | `appearance.js` |
| 3. Temporary processing data | Image preview, previews of processing steps and text read from the image, held in memory while the page is in use. The app discards them on New scan, Replace and Clear. | Sage's code; Forge checks (UX-089b in 08) |
| 4. Browser-level traces | Caches, history, files and anything the browser or operating system keeps. The app does not control these. | outside the app |

## 1. E: engine output shown as is

States (`assessment.state`): "Strong warning signs", "Worth a closer look", "No specific warning signs identified", "Unable to assess". QR status lines (`assessment.qrStatus`): "Unable to read QR code.", "Payment QR code detected — not assessed.", "Authenticator QR code detected — not assessed.", "QR code decoded — unsupported format.". N1 with `unexamined` QR, second line: "No specific warning signs were identified in the text.". Also verbatim: `summary`, `coverage`, `caveats`, `limitations`, each sign's `explanation`, `evidence`, `recommendation` (the five constants in `public/js/analysis/signs.js`), and the pipeline's fixed OCR sub-status lines.

## 2. A: approved by Natty

- Reset app data title, body, buttons, success line, blocked line, limit note (storage proposal section 6), reproduced in 04 section 2.5. The approved Reset success line says the appearance setting "was kept"; P13 and T16 below are written to agree with it.
- State labels, 12 summary descriptions, the Strong disclaimer, QR disclaimer, 25 finding descriptions, five caveat descriptions and the fixed limitations note (storage proposal section 7), used in saved-record detail.
- The Q9 QR lines are DRAFT for confirmation in this UX pass. Confirmed here as a recommendation, still to be confirmed by Natty: examined, undecoded, unexamined payment, authenticator and unsupported as written in storage section 7.
- U1's first-person voice ("We couldn't") is noted as non-blocking by Natty; recorded for this pass. Recommendation: leave unchanged, because it is approved text and a calm first person is consistent with the "knowledgeable friend" voice.

## 3. P: proposed privacy and storage wording (for Natty)

Revision 2 text, kept for history. Statuses and exact approved text are in section 8 (Revision 3), which wins where they differ. Rows marked "superseded" are no longer the wording to build. "Held" means it must not ship until Forge's evidence, an independent security review and Natty's separate approval of the exact wording exist.

| ID | Where | Kind | Proposed text |
|---|---|---|---|
| P1a | Upload, note (Tier A, no processing claim) | 1 | "Assessments are not saved automatically." |
| P1b | Upload and Processing, note | processing location | **HELD.** Tier B. Not proposed in revised form until Forge's network test passes. Old text kept only for the record: "Your image is checked in this browser and is not sent to any server." Do not ship. |
| P3 | Save dialog, full text | 1 | See P3 block below. |
| P4 | After saving | 1 | "Saved in this browser. You can find it in My assessments." |
| P4b | After "Undo save" succeeds | 1 | "Removed. This saved assessment is no longer in My assessments." |
| P4c | After "Undo save" fails | 1 | Superseded in Revision 3: "We couldn't remove it. You can delete it from My assessments." |
| P5 | Results, above the actions | 1 and 3 | Superseded in Revision 3: "This result is not saved automatically. If you start a new scan or leave this page, it will no longer be on screen unless you save it." |
| P6 | My assessments footer | 1 | Superseded in Revision 3: "Saved assessments are stored in this browser. You can delete them one at a time, or use Reset app data to delete them all." |
| P8 | Saved-record detail | 1 | "A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents." |
| P9 | Save failed, and storage confirmed that nothing was written | 1 | "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen." |
| P9c | Save failed, outcome not confirmed | 1 | "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again." |
| P9b | History cannot open | 1 | Superseded in Revision 3: "We couldn't open your saved assessments. This can happen in some private windows or when the browser blocks storage. You can still check images." |
| P11 | About, "Privacy and saved data" (draft) | 1, 2, 3, 4 | See P11 block below. |
| P12 | How it works, "What happens to your image" (draft) | processing location | **HELD.** Only a Tier B statement could go here, and only after Forge's network verification and Natty's approval. Until then the section says what the app saves (P11, parts 1 to 3) and nothing about where processing occurs. |
| P13 | History, unreadable items | 1 and 2 | "1 saved item couldn't be read, so it isn't shown." or "[N] saved items couldn't be read, so they aren't shown." (count sentence kept) then, second sentence superseded in Revision 3: "Reset app data removes them, together with your saved assessments. Your appearance setting is kept." |
| P14 | History, while a Reset is still waiting | 1 | Superseded in Revision 3: "Deletion is still waiting for other open copies of this app. Saved assessments can't be shown until it finishes." |

### P3 block (Save dialog)

Title: "Save this assessment?"

P3a: "Assessments are not saved automatically. You choose whether to save this one."

"If you save, this browser will keep:"
- "When you checked (date and time)"
- "The overall result"
- "A short summary and the kinds of warning signs noted"
- "Notes about anything that could not be read or checked"
- Revision 2 text, superseded in Revision 3: "Technical labels the app uses to manage saved assessments: a random ID, the app version and a data-format number". Approved text: "Technical information used to manage your saved assessment (a random ID, app version and data-format version)." (section 8, P3-keeps)

"The saved assessment will not include:"
- "Your image or its file name"
- "The text read from your image"
- "Any links or QR code contents"

Revision 2 text, superseded in Revision 3: "Your saved assessment will be stored locally in this browser. Other people using the same browser profile may be able to access it." Now two sentences with separate statuses (section 8, P3-where1 Approved, P3-where2 Conditionally approved).

"You can delete it at any time from My assessments."

Buttons: "Cancel", "Save locally".

What changed and why: the old list omitted three stored fields (`id`, `schemaVersion`, `appVersion`); the new fifth bullet covers them (section 4). "It will not keep" became "The saved assessment will not include" so the sentence is about the saved record (kind 1) and does not say anything about temporary processing data or browser traces.

### P9 and P9c: which text, and why (storage facts)

Sage chooses by the error `code` of the rejected `save()` (`public/js/storage/errors.js`, `db.js` `runTx`, `schema.js`).

| Error code | Did the record commit? | Text |
|---|---|---|
| `QUOTA`, `ABORTED`, `INVALID_RECORD` | No. The transaction aborted or the record was rejected before any write (Natty's facts; `schema.js` `bad()` throws before `store.add`; `db.js` line 175 maps `onabort`). | P9 |
| `UNKNOWN` | Not confirmed either way. | P9c |
| `BLOCKED`, `UNSUPPORTED` | Code reading: these reject while opening the database (`db.js` lines 83 to 130), before a transaction starts, so nothing is written. This was not on Natty's list and is untested. **Decision D-A for Natty.** | Until decided, P9c (the cautious text). |
| Any code not listed, or no code | Not confirmed. | P9c |

A short rule for the interface: **the words "was not added" or "nothing was saved" appear only for a code on the confirmed list.** "Try again" in the P9c state may create a second record if the first did commit, so P9c tells the person to check My assessments first and the same view offers "Open My assessments" (new tab, so the result on screen is not lost), "Try again" and "Cancel". A person who ends up with two copies can delete one in two steps.

### P11 block (About, "Privacy and saved data", draft)

Revision 2 draft, superseded in Revision 3 by the approved P11-1 to P11-4 in section 8 (the part 2 "if your browser allows it" question, D-B, is resolved there as D-1). Four short parts, each with a plain sub-heading. A person can read one without the others.

1. **Saved assessments.** "Assessments are not saved automatically. If you choose to save one, this browser keeps a short summary: when you checked, the overall result, the kinds of warning signs noted and any limits. It does not keep your image, the text read from it, or any links or QR code contents. You can delete saved assessments at any time in My assessments."
2. **Appearance setting.** "If you choose light, dark or match my device, this browser remembers that choice. It is separate from your saved assessments. Reset app data keeps it."
3. **While you check an image.** "While you use the page, the image preview, the steps shown and the text read from your image are held temporarily by the page. The app discards them when you start a new scan, choose a different image or remove the image."
4. **Outside the app's control.** "Your browser may keep traces outside the app's control; browser site settings can clear more." (the approved limit note, verbatim)

Not in P11 and held: any sentence about where processing happens, network requests or third parties (see P1b, P12). Part 3 says what the app discards, not where processing occurs; Forge confirms the discard behavior (08, UX-089b) before it can ship.

Ordering of approvals suggested for Natty: P3 and P5 (needed for the Save flow), P4, P4b, P4c, P9, P9c, P9b, P13, P14, P6, P8, then P11, then P1 and P12 last (held; they depend on Forge's evidence).

## 4. Save consent vs implemented allow-list

Line numbers are for `public/js/storage/` as read on 2026-11-24 and may drift; Forge should compare against the file at test time. "Supported" means the statement matches what the code stores or does. It is design-time reading, not a test result. Not Verified.

| # | P3 statement | Schema field(s) | Code that supports it | Result |
|---|---|---|---|---|
| 1 | "Assessments are not saved automatically." | none (behavior) | `index.js` header comment and `save()` (lines 44 to 48): `save()` writes only when called. The call site is Sage's Save dialog; storage has no caller of its own. | Supported by storage; the only caller must be the Save dialog. Forge checks UX-080. |
| 2 | "When you checked (date and time)" | `scannedAt` | `schema.js` `RECORD_KEYS` (line 21); format check lines 99 to 104; set from `meta.scannedAt` (line 240). The caller supplies the time analysis completed. | Supported. |
| 3 | "The overall result" | `assessmentState`, `summaryCode` | `schema.js` lines 148 and 149; mapped from the engine's state at lines 234 to 236 and 241 to 242. Shown through `STATE_LABELS` (descriptions.js lines 17 to 22). | Supported. |
| 4 | "A short summary" | `summaryCode` | Closed set of 12 codes (`schema.js` line 26). Text is looked up from `SUMMARY_TEXT` (descriptions.js lines 24 to 37); the engine's own summary string is never read (schema.js lines 186 to 187). | Supported. |
| 5 | "the kinds of warning signs noted" | `findingIds` | Closed set of 25 ids (`schema.js` lines 32 to 40); validated line 150; built from `signs[].id` (lines 213 to 221, 243). Text from `FINDING_TEXT` (descriptions.js lines 65 to 91). | Supported. The record holds ids, not the matched text. |
| 6 | "Notes about anything that could not be read or checked" | `caveatCodes`, `qr`, `qrKind` | `caveatCodes`: five codes (`schema.js` line 29), built lines 223 to 232. `qr` and `qrKind`: lines 152 to 153, 245 to 246. Text from `CAVEAT_TEXT` (descriptions.js lines 54 to 60) and `QR_LINES` (lines 46 to 52). The "Unable to assess" cases are covered by the overall result (item 3). | Supported. "Could not be read or checked" covers caveats and QR status. |
| 7 | "Technical labels ...: a random ID, the app version and a data-format number" | `id`, `appVersion`, `schemaVersion` | `id`: `newId()` (index.js lines 26 to 33), format check `schema.js` lines 91 to 93. `appVersion`: allow-list `APP_VERSIONS` (line 18), check line 155. `schemaVersion`: constant 2 (line 15), check line 151. | **Added in revision 2.** The previous P3 listed none of these although all three are stored. |
| 8 | "will not include: Your image or its file name" | none (no field exists) | The record has exactly 10 keys; an unknown key is rejected, not dropped (`schema.js` lines 137 to 142). `toSavedAssessment` rejects extra keys on the analysis object (lines 197 to 199). `index.js` header lists what is never stored. | Supported. |
| 9 | "will not include: The text read from your image" | none | `toSavedAssessment` never reads OCR text, evidence or the free-text summary (`schema.js` lines 186 to 187). | Supported. |
| 10 | "will not include: Any links or QR code contents" | none | Same lines. `urls` is accepted as a key on the analysis object (line 198) but never read. | Supported. |
| 11 | "stored locally in this browser" | n/a | IndexedDB database "scamshield" (`index.js` lines 1 to 2). This is a statement about where the record is stored. It is not a claim about processing or network use. | Supported as to storage location. Network behavior is held until Forge's verification. |
| 12 | "Other people using the same browser profile may be able to access it." | n/a | Browser behavior: IndexedDB is readable by any code on the same origin in the same profile. No code in this app limits it. | Revision 2 sentence. In Revision 3 replaced by the conditional P3-where2 (section 8); its condition is a check that records are reachable through the app by another person in the same profile. |
| 13 | "You can delete it at any time from My assessments." | n/a | `deleteOne(id)` (`index.js` lines 97 to 112); Reset (lines 126 to 158). | Supported. It works on an unreadable record too (line 94). |

Result of the check: 12 statements supported, 1 gap found and fixed in the proposed text (item 7). No statement requires a storage behavior that does not exist.

Other storage statements checked against the code:

| Statement | Code | Result |
|---|---|---|
| P4b "no longer in My assessments" | `deleteOne` removes the record by id (index.js lines 100 to 110). | Supported. It says nothing about other traces. |
| P13 "Reset app data removes them" | `resetAppData` deletes the whole database, including records that fail validation (lines 126 to 158). Only Reset removes unreadable records; `deleteOne` can too, but the list does not show them, so a person cannot choose one (storage Q4, Natty's). | Supported. |
| P13 / T16 "Your appearance setting is kept" | Reset calls only `deleteDatabase("scamshield")`; the key `guardian-suite.appearance` is separate (appearance.js header). | Supported. |
| P14 | While a delete is queued, other storage calls reject `BLOCKED` at once (db.js line 83; index.js lines 120 to 124). | Supported. |
| P11 part 2 | `getAppearance` / `setAppearance` (appearance.js). If localStorage is blocked the choice holds for the page only (lines 8 to 11). | Supported. A person with blocked storage would not have it "remembered"; part 2 begins "this browser remembers" and may need "if your browser allows it". **Decision D-B for Natty.** |
| P11 part 3 | Not storage code. Depends on Sage's New scan, Replace and Clear handling (revoke object URL, drop references). | Needs Forge's check. |

## 5. T: ordinary interface copy (proposed)

| ID | Where | Text |
|---|---|---|
| T1 | Home, purpose sentence | "ScamShield helps you look at a suspicious message and understand what to check next." |
| T2 | Upload, instruction | "Upload a screenshot of a message, email or other image. We'll look for common warning signs and help you decide what to do next." |
| T3 | Upload, preview advice | "After you choose an image you'll see a preview. Nothing is checked until you say so." |
| T4 | Upload, supported types | "Supported: [types]. Up to [limit]." (values from the validator) |
| T5 | Drag over | "Drop to choose this image" |
| T6 | Preview heading | "Check your image" |
| T7 | Processing heading and line | "Checking your image" / "This can take a moment." |
| T8 | Error heading | "We couldn't check this image" |
| T9 | Results subheadings | "What we noticed", "What you can do next", "What this check cannot tell you" |
| T10 | Severity label | "How much it stands out: Significant / Notable / Minor" |
| T11 | Untrusted labels | "Text from your image", "Link found in your image (not clickable)", "Text inside the QR code (not clickable)" |
| T12 | Sample cannot be saved | "This is a sample, so there is nothing to save." |
| T13 | Incomplete check | "This check is incomplete", "What worked", "What could not be done" (items in 02 section 6) |
| T14 | N1 optional next step (needs Natty) | "If something still feels wrong, contact the organization using a phone number or website you already know." |
| T15 | Saved-record optional next step (needs Natty) | "Check anything like this through an official channel you already know, not through the message." |
| T16 | Reset control helper (storage-related) | Superseded in Revision 3 (section 8, D-3): "Deletes all saved assessments in this browser. Your appearance setting is kept." |
| T17 | History delete confirm (revised, storage-related; same note) | "Delete this saved assessment? It will be removed from My assessments." Buttons, in this order: "Keep it", "Delete assessment". |
| T17a | Cancel handled after the check finished (R2) | "The check had already finished, so here is the result." |
| T17b | Layer 3, only grayscale ran (R6) | "No other changes to your image were needed." |
| T17c | Layer 3, no step ran (R6) | "No changes to your image were needed." |
| T17d | Layer 3, reading score (R7) | "Reading score: 87 out of 100" (number from the result) and "This is a rough score from the text reader about how clearly it could read the words. It is not a chance of being right, and it does not say how reliable the assessment is." |

T17a to T17d are ordinary copy, not privacy wording.

| ID | Where | Text |
|---|---|---|
| T18 | History empty | "No saved assessments yet" / "Assessments you choose to save will appear here." |
| T19 | History intro | "Revisit the assessments you've chosen to keep." (the owner's mockup sentence) |
| T20 | Unsupported browser | "This browser may not support the tools ScamShield needs. Try a current version of your browser." |
| T21 | `noscript` | "ScamShield needs JavaScript to read images. Please turn it on and reload the page." |
| T22 | Error and rejection lines | As in 03 sections 4 and 5. |
| T23 | Delete one failed | "We couldn't delete that. Try again." (unchanged from 04 section 2.4; listed for completeness) |

## 6. Change log: old text to new text (for Natty's quick review)

All "new" text is **PROPOSED — pending Natty approval (D4)**.

| ID | Old | New | Why |
|---|---|---|---|
| P1a | "Nothing is saved unless you choose to save it." | "Assessments are not saved automatically." | Natty's preferred form. The old sentence also covered the appearance setting and temporary data, which are kept or held without a Save. |
| P1b | "Your image is checked in this browser and is not sent to any server." | Unchanged and HELD (do not ship). | Processing-location and network claim, waits for Forge. |
| P3a | "Nothing is saved unless you choose to save it." | "Assessments are not saved automatically. You choose whether to save this one." | Same reason as P1a. |
| P3 list | Four kept items. | Five kept items; the fifth names the random ID, app version and data-format number. | The old list left out three stored fields (section 4, item 7). |
| P3 "not keep" | "It will not keep:" | "The saved assessment will not include:" | Limits the statement to the saved record. It no longer reads as a claim about temporary data or browser traces. |
| P4 | "Saved in this browser. You can find it in My assessments." | Unchanged. | Already scoped to the saved assessment. |
| P4b | "Removed. Nothing from this check is saved." | "Removed. This saved assessment is no longer in My assessments." | The old text claimed that nothing from the check exists anywhere. The new text confirms only the removal of the record. |
| P4c | (none) | "We couldn't remove it. You can delete it from My assessments." | New. Covers a failed Undo so the interface never says "Removed" when it is not. |
| P5 | "Results are not kept unless you save them." | "This result is not saved automatically. If you start a new scan or leave this page, it will no longer be on screen unless you save it." | "Not kept" was broad. The new text says what happens to the screen and names the choice. |
| P6 | "Stored in this browser. You control what stays." | "Saved assessments are stored in this browser. You can delete them one at a time, or use Reset app data to delete them all." | "You control what stays" is too broad (appearance setting, unreadable items, browser traces). |
| P8 | "A saved assessment keeps only a short summary. It does not include your image, the text from it, or any links." | "A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents." | Lists what is kept; adds QR contents to the not-kept list to match P3. |
| P9 | "We couldn't save this assessment, so nothing was saved. Your result is still on screen." | "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen." Shown only for `QUOTA`, `ABORTED`, `INVALID_RECORD`. | The old text guaranteed "nothing was saved" for every failure, which is not confirmed for `UNKNOWN`. |
| P9c | (none) | "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again." Shown for `UNKNOWN` and any other code. | New. Honest about an unconfirmed outcome; avoids a duplicate save. |
| P9b | "We couldn't open your saved assessments. ..." | Unchanged. | Makes no claim about what was saved. |
| P11 | One paragraph: "ScamShield saves nothing unless you choose to save an assessment. ... Your appearance setting is also stored in this browser. ..." | Four parts: saved assessments, appearance setting, temporary data while checking, outside the app's control (section 3). | Separates the four kinds of data. "Saves nothing unless" was wrong for the appearance setting. |
| P12 | Held. | Held, unchanged in meaning. Cross-reference updated to P11 parts 1 to 3. | Waits for Forge. |
| P13 | "[N] saved item(s) couldn't be read, so they aren't shown. Reset app data removes everything this app has saved in this browser." | "1 saved item couldn't be read, so it isn't shown." or "[N] saved items couldn't be read, so they aren't shown." + "Reset app data removes them, together with your saved assessments. Your appearance setting is kept." | "Everything this app has saved" was wrong: Reset keeps the appearance setting. Singular and plural written out. |
| P14 | (none) | "Deletion is still waiting for other open copies of this app. Saved assessments can't be shown until it finishes." | New. A blocked Reset stays queued in the browser; this tab's storage calls fail until it finishes. Without this the person would see P9b, which blames private windows. |
| T16 | "Deletes all saved assessments in this browser." | "... Your appearance setting is kept." | Matches the approved Reset success line. |
| T17 | "... It will be removed from this browser." | "... It will be removed from My assessments." | Same scope as P4b. |

## 7. Words and phrases that must not appear in interface text

Until Natty has approved them and Forge's evidence exists: "not sent to any server", "processed in this browser", "stays on your device", "never leaves", "private" as a guarantee, "secure", "protected", "100%", "accurate", "certified", "guaranteed". Added in revision 2, because they overstate what the storage does: "nothing is saved" or "nothing was saved" as a general statement (allowed only in P9, for a confirmed failure, in the form "it was not added to My assessments"), "no traces", "everything is deleted", "you control what stays", "removes everything this app has saved". Always: "safe", "safety" and "fraud" outside the four approved strings; "scam confirmed", "dangerous", "malicious", "verified" (except in "does not verify" statements from approved text); urgency language and countdowns; second-person blame ("you should have", "you failed to"). Engine text is exempt from the word list because it is frozen and already reviewed.

## 8. Revision 3 (2026-11-25) — owner decision

Source: Natty's consolidated D4 decision, recorded verbatim in `docs/privacy/d4-owner-decision-2026-11-25.md`. The text below is copied from it exactly; Sage must not paraphrase. Status words:

- **Approved**: owner approved the exact wording. Not verified, not release-ready on its own.
- **Conditional**: approved wording, but must not ship as a claim until the named condition is met by Forge's recorded evidence. Sage keeps a pending marker until then. If the condition cannot be met, the item stays conditional or held and goes to Natty.
- **Held**: not authorized for publication. No replacement wording exists.

D4 is not closed. Nothing here is Verified. Existing approved wording outside this decision set is unchanged. D-1, D-2 and D-3 (differences between earlier UX drafts and the application's wording) are resolved in favor of the application wording, per Natty and Wren's brief.

### 8.1 Status and exact text

| ID | Where | Status | Exact text (verbatim) |
|---|---|---|---|
| P1a | Upload note | Approved | "Assessments are not saved automatically." |
| P1b | Upload and Processing note | **Held** | No wording authorized. Do not ship. |
| P12 | How it works, "What happens to your image" | **Held** | No wording authorized. Do not ship. |
| P3-title | Save dialog heading | Approved | "Save this assessment?" |
| P3a | Save dialog introduction | Approved | "Assessments are not saved automatically. You choose whether to save this one." |
| P3-keeps | Save dialog, kept list | Approved | Existing introduction, then four bullets: "When you checked (date and time)", "The overall result", "A short summary and the kinds of warning signs noted", "Notes about anything that could not be read or checked", then the fifth: "Technical information used to manage your saved assessment (a random ID, app version and data-format version)." |
| P3-notkeeps | Save dialog, not-kept list | Approved | Existing list introduction, then three bullets: "Your image or its file name", "The text read from your image", "Any links or QR code contents" |
| P3-where1 | Save dialog | Approved | "Your saved assessment will be stored locally in this browser." |
| P3-where2 | Save dialog | **Conditional** | "If you share this browser profile with someone else, they may be able to view your saved assessments." Condition: confirm saved assessments can be accessed through Guardian Suite by another person using the same browser profile. Do not imply access across separate profiles, or that profiles are an absolute security boundary. |
| P3-delete | Save dialog | Approved | "You can delete it at any time from My assessments." |
| Save-button / Save-open | Button labels | Approved | "Save assessment", "Save locally", "Cancel". Keep the existing "Try again" for applicable Save failure states. |
| P4 | After Save | Approved | "Saved in this browser. You can find it in My assessments." |
| P4b | After Undo succeeds | Approved | "Removed. This saved assessment is no longer in My assessments." |
| P4c | After Undo fails | **Conditional** | "We couldn't remove this saved assessment. You can check My assessments and try deleting it there." Condition: targeted failed-Undo check that the app does not report successful deletion and the approved message appears. Do not imply a later delete is guaranteed to succeed. |
| P5-1 / P5-2 | Results, above the actions | Approved | "This result is not saved automatically. If you want to keep a summary for later, choose Save assessment." Shown only where Save assessment is available. Not shown for the practice sample, which cannot be saved (T12). |
| P6 | My assessments footer | Approved | "Saved assessments are stored in this browser. You can delete individual assessments from your history, or use Reset app data to delete all saved assessments." |
| P8 | Saved-record summary | Approved | "A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents." |
| P9 | Confirmed Save failure | Approved | "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen." Keep the distinction from P9c. |
| P9c | Unconfirmed Save outcome | Approved | "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again." Keep the "Open My assessments" link and "Try again". |
| P9blocked | Save blocked by another open copy | **Conditional** | "Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again." Condition: targeted check that it appears in the blocked-Save state. |
| P9b | History cannot be opened | **Conditional** | "We couldn't open your saved assessments. Your browser may be preventing access to saved data. You can still check images without saving an assessment." Condition: targeted storage-unavailable check that it appears and analysis still works without saving. It must not imply saved assessments were deleted. |
| P13 / D-2 | History, unreadable items | Approved | Count sentence kept (singular and plural as in section 3), then: "Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept." |
| P14 | History, Reset waiting | **Conditional** | "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes." Condition: targeted check that it appears in the blocked-deletion state and existing recovery still works. |
| P14b | History, access to saved assessments blocked, no pending Reset established (added 2026-11-26) | **Conditional** | "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again." Approved by Natty 2026-11-26. Condition: runtime verification by Forge that it appears when access to saved assessments is blocked and no Reset started by this tab is pending, and that "Try again" still works. Presentation: P14 shows only when a pending deletion is established (a Reset started by this tab is still pending). P14b shows when access is blocked without an established pending Reset. P9b keeps its existing condition and use. It must not imply saved assessments were deleted. |
| T16 / D-3 | Reset control helper | Approved | "Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept." |
| O5 | Beneath T16, and in the Reset dialog (existing placement kept) | Approved | "Your browser may keep traces outside the app's control; browser site settings can clear more." A documented browser-level limit. It must not imply forensic erasure, removal of all device traces or control over browser or operating-system behavior. |
| T17 | History delete confirm | Approved (unchanged) | "Delete this saved assessment? It will be removed from My assessments." Buttons stay "Keep it", "Delete assessment" (04 section 2.4). |
| P11-1 | About, saved assessments | Approved | Three paragraphs, structure kept. (1) "Assessments are not saved automatically. If you choose to save one, this browser keeps a short summary: when you checked, the overall result, the kinds of warning signs noted and any limits." (2) "The saved assessment does not include your image, its file name, the text read from it, or any links or QR code contents." (3) "You can manage and delete your saved assessments in My assessments." |
| P11-2 / D-1 | About, appearance | Approved | "Your browser remembers your appearance choice when browser storage is available. This preference is separate from your saved assessments. Reset app data keeps it." |
| P11-3 | About, temporary data | **Conditional** | Two paragraphs, structure kept. (1) "While you check an image, Guardian Suite temporarily uses your image preview, extracted text and processing information to display your assessment." (2) "Starting a new scan, choosing a different image or removing the image clears the previous assessment and its associated image data from the application's active session." Condition: targeted state check over New scan, replace-image and remove-image that image data, extracted text, and assessment and processing information are cleared from active state (not just hidden), and saved summaries are unaffected. Makes no claim of secure memory erasure or forensic deletion. |
| P11-4 | About, outside the app's control | Approved | Two paragraphs. (1) "Your browser may keep traces outside the app's control; browser site settings can clear more." (2) "Guardian Suite manages its own saved assessments, but your browser and operating system may retain other information independently. Reset app data is not designed to securely erase all traces of activity from your device." The expanded text is for the About page only. The Reset dialog and T16 keep the short notice. |
| Res-intro | Resources page intro | **Conditional** | "Links on this page are chosen by the project team and open in a new tab. Guardian Suite displays web addresses found in your images as text, not as clickable links." Condition: runtime check that OCR and QR-decoded addresses are non-clickable text, curated links keep new-tab behavior, and no extracted address becomes a link. Synthetic addresses only. Recheck when link rendering changes. |
| QR-caption / QR-alt | QR outline figure, visible caption and alternative text | Approved | "Where a QR code was found (outline drawn by OpenCV.js)" Same text for both. |
| QR-note | QR outline figure, explanation | Approved (confirmed) | "The outline shows where a QR code was detected and read. It is not a warning by itself. The contents of the QR code are considered separately in your assessment, when they can be checked." Do not revert to the earlier "QR line above" reference. Detection, decoding, assessment and verification stay distinct. |

Held items P1b and P12 need all of: local verification evidence, deployed verification evidence, independent security review, and Natty's separate approval of exact wording. Until then no sentence in this file or in the interface may say images are never sent, that nothing leaves the device, that there is no network traffic, or that processing-location guarantees are established. Absence of observed external traffic in one test is not a guarantee.

### 8.2 Old to new log (Revision 3)

| ID | Revision 2 text (history) | Revision 3 text | Reason |
|---|---|---|---|
| P3 fifth bullet | "Technical labels the app uses to manage saved assessments: a random ID, the app version and a data-format number" | "Technical information used to manage your saved assessment (a random ID, app version and data-format version)." | Owner wording. |
| P3 where | "... stored locally in this browser. Other people using the same browser profile may be able to access it." | Split: P3-where1 (Approved) and P3-where2 "If you share this browser profile with someone else, they may be able to view your saved assessments." (Conditional) | Owner wording; second sentence needs a check. |
| P3 buttons | "Cancel", "Save locally" | Unchanged; "Save assessment" confirmed as the results button label. | Confirmed. |
| P4c | "We couldn't remove it. You can delete it from My assessments." | "We couldn't remove this saved assessment. You can check My assessments and try deleting it there." | Does not promise a delete will work. Conditional. |
| P5 | "This result is not saved automatically. If you start a new scan or leave this page, it will no longer be on screen unless you save it." | "This result is not saved automatically. If you want to keep a summary for later, choose Save assessment." | Removes the claim about what remains on screen. |
| P6 | "... You can delete them one at a time, or use Reset app data to delete them all." | "... You can delete individual assessments from your history, or use Reset app data to delete all saved assessments." | Owner wording. |
| P9b | "We couldn't open your saved assessments. This can happen in some private windows or when the browser blocks storage. You can still check images." | "We couldn't open your saved assessments. Your browser may be preventing access to saved data. You can still check images without saving an assessment." | Owner wording. Conditional. |
| P9blocked | (none) | New text, see 8.1. | New state. Conditional. |
| P13 / D-2 | "Reset app data removes them, together with your saved assessments. Your appearance setting is kept." | "Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept." | D-2 resolved to application wording. |
| P14 | "Deletion is still waiting for other open copies of this app. Saved assessments can't be shown until it finishes." | "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes." | Owner wording. Conditional. |
| P14b (2026-11-26) | (none) | "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again." (Conditional) | New state, owner-approved wording. Separates "blocked without a pending Reset" (P14b) from "Reset by this tab still pending" (P14, now shown only then). |
| D-A save mapping (2026-11-26) | Until decided, `BLOCKED` and `UNSUPPORTED` showed P9c. | `BLOCKED` shows P9 together with P9blocked, with no "Open My assessments" link. P9c stays for uncertain outcomes. | Revised mapping approved with the 2026-11-26 decision. `UNSUPPORTED` and other codes: unchanged, P9c unless on the confirmed list. |
| T16 / D-3 | "Deletes all saved assessments in this browser. Your appearance setting is kept." | "Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept." | D-3 resolved to application wording. |
| O5 | Notice in the Reset dialog only. | Same, plus the short notice beneath T16. | Owner placement. |
| P11 part 1 | One paragraph ending "You can delete saved assessments at any time in My assessments." | Three paragraphs (P11-1). | Owner wording. |
| P11 part 2 / D-1 | "If you choose light, dark or match my device, this browser remembers that choice. It is separate from your saved assessments. Reset app data keeps it." | "Your browser remembers your appearance choice when browser storage is available. ..." | D-1 resolved to application wording. Also settles D-B. |
| P11 part 3 | "While you use the page, the image preview, the steps shown and the text read from your image are held temporarily by the page. The app discards them when you start a new scan, choose a different image or remove the image." | Two paragraphs (P11-3). | Owner wording. Conditional. |
| P11 part 4 | Short notice only. | Short notice plus second paragraph (P11-4). | Owner wording. |
| Res-intro | (none) | New text, see 8.1. | New. Conditional. |
| QR-caption, QR-alt, QR-note | Not specified in this file. | See 8.1. | New to this file. The earlier "QR line above" reference is not used. |
| P1b, P12 | Held. | Held, unchanged. | Group B. |
| P1a, P3-title, P3a, P3-notkeeps, P3-delete, P4, P4b, P8, P9, P9c, T17 | As Revision 2 | Same text, now Approved. | Owner approval. |

### 8.3 Open items

- Conditional items (P3-where2, P4c, P9blocked, P9b, P14, P11-3, Res-intro) wait for Forge's targeted batch. Wren has run no test.
- Decision D-A (06 section 3: text for `BLOCKED` and `UNSUPPORTED` Save errors) is answered in part: P9blocked is now the approved, conditional text for a Save blocked by another open copy. Which error codes use P9blocked versus P9c was then for Sage, Forge and Natty to confirm; the unconfirmed-outcome rule (P9c unless a code is on the confirmed list) is unchanged. Reported to Orion.
  - Update 2026-11-26: Natty revised D-A on 2026-11-26. BLOCKED -> P9 + P9blocked (no link); QUOTA, ABORTED and INVALID_RECORD -> P9; UNSUPPORTED, UNKNOWN and any other code -> P9c with link. Forge's targeted verification recorded PASS for this mapping (docs/status/2026-11-26-targeted-verification.md).
- P9blocked and the older line "Another open copy of this app may be in the way..." in 04 section 1.4 overlap. Revision 3 treats P9blocked as the replacement for that added sentence.
