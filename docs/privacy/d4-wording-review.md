# D4 privacy wording review table

> **Owner decision recorded 2026-11-25:** see [d4-owner-decision-2026-11-25.md](d4-owner-decision-2026-11-25.md). Status per item: Approved / Conditionally approved (verification pending) / Held (P1b, P12). Not release-ready until conditions are met.
>
> The status column below is the historical status as of 2026-11-24 and is left unchanged. The owner status per item is in this note (taken from the decision file; verification of conditions is not done, nothing here is Verified):
>
> | Owner status (2026-11-25) | Items |
> |---|---|
> | Approved | P1a, P3-title, P3a, P3-keeps (fifth bullet replaced), P3-notkeeps, P3-where1, P3-delete, Save-button / Save-open (Save assessment, Save locally, Cancel), P4, P4b, P8, T17, P13 / D-2 (live wording kept), P6 (new wording), T16 / D-3 (live wording kept), O5 (limit note also beneath T16), P11-1 (three paragraphs), P11-2 / D-1 (live wording kept), P11-4 (expanded text on About only), P9, P9c, P5-1 / P5-2 (replaced by one sentence pair, only where Save assessment is available), QR-caption / QR-alt, QR-note (earlier revision confirmed) |
> | Conditionally approved (verification pending) | P3-where2, P14, P11-3, P9blocked, P4c, P9b, Res-intro |
> | Held | P1b, P12 (no wording authorized) |
>
> Where the decision's approved text differs from the "Exact wording" cells below (P3-keeps fifth bullet, P3-where2, P6, P14, P11-1, P11-3, P11-4, P9blocked, P4c, P5, P9b, Res-intro, QR-note), the decision file is the owner-approved text and the cells below are the historical proposals. The three discrepancies D-1, D-2, D-3 are resolved in favor of the live application wording, per the decision. Conditions are listed in section 7 of the decision file.

> **Note, 2026-11-26 (ninth owner set, as relayed by Orion; documentation, not test evidence).** Recorded in the [milestone record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md), "Owner decisions, ninth set". The tables below are the historical proposals and are not edited. Nothing here is Verified, and no wording is approved by this note.
>
> - **D-A mapping revised.** For BLOCKED the failed-save box shows P9 + P9blocked, with **no link**. P9c (with its link) stays for uncertain outcomes. Evidence: [combined verification 2](../status/2026-11-25-combined-verification-2.md), D-5: BLOCKED never starts a transaction. Implementation is pending (Sage).
> - **Superseded mapping, kept for history.** Third set, D-A: P9 only where failure is established; P9c for BLOCKED, UNSUPPORTED, UNKNOWN and unrecognized errors. The P9, P9c and P9blocked rows below describe that earlier mapping and the live `public/` text at the time. The "deletion waiting" presentation is to be investigated.
> - **P14 placement.** P14 is applied to the blocked-Reset state (a Reset that is waiting for other open copies).
> - **P5 behaviour.** P5 is hidden after a confirmed save and restored after a confirmed Undo.
> - **Residual limitation (v1): duplicate save.** Natty accepted, as relayed by Orion, that under an injected fault a retry can create a duplicate saved assessment. No deduplication mechanism is planned. P9c already tells the user to check My assessments before saving again. Recorded here and in the milestone record only.

> **Addition, 2026-11-26 (tenth owner set, as relayed by Orion; documentation, not test evidence).** Recorded in the [milestone record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md), "Owner decisions, tenth set". It adds to the 2026-11-26 note above and does not rewrite it. Nothing here is Verified.
>
> - **P14, narrowed condition (Planned; implementation pending).** Show the existing approved P14 wording only when a pending deletion is established. Do not show deletion-waiting guidance merely because access to saved assessments is blocked. This narrows the note above ("P14 is applied to the blocked-Reset state"). P9b keeps its existing approved condition. The revised D-A mapping (BLOCKED shows P9 + P9blocked, no link) is preserved. The P14 row in section 1 is historical and unchanged.
> - **New item P14b (provisional ID; Wren assigns the final ID). Approved exactly as proposed, conditional pending runtime verification (Planned; not release-ready).** Exact text: "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again." Condition: the owner's condition is runtime verification. Quill's reading, not stated by Natty or Orion, is that it is meant for blocked access to saved assessments without an established pending deletion (the case P14 no longer covers); Orion to confirm. Forge has not recorded a runtime check. It makes no storage-content, processing-location or network claim. It is not in the tables below, and not yet in `public/`. It is not marked as a change to P9b.
> - **Dependency.** Showing P14 only on an established pending deletion needs the existing pending-Reset check exposed by the storage interface (Nexus; approved narrowly, pending). Open: whether that state covers only a Reset started by the current tab, or pending deletion more broadly. P14 and P14b must not say anything about other tabs' deletion states that the available information cannot support.

