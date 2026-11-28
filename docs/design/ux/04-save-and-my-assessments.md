# 04 Save consent and My assessments

Status: Planned. Stays inside the approved storage allow-list (`docs/storage/schema-v2-proposal.md`): `id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion`. This spec needs no other field. All privacy and storage sentences here are **PROPOSED — pending Natty approval (D4)** unless marked A (already approved). Exact text is in `06-proposed-wording.md`. Nothing may say that images stay on the device until Forge verifies it.

## 1. Save flow

```
Results --Save assessment--> Save dialog --Cancel--> Results (focus on Save assessment)
                                  |
                              Save locally
                                  |
          success --> in-place confirmation with "Undo save" and "Open My assessments"
          failure --> dialog stays open, error shown, "Try again" / "Cancel", result still on screen
```

**[REQ]** Saving is always user-initiated (brief 11.7). Opening the dialog writes nothing. Nothing is written until "Save locally" is pressed. Cancel writes nothing.

### 1.1 The dialog

Modal dialog (`role="dialog"`, `aria-modal="true"`, accessible name from its visible title "Save this assessment?"). **[GUIDE]** W3C APG: when a dialog has several paragraphs or lists, initial focus goes to a static element at the top (the title, with `tabindex="-1"`), not to a button.

Content, in this order (exact text, slot P3):
1. Title: "Save this assessment?"
2. One line that assessments are not saved automatically and the person chooses (P3a).
3. "If you save, this browser will keep:" a short list of the five kept items (four plain-language items plus "Technical information used to manage your saved assessment (a random ID, app version and data-format version).").
4. "The saved assessment will not include:" a short list of the not-kept items. This is about the saved record only; it says nothing about temporary processing data or browser traces.
5. Where it is kept and who might see it: "Your saved assessment will be stored locally in this browser." (P3-where1, Approved) and "If you share this browser profile with someone else, they may be able to view your saved assessments." (P3-where2, Conditionally approved, verification pending). Exact text and statuses in 06 section 8.
6. How to delete: "You can delete it at any time from My assessments."
7. Optional disclosure "See exactly what will be saved" (**[PREF]**), showing the same text the saved record will show (state label, date and time, summary from the approved table). It uses the same renderer as record detail, so it cannot disagree with what is stored.
8. Buttons: "Cancel" and "Save locally", equal size, Cancel first in reading and tab order.

Covers every item in brief 11.7: not saved automatically, what is kept, where, what is not kept, same-profile access, how to delete. Revision 2: each "kept" item is traced to a schema field in the table "Save consent vs implemented allow-list" in 06 section 4 (the earlier list omitted `id`, `schemaVersion` and `appVersion`). Does not repeat the mockup's processing claim ("designed to process your scans on your device") because privacy wording about processing is gated on Forge's network verification and Natty's approval (D4). A Tier B sentence is held in 06 for use only after that.

Behavior:
- Escape and Cancel close the dialog and return focus to "Save assessment" (the element that opened it). A click outside does nothing, so the dialog is not dismissed by accident.
- Tab and Shift+Tab stay inside the dialog; the page behind is inert (no focus, hidden from screen readers).
- The dialog scrolls inside itself at 200% zoom and on small phones; both buttons are reachable by scrolling and are never covered by fixed page chrome (2.4.11); no page chrome is sticky (R1).
- No timer. No countdown.

### 1.2 Does an acknowledgment checkbox help or add friction? Recommendation: do not add one

Question from the brief (11.7). Options compared:

| Option | Effect |
|---|---|
| A. Dialog with a notice and a deliberate "Save locally" button (recommended) | One deliberate act, at the moment of the decision, with the consequences printed above the button. Cancel is equally prominent. |
| B. Same dialog plus a "I understand" checkbox that enables Save | Adds one more control, one more target, one more state (a disabled button or an error "please tick the box"), and one more thing to read aloud and operate by keyboard and screen reader. |

