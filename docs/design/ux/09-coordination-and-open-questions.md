# 09 Coordination notes and open questions

Status: Planned. For Orion. Wren and Sable wrote in parallel; Wren has not read Sable's files in `docs/design/ui/` and wrote nothing there. Items marked "for Sable" are conflicts Orion should reconcile with Sable's specification before Sage builds.

**Stop-and-report check.** No schema field outside the approved allow-list is needed, no scope expansion, no change to the product vision, and no human gate was crossed by this specification. Two items would have needed one and were designed around (see C11 and C12). Privacy wording is drafted only as "PROPOSED — pending Natty approval (D4)".

## 1. Coordination notes: departures from the reference mockups

| ID | Reference shows | This spec does | Why | For |
|---|---|---|---|---|
| C1 | "Strong warning signs identified" headline | Engine string "Strong warning signs" | Frozen engine output must not be reworded (brief 11.5) | Sable |
| C2 | Placeholders "The engine's original explanation/recommendation appears here." | Real `explanation` and per-sign `recommendation` | Brief and Natty's notes: never ship placeholders | Sable |
| C3 | Processing screen: 75% bar, "just a few seconds", four stages | Five real stages, text states, no percentage, no time claim, Cancel | Brief 11.4; intake check | Sable, Sage |
| C4 | Processing and upload mockups put How it works, Resources, Privacy in the primary navigation | Primary navigation is Home, My assessments, About, Appearance; the others from About and the footer; Privacy is a section of About | D1 and brief 10 | Sable |
| C5 | Single moon icon toggle | Three-choice Appearance control (Match my device, Light, Dark), with the sun/moon icon kept beside the visible label as a decorative, `aria-hidden` cue (Natty, 2026-11-24; 05 section 4a) | Approved values include `system`; a toggle cannot express it | Sable |
| C6 | "Delete all" small red link | "Reset app data" 44 px button with helper sentence, approved confirmation | Natty's approved label and wording; target size | Sable |
| C7 | "How to recognize this yourself" and "Understanding your assessment" before the buttons | Actions after layer 1; layer 2 and layer 3 are closed disclosures after the actions | Keep actions near the result; brief 8 | Sable |
| C8 | Breadcrumb "Home > ScamShield > Assessment" | "Home > ScamShield" on all stages | ScamShield is one page with stages; the stage heading shows progress | Sable |
| C9 | Hero "Check something suspicious" and card button "Start a scan" | Both named "Check something suspicious" | Consistent identification (3.2.4) | Sable |
| C10 | Save dialog opens with "Guardian Suite is designed to process your scans on your device" | Not used. The dialog describes what is stored | Processing wording is gated on Forge's network test and Natty (D4) | Sable |
| C11 | "Try a sample image" as the only button on one reference | "Choose an image" primary, sample secondary (as the primary upload reference) | Real tasks first | Sable |
| C12 | Sample could be saved like any result | Save is not offered for the sample | The record has no field to mark samples; adding one would be a schema change | Orion |
| C13 | "Analysis complete" view with original and processed images as its own screen | In-page layer 3 disclosure with real previews | Brief 8 (expandable) | Sable |
| C14 | Green checkmark style is used elsewhere in the mockups | N1 and Unable use neutral styling, never success styling | Calibrated trust (brief 4.6): absence of signs is not safety | Sable (token needed) |
| C15 | History rows show a category subtitle ("Sensitive information request", "Urgency and pressure", "Insufficient readable information") | Rows show date, state, and "Signs noted: N" | Category is not stored and a record may have several; approved summaries differ from the mockup text | Sable, Nexus |
| C16 | n/a | Live result shows the engine's QR lines; saved record shows the approved lookup lines. The wording differs slightly ("Payment QR code detected — not assessed." vs "A payment QR code was detected and not assessed.") | Live must be verbatim; saved wording is Natty-approved | Orion, Natty |
| C17 | "Detected evidence" label | "Text from your image" | Clearer for a general audience; labels untrusted text | Sable |

Tokens and components Wren asks Sable to provide (Sable owns the specifics): a neutral result treatment for N1 and Unable; icon shapes distinct per state; an "untrusted text" box style that cannot be mistaken for a link; the three-choice Appearance control; an inline confirmation pattern for History; a stage list with text states; a dialog pattern that scrolls internally; focus ring token (2 px, 3:1); minimum 44 px target tokens; reduced-motion variants.

