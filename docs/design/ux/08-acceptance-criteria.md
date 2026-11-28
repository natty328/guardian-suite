# 08 Acceptance criteria (for Forge and Natty)

Status: Planned. These are checks to run against a build. This file is not test evidence. Method: **A** = can be automated (DOM, storage or string checks), **M** = manual (keyboard, screen reader, zoom, visual). Each check needs a recorded result: who ran it, how, what was observed. If a required check is not done, accessibility verification is incomplete and the gap is listed. For screen-reader checks, name the reader, browser and operating system. Synthetic data only (fictional text such as "URGENT ACCOUNT ALERT ..."). Wording marked P in 06 must be Natty-approved before the wording criteria can pass.

## 1. Structure and navigation

| ID | Criterion | M |
|---|---|---|
| UX-001 | Every page has one `header`, one `nav` labelled "Main", one `main`, one `footer`; the first Tab stop is a "Skip to main content" link that moves focus to `main` and is visible when focused. | A, M |
| UX-002 | Primary navigation is exactly Home, My assessments, About plus the Appearance control, in the same order on every page; the current page link has `aria-current="page"`. | A |
| UX-003 | The footer contains How it works, Resources and About in the same order on every page. About contains links to How it works and Resources. | A |
| UX-004 | Each page has one H1, no skipped heading levels in `main`, a unique descriptive `<title>`, and `lang` set. | A |
| UX-005 | QR Guardian, PrivacyLens and RedactRight cards show "Coming soon" as text, contain no link or button, and are not in the tab order. The ScamShield card has one link. | A |
| UX-006 | The hero entry and the ScamShield card link have the same accessible name, "Check something suspicious". | A |
| UX-007 | The breadcrumb is a `nav` with an accessible label, the last item is not a link and has `aria-current`. It appears on the ScamShield page in every stage, and on no other page (R9). | A |

## 2. Upload and preview

| ID | Criterion | M |
|---|---|---|
| UX-010 | A real `input type=file` with a visible label "Choose an image" opens the picker with Enter and Space; the whole upload can be done without drag and drop (2.5.7). | M |
| UX-011 | The supported types and the size limit shown on the page and in rejection messages equal the constants the validator enforces (compare text to constants; test a file just over the limit). | A |
| UX-012 | Choosing a valid file shows the Preview stage and does not start processing; no pipeline call occurs until "Check this image" is activated. | A |
| UX-013 | The Upload stage states that a preview appears before anything is checked (T3). | A |
| UX-014 | An unsupported file, an empty file, more than one dropped file and an oversized file each show the message from 03 section 5 in the alert region, change no stage, and leave focus in place; the person can retry by keyboard. For more than one file none is accepted. | A, M |
| UX-015 | Dropping a file outside the drop area does not navigate the browser away from the app. | M |
| UX-016 | While dragging over the drop area, the text changes to T5 (not color only). | M |
| UX-017 | "Try a sample image" loads a bundled image with no network request, the preview calls it a sample, and the result has no Save control and shows T12. | A, M |
| UX-018 | The preview shows the selected image, with file name, type and size as plain text set via `textContent`; the image's alternative text is the fixed sentence in 05 section 4, not the file name. | A |
| UX-019 | "Choose a different image" replaces the preview and clears any earlier results. "Remove image" returns to Upload with focus on the Upload H2. At most one preview object URL is live at any time, and none remains after Remove, New scan or leaving the page. | A (test hook) |
| UX-020 | Activating "Check this image" twice quickly starts exactly one pipeline run. | A |

## 3. Processing and errors

| ID | Criterion | M |
|---|---|---|
| UX-030 | The stage list contains only the five stages in 03 section 2 (or the stages confirmed by Sage and Vera as the real events), each with a text state ("Waiting", "In progress", "Done", "Couldn't finish"). | A |
| UX-031 | No "%" character, no determinate progress bar, no time estimate, and no phrase such as "a few seconds" appears in the Processing stage. | A |
| UX-032 | No stage shows "Done" before its real completion event, checked by instrumenting a run; no timer-based padding exists in the code path (code review). | A, M |
| UX-033 | Each start of stages 1 to 4 is announced once in the polite status region as "Step N of 5: ...". Sub-status lines in stage 4 are not announced. A "Step 5 of 5" message may be sent but is not required to be seen or heard (R2). | A, M |
| UX-034 | "Cancel" is focusable and works during stages 1 to 4 (use a synthetic slow or large image to reach them); it returns to Preview with the image kept and focus on the Preview H2, and the status says "Checking was stopped." | M |
| UX-035 | On completion, focus is on the results headline H2; on failure, focus is on the error H2. No second announcement duplicates it. | M |
| UX-036 | Each pipeline error code in 03 section 4 produces its message, the right buttons, a visible "Error code: X" line, and keeps the image chosen. An unknown code produces the generic message. | A |
| UX-037 | No looping animation exists in the Processing stage, with or without `prefers-reduced-motion`. | M |
| UX-038 | While stages 1 to 4 run, Tab reaches Cancel and the header links, and the page responds to key presses. The page is not required to respond during stage 5. | M |
| UX-038a | The Processing stage never hides or disables Cancel during stage 5. If Cancel is handled after the result exists, the result is shown, the T17a message is in the polite region, and focus is on the results headline (R2). | A, M |
| UX-039 | If the environment lacks required APIs, the T20 message replaces the Upload stage and other pages still work. If scripting is off, T21 shows. | A, M |

