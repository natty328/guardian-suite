# 05 Interaction and accessibility

Status: Planned. This specification targets WCAG 2.2 AA. It does not claim the product meets it; only Forge's recorded evidence can. Automated tools (axe-core, approved test-only under D3) supplement and never replace the manual checks in 08.

## 1. Page structure and keyboard order

**[REQ]** Every page: a skip link as the first focusable element ("Skip to main content", visible on focus), then `header` with the logo link (name "Guardian Suite, home"), the main `nav` (label "Main"), the Appearance control, then one `main`, then `footer`. One H1 per page, headings without skipped levels. Current page link has `aria-current="page"`. Document language is set. Each page has a unique, descriptive title.

Tab order follows reading order at every width (WCAG 1.3.2, 2.4.3). Visual order and DOM order match, including when buttons stack on narrow screens.

| Screen | Tab order after the header |
|---|---|
| Home | Hero entry, ScamShield card link, footer links |
| Upload | "Choose an image", "Try a sample image", footer |
| Preview | "Check this image", "Choose a different image", "Remove image", footer |
| Processing | "Cancel", footer |
| Error | "Try again", "Choose a different image", footer |
| Results | "Show N more signs" (if present), "Save assessment", "New scan", "Why these signs matter", "How we looked at your image", footer. Content inside open disclosures follows its button. |
| Save dialog | Title (focus on open), disclosure "See exactly what will be saved" if present, "Cancel", "Save locally". Wraps inside the dialog. |
| My assessments | per row: row button, "Delete"; after the list: "Reset app data". Inline confirmation inserts its two buttons directly after that row's Delete. |
| Reset dialog | "Cancel" (focus on open), "Reset app data". Wraps inside the dialog. |

No keyboard traps (2.1.2) except the intended modal containment, which Escape always exits. All functions work by keyboard (2.1.1): choosing a file, sample, check, cancel, save, undo, expand, delete, reset, appearance.

## 2. Focus management

**[REQ]** Focus moves on purpose; stage changes replace the content, so the new content's heading takes focus (headings get `tabindex="-1"`). Focus is never lost to the document body.

| Event | Focus goes to |
|---|---|
| Upload to Preview (file chosen) | Preview H2 |
| Preview to Processing | Processing H2 |
| Processing to Results | Results headline (H2) |
| Processing to Error | Error H2 |
| Cancel during processing | Preview H2 |
| Remove image, New scan | Upload H2 |
| Try again | Processing H2 |
| Upload rejection | Stays put; message is announced (alert) |
| Open Save dialog | Dialog title |
| Cancel or Escape in Save dialog | "Save assessment" |
| Save success | The confirmation message |
| Undo save | "Save assessment" |
| Save failure | Stays in the dialog; the error is announced (alert) and linked to the dialog |
| Open Reset dialog | "Cancel" |
| Cancel or Escape in Reset dialog | "Reset app data" |
| Reset success | Empty-state heading |
| Open inline delete confirmation | "Keep it" |
| Keep it | That row's "Delete" |
| Delete confirmed | Next row's expand button, else previous, else the empty-state heading |
| Open or close a disclosure | Stays on the button |
| Appearance change | Stays on the control |

**[REQ]** Focus indicators are always visible and never hidden behind fixed chrome (2.4.7, 2.4.11). Resolution R1: nothing in the page is sticky or fixed, including the header (Sable 3.6, 5.2). Dialogs are the only layered elements and scroll inside themselves. Sage may still add a small `scroll-padding-top` as a safeguard; it is not required. **[PREF]** Use a focus ring at least 2 CSS px thick with at least 3:1 contrast against what surrounds it, in both appearances (this follows the AAA focus-appearance idea, which is beyond AA).

## 3. Live regions and announcements

**[REQ]** WCAG 4.1.3: status messages are exposed without moving focus. Two regions exist in the page from load and start empty: a polite one (`role="status"`) and an assertive one (`role="alert"`). Messages are short and plain. A message is never announced twice for one event, and nothing is announced when focus already moves to the new content.

