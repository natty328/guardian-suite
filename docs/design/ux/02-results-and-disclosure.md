# 02 Results and progressive disclosure

Status: Planned. The frozen engine contract is `public/js/contracts/analysis.js`; the headline rules are in `docs/architecture/analysis-engine.md` ("What the UI should display as the headline"). This file does not change either. Engine wording (class E) is shown verbatim.

## 1. The three layers

**[REQ]** Brief section 8: Layer 1 "Help me make a decision", Layer 2 "Help me understand", Layer 3 "Show me how it works". Critical warnings and material limitations are never hidden only inside expandable content.

**[GUIDE]** NN/g advises that more than two disclosure levels usually hurts usability because people get lost, and that what is shown first signals importance. The brief requires three layers, so the design keeps them flat: layer 1 is always visible, layers 2 and 3 are each one closed disclosure at the same level, and there is no disclosure inside a disclosure. **[ASSUME]** This keeps the benefit of three layers without nesting. Needs testing with real users.

| Layer | Name on screen (C) | Default | Holds |
|---|---|---|---|
| 1 | The result itself (no disclosure) | Always visible | Headline, QR status, incomplete-check notice, caveats, summary, warning signs, next steps, limits, actions |
| 2 | "Why these signs matter" | Closed | Short educational explanations, how to check for yourself, what the labels mean |
| 3 | "How we looked at your image" | Closed | Original and processed images, what we did in order, steps applied, text read, QR details, extraction quality, how reading, assessing and verifying differ |

## 2. Headline mapping (renders the engine table without rewording)

**[REQ]** The headline is `assessment.state` verbatim (exactly one of "Strong warning signs", "Worth a closer look", "No specific warning signs identified", "Unable to assess"), except in the one case where the engine table makes the QR status line the headline. The mockup's "Strong warning signs identified" is not the engine string and must not be used (see 09, C1).

The headline element is an H2 and receives focus when results appear.

| state (rule) | `qr` | Headline (H2, largest text) | Directly under it, in this order |
|---|---|---|---|
| Strong (S1 to S7) | `none` or `examined` | `state` | caveats, summary |
| Strong (S1 to S7) | `undecoded` or `unexamined` | `state` | `qrStatus` line (same prominence as a caveat, never collapsed), caveats, summary |
| Worth a closer look (W1) | any | `state` | same pattern as the two rows above |
| Unable to assess (U1 to U3) | any | `state` | `qrStatus` line if present, caveats, summary |
| No specific warning signs identified (N1) | `none` or `examined` | `state` | summary, coverage |
| N1 | `unexamined` | the `qrStatus` line | second line, exactly: "No specific warning signs were identified in the text." Then caveats, summary, coverage |
| N1 | `undecoded` | does not occur (a gap turns it into U3); if it ever does, treat as the row above | |

Rules that follow from the engine documentation:
- **[REQ]** `summary`, `coverage`, `caveats`, `limitations`, each sign's `explanation` and `recommendation` are set with `textContent` and not edited, shortened, merged or reworded. Dropping exact duplicates of the same string (see section 4) is the only change allowed to a list.
- **[REQ]** A QR limitation never suppresses or downgrades a finding from the text. The state shown is the engine state.
- **[REQ]** Nothing in the result may imply that no warning signs means safe. N1 uses neutral visual treatment: no checkmark, no success green, no "all clear" or similar words (calibrated trust, brief 4.6). Sable defines the neutral treatment; Wren requires that it is not a success style.
- **[REQ]** The `qrStatus` text already begins `summary`. Default behavior: show both verbatim, even though the QR line then appears twice (once as its own line, once as the start of the summary). Trimming the repeat would be an edit to engine output, which the brief forbids without approval. See open question Q4 in 09 for an optional change.

## 3. Layer 1, content and order

Top to bottom. Every item is visible without any interaction.

1. Headline (H2), per section 2.
2. QR status line(s) when `qr` is `undecoded` or `unexamined`.
3. Incomplete-check notice, only when extraction status is `partial` (section 6).
4. Caveats (`assessment.caveats`), as a short list beside or directly under the state.
5. Summary (`assessment.summary`).
6. "What we noticed" (H3): the warning signs (section 4). Absent when there are none.
7. "What you can do next" (H3): recommendations (section 4). Absent when there are no signs.
8. "What this check cannot tell you" (H3): `coverage` when present, every string in `limitations`, and for an `examined` QR the examined line (section 5). **[REQ]** The engine does not tag which limitations are material, so all are shown. This is a plain list, not a disclosure.
9. Note P5 ("This result is not saved automatically. If you want to keep a summary for later, choose Save assessment.", Approved in Revision 3; shown only where Save assessment is available, so not on the practice sample), then the actions "Save assessment" and "New scan".
10. The two disclosures: "Why these signs matter" (layer 2), "How we looked at your image" (layer 3).