## 4. Results

| ID | Criterion | M |
|---|---|---|
| UX-040 | For all four states, the headline text equals `assessment.state` exactly (string equality); no added words (for example "identified"). | A |
| UX-041 | For N1 with `qr` `unexamined`, the headline equals `qrStatus` and the second line equals "No specific warning signs were identified in the text." exactly. | A |
| UX-042 | When `qr` is `undecoded` or `unexamined` for Strong, W1 or U, the `qrStatus` line is visible without interaction directly under the headline. | A |
| UX-043 | `summary` on screen equals `assessment.summary` exactly and is visible without interaction. | A |
| UX-044 | Every string in `caveats` is visible without interaction next to the headline. Every string in `limitations`, and `coverage` when present, is visible without interaction. | A |
| UX-045 | Every sign with `severity` "significant" is visible without interaction with category, explanation, labelled evidence and a text severity label. With more than 6 signs, a button "Show N more signs" states the exact hidden count and reveals them in place. | A |
| UX-046 | The set of distinct recommendation strings on screen equals the set of distinct `signs[].recommendation` strings, each shown once, unchanged. | A |
| UX-047 | N1 and Unable results show no checkmark or success styling and none of the words "safe" (outside the approved N1 sentence), "verified", "all clear". | A, M |
| UX-048 | In a grayscale rendering, the four states remain distinguishable by text and icon shape. | M |
| UX-049 | DOM order in layer 1 is: headline, QR line, incomplete notice, caveats, summary, signs, next steps, limits, P5, actions, then the two disclosures. | A |
| UX-050 | When extraction status is `partial`, an "incomplete check" notice lists what worked and what could not be done from the table in 02 section 6; when `complete`, it is absent. It never replaces the headline. | A |
| UX-051 | "Why these signs matter" and "How we looked at your image" are buttons with `aria-expanded` and `aria-controls`, closed by default, with the panel directly after the button, and focus stays on the button. | A |
| UX-052 | No critical item listed in UX-040 to UX-046 exists only inside a closed disclosure. No disclosure is nested inside another. | A |
| UX-053 | For `qr` `examined`, the examined line is in "What this check cannot tell you" and no QR line contains "verified". | A |
| UX-054 | Layer 2 shows content only for categories present in the result; text matches the final reviewed and sourced copy (not the draft in 02 until reviewed). | M |

## 5. Untrusted text and links

| ID | Criterion | M |
|---|---|---|
| UX-060 | In any container that holds OCR text, evidence, QR contents, extracted URLs or file names, there is no `<a>`, no `href`, no `role="link"`, no `tabindex`, no `onclick`. | A |
| UX-061 | Feeding `<script>window.__x=1</script>`, `<img src=x onerror=...>` and `javascript:void(0)` through the pipeline shows the strings as visible text, adds no elements, leaves `window.__x` undefined and creates no link. | A |
| UX-062 | Each untrusted block has a visible label from T11 and `aria-labelledby` linking it; computed style shows no underline and a default cursor. | A |
| UX-063 | Clickable external links exist only on Resources; each has `rel="noopener noreferrer"`, a visible name, and the text "(opens in a new tab)" if it opens one. Results-stage links to About, How it works or Resources open in a new tab with the same indicator. | A |
| UX-064 | A 2,000-character unbroken string in evidence and in the text read causes no horizontal scrollbar at 320 CSS px. | M |
| UX-065 | Non-address QR payloads are hidden by default behind "Show the text inside the QR code" and are not remembered; address payloads are shown as plain text. (Applies once Cipher confirms 09 Q8.) | A, M |

## 6. Layer 3