Reasoning:
1. **[GUIDE]** NN/g (confirmation dialogs) says to name the outcome on the button, to avoid defaulting to "Yes", and warns that frequent or redundant confirmations train people to click through without reading. "Save locally" already names the outcome. A checkbox is a second confirmation for the same decision.
2. **[GUIDE]** W3C COGA asks that consequences be stated before an action and that processes avoid unnecessary steps. The dialog states consequences; the checkbox does not add information.
3. **[REQ]** WCAG 3.3.4 (error prevention for legal, financial or data submissions) targets submissions that are hard to reverse. A saved record here holds no image, text or links and can be deleted in two steps, and "Undo save" is offered immediately. So the safeguard the criterion asks for is already present, with reversibility rather than extra ticking.
4. **[PREF]** A disabled Save button until a box is ticked can read as pressure or as a puzzle to an anxious person, and the follow-up error ("You must tick the box") sounds like blame. It also adds an extra keyboard stop.
5. **[ASSUME]** A checkbox may feel more formal to some people, but this spec found no source comparing consent checkboxes with notice-plus-button for this kind of local, deletable record. That is a design judgment, not an empirical result, and can be tested with representative people later.
6. Keeping the decision visible and reversible respects the rule that deleting must not be harder than saving: both take two activations (see 2.4).

Revisit only if Natty or a later legal review requires an explicit consent record, or testing shows people save without reading.

### 1.3 After saving

- **[REQ]** Success is stated in a polite status message and shown in place of the Save button: "Saved in this browser. You can find it in My assessments." (P4). Focus moves to that message (a static element with `tabindex="-1"`), so a screen-reader user hears the outcome.
- The message holds two buttons: "Undo save" (removes the record just created) and "Open My assessments". The Save button is not shown again for this result, so duplicate saves are not possible.
- "Undo save" deletes only the record just created. The status says "Removed. This saved assessment is no longer in My assessments." (P4b). It confirms the removal of that record and does not claim that no other traces exist. The Save assessment button returns and takes focus. If the removal fails, the confirmation stays and a polite message says "We couldn't remove this saved assessment. You can check My assessments and try deleting it there." (P4c, Conditionally approved; it does not promise a later delete will work); "Removed" is never shown unless `deleteOne` resolved.
- The saved record's time is the moment analysis completed, not the time of pressing Save; the list labels it "Checked" (storage proposal Q1).

### 1.4 Failure and edge states

| State | Behavior |
|---|---|
| Save fails, and the error code confirms nothing was written (`QUOTA`, `ABORTED`, `INVALID_RECORD`) | The dialog stays open. An alert says: "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen." (P9) plus "Try again" and "Cancel". No record content appears in any message. The scan result is unaffected. |
| Save fails and the outcome is not confirmed (`UNKNOWN`, any other or missing code; `BLOCKED` and `UNSUPPORTED` until Natty decides D-A in 06) | The dialog stays open. An alert says: "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again." (P9c). Buttons: "Open My assessments (opens in a new tab)", "Try again", "Cancel". The interface never says "not saved" or "nothing was saved" in this state. |
| Upgrade or reset blocked by another open copy of the app | Revision 3: for a Save blocked by another open copy, the text is P9blocked: "Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again." (Conditionally approved). It replaces the earlier added sentence "Another open copy of this app may be in the way. Close other copies and try again." Which error codes show it versus P9c: see 06 section 8.3. |
| Sample result | No Save control. A line explains: "This is a sample, so there is nothing to save." (slot T12). |
| Result is the engine's "Unable to assess" | Save is still available (a person may want a record that a check was inconclusive). The record is valid under the allow-list. |
| Duplicate press | One dialog, one save. A second activation during the write does nothing. |

## 2. My assessments

H1 "My assessments". Focus lands on the H1 when the page opens by navigation (the browser handles it; Sage sets focus to H1 only for in-page changes).

### 2.1 States