**Prepared for Natty's D4 decision. Not approved wording.** Nothing in this file approves, publishes or ships any sentence. D4 stays OPEN. Natty's fourth-set message asked for this table and said it is not approval of the wording ([milestone record](../milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md), "Owner decisions, fourth set").

Prepared by Quill, 2026-11-24. Completed 2026-11-25 as asked in Natty's sixth-set message (Resources and QR-view sentences added, button labels added, the three 06-versus-`public/` discrepancies shown side by side). Documentation, not test evidence.

## Decision checklist for Natty

One line per item. Mark approve, reject or edit. Nothing below is approved until you say so. Evidence is Forge's storage v2 runtime verification (file S) unless stated.

**Three wording discrepancies (section 4): choose which text becomes the approved one**
- [ ] D-1 P11 part 2 (appearance setting): `public/` text or 06 text? (Quill reports `public/` is the live one.)
- [ ] D-2 P13 (unreadable items): `public/` text or 06 text?
- [ ] D-3 T16 (Reset helper text): `public/` text or 06 text?

**Group A, storage (can be approved on their own)**
- [ ] P1a "Assessments are not saved automatically."
- [ ] P3-title "Save this assessment?"
- [ ] P3a Save dialog intro
- [ ] P3-keeps list of what is kept (5 bullets)
- [ ] P3-notkeeps list of what is not kept (3 bullets)
- [ ] P3-where1 "stored locally in this browser" (note the word "locally")
- [ ] P3-delete "You can delete it at any time from My assessments."
- [ ] Save-button "Save locally" (dialog) and "Cancel"
- [ ] Save-open "Save assessment" (results-screen button; not in 06)
- [ ] P4 "Saved in this browser. ..."
- [ ] P4b "Removed. ..."
- [ ] P6 My assessments footer (O5 applies)
- [ ] P8 saved-record summary
- [ ] P9 failed save, failure established
- [ ] P9c failed save, outcome unconfirmed
- [ ] P9blocked "Another open copy ..."
- [ ] P13 unreadable items (see D-2; O5 applies)
- [ ] P14 deletion waiting
- [ ] T16 Reset helper (see D-3; O5 applies)
- [ ] T17 inline delete confirmation
- [ ] P11-1 About, saved assessments
- [ ] P11-2 About, appearance setting (see D-1)
- [ ] P11-4 About, outside the app's control
- [ ] O5 decision: add the limit note beside P6, P13 or T16, or leave as is?

**Group B, processing and network (on hold; nothing to approve yet)**
- [ ] P1b and P12: keep HELD until the network verification is done and reviewed. No sentence is proposed.

**Group C, other or unverified**
- [ ] P3-where2 "Other people using the same browser profile may be able to access it."
- [ ] P4c failed Undo
- [ ] P5-1 and P5-2 result-not-saved note (P5-2 untested)
- [ ] P9b history cannot open (cause untested)
- [ ] P11-3 temporary data on the page (untested)
- [ ] Res-intro Resources intro sentence (new; Forge runtime check pending)
- [ ] QR-caption and QR-alt (new; ordinary copy, listed for completeness)
- [ ] QR-note (new; ordinary copy, listed for completeness)

## How to read this