| Event | Region | Text (C unless noted) |
|---|---|---|
| Each processing stage starts | polite | "Step N of 5: <stage name>." (step 5 is best effort, see 03 section 2) |
| 10 seconds without finishing | polite | "Still working. You can stop at any time." (once) |
| Cancel | polite | "Checking was stopped." |
| Cancel handled after stage 5 already finished (R2) | polite | "The check had already finished, so here is the result." (focus goes to the results headline; no second message) |
| File rejected | alert | the message from 03, section 5 |
| Results appear | none | focus moves to the headline |
| Error appears | none | focus moves to the error H2 |
| Save success | polite | the confirmation text (focus also moves to it; avoid reading it twice by setting the region only when focus is not moved, as Sage implements) |
| Undo save | polite | "Removed. This saved assessment is no longer in My assessments." (P4b); if it fails, "We couldn't remove this saved assessment. You can check My assessments and try deleting it there." (P4c, Conditionally approved) |
| Save failure | alert | P9 text when the error code confirms nothing was written; P9c text otherwise (04 section 1.4) |
| My assessments while a Reset is still waiting | polite | P14 text (06 section 8; Conditionally approved) |
| Delete one | polite | "Assessment deleted." |
| Reset success or blocked | polite | the approved result line (A) |
| Disclosure open or close | none | state is exposed by `aria-expanded` |
| "Show N more signs" | polite | "N more signs shown." |
| Appearance change | none | the control's own selected state |

## 4. Accessible names (the visible label is contained in the name, 2.5.3)

| Control | Accessible name |
|---|---|
| Logo link | "Guardian Suite, home" |
| Hero entry and ScamShield card link | "Check something suspicious" (same name for same function, 3.2.4) |
| File button | "Choose an image" |
| Sample button | "Try a sample image" |
| Preview image | "The image you chose, shown so you can check it is the right one." (sample: "Sample image, a made-up example.") |
| Preview actions | "Check this image", "Choose a different image", "Remove image" |
| Stage list | ordered list named "Steps"; each item exposes its name and state text |
| Cancel | "Cancel" |
| Layer disclosures | "Why these signs matter", "How we looked at your image" |
| Layer 3 figures | fixed alternative text from the pipeline (size and steps applied); QR outline described in text, never QR content; decorative art `aria-hidden`. The QR outline caption and alternative text are both "Where a QR code was found (outline drawn by OpenCV.js)" (QR-caption / QR-alt, Approved) |
| Save and New scan | "Save assessment", "New scan" |
| Dialog buttons | "Cancel", "Save locally"; "Cancel", "Reset app data" |
| Saved confirmation buttons | "Undo save", "Open My assessments" |
| History row | "Checked <date and time>, <state label>" (expand), "Delete assessment from <date and time>" |
| Inline confirm buttons (in this order, R14) | "Keep it", "Delete assessment" |
| Appearance | "Appearance" with options "Match my device", "Light", "Dark" (the icon does not contribute to the name, see 4a) |
| Icons | Decorative icons are `aria-hidden`; meaning is always in adjacent text |

### 4a. Appearance control with a sun or moon icon (Natty, 2026-11-24)

Natty asked to keep the sun/moon icon beside the visible "Appearance" label. This is compatible with the accessibility targets under these conditions.

1. **[REQ]** The visible text "Appearance" stays, as a real `label` for the native `select` (R12). The label text is the accessible name. The icon is not inside the `label` element, or if it is, it is `aria-hidden="true"` and `focusable="false"` and has no `title`, `alt` or text, so it adds nothing to the name. This keeps WCAG 2.5.3 (Label in Name), 1.1.1 (a decorative image is hidden from assistive technology) and 4.1.2 (name, role, value) simple: the name is exactly the visible label.
2. **[REQ]** The icon is decorative. It carries no meaning that is not already in text: the selected value ("Match my device", "Light" or "Dark") is visible in the `select`, so the icon is a redundant cue and never the only signal (1.4.1).
3. **[PREF]** The icon may reflect the current choice (sun for Light, moon for Dark, and a distinct neutral shape for "Match my device", which Sable must supply because the mockup has only sun and moon; see 09 Q15). It updates with the choice. The update makes no announcement; the `select`'s own value is the feedback (as in R12).
4. **[REQ]** The icon is not a separate control: no click handler, no tab stop, no tooltip needed. The single target is the native `select`, at least 44 by 44 CSS px (2.5.8). The icon sits inside or next to that target so a press on it does not do something different from a press on the label.
5. **[REQ]** The icon is a local asset (inline SVG or an image already in the project, drawn by Sable). No remote icon set, font or CDN. It uses `currentColor`, so it follows light, dark and forced-colors modes (Windows High Contrast), and it is not required to be seen to use the control. Contrast: **[PREF]** 3:1 against its background, although a purely decorative graphic is exempt from 1.4.11.
6. **[REQ]** No animation on change beyond what 05 section 7 allows; with `prefers-reduced-motion: reduce` the icon swaps instantly.
7. **[REQ]** At 200% zoom and 320 CSS px the icon does not push the label or the select off screen, and the label does not truncate (1.4.4, 1.4.10). At small widths Sable may hide the icon, never the label.