## 2. Open questions

| ID | To | Question |
|---|---|---|
| Q1 | Natty | Approve or revise the P wording in 06 section 3 (revision 2, order suggested there; change log in 06 section 6). P1b, P12 and any processing statement stay held until Forge's network test passes. D4 is OPEN. |
| Q2 | Natty | Accept the recommendation not to add an acknowledgment checkbox to the Save dialog (04 section 1.2)? |
| Q3 | Natty | Accept the approved label "Reset app data" in My assessments instead of the mockup's "Delete all" (C6)? |
| Q4 | Orion, Natty | The engine puts the `qrStatus` line at the start of `summary` too, so it can appear twice. The spec shows both unchanged. Optionally allow Sage to omit the repeated leading line when `summary` begins with exactly the `qrStatus` string and the status is shown directly above. This is a display change, not a rewording, but it touches engine output, so it needs a decision. |
| Q5 | Natty | Confirm the Q9 QR lines (examined, undecoded, unexamined by kind) as written in storage section 7, and the choice not to add the shared QR disclaimer to the live `examined` result (02 section 5). |
| Q6 | Nexus, Orion | For unreadable records (storage Q4): the spec shows a count and sends people to Reset app data, and does not delete automatically. Confirm that the list API returns the skipped count, and what a blocked Reset leaves pending if the person closes the dialog. |
| Q7 | Natty | Approve optional next-step lines T14 (N1) and T15 (saved record), or leave those views without a next step. |
| Q8 | Cipher | (a) Confirm that payment, authenticator and other non-address QR contents stay hidden behind a "Show" button in layer 3. (b) Review the layer 2 educational text and re-source it (the CISA page used is marked archived). (c) Confirm no automatic copy-to-clipboard for untrusted text. |
| Q9 | Vera, Sage, Atlas | Confirm the real `onProgress` stage ids and order, the supported file types and the real size limit (still open in ADR-0001), the wording about OCR confidence in layer 3, and whether `fraction` is steady enough to show later. |
| Q10 | Quill | Own the Resources link list and its verification record, the acknowledgments (including the logo's origin), final About and How it works copy, and re-sourcing of layer 2. |
| Q11 | Natty | Is it acceptable that a sample result cannot be saved (C12)? Making it savable would need a schema field, which this spec does not propose. |
| Q12 | Orion | **Resolved in wave 2 (README updated).** Earlier: `knowledge/wren/README.md` still said Wren's agent file and skills are Planned and "no notes" exist. That file is not in Wren's write scope, so it was not changed. Quill or Orion may update it. |
| Q13 | Natty | Future usability testing with representative older adults, teenagers and assistive-technology users needs your approval; nothing here recruits anyone. |
| Q14 | Forge | Confirm each WCAG 2.2 level marked "not re-read" in 05 section 10 against the Recommendation text before building checks. |
| Q15 | Sable | (Wren to Sable, via Orion.) Supply a local icon for "Match my device" (the mockups have only sun and moon), and say whether the icon reflects the current choice or is fixed. See 05 section 4a. |
| Q16 (D-A) | Natty | For save errors `BLOCKED` and `UNSUPPORTED`: code reading (`db.js` lines 83 to 130) shows they reject before any transaction, so nothing is written. Should they use P9 ("was not added") or the cautious P9c? Until you decide, P9c. Nexus can confirm the code reading. |
| Q17 (D-B) | Natty | P11 part 2 says the browser "remembers" the appearance choice. If localStorage is blocked it holds for the page only. Add "if your browser allows it", or leave as is? |
| Q18 (D-C) | Natty | Revision 2 adds three new P items (P4c, P9c, P14) and revises T16 and T17. Include T16 and T17 in the D4 review? |

## 2a. Resolution log (wave 2, 2026-11-24)

Answers to Sable's section 9.3 in `docs/design/ui/warm-and-wise-visual-spec.md`. Planned, not built, not verified. Pipeline facts come from code reading by Vera and Atlas via Orion and are not tested. None of these touches privacy wording, stored data or the architecture. Privacy wording stays pending Natty (D4).

| ID | Outcome | Where changed |
|---|---|---|
| R1 | Confirmed: nothing is sticky or fixed, including the header. Scroll padding is an optional safeguard for Sage. | 05 sections 2, 6; 04 2.2; 08 UX-141 |
| R2 | Made truthful. Stages 1 to 4 run in the worker and Cancel works. Stage 5 (`analyze`) is synchronous and expected to be brief: it may not paint, and Cancel may not respond. Cancel is not hidden or disabled. If a press is handled after the result exists, the result is shown with "The check had already finished, so here is the result." The "Step 5 of 5" message is best effort. No architecture change. If real runs show a long freeze, Orion decides whether to ask for an ADR. | 03 sections 2, 3; 05 section 3; 06 T17a; 08 UX-033, 034, 038, 038a |
| R3 | Rewritten as a test: at 320 by 640 CSS px with a tall synthetic image, the image is at most 16rem high and scrolling at most 640 px shows the whole "Check this image" button. Sable's value is an estimate; Forge records the measured offset. | 05 section 6; 08 UX-141a |
| R4 | Default, Natty may override: no decorative artwork in Processing. The line in 03 about optional artwork no longer applies. | none needed |
| R5 | Yes, the five-stage record is in layer 3, as the section "What we did, in order", for live results only, in its final states. 02 and 03 now agree. | 02 section 9; 03 section 6; 08 UX-071a |
| R6 | Wording (ordinary copy): "No other changes to your image were needed." when only grayscale ran; "No changes to your image were needed." when no step ran. Not shown if any other step ran or a step was skipped (then the reason shows). | 02 section 9; 06 T17b, T17c; 08 UX-071b |
| R7 | Format: "Reading score: 87 out of 100", no percent sign, bar, colour or quality word. Shown only when the value is above 0 and text was read, because 0 also means missing. The section is renamed "How clearly the text was read" (Sable's internal name is unchanged). Explanation says it is a rough score, not a chance of being right, and not a measure of the assessment. The provisional 60 cut-off is not shown. Vera to confirm at integration. | 02 section 9; 06 T17d; 08 UX-071 |
| R8 | Default, Natty may override: Wren's on-screen layer names ("Why these signs matter", "How we looked at your image"). The brief's names are internal. | none needed |
| R9 | Only ScamShield stages have a breadcrumb. My assessments, About, How it works and Resources have none: each is one step from Home and reached from the header or footer. | 05 section 6; 08 UX-007 |
| R10 | Agreed: the blocked Reset notice is neutral, not the error style. Waiting is not a failure. | none needed |
| R11 | No change. Wording stays pending Natty (D4). If P5 is not approved, the actions follow "What this check cannot tell you" directly. | none |
| R12 | Native `select` accepted: visible label, applies on `change`, focus stays, no announcement. The open list is not themed, which is accepted. | 05 section 6; 08 UX-141b |
| R13 | Agreed: no disabled "Check this image". | none needed |
| R14 | DOM and visual order: "Keep it", then "Delete assessment" (stacked with Keep it on top when narrow). Focus starts on "Keep it", so order and focus agree. | 04 section 2.4; 05 section 4; 06 T17; 08 UX-104 |

Also done: Q12 is resolved by updating `knowledge/wren/README.md`.

Left for Natty: R4 and R8 defaults (override if wanted); P-class wording (D4); the new ordinary copy T17a to T17d (not privacy wording, but Natty may wish to read it); R2 only if a long stage 5 freeze is found later.

## 3. Disagreements and assumptions to watch

- **[ASSUME]** The flat three-layer structure (02) is a mitigation of NN/g's two-level guidance. It could still feel heavy; a usability test would tell.
- **[ASSUME]** Showing all limitations in layer 1 (the engine does not tag the material ones) is long. If Vera and Orion can identify the material ones without changing the frozen engine, the rest could move to layer 3.
- **[PREF]** No confirmation on New scan (01 section 2.8) and an inline, not modal, confirmation for deleting one record (04 section 2.4). Both can be reversed if testing shows accidental loss.
- The pipeline and engine documents describe code that was partly untested; the stage list (03) follows the documents and must be reconciled with the real events at integration.