**[PREF]** The actions come before the two disclosures so a person who is done reading can act without moving past long optional content. The mockup puts educational content before the buttons; see 09, C7.

For N1 there is no engine recommendation, so "What you can do next" is not shown. Optional line for Natty to approve: slot T14, "If something still feels wrong, contact the organization using a phone number or website you already know." It re-uses the meaning of the engine's own U1 to U3 next step and adds no claim.

## 4. Warning signs, severity and recommendations

**What we noticed.**
- One card per sign (`signs[]`). A card shows: the category text (`category`), the explanation (`explanation`, E), the label "Text from your image" followed by the evidence (`evidence`, plain text, section 8), and the severity as text.
- **[REQ]** Severity is preserved and shown as a text label ("Significant", "Notable", "Minor" from `severity`) with an icon shape in addition to any color (no color-only meaning, 1.4.1). The label reads "How much it stands out: Significant" (C). Minor signs are not styled so as to look like successes.
- Order: by severity (significant, notable, minor), then engine order. **[REQ]** Never obscure or downgrade strong signs (brief 11.5), so every significant sign is always shown. **[PREF]** If there are more than 6 signs in total, show all significant signs plus enough others to reach 6, then a button "Show N more signs" with the exact number N. The button expands in place and keeps focus. Pressing it again reads "Show fewer signs". The engine caps signs at 40.
- Evidence with several parts (`evidenceParts`, for example "Link text" and "Destination") is shown as separate labelled lines in the same order.
- Evidence is untrusted. See section 8.

**What you can do next.**
- Each sign carries its own `recommendation` (engine constants such as "Do not open this link from the message. ..."). The assessment has no single recommendation.
- Show each distinct recommendation string once, in the order of the most severe sign that uses it. **[REQ]** Strings are shown exactly as the engine gives them. Identical strings are merged because several signs share the same five constants; this does not change any text.
- For U1 to U3 the next step is already the last sentence of `summary`; no extra recommendation list appears.

## 5. QR status in the result

**[REQ]** Distinguish reading (decoding), checking by rules (assessment), and verification (brief 11.5; engine doc).

| `qr` | Layer 1 | Layer 3 |
|---|---|---|
| `none` | Nothing about QR. | "No QR code was found." only if the extraction result says so. |
| `undecoded` | `qrStatus` (E): "Unable to read QR code." | QR section: what the reader did, no content to show. |
| `unexamined` (`qrKind` payment, authenticator or unsupported) | `qrStatus` (E): "Payment QR code detected — not assessed." / "Authenticator QR code detected — not assessed." / "QR code decoded — unsupported format." | QR section with the kind. The content is hidden until the person asks to see it (section 9, and open question Q8 for Cipher). |
| `examined` | The examined line (A draft, below) in "What this check cannot tell you". Not a headline. | QR section: the web addresses read from the code, shown as non-clickable text, and the explanation of the three steps. |

Examined line (**draft from storage proposal section 7, Q9, confirmed as a UX recommendation here; Natty confirms**): "Web addresses read from a QR code were checked as text for the same warning signs as links in the text. This does not verify where they lead."

**[PREF]** For `examined` the shared sentence "Reading a QR code does not verify its safety or legitimacy." is not added in the live result, because the examined line already carries its own limitation and saying it twice adds reading load. In saved records it follows the storage table (storage proposal section 7). For `undecoded` and `unexamined` the live result relies on the engine's own limitation text (already in `limitations`/`summary`), so no UI-added disclaimer is needed. Note: live wording (engine `qrStatus`) and saved wording (approved lookup) for the same QR state differ slightly; see 09, C16.

## 6. Incomplete-check notice (partial state)

**[REQ]** When the extraction `status` is `partial`, a notice in layer 1 says that the check is incomplete, what worked and what did not (skill requirement; brief 11.4 and 12 on understandable states). It never replaces or softens the engine headline. It appears below the QR line and above the caveats.

Format: a short heading "This check is incomplete" (C), then two short lists "What worked" and "What could not be done", built from real result fields, never from guesses.