- **Exact wording** is copied from the revised proposal [docs/design/ux/06-proposed-wording.md](../design/ux/06-proposed-wording.md) (Revision 2) and checked against what is in `public/` today. Where the two differ, the wording in the table is what is **in `public/`** and the difference is listed in section 4. Wren owns 06; Sage owns `public/`. Quill reports mismatches and does not choose.
- **Where it appears** names the page and element. Every `public/` element that shows proposed wording carries `data-wording="pending-d4"` (set by `pending()` in `public/js/ui/dom.js`; in `about.html` the whole "Privacy and saved data" section carries it).
- **Evidence** is Forge's [storage v2 runtime verification](../status/2026-11-24-storage-v2-runtime-verification.md) (file S below). Its status is **Tested, mixed**: run 1 emitted 79 PASS, 1 FAIL (a defect in Forge's own check, corrected and rerun to PASS), 6 REVIEW, 4 INCONCLUSIVE, 1 NOTRUN. Forge has **not** marked it Verified. Chrome 158 headless, one macOS machine, synthetic data; Edge was NOTRUN. Test IDs below are Forge's. Some failure paths were simulated by overriding browser APIs inside the page, not by a real full disk.
- **Status** is one of three values:
  - **Supported by storage verification**: a Forge test in S matches the behaviour the sentence describes. It does not mean approved, and it does not mean Verified.
  - **Requires network verification (C2 currently REVIEW)**: the sentence is about where processing happens or what leaves the browser. In S, all six network phases (NET1 to NET6) ended REVIEW, not PASS: only Chrome-initiated failed lookups to four Google hosts, none attributed to the page. Natty retained Strict mode, so unattributed or ambiguous traffic stays REVIEW. The corrected C2 harness has not yet been run or independently reviewed.
  - **Otherwise unverified**: no recorded test covers it.
- A "supported" sentence is supported only for the conditions Forge tested.
- Line numbers refer to `public/` on 2026-11-24, and some were rechecked on 2026-11-25 (marked). The code changed in between, so other line numbers may have shifted. Use the file and the element or symbol name.
- Combined Forge verification (including a QR-containing scan **with** Save, and the Resources sentence) has **not** run yet. Statuses here are unchanged by it.

## 1. Group A: storage-related claims

These can be approved independently of groups B and C.