| ID | Criterion | M |
|---|---|---|
| UX-070 | Layer 3 images are the real pipeline previews from the result; a preview kind absent from the result is not shown and no placeholder appears. Each has a fixed text alternative and a caption. | A |
| UX-071 | Every number in layer 3 (confidence, timings, sizes) equals a field of the result object (the reading score equals the result's confidence times 100, rounded); none is shown when the field is missing. The reading score is also not shown when it is 0 or when no text was read. It has no "%" character, bar, colour band or quality word, and the explanation sentence in T17d follows it (R7). | A |
| UX-071a | The layer 3 section "What we did, in order" lists the five stages of the run in order with a text state, appears for every live result, and does not appear in a saved record (R5). | A |
| UX-071b | When the applied steps are only grayscale, "No other changes to your image were needed." follows the steps list; when no step ran, "No changes to your image were needed."; when any other step ran or a step was skipped with a reason, neither sentence appears (R6). | A |
| UX-072 | The steps list matches the plan and applied steps of the result, with the stored reason for skipped steps. | A |
| UX-073 | Layer 3 states the difference between reading, checking and verifying. | M |
| UX-074 | The stage list from the run is shown with "Couldn't finish" on the failed stage in a partial run. | A |

## 7. Save

| ID | Criterion | M |
|---|---|---|
| UX-080 | Opening the Save dialog and pressing Cancel or Escape leaves the IndexedDB store unchanged (zero records). Records are written only after "Save locally". | A |
| UX-081 | The dialog has `role="dialog"` and `aria-modal="true"`, is named by its visible title, receives focus on the title, contains Tab and Shift+Tab, closes on Escape, ignores clicks outside, and returns focus to "Save assessment" on Cancel. The page behind is inert. | M |
| UX-082 | The dialog text equals the approved wording in 06 section 8 (P3-title, P3a, P3-keeps with the revised fifth bullet, P3-notkeeps, P3-where1, P3-where2, P3-delete) and covers: not saved automatically, what is kept, what is not kept, where it is stored, same-profile access, how to delete. P3-where2 is Conditional: until Forge's shared-profile check passes it keeps a pending marker and is not claimed as released. | A, M |
| UX-083 | The dialog contains no checkbox; "Cancel" and "Save locally" are the same size, both reachable by keyboard at 200% zoom and at 320 CSS px. | M |
| UX-084 | After a successful save, the dialog is closed, a status message (P4) appears and has focus, Save assessment is replaced by "Undo save" and "Open My assessments", the record count is one higher, and a second save of the same result is not possible. | A, M |
| UX-085 | "Undo save" removes only that record, shows P4b (and not any statement that no other traces exist), restores Save assessment and moves focus to it. On a forced delete failure, the approved P4c text ("We couldn't remove this saved assessment. You can check My assessments and try deleting it there.") is shown, "Removed" is not shown, the text does not promise a later delete will work, and the record still exists. P4c is Conditional until this check is recorded. | A, M |
| UX-086 | On a forced storage failure with error code `QUOTA`, `ABORTED` or `INVALID_RECORD`, the dialog stays open, P9 is announced as an alert, the result stays on screen, "Try again" and "Cancel" work, no record exists, and no record content appears in any message. | A |
| UX-086a | On a forced failure with code `UNKNOWN` (or any code not on the UX-086 list), P9c is shown instead of P9; the strings "not added", "not saved" and "nothing was saved" do not appear; "Open My assessments" opens in a new tab and the result stays on screen. For `BLOCKED` and `UNSUPPORTED`, the text follows Natty's decision D-A (06 section 3). | A |
| UX-087 | The saved record's `scannedAt` equals the time analysis completed, not the time Save was pressed, and the list labels it "Checked". | A |
| UX-088 | If a preview of the saved text is shown in the dialog, it equals the text later rendered in record detail for the same record. | A |
| UX-089 | A saved record contains exactly the 10 approved keys and none of the canary strings (storage proposal section 8 tests 1 to 3); this criterion defers to Forge's storage tests. | A |
| UX-089a | Parity of the Save dialog with the allow-list: for a record saved from each of the four states, every item under "If you save, this browser will keep" corresponds to at least one stored field, every stored field (`id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion`) is covered by some item, and nothing under "will not include" appears in the stored record (06 section 4). | A, M |
| UX-089c | Revision 3 wording sync: every item in 06 section 8.1 appears in its intended location with the exact approved text, in light and dark appearance and in each applicable dialog or conditional state. P1b and P12 text appears nowhere. Items marked Conditional keep a pending marker until Forge records the named check; if a check cannot be established the item stays conditional or held and is reported. | A, M |
| UX-089d | P5 appears only where Save assessment is available and never on the practice sample. | A |
| UX-089e | P11-3 condition (targeted state check): after New scan, replace-image and remove-image, previous image data, extracted text, and assessment and processing information are absent from the application's active state (not merely hidden), and previously saved summaries are unchanged. The wording makes no claim of secure memory erasure or control over browser traces. | A, M |
| UX-089f | Res-intro condition (synthetic addresses only): OCR-extracted and QR-decoded web addresses render as non-clickable text, curated Resources links open in a new tab with the visible indicator, and no extracted address becomes a link. Recheck when link rendering changes. | A |
| UX-089g | QR figure caption and alternative text equal "Where a QR code was found (outline drawn by OpenCV.js)"; the QR-note equals the approved text and does not refer to "the QR line above". | A |
| UX-089b | Temporary processing data: after New scan, "Choose a different image" and "Remove image", the preview object URL is revoked, no preview or text from the earlier image remains in the page, and IndexedDB holds no new record. Forge states what it could and could not inspect; browser-level traces (caches, history, operating system) are out of scope and are not claimed either way. | A, M |

## 8. My assessments

| ID | Criterion | M |
|---|---|---|
| UX-100 | Records are listed newest first by `scannedAt`; the count text is correct for 1 and many. No sample or invented record appears. | A |
| UX-101 | Each row shows "Checked" date and time, the state label as text with an icon shape, and "Signs noted: N" equal to the number of `findingIds`. | A |
| UX-102 | Each row has an expand button named "Checked <date and time>, <state>" with `aria-expanded`, and a separate "Delete" button named with the date and time. Neither is nested in the other. | A |
| UX-103 | Record detail shows only text from the approved lookup tables and P8; no canary string, evidence, link, QR contents, file name or OCR text appears (storage tests 2, 7 and 8). | A |
| UX-104 | "Delete" opens an inline confirmation under that row and moves focus to "Keep it"; in the DOM and on screen "Keep it" comes before "Delete assessment" (stacked, Keep it on top) and they are the same size (R14); both buttons have `aria-describedby` for the question. "Keep it" returns focus to that row's Delete. | M |
| UX-105 | "Delete assessment" removes exactly one record, announces "Assessment deleted.", updates the count and moves focus as specified in 04 section 2.4. A forced delete failure keeps the record and shows the error. | A, M |
| UX-106 | Deleting one record takes the same number of activations as saving one (two). | M |
| UX-107 | "Reset app data" is a button (not a small link), at least 44 px high, with the sentence T16 exactly as approved ("Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept.") and the O5 notice beneath it. It is present only when records or unreadable items exist. | A |
| UX-108 | The Reset dialog uses `role="alertdialog"`, text equal to the approved wording (title, body, buttons), focus on "Cancel", Escape cancels, focus returns to the Reset button. | A, M |
| UX-109 | After a successful Reset the success line is shown verbatim, `guardian-suite.appearance` is unchanged, the list shows the empty state, and no other storage key was cleared. | A |
| UX-110 | When deletion is blocked, the blocked line is shown verbatim, the interface never says "deleted", and "Try again" and "Close" work. | A |
| UX-110a | After a blocked Reset is closed with "Close", the deletion stays queued; while it is, this tab's My assessments shows the approved P14 text (06 section 8; Conditional until this check is recorded) (not P9b, not the empty state). When the other copies close and the deletion completes, "Try again" leads to the empty state. | A, M |
| UX-111 | Empty state shows heading, sentence and the "Check something suspicious" link, and no Reset control. | A |
| UX-112 | A forced IndexedDB failure shows the approved P9b text (06 section 8) with "Try again", the empty-state text is not shown, no text suggests saved assessments were deleted, and image analysis still works without saving. P9b is Conditional until recorded. | A |
| UX-113 | While loading, only the loading status shows; the empty state does not flash before the result is known. | M |
| UX-114 | With one or more unreadable records, the readable ones are listed and the notice P13 shows the correct count, uses the singular form for one item, says "Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept." (D-2). After Reset, those unreadable items no longer exist and `guardian-suite.appearance` is unchanged. | A |
| UX-115 | Saved records persist after refresh and after closing and reopening the browser. | M |

## 9. Pages and appearance

| ID | Criterion | M |
|---|---|---|
| UX-120 | How it works describes the five real steps and the reading, checking, verifying distinction, and makes no accuracy claim and no privacy claim beyond Natty-approved text. | M |
| UX-121 | Resources has two groups; every link has been verified and its check recorded by Quill or Forge; it includes the GitHub repository and the assignment guide (D1). | M |
| UX-122 | About has sections for mission, how ScamShield works, privacy and saved data, limits, data controls, acknowledgments, and links to How it works and Resources. | M |
| UX-123 | A text search of all interface strings finds none of the phrases in 06 section 7, other than permitted engine output and the four approved strings. | A |
| UX-124 | The Appearance control offers "Match my device", "Light", "Dark" as visible text, is operable by keyboard, applies without reload, persists, and shows no error if storage is blocked. | M |
| UX-125 | Every privacy or storage sentence in the build matches a P entry marked Approved by Natty. | M |

## 10. Cross-cutting accessibility

| ID | Criterion | M |
|---|---|---|
| UX-140 | Every function is operable by keyboard alone; Tab order equals visual order at 1280 and 320 CSS px; there is no keyboard trap outside the dialogs. | M |
| UX-141 | A visible focus ring (at least 2 px, at least 3:1 against surroundings) appears on every focusable element in both appearances, and is never hidden by fixed chrome or a dialog edge. The header is not sticky or fixed (R1). | M |
| UX-141a | In a 320 by 640 CSS px viewport with a synthetic 1080 by 2400 image, the Preview image renders at most 16rem high, and with the Preview H2 at the top, scrolling by at most 640 px shows the whole "Check this image" button (R3). Forge records the measured offset. | M |
| UX-141b | The Appearance control is a native `select` with the visible label "Appearance"; choosing a value applies it at once, focus stays on the select, no dialog or announcement appears (R12). | M |
| UX-141c | If a sun or moon icon is shown beside the Appearance label (05 section 4a): the icon is `aria-hidden="true"` (and `focusable="false"` if SVG), has no `title`, `alt` or text, is not a tab stop and has no click handler; the select's accessible name is exactly "Appearance" (read from the accessibility tree); the visible label is present at 200% zoom and 320 CSS px; the icon is a local asset (no external request in the network log); in forced-colors mode it is still visible. | A, M |
| UX-142 | All targets are at least 44 by 44 CSS px with at least 8 px between neighbors, or meet a stated WCAG 2.5.8 exception. | A, M |
| UX-143 | At 200% zoom on 1280 by 800 and at 320 CSS px width, all screens work with no horizontal scrolling and no loss of function. | M |
| UX-144 | With the 1.4.12 text-spacing overrides applied, no text is clipped or overlapped. | M |
| UX-145 | With `prefers-reduced-motion: reduce`, no non-essential transition or animation runs. | M |
| UX-146 | Contrast meets 4.5:1 (text), 3:1 (large text, icons, component boundaries) in light and dark, including tinted result panels. | A, M |
| UX-147 | Result state, severity, stage state, drag-over, errors and the destructive Reset button are each identifiable without color. | M |
| UX-148 | Two live regions (polite, assertive) exist at load; messages match 05 section 3; no event is announced twice. Tested with a named screen reader, browser and operating system. | M |
| UX-149 | Decorative icons are hidden from assistive technology; informative images have the text in 05 section 4. | A |
| UX-150 | Body text computes to at least 16 px and scales to 200% with browser text zoom. | A, M |
| UX-151 | The interface contains no time limit, countdown or urgency wording. | A |
| UX-152 | Both appearances were reviewed for every screen and state above. | M |

## 11. Manual walk-throughs (checklist for Forge or Natty; synthetic data; no real users)

Run each on Chrome (primary target), and record any other browser separately. Each task passes if the listed criteria pass and the task is completed without help.

1. Keyboard only: Home to a sample check to results to save to My assessments to delete one (UX-010, 012, 034, 035, 080 to 085, 100 to 106, 140, 141).
2. Screen reader (name it): the same task, listening for the order in 05 sections 2 and 3 (UX-033, 035, 081, 084, 104, 148).
3. 200% zoom and a 320 px window: upload, results with several signs, Save dialog, Reset dialog (UX-083, 143, 144).
4. Each engine state with a synthetic fixture: Strong, W1, N1, U1, U2, U3, and the QR cases none, undecoded, unexamined (three kinds), examined (UX-040 to 053).
5. Failure paths: oversize file, wrong type, forced timeout, forced storage failure, blocked reset (UX-014, 036, 086, 110, 112).
6. Hostile strings through the pipeline (UX-060 to 064).
7. Both appearances for steps 1 to 5 (UX-146, 152).

Future validation (not part of this milestone, needs Natty's approval): usability testing with representative older adults, teenagers and assistive-technology users. No claim of preference or ease for any group is made from this checklist.