| Source in extraction result | "What worked" / "What could not be done" (C) |
|---|---|
| `ocr` present with text | Worked: "The text in the image was read." |
| warning `NO_TEXT` | Could not: "No readable text was found." |
| warning `LOW_CONFIDENCE` | Could not: "The text reader was unsure of some words." |
| warning `OCR_TEXT_TRUNCATED` | Could not: "Only the first part of a long text was checked." |
| error `ASSET_LOAD_FAILED`, `TIMEOUT` or `PROCESSING_FAILED` with `ocr` null | Could not: "The text in the image could not be read." |
| QR `status` `found` | Worked: "A QR code was read." |
| warning `QR_FAILED` or `QR_UNSUPPORTED` | Could not: "A QR code could not be read." |
| warning `IMAGE_DOWNSCALED`, `STEP_UNAVAILABLE` | Not shown in layer 1 (informational). Shown in layer 3. |

Never fabricate an item. If a code is not in the table, show nothing for it in layer 1 and show it by code in layer 3. The engine's own caveats and limitations still appear unchanged.

## 7. Layer 2, "Why these signs matter"

One disclosure button, closed by default. Content is optional, specific and short, and is chosen from the categories actually present in the result (no generic lessons, no repeated warnings; brief 8).

**[REQ]** Any educational claim must be sourced and reviewed before it ships (brief 8). The text below is PROPOSED content for Quill and Cipher to review and source; it is not final. The CISA page used for support is marked archived, so the live official source must be confirmed before citing (see 07).

| Category present | Proposed explanation (C, pending source review) | Support |
|---|---|---|
| Urgency or pressure | "Messages that push you to act right away leave little time to check. Taking a moment first is a reasonable response." | CISA phishing guidance: urgent or emotional language |
| Request for sensitive information or payment | "A request by message for a password, a code, personal details or a payment is one of the common signs people are advised to check." | CISA: requests for personal or financial information |
| Suspicious link | "Shortened links and web addresses with a small difference in spelling can hide where a link goes. Typing the organization's address yourself avoids relying on the link." | CISA: shortened URLs, slightly wrong domains |
| Possible impersonation | "A message can say it is from a bank or a delivery service without being from them. Contacting the organization through a number or website you already know is a way to check." | CISA: verify through a known channel |