| ID | Exact wording | Where it appears | Supporting evidence (S = storage v2 runtime verification) | Status |
|---|---|---|---|---|
| P1a | "Assessments are not saved automatically." | Upload stage, note under the upload area: `scamshield.html` `#p1a` (text set in `scamshield.js` line 145) | S: UI-NOAUTO (scan of a synthetic fixture, nothing stored before Save), UI-NOAUTO-QR (QR-containing scan `qr_text.png`, nothing stored), UI-SAMPLE, LOAD-STORE (loading the 6 pages writes nothing) | Supported by storage verification |
| P3-title | "Save this assessment?" | Save dialog heading: `scamshield.html` `#save-title`. A static heading; not marked `pending-d4`. | No claim in it. | Supported by storage verification (makes no claim) |
| P3a | "Assessments are not saved automatically. You choose whether to save this one." | Save dialog, first paragraph (built from `copy.js` `P.P3.intro`) | S: UI-NOAUTO, UI-NOAUTO-QR | Supported by storage verification |
| P3-keeps | "If you save, this browser will keep:" then five bullets: "When you checked (date and time)"; "The overall result"; "A short summary and the kinds of warning signs noted"; "Notes about anything that could not be read or checked"; "Technical labels the app uses to manage saved assessments: a random ID, the app version and a data-format number" | Save dialog, first list | S: T1 (a saved record has exactly 10 keys, each matching its closed format), UI-SAVE-S2, UI-SAVE-S3 (real scans then Save: exactly 10 keys, closed values). The mapping of each bullet to a stored field is a design-time code reading in 06 section 4 (not a test). | Supported by storage verification |
| P3-notkeeps | "The saved assessment will not include:" then three bullets: "Your image or its file name"; "The text read from your image"; "Any links or QR code contents" | Save dialog, second list | S: T2 (every IndexedDB database, store, record and key, plus localStorage, sessionStorage and Cache names: none of 17 canary strings or fragments), UI-SAVE-S2/S3 (none of the OCR text, URL, QR text or file name strings anywhere in browser storage), T3a (extra keys rejected). Scope: the app's own storage as inspected through the browser APIs. See O5 below for bytes on disk. | Supported by storage verification |
| P3-where1 | "Your saved assessment will be stored locally in this browser." | Save dialog (first sentence of `P.P3.where`) | S: T1, UI-SAVE-S2/S3, UI-PERSIST-RELOAD, UI-PERSIST-REOPEN (records present in this browser's IndexedDB after reload and after a browser restart on the same profile). This is a statement about where the saved record is kept. It says nothing about processing or network. Natty may wish to read "locally" with that in mind; 06 section 7 bans "stays on your device". | Supported by storage verification |
| P3-delete | "You can delete it at any time from My assessments." | Save dialog, last paragraph (`P.P3.deleteHow`) | S: UI-DELETE-ONE | Supported by storage verification |
| Save-button | "Save locally" (dialog confirm button; the label becomes "Try again" after a failed save). Cancel button: "Cancel". | `scamshield.html` `#save-confirm` (line 146, rechecked 2026-11-25) and `scamshield.js` line 331 | S: UI-SAVE-S2/S3, ERR-RETRY. Label matches 06 (P3 block, "Buttons", 06 line 72). | Supported by storage verification |
| Save-open | "Save assessment" (the button on the results screen that opens the Save dialog) | Results, action buttons: `public/js/ui/render.js` line 594 (rechecked 2026-11-25; it was line 565 yesterday, so line numbers in this table can drift) | S: the Save flow tests (UI-SAVE-S2/S3) use this path, but S's table does not say the label string was compared. 06 does not define this label (it defines only "Cancel" and "Save locally"). It names an action and makes no privacy claim. Wren and Sage to confirm the label. | Supported by storage verification (label not in 06) |
| P4 | "Saved in this browser. You can find it in My assessments." | Results, confirmation line after a successful Save (`render.js` line 609) | S: UI-SAVE-S2/S3, UI-PERSIST-RELOAD (the saved records are listed in My assessments). S's table describes behaviour; it does not say the exact string was compared. | Supported by storage verification |
| P4b | "Removed. This saved assessment is no longer in My assessments." | Results, note after "Undo save" succeeds (`scamshield.js` line 358, `render.js` `setNote`) | S: UI-UNDO (Undo save removes exactly that record; a "Removed" note is shown). **O5:** the sentence confirms removal of the record from My assessments only and does not claim that no other traces exist, which is consistent with O5. | Supported by storage verification |
| P6 | "Saved assessments are stored in this browser. You can delete them one at a time, or use Reset app data to delete them all." | My assessments, footer (`assessments.js` line 107) | S: UI-PERSIST-*, UI-DELETE-ONE, T10-ui (Reset). **O5** applies to "delete them all": the sentence describes what the app deletes; bytes of deleted data can remain in the browser's own files (O5). The Reset dialog carries the approved limit note; this footer does not. Natty to decide whether P6 needs it. | Supported by storage verification (O5 applies) |
| P8 | "A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents." | My assessments, expanded saved record (`assessments.js` line 189) | S: T1, T2, T5, UI-SAVE-S2/S3, T20-ui (rendered saved view checked). | Supported by storage verification |
| P9 | "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen." | Save dialog error box, shown only for QUOTA, ABORTED, INVALID_RECORD (`messages.js` line 43) | S: ERR-QUOTA, ERR-ABORTED, ERR-INVALID_RECORD (text is P9, no link, nothing stored), MSG1. Quota and abort were **simulated** by overriding IndexedDB methods inside the page, not by a real full disk. | Supported by storage verification |
| P9c | "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again." (plus an "Open My assessments" link that opens a new tab) | Save dialog error box for BLOCKED, UNSUPPORTED, UNKNOWN and any other code | S: ERR-UNKNOWN, ERR-UNSUPPORTED, ERR-BLOCKED, ERR-RETRY, MSG1. NOT_FOUND, a missing code and an unknown code map to P9c at unit level only, not through the UI. | Supported by storage verification |
| P9blocked | "Another open copy of this app may be in the way. Close other copies and try again." | Save dialog error box, added after P9c when the code is BLOCKED (`messages.js` line 44) | S: ERR-BLOCKED, MSG1. Not in 06; it comes from 04 section 1.4 (see section 4, item 4). | Supported by storage verification |
| P13 | "1 saved item couldn't be read, so it isn't shown." or "[N] saved items couldn't be read, so they aren't shown." then (as in `public/`): "Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept." | My assessments, notice about unreadable records (`assessments.js` line 89) | S: Q4-ui (exact count, disclosure shown, nothing auto-deleted), Q4-ui-all, Q4c, T10-ui. **Differs from 06** (section 4, D-2; the text shown here is the live one). **O5** applies: "removes" describes the app's deletion; it does not claim that no browser-level trace remains. The sentence does not carry the limit note. | Supported by storage verification (wording differs from 06; O5 applies) |
| P14 | "Deletion is still waiting for other open copies of this app. Saved assessments can't be shown until it finishes." | My assessments, while a Reset is queued (`assessments.js` lines 35 and 43) | S: T11m, T11-ui (blocked Reset: calls reject BLOCKED at once, the deletion completes after the holder closes). Produced by a deliberately misbehaving test page. | Supported by storage verification |
| T16 | "Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept." | My assessments, helper text under the Reset button (`assessments.js` line 75) | S: T10-ui, T12-after-reset, Q4c (Reset removes readable and unreadable records; appearance key kept). **Differs from 06** (section 4, D-3; the text shown here is the live one). **O5** applies. | Supported by storage verification (wording differs from 06; O5 applies) |
| T17 | "Delete this saved assessment? It will be removed from My assessments." | My assessments, inline delete confirmation (`assessments.js` line 208) | S: UI-DELETE-ONE (inline confirmation; only that record removed). 06 also gives the buttons "Keep it" and "Delete assessment"; not compared here. | Supported by storage verification |
| P11-1 | "Assessments are not saved automatically. If you choose to save one, this browser keeps a short summary: when you checked, the overall result, the kinds of warning signs noted and any limits. It does not keep your image, the text read from it, or any links or QR code contents. You can delete saved assessments at any time in My assessments." | About, "Privacy and saved data", part "Saved assessments" (`about.html` line 53) | S: UI-NOAUTO, UI-NOAUTO-QR, T1, T2, UI-SAVE-S2/S3, UI-DELETE-ONE | Supported by storage verification |
| P11-2 | "Your browser remembers your appearance choice when browser storage is available. This preference is separate from your saved assessments. Reset app data keeps it." | About, part "Appearance setting" (`about.html` line 60, rechecked 2026-11-25; also `copy.js` `P11Appearance`, line 77) | S: T12-ui, T12-after-reset (choice persisted through reload and Reset, only one localStorage key), T13b, T13-ui-blocked (blocked localStorage: page works, choice holds for the page only). **Differs from 06** (section 4, D-1; the text shown here is the live one). | Supported by storage verification (wording differs from 06) |
| P11-4 | "Your browser may keep traces outside the app's control; browser site settings can clear more." | About, part "Outside the app's control" (`about.html` line 59); also the Reset dialog (`assessments.html` line 62), where it is already approved text | **O5**, observed in S section 7.3: after the Q4 seeding and Reset, strings from an unreadable record **written by the test itself** were found in a browser IndexedDB data file (`.ldb`) on disk, while none of the strings from app-saved records were found. This is information, not a pass or fail result. It supports keeping this limit and argues against any claim of forensic erasure. | Supported by storage verification (O5 is the supporting observation) |

### Reference only: already approved, listed because O5 touches them

These are class A (approved by Natty earlier). They are not up for decision here. In `public/` they are in `assessments.html` lines 58 to 62 and `copy.js` lines 90 and 91: "This permanently deletes all saved scan data stored by this app in this browser, including every saved result. Your appearance setting (light, dark or system) is kept. This cannot be undone. It does not affect anything outside this browser." and "Saved scan data was deleted. Your appearance setting was kept." S: T10-ui and T12-after-reset show the dialog text equals the approved text and that Reset deleted only the `scamshield` database. The dialog also carries the limit note (P11-4).

## 2. Group B: processing-location and network claims

These stay on hold and can be approved independently of groups A and C. None of them is in `public/`.

| ID | Exact wording | Where it would appear | Supporting evidence | Status |
|---|---|---|---|---|
| P1b | HELD, do not ship. Old text kept in 06 for the record only: "Your image is checked in this browser and is not sent to any server." | Upload and Processing, note (not present) | S: NET1 to NET6, all REVIEW. Page-attributed non-loopback requests: none observed. Four Chrome-initiated failed lookups to Google hosts appeared in every phase and on a blank page without the app. Forge's own note: until Natty decides on REVIEW from browser noise, privacy stays a design goal. Corrected C2 harness not yet run. | Requires network verification (C2 currently REVIEW) |
| P12 | HELD. 06 says only a statement about where the image is processed could go here, and only after Forge's network verification and Natty's approval. No exact sentence is proposed. | How it works, "What happens to your image" (not present; `how-it-works.html` has no such statement) | As P1b. | Requires network verification (C2 currently REVIEW) |

**Check that nothing from this group is in `public/`:** a text search of `public/*.html` and `public/js` (outside vendored files) for "not sent", "any server", "your device", "never leaves", "processed in", "checked in this browser" and "stays on" found no user-facing match (only the "locally" in P3-where1 and code comments). This was a search by Quill, not a Forge test. Forge should repeat it. Words that 06 section 7 bans until approval: "not sent to any server", "processed in this browser", "stays on your device", "never leaves".

## 3. Group C: other or unverified claims

| ID | Exact wording | Where it appears | Supporting evidence | Status |
|---|---|---|---|---|
| P3-where2 | "Other people using the same browser profile may be able to access it." | Save dialog (second sentence of `P.P3.where`) | None recorded. 06 section 4 item 12 calls it browser behaviour (any code on the same origin in the same profile can read IndexedDB), a design-time reading. It is Natty's own mockup sentence. | Otherwise unverified |
| P4c | "We couldn't remove it. You can delete it from My assessments." | Results, note when "Undo save" fails (`scamshield.js` line 351) | No Forge test of a failed Undo appears in S's results table. | Otherwise unverified |
| P5-1 | "This result is not saved automatically." (first sentence) | Results, above the actions (`render.js` line 553) | S: UI-NOAUTO, UI-NOAUTO-QR. Listed in group C only because P5 is one element; this sentence alone would belong in group A. | Supported by storage verification |
| P5-2 | "If you start a new scan or leave this page, it will no longer be on screen unless you save it." (second sentence) | Same element as P5-1 | None recorded. It depends on how the page clears the result on New scan and on leaving. S has no test of this. | Otherwise unverified |
| P9b | "We couldn't open your saved assessments. This can happen in some private windows or when the browser blocks storage. You can still check images." | My assessments, when history cannot open (`assessments.js` line 35) | S: T15b (indexedDB missing or throwing: save, list and reset reject UNSUPPORTED, analysis still runs). S 7.4: private browsing was **not** tested. The sentence's cause ("some private windows") is not tested, and the on-screen display of this sentence is not named in S's table. | Otherwise unverified |
| Res-intro | "Web addresses found inside your images are never turned into links." (second sentence of the intro: "Links on this page are chosen by the project team and open in a new tab. Web addresses found inside your images are never turned into links.") | Resources page, intro paragraph: `public/resources.html` line 41 | Code reading only. cipher-review's batch UI and storage review (security review retained privately), item 5, says it confirmed this behaviour claim "for the current code" and noted that the sentence is privacy-adjacent wording needing Natty's approval, to be rechecked whenever link rendering changes. Orion also relayed that the UI review supports it (Quill did not re-read that review for this row). Both are security reviews, **not test results**. Forge has recorded no runtime check of it. The sentence is about links in the app's results, not about where processing happens. It is not marked `pending-d4` in the page. | Otherwise unverified (supported by code reading; Forge runtime check pending) |
| QR-caption | "Where a QR code was found (outline drawn by OpenCV.js)". Used as both the image's alternative text (`QR_VIEW.alt`) and the visible caption (`QR_VIEW.caption`). | Results, Layer 3 QR view: `public/js/ui/copy.js` lines 150 and 151, used at `public/js/ui/render.js` lines 347 and 353 | Ordinary interface copy (class T, like the other tool labels). It says where a code was detected and which tool drew the outline. It makes no storage, processing-location or network claim. No Forge test of this wording is recorded. Listed for completeness. | Otherwise unverified (ordinary copy; no privacy claim) |
| QR-note | "The outline only shows where a code was detected and read. It is not a warning by itself. What the code contains is assessed separately, as described in the QR line above." | Results, Layer 3 QR view, paragraph under the figure: `copy.js` line 152, `render.js` line 355 | As QR-caption. The cipher-review batch review (item 4) notes the text says "It is not a warning by itself" and does not say safe or fraud. That is a security review, not a test. Matches Natty's fifth-set condition that detection stays separate from assessment of the contents. Listed for completeness. | Otherwise unverified (ordinary copy; no privacy claim) |
| P11-3 | "While you use the page, the image preview, the steps shown and the text read from your image are held temporarily by the page. The app discards them when you start a new scan, choose a different image or remove the image." | About, part "While you check an image" (`about.html` line 57) | None recorded. 06 says Forge confirms the discard behaviour (UX-089b in 08) before it can ship. S does not contain that test. It describes what the app discards, not where processing occurs. | Otherwise unverified |

## 4. Mismatches between 06 and `public/` (reported to Orion; Quill does not choose)

The first three are the 06-versus-`public/` discrepancies Natty asked to see side by side. In each, the text in the **`public/`** column is the one **live in the app today** (confirmed by Quill's search of `public/` on 2026-11-25: `about.html` line 60, `copy.js` lines 77, 79 and 81). The 06 column is the proposal text Wren owns. **Natty decides which becomes the approved text.** If Natty picks the 06 text, Sage changes `public/`; if the `public/` text, Wren updates 06. Quill chooses neither.

| ID | 06 (Revision 2, Wren) | `public/` (live, Sage) | Why they differ |
|---|---|---|---|
| D-1 (P11 part 2, appearance) | "If you choose light, dark or match my device, this browser remembers that choice. It is separate from your saved assessments. Reset app data keeps it." (06 line 94) | "Your browser remembers your appearance choice when browser storage is available. This preference is separate from your saved assessments. Reset app data keeps it." (`about.html` line 60, `copy.js` `P11Appearance`) | `public/` uses the D-B direction Natty gave in his third set. 06 section 4 still lists D-B as open, so 06 was probably not updated afterwards. The `public/` text adds the "when browser storage is available" caveat (supported by S: T13b, T13-ui-blocked). |
| D-2 (P13, unreadable items) | "[count sentence] Reset app data removes them, together with your saved assessments. Your appearance setting is kept." (06 line 47) | "[count sentence] Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept." (`copy.js` line 79, shown by `assessments.js` line 89) | `public/` follows Natty's Q4 Option A direction: "Clearly explain that Reset removes both readable and unreadable saved assessments while preserving the appearance preference." The count sentence is identical in both. |
| D-3 (T16, Reset helper) | "Deletes all saved assessments in this browser. Your appearance setting is kept." (06 line 154) | "Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept." (`copy.js` line 81, shown by `assessments.js` line 75) | The `public/` text adds "including any that could not be read", consistent with Q4 Option A and with D-2. |

Other items:

4. **P9blocked.** The sentence "Another open copy of this app may be in the way. Close other copies and try again." is in `public/` and in Forge's MSG1, but 06 only refers to it ("BLOCKED adds the 'another open copy' sentence"); its source is 04 section 1.4, which Quill did not re-read for this table.
5. **Results-screen button label.** The button that opens the Save dialog reads "Save assessment" (`render.js` line 594, rechecked 2026-11-25). 06 defines only the dialog buttons ("Cancel", "Save locally"). Not a privacy claim; listed as Save-open so Wren and Sage can confirm the label.
6. **New sentences not in 06's P-list.** The Resources intro sentence (Res-intro) and the QR-view texts (QR-caption, QR-note) are in `public/` but are not privacy or storage proposals in 06. They are listed here for completeness.
7. **No other differences found** in P1a, P3 (title, intro, both lists, where, delete), P4, P4b, P4c, P5, P6, P8, P9, P9c, P9b, P11 parts 1, 3 and 4, P14 and T17. Compared by Quill by reading both files on 2026-11-24, not by a tool. Not re-compared in full on 2026-11-25; only the three discrepancies and the button label were rechecked.

If Natty approves a sentence, the approved text must be the same in 06, `public/` and the user docs.

## 5. O5 (browser-level data remanence), as it affects the wording

O5 (S section 7.3) is a limitation, not a defect, and Natty's fourth-set message says to document it as a browser-level data-remanence limitation: no forensic secure erasure is implemented, and no claim is made that Reset removes all browser-level traces. It bears on every sentence that says something is "deleted" or "removed": P4b, P6, P13, T16, T17 and the Reset dialog. Those sentences describe what the app does. None of them says "no traces", and 06 section 7 bans "no traces" and "everything is deleted". Only P11-4 and the Reset dialog state the limit. Whether the limit note should also appear beside P6, P13 or T16 is a decision for Natty. Observation scope: one profile, one file, a record written by the test itself (S 7.3 and 7.4).

## 6. What would change a status

- Group A items stay "Supported by storage verification" only for the tested conditions. Edge (test 17) was NOTRUN. A QR-containing scan **with a Save** is still to be added by Forge (Natty approved it; S records that the QR-containing scan was not saved).
- Group B items change only when the corrected C2 harness has run, has had its independent review, and Forge's evidence says so. Strict mode stays: unattributed, ambiguous or insufficiently verified traffic remains REVIEW, never PASS. Even then, Natty must approve the exact words.
- Group C items need a test written for them or a decision to drop or reword them.
- Natty approves the exact words. Nothing is approved by this file.
