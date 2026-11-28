# 01 Flows and states

Status: Planned. Wording slots are listed in `06-proposed-wording.md`. Focus and announcement rules are consolidated in `05-interaction-and-accessibility.md`.

## 1. Flow map

```
Home
 +-- Check something suspicious --> ScamShield (one page, five stages)
 |      Upload --(choose / drop / sample)--> Preview --(Check this image)--> Processing
 |         ^           ^  Remove / Choose different        |  Cancel -> back to Preview
 |         |           +------------------------------------+  Error -> Error stage (Try again / Choose different)
 |         |                                                 v
 |         +------------------ New scan <------------------ Results
 |                                                           +-- Save assessment --> Save dialog --> Saved (Undo)
 +-- My assessments --> list --> record detail (inline) --> Delete one (inline confirm)
 |                                  +-- Reset app data --> confirmation dialog --> result
 +-- About --> How it works, Resources (also in footer)
 +-- Appearance (header control, every page)
```

**[REQ]** Primary navigation is Home, My assessments, About, plus the Appearance control (brief section 10, D1). How it works and Resources are reached from About and the footer, not from the primary navigation (D1). The navigation is identical and in the same order on every page (WCAG 3.2.3 consistent navigation, 3.2.6 consistent help).

**[PREF]** ScamShield is one page with five stages (upload, preview, processing, results, error) rather than five routes. Reason: fewer page loads, simple object-URL and worker lifecycle, one heading structure. The browser Back button leaves ScamShield and discards unsaved results, so the results stage carries a short note (P5) and in-results links to other pages open in a new tab (see 02, section 8).

## 2. Screens and states

Every screen lists: empty, loading, success, partial, error, disabled where they apply. A state that cannot occur is marked "n/a".

### 2.1 Home

| State | Behavior |
|---|---|
| Default | H1 "A little more confidence in your digital world." (brief 11.1). One sentence on purpose (C). Primary entry "Check something suspicious". Four module cards in the approved hierarchy. |
| ScamShield card | Status text "Available". One link whose accessible name equals the hero entry name (consistent identification). |
| Future cards (QR Guardian, PrivacyLens, RedactRight) | **[REQ]** Plain content with visible text "Coming soon". They are not links or buttons, are not in the tab order, and are not styled as disabled buttons. No dead controls. |
| Loading, error, partial, empty | n/a (static page). If scripting is unavailable, a `noscript` message says the tools need JavaScript (C). |

### 2.2 ScamShield, Upload stage

Heading: H1 "ScamShield" (page title), H2 "Something feel suspicious?" (brief 11.2). Focus lands on this H2 when the stage is entered.

| State | Behavior |
|---|---|
| Default | One-sentence instruction (C). A drop area containing a real file input with a visible "Choose an image" button, and a secondary "Try a sample image" button. Supported types and the real size limit as text, taken from the validator's constants (**[REQ]** brief 11.2: actual limits). A line telling the person that a preview appears before anything is checked (this is the advice that makes WCAG 3.2.2 satisfied when choosing a file moves to the preview stage). |
| Drag over | **[REQ]** Text changes ("Drop to choose this image") as well as style; color is never the only signal (1.4.1). Dragging is optional: the button does the same job (2.5.7). |
| Rejected file | Message in the alert region and visible beside the drop area, with what happened and what to try (3.3.1, 3.3.3). Wrong type, empty file, more than one file, too large, unreadable (see 03, section 5). Focus stays where it is. The person can try again by keyboard. No stage change. |
| Sample chosen | **[PREF]** The bundled synthetic sample goes through the same preview and check path. The preview names it "Sample image (a made-up example)". Save is not offered for a sample result, with a visible explanation (slot T12). Reason: the approved record has no field that could mark a record as a sample, so a saved sample would look like real history, which the brief forbids (11.8). No schema change is needed. |
| Drop outside the area | **[REQ]** A file dropped anywhere on the page must not make the browser open the file and leave the app. |
| Privacy note | Slot P1. Two tiers: Tier A (what is stored; no claim about processing) and Tier B (processing statement), Tier B only after Forge's network test passes and Natty approves exact words (D4). |
| Loading, partial, disabled | n/a. No control is disabled in this stage. |

### 2.3 Preview stage

H2 "Check your image" (C). Focus lands on it.

| Element | Behavior |
|---|---|
| Image | The actual selected image. Informative text alternative that does not describe content: "The image you chose, shown so you can check it is the right one." (C). **[ASSUME]** People who cannot see the image still get the read text in the results. |
| File facts | File name, type, size, pixel dimensions when known, as plain text set with `textContent`. File names are untrusted text. |
| Actions (in order) | "Check this image" (primary), "Choose a different image", "Remove image". |
| Replace | Opens the picker. On a valid choice the preview is replaced, the old object URL is revoked, any earlier results are cleared. On cancel of the picker nothing changes. |
| Remove | Returns to Upload, revokes the object URL, focus to the Upload H2. |
| Duplicate processing | The stage is replaced as soon as "Check this image" is activated, so there is no second button to press (**[REQ]** brief 11.3: prevent accidental duplicate processing). A second activation in the same instant starts nothing. |
| Disabled | None. Nothing is greyed out; if an action is not available it is not shown. |