Also in layer 2: "What do Minor, Notable and Significant mean?" (C): "These describe how much a single sign stands out. They do not say how likely it is that something is wrong." (from the engine's severity-tier note). And for N1 and U states: "How to check a message yourself" using only the known-channel idea above.

Tone: no "you should have", no lectures, no assumptions about age. **[GUIDE]** Dignity without judgment (brief 4.7).

## 8. Untrusted text and URLs vs trusted links

Untrusted: OCR text, QR contents, extracted URLs, evidence snippets, file names. Trusted: the curated links on the Resources page and in-app navigation.

**[REQ]** (brief 11.5, 14; safe-plain-text-rendering skill; storage rules)
1. Untrusted text is set with `textContent`. It is never HTML, never an `href`, never `window.open`, never `role="link"`, never given `tabindex`, never built into a selector or attribute.
2. Untrusted URLs are not clickable. No `<a>`, no click handler, no pointer cursor, no link color or underline. No "open", "visit" or "preview" action. No automatic copy-to-clipboard button (people can still select text by hand).
3. Each block of untrusted text has a visible label that says what it is: "Text from your image", "Link found in your image (not clickable)", "Text inside the QR code (not clickable)". The label is a text node before the content and linked to it with `aria-labelledby` so a screen reader announces it.
4. Untrusted blocks have a neutral boxed look chosen by Sable, different from the link style used on Resources. The two are never styled alike.
5. Long strings wrap (no horizontal scrolling, 1.4.10). The engine has already stripped hidden and direction-changing characters, and evidence is clipped to 120 characters.
6. Trusted links (Resources page only, plus in-app navigation) look like links: underline, visible focus, an external indicator in text "(opens in a new tab)" when they leave the site, `rel="noopener noreferrer"`.
7. From the results stage, any link to About, How it works or Resources opens in a new tab with the same indicator so the unsaved result stays on screen. Primary navigation in the header is normal same-tab navigation.

**[GUIDE]** Distinguishing the two kinds visibly and in text, not only in color, supports people who use screen readers and people with color-vision differences.

## 9. Layer 3, "How we looked at your image"

One disclosure button, closed by default. Content is flat (headings, no nested disclosures). Everything shown is actual output from this run; nothing is invented (brief 11.6).

| Section (H3, C) | Content |
|---|---|
| "Your image, before and after" | The actual previews returned by the pipeline, each a figure with a caption and a fixed text alternative: Original, Grayscale (when present), "What the text reader saw" (`ocrInput`), and the QR outline view (only when a QR code was found). A preview kind that was not returned is not shown, and no placeholder is drawn. Images stack in one column at narrow widths. |
| "What we did, in order" (R5) | The five-stage record of this run (03 section 2) as an ordered list in its final states, text only: stage name and "Done" or "Couldn't finish". No "Waiting" or "In progress" can appear because a result exists. It is built from the same stage states the Processing stage used, not from invented data. Shown for every result that came from a live run (never for a saved record, which has no layer 3). Placed after the images and before "Steps applied". |
| "Steps applied" | The preprocessing steps from the result's plan and which ran, with the stored reason for any step that was skipped, as a list. Step names in plain words (C). The two lists differ: "What we did, in order" is what the app did; "Steps applied" is what was done to the picture. When the list contains nothing beyond converting to grayscale, or no step ran, one plain sentence follows it (R6): "No other changes to your image were needed." if only grayscale ran; "No changes to your image were needed." if no step ran. These are ordinary copy, not privacy wording. The sentence is not shown when any step ran beyond grayscale, or when a step was skipped for a stored reason (the reason is shown instead). |
| "Text we read" | The full text from the image, labelled and untrusted (section 8). Empty text is said plainly: "No text was read." |
| "How clearly the text was read" (R7; Sable's internal name "Reading quality" is unchanged) | Based on Vera's code reading (not tested): the value is Tesseract's own overall score divided by 100, and is 0 when the score is missing. It is not a probability and is not calibrated. So a 0 cannot be told apart from a missing score. Rules: show it only when the value is greater than 0 and text was read; otherwise show nothing for this section. Format: the value times 100, rounded to a whole number, written as "Reading score: 87 out of 100" (C). No percent sign, no bar, no colour band, no words such as "good" or "poor", and no mention of the 60 cut-off (it is provisional and belongs to the warning "The text reader was unsure of some words."). Explanation sentence directly after it (C): "This is a rough score from the text reader about how clearly it could read the words. It is not a chance of being right, and it does not say how reliable the assessment is." No other quality numbers. Vera to confirm the wording at integration. |
| "QR code" | Status. Web addresses read from the code as non-clickable text. For a payment, authenticator or other non-address payload, the content is hidden behind a button "Show the text inside the QR code" (not remembered between scans), because such content can contain secrets. This is a proposal for Cipher to confirm (09, Q8). |
| "Reading, checking and verifying" | Fixed explanation (C): reading turns the picture into text; checking looks for warning signs using fixed rules; verifying is something only you can do, through an official channel. |
| "Time taken" (optional, **[PREF]**) | The real timings from the result, labelled as measured on this device. Omit if the result has none. |
| "Notes" | `IMAGE_DOWNSCALED` and `STEP_UNAVAILABLE` shown in plain words. |

**[REQ]** No percentages, confidence values or timings appear unless they come from the result object (the reading score is the result's value times 100, rounded, with no percent sign). The processed image is the real pipeline preview, never a mock.

## 10. Disclosure behavior

- **[REQ]** Each disclosure is a real `<button>` with `aria-expanded` and `aria-controls`, a visible name that predicts what is inside ("Why these signs matter", "How we looked at your image"), and the panel immediately follows it in the DOM. Focus stays on the button when it opens or closes. (NN/g: label the control so people can predict what lies beyond it.)
- **[REQ]** Closed by default; open state is not remembered between scans.
- **[REQ]** Reduced motion: open and close without animated height (see 05).
- Layer 3 images load their data from this run's results only (no network).

## 11. What must be visible in layer 1, per state (summary for review)

| State | Must be visible without interaction |
|---|---|
| Strong S1 to S7 | Engine state, QR line if `undecoded` or `unexamined`, incomplete notice if partial, caveats, summary (which ends with the engine's severity note), all significant signs with evidence, recommendations, limitations, actions |
| W1 | Same as Strong, with the W1 summary |
| N1 with QR `none` or `examined` | Engine state, summary, coverage, caveats if any, limitations, examined line if `examined`, actions. No success styling |
| N1 with QR `unexamined` | The QR line as headline, then the exact second line, summary, caveats, coverage, limitations, actions |
| U1 to U3 | Engine state, QR line if present, incomplete notice if partial, caveats, summary (ends with the official-channel next step), limitations, actions |