Untested in any assistive technology. If the icon is ever made the only visible cue (for example on a very narrow header), this section no longer applies and Wren must be consulted.

## 5. Target size

**[REQ]** WCAG 2.5.8 (AA): pointer targets are at least 24 by 24 CSS px, unless one of its exceptions applies (spacing, an equivalent control, inline in a sentence, a user-agent control, or essential). **[REQ]** The brief asks for 44 by 44 CSS px where practical. Spec: all buttons, nav links, footer links, row controls, disclosure buttons, the appearance control and the close and cancel buttons are at least 44 by 44; adjacent targets have at least 8 px between them. Inline links inside sentences may be smaller. The mockup's small "Delete all" link is replaced by a full-size button.

## 6. Zoom, reflow and text

- **[REQ]** At 200% browser zoom on a 1280 by 800 window, all content and functions remain available; no horizontal scrolling (1.4.4, 1.4.10).
- **[REQ]** At 320 CSS px wide (the 400% zoom equivalent), content reflows to one column with no two-dimensional scrolling. Images scale to the container; long text and URLs wrap. The side-by-side original and processed images stack.
- **[REQ]** Text spacing overrides (line height 1.5, paragraph spacing 2 times, letter spacing 0.12 em, word spacing 0.16 em) cause no clipped or overlapping text (1.4.12).
- **[REQ]** Body text is set in relative units and is at least 16 CSS px by default (brief 12: prefer 16 to 18). Text scales with the browser's text size setting.
- Dialogs have an internal scroll and a maximum height of the viewport; at 200% zoom and in phone landscape, both buttons stay reachable without covering other content.
- Preview stage at 320 px (R3). The earlier wording "visible without scrolling past the image" cannot be literally true on a short phone, because the actions follow the image in reading order. Testable statement: in a 320 by 640 CSS px viewport, with a synthetic tall image (for example 1080 by 2400), (a) the image's rendered height is at most 16rem (Sable 5.9, 27); and (b) with the Preview H2 at the top of the viewport, scrolling down by at most one viewport height (640 px) brings the whole "Check this image" button into view. Sable's value is an estimate and untested; if (b) fails, Forge reports the measured offset to Sable to lower the image height. The three actions stay in the order Check this image, Choose a different image, Remove image.
- Appearance control (R12): a native `select` is accepted. It has the visible label "Appearance", applies the choice on its `change` event with no reload and no confirmation, keeps focus on itself, and makes no announcement of its own (the control's selected value is the feedback). The open list is drawn by the browser and is not themed; that is accepted for reliability and familiarity. Untested in any assistive technology.
- Breadcrumbs (R9): only the ScamShield page shows "Home > ScamShield" (01 and 09 C8). My assessments, About, How it works and Resources show none, because each is one step from Home, reached from the header or footer, and has its own H1; a breadcrumb there would add a line without adding a way to get anywhere. The "Home" link in the header and the logo remain on every page.

## 7. Motion

- **[REQ]** Nothing loops. No auto-playing animation lasts more than 5 seconds without a pause control (2.2.2).
- **[REQ]** `prefers-reduced-motion: reduce` removes non-essential transitions: disclosures and dialogs open and close without animated height or fade, stage changes are instant, drag-over has no motion. (WCAG 2.3.3, Animation from Interactions, is AAA, so this is a requirement of the brief rather than of AA.)
- **[PREF]** Even without that setting, motion is limited to short, single-shot fades.

## 8. Color, contrast and not relying on color

- **[REQ]** Text 4.5:1, large text 3:1, non-text UI components and meaningful icons 3:1 against adjacent colors (1.4.3, 1.4.11), in light and dark, including tinted result panels. Sable owns the values; Forge measures.
- **[REQ]** Color is never the only signal (1.4.1): result state, severity, drag-over, stage state, errors and destructive actions each have text, and where useful a distinct icon shape.
- **[REQ]** Calm palette: no flashing, no alarm animation, no urgent red washes beyond the approved tint (brief 6). N1 and Unable use neutral treatment, not a success style.

## 9. Language and tone

**[REQ]** Describe signs, never verdicts. The words "safe", "safety" and "fraud" appear only in the four exact strings approved by Natty (W1, N1, the Strong disclaimer, the QR disclaimer). No "scam confirmed", "dangerous", "malicious", "verified" or "protected" in interface text. No urgency words, no countdowns, no exclamation marks in interface copy. Plain words, short sentences, no jargon (for example "text reader" or "image tools" rather than "OCR" or "WebAssembly"; technical names may appear in layer 3).

## 10. WCAG 2.2 criteria applied

Numbers and names were read in the W3C Recommendation of 12 December 2024 (first 100,000 characters of the page; see sources). Levels shown are those read; "level not re-read" marks items whose number and name were confirmed but whose level was not printed in the text read in this task. Forge should confirm each against the Recommendation text.

| SC | Name | Level | Where applied |
|---|---|---|---|
| 1.3.2 | Meaningful Sequence | A | DOM order matches visual order; stacked buttons |
| 1.4.1 | Use of Color | A | Section 8 |
| 1.4.10 | Reflow | AA | Section 6 |
| 1.4.11 | Non-text Contrast | AA | Section 8 |
| 1.4.12 | Text Spacing | AA | Section 6 |
| 2.1.1 | Keyboard | A | Section 1 |
| 2.1.2 | No Keyboard Trap | A | Dialogs exit with Escape |
| 2.2.2 | Pause, Stop, Hide | A | Section 7 |
| 2.3.3 | Animation from Interactions | AAA | Reduced motion, brief requirement |
| 2.4.3 | Focus Order | A | Sections 1 and 2 |
| 2.4.7 | Focus Visible | AA | Section 2 |
| 2.4.11 | Focus Not Obscured (Minimum) | AA | Sticky header, dialogs |
| 2.5.3 | Label in Name | A | Section 4 |
| 2.5.7 | Dragging Movements | AA | "Choose an image" button is an equal alternative to dropping |
| 2.5.8 | Target Size (Minimum) | AA | Section 5 |
| 3.2.6 | Consistent Help | A | Footer and About links stay in the same place on every page |
| 3.3.7 | Redundant Entry | A | No entry is requested twice |
| 4.1.3 | Status Messages | AA | Section 3 |
| 3.2.2 | On Input | level not re-read | Choosing a file moves to the preview, so the page tells people this will happen beforehand |
| 3.3.1, 3.3.3 | Error Identification, Error Suggestion | 3.3.1 level not re-read; 3.3.3 not read | Error messages in 03 |
| 3.3.4 | Error Prevention (Legal, Financial, Data) | level not re-read | Save and delete are reversible or confirmed; see 04 section 1.2 |
| 4.1.2 | Name, Role, Value | level not re-read | Section 4, `aria-expanded`, dialog roles |
| 1.4.3, 1.4.4, 1.3.1, 2.4.1, 2.4.2, 2.4.6, 3.1.1, 3.2.3, 3.2.4, 3.3.2 | Contrast (Minimum), Resize Text, Info and Relationships, Bypass Blocks, Page Titled, Headings and Labels, Language of Page, Consistent Navigation, Consistent Identification, Labels or Instructions | not re-read | Numbers and names are from general knowledge, not re-read in this task. Forge confirms before building checks. |

Not applicable: 3.3.8 Accessible Authentication (no sign-in), 2.2.1 Timing Adjustable (no time limits designed in). Pointer-gesture criteria are met by having no path-based or multipoint gestures. 4.1.1 Parsing was removed in WCAG 2.2.

## 11. Cognitive accessibility patterns used

**[GUIDE]** W3C COGA Note (29 April 2021): help users understand what things are and how to use them; help users avoid mistakes and know how to correct them; help users focus; ensure processes do not rely on memory; provide help and support. Applied as: one task per stage, consequences stated before actions (save, delete, reset), undo after save, no timeouts, consistent terms, stage text that repeats what the system is doing, and nothing that has to be remembered from an earlier screen. This note is a Working Group Note, not a requirement.