| State | What the person sees |
|---|---|
| Loading | A short line in a polite status region ("Loading your saved assessments"), no spinner. Replaced by one of the states below. The empty state is never shown while loading. |
| List | Intro sentence (C). Count line, correct singular and plural ("1 saved assessment", "3 saved assessments"). Rows, newest first by `scannedAt`. Footer note P6. "Reset app data" control. |
| Empty | H2 "No saved assessments yet", one sentence, and a link "Check something suspicious". "Reset app data" is not shown because it would do nothing (no dead controls). |
| Storage failure | **[REQ]** A distinct error, never the empty state (it would wrongly suggest nothing is saved). "We couldn't open your saved assessments. Your browser may be preventing access to saved data. You can still check images without saving an assessment." with "Try again" (slot P9b, Conditionally approved). It must not suggest saved assessments were deleted. |
| Partial (some records unreadable) | Readable records are listed. A notice says how many items could not be read and are not shown, using the count storage returns, and points to "Reset app data" as the way to remove them, and says "Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept." (slot P13, Approved, D-2; only Reset removes unreadable items, storage Q4, Natty's). Auto-deleting unreadable items is not designed in, because deleting without the person's choice conflicts with user agency; this follows storage open question Q4 (09, Q6). |
| Reset blocked / done | See 2.5. While a blocked Reset is still queued in the browser, this tab's storage calls fail at once, so the list shows P14 ("Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes.", Conditionally approved) with "Try again", not P9b and not the empty state. **Presentation conditions (2026-11-26):** P14 shows only when a pending deletion is established (a Reset started by this tab is still pending). When access to saved assessments is blocked and no pending Reset is established, the list shows P14b ("Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again.", Conditionally approved, pending runtime verification) with "Try again". P9b keeps its existing condition. None of these may be shown as the empty state or suggest saved assessments were deleted. |

### 2.2 A row

Collapsed row content: "Checked" date and time (device locale, with the time), state label as text with an icon shape (from the approved state labels: "Strong warning signs", "Worth a closer look", "No specific warning signs identified", "Unable to assess"), and "Signs noted: N" where N is the number of finding ids (zero for N1 and Unable). The mockup's per-row subtitles (for example "Sensitive information request") are not stored; category names are derivable from ids but a record can have several, so the count is used instead (09, C15).

Two buttons per row, never nested:
- the row's main control, a disclosure button whose accessible name includes the date and state, for example "Checked November 24, 2026 at 11:42 AM, Strong warning signs", `aria-expanded`, whole row width as the target (44 px minimum height);
- "Delete", visible without expanding, named "Delete assessment from November 24, 2026 at 11:42 AM". It is separate from the expand control so a tap on the row cannot delete.

### 2.3 Record detail (inline, opened by the row button)

Shows only text from the approved lookup tables (storage proposal section 7). Rendered from codes with `textContent`. Nothing user-derived is shown because none is stored.

1. State label.
2. Summary description for `summaryCode`, plus the approved Strong disclaimer for Strong, plus the approved official-channel sentence for U1 to U3.
3. QR line for `qr` and `qrKind` (approved lookup, Q9 draft lines), with the approved QR disclaimer where the table pairs it.
4. Caveat descriptions for each `caveatCode`.
5. "Warning signs noted": the approved description for each finding id, as a list.
6. The fixed limitations note ("This check looks only for certain common warning signs, in English text. ...").
7. Note P8: "A saved assessment keeps only a short summary. It does not include your image, the text from it, or any links."

Not shown, because it is not stored: evidence text, the engine's recommendations, links, QR contents, image, file name. **[ASSUME]** A saved record therefore has no "What you can do next" section. For U1 to U3 the approved next-step sentence is present. For Strong and W1, a fixed next-step line would help, but no approved text exists. Optional line for Natty to approve: slot T15, "Check anything like this through an official channel you already know, not through the message." Not included until approved (09, Q7).

### 2.4 Delete one

- Pressing "Delete" opens an inline confirmation directly under that row (no modal). Text (C, covers storage per P-class): "Delete this saved assessment? It will be removed from this browser." Buttons, in this order in the DOM and visually (R14): "Keep it", then "Delete assessment". When the row is narrow they stack with "Keep it" on top. Same size and same weight; neither is a default "Yes". **[GUIDE]** NN/g: name the outcome on each button. The safe choice comes first, as "Cancel" does in the dialogs, so keyboard order, visual order and the focus target agree.
- Focus moves to "Keep it" (**[GUIDE]** W3C APG: for irreversible actions focus the least destructive control). Both buttons have `aria-describedby` pointing at the question so the screen reader reads it.
- "Keep it" closes the confirmation and returns focus to that row's Delete button.
- "Delete assessment" removes exactly that record, then says "Assessment deleted." in the status region and moves focus to the next row's expand button (or the previous one if it was last, or the empty-state heading if none remain). The count updates.
- **[REQ]** Deleting is not harder than saving. Saving is two activations (Save assessment, Save locally) and Undo is one. Deleting is two (Delete, Delete assessment). If delete fails: "We couldn't delete that. Try again." (C) with the record still shown.
- A short inline confirmation (not a modal) is a **[PREF]**: the data is a small summary, and a modal for every delete would be routine friction.

### 2.5 Delete all: "Reset app data"

**[REQ]** Natty approved the user-facing label "Reset app data" and its confirmation (storage proposal section 6, class A). The mockup's "Delete all" is not used as the label. The control sits under the list with the visible sentence "Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept." (T16, Approved, D-3) and beneath it "Your browser may keep traces outside the app's control; browser site settings can clear more." (O5, Approved), so the label's effect and its limit are clear. Scope in the code: Reset deletes only the IndexedDB database "scamshield" (all saved assessments, including unreadable ones). It keeps the appearance key and touches nothing else. It is a real button, 44 px high, not a small red link. Destructive meaning is carried by words, not only color.

Dialog (`role="alertdialog"`, `aria-modal="true"`), wording verbatim from the approved text:
- Title: "Reset app data?"
- Body: "This permanently deletes all saved scan data stored by this app in this browser, including every saved result. Your appearance setting (light, dark or system) is kept. This cannot be undone. It does not affect anything outside this browser."
- Limit note shown with it: "Your browser may keep traces outside the app's control; browser site settings can clear more."
- Buttons: "Reset app data" (confirm) and "Cancel".
- Focus on open: "Cancel" (least destructive). The body is exposed with `aria-describedby` since it is one short paragraph. Escape = Cancel. Cancel returns focus to the Reset button.

Results (verbatim, class A):
- Success: "Saved scan data was deleted. Your appearance setting was kept." Focus moves to the empty-state heading, and the same text is in the status region.
- Blocked (revised 2026-11-26, slot P14, Conditionally approved, see 06 section 8.1): "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes." Shown in the dialog with buttons "Try again" and "Close". **[REQ]** The interface never says "deleted" while blocked. A blocked delete stays queued in the browser and completes when the other copies close, even after "Close" is pressed; P14 also covers this tab's list in the meantime. History, superseded: the earlier line "Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet." is no longer the wording to build.
- Reset never changes the appearance control; the control still shows the person's chosen value afterwards (brief 11.8).
- **[REQ]** The control must not clear anything else (no clearing of unrelated storage).

### 2.6 Persistence and honesty about records

- **[REQ]** The list shows only real saved records. No sample or fake records appear as history (brief 11.8).
- After a refresh or reopening the browser, the same records are listed (Forge verifies).
- The footer note P6 (revised): "Saved assessments are stored in this browser. You can delete individual assessments from your history, or use Reset app data to delete all saved assessments." (Approved in Revision 3). The mockup's "You control what stays." is not used because it is broader than what is true (appearance setting, unreadable items, browser traces).

## 3. Appearance control (header, every page)

**[REQ]** Light, Dark and System (approved values). The mockups show a single moon icon that only toggles light and dark, which cannot express "System". Spec: one control named "Appearance" with three choices in visible text: "Match my device" (stored as `system`), "Light", "Dark" (**[PREF]** a native select or a three-option radio group; Sable chooses the visual). A sun or moon icon is kept beside the visible label "Appearance" (Natty, 2026-11-24): decorative only, `aria-hidden`, the visible text label stays the accessible name (see 05 section 4a). Changes apply immediately without a reload, need no confirmation, and persist under the approved key. If the browser blocks storage the choice works for the current page and no error is shown (approved behavior). Reset leaves it untouched. Target size 44 px.