### 2.4 Processing stage

Specified in `03-processing-and-errors.md`. Summary: stage list built only from real pipeline events, no percentage, no time estimate, no fake delay, a Cancel button from the start, focus to the stage H2 on entry, progress in one polite status region.

### 2.5 Results stage

Specified in `02-results-and-disclosure.md`. Summary: the headline is the engine state (or QR status line, per the engine table), layer 1 holds every critical warning and every material limitation, layers 2 and 3 are closed by default, and Save assessment and New scan sit directly after layer 1.

Results states: Strong (S1 to S7), Worth a closer look (W1), No specific warning signs identified (N1) with QR `none`, `examined` or `unexamined`, Unable to assess (U1 to U3), each with QR `none`, `undecoded`, `unexamined` or `examined`, plus an "incomplete check" notice when the extraction was partial.

### 2.6 Save flow

Specified in `04`. Summary: Save assessment opens a dialog that says what is kept and not kept; "Save locally" is the deliberate action; no checkbox; after saving, an in-place confirmation offers "Undo save"; failure keeps the dialog open and the result on screen.

### 2.7 My assessments

Specified in `04`. States: loading, list, empty, storage failure, partial (some records unreadable), delete confirmation, Reset confirmation, Reset blocked, Reset done.

### 2.8 New scan

**[PREF]** "New scan" returns to the Upload stage immediately, with no confirmation. Reasons: results can be recreated from the same image, routine confirmations teach people to click through (NN/g, see 07), and the Save control sits next to it. P5 ("This result is not saved automatically. If you start a new scan or leave this page, it will no longer be on screen unless you save it.") sits directly above the two actions so the consequence is stated before the choice (COGA objective 4). New scan clears results, revokes the preview object URL, discards the extraction and analysis, and moves focus to the Upload H2. **[ASSUME]** If testing shows people lose results by accident, add a confirmation only when the result is unsaved.

### 2.9 Global states

| State | Behavior |
|---|---|
| No scripting | `noscript` message (C). |
| Environment cannot run the tools (no Worker, WebAssembly or required APIs) | On entering ScamShield, a calm message that this browser may not support the tools, naming recent Chrome or Edge as the tested path only if Forge has verified that; until then say "a current version of your browser" (C). The Upload stage is not shown. Other pages still work. **[REQ]** brief 13: no support claims without testing. |
| Storage unavailable | Does not block scanning. Shown only where saving or history is used (see 04). |

## 3. About, How it works, Resources (D1)

All three are static content pages with one H1, short sections, no interactive widgets other than links. Content is plain and short; reading level target is plain language (**[GUIDE]** WCAG 3.1.5 reading level is AAA, so this is a preference). Quill owns the final copy; this section fixes structure and rules.

**About** (primary navigation). Sections, each an H2: Our aim (mission, from brief section 3); How ScamShield works (two sentences and a link to How it works); Privacy and saved data (slot P11; draft in 06); What this tool cannot do (limits; no accuracy or certification claim); Your saved data (links to My assessments, mentions Reset app data); Resources (link); About this project (academic context and acknowledgments, including the recorded origin of the logo, written by Quill). **[REQ]** No claims of certification, detection accuracy, universal compatibility or privacy guarantees (brief 11.9).

**How it works** (from About and the footer). Plain five-step explanation that matches the real pipeline: open the image, improve it for reading, look for a QR code, read the text, check for warning signs. Then the three-way distinction **[REQ]** (brief 8, engine doc): reading (extraction), checking against fixed rules (assessment), and checking for real (verification, which only the person can do through an official channel). Then limits in one short list. Slot P12 for "what happens to your image", draft only.

**Resources** (from About and the footer). Two groups, each an H2: "Help and advice on scams" (official public bodies) and "About this project" (official documentation for the tools used, the GitHub repository, the assignment guide; D1 requires the last two). Each entry is a real link with a descriptive name, a one-line description, and the external-link indicator. **[REQ]** Every link is verified before inclusion (brief 11.9), uses `rel="noopener noreferrer"`, and these curated links are the only clickable external links in the product. Quill and Forge own the list and the check; Wren does not fix URLs here.

**Trusted links vs untrusted text.** On Resources, links look and behave like links (underline, indicator, keyboard focus). Extracted text and URLs never do (02, section 8). The two must not share a style.

## 4. Consistency rules across pages

- Same terms everywhere: "assessment" (the result), "warning signs", "Check this image" (action), "Save assessment" (results action), "Save locally" (dialog action), "New scan", "My assessments", "Reset app data". **[REQ]** consistent terminology (brief 12).
- The word "scan" appears only in the approved names "New scan" and "scan data". The action on the preview is "Check this image".
- Dates in saved records are labeled "Checked", never "Saved" (storage proposal, Q1).
