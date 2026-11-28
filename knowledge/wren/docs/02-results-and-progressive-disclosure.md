# 02 Results and progressive disclosure

Consolidated 2026-11-28 by Quill from UX files [02](../../../docs/design/ux/02-results-and-disclosure.md) and [03](../../../docs/design/ux/03-processing-and-errors.md). Status: **Implemented** (spec built); parts **Tested** as noted. Nothing Verified.

## The three layers

| Layer | Name on screen | Default | Holds |
|---|---|---|---|
| 1 | The result itself | Always visible | Headline, QR status, incomplete-check notice, caveats, summary, warning signs, next steps, limits, actions |
| 2 | "Why these signs matter" | Closed | Short educational explanations and how to check for yourself |
| 3 | "How we looked at your image" | Closed | Original and processed images, what was done in order, steps applied, text read, QR details, reading quality, how reading, assessing and verifying differ |

The brief's internal names for the layers differ ("Help me make a decision", "Help me understand", "Show me how it works"). Critical warnings and material limitations are never hidden only inside a closed layer. Because NN/g advises that more than two disclosure levels usually hurts (WR8, an expert guide from 2006, not a controlled study), layers 2 and 3 are flat, with no disclosure inside a disclosure. That choice is an assumption needing user testing.

## Headline rules

- The headline is the engine's `assessment.state`, word for word: "Strong warning signs", "Worth a closer look", "No specific warning signs identified", or "Unable to assess". The engine is frozen, so its wording is never edited.
- Summary, caveats, limitations, each sign's explanation and recommendation are shown as the engine gave them.
- "No specific warning signs identified" and "Unable to assess" use a neutral style: no check mark, no success colour, no "all clear". Absence of signs is not presented as a verdict.

## Untrusted text

Text from OCR, QR contents and web addresses found in an image are untrusted. They are shown as plain text in labelled blocks ("Text from your image", "Link found in your image (not clickable)"), never as links. Only the curated links on the Resources page are clickable.

**Forge:** plain-text rendering, 13 of 13 cases PASS (2026-11-25, one headless Chrome run). Address rendering for the Resources-intro wording is a D4 condition; see note 04.

## Processing stages

Five real stages, shown as an ordered list with text states ("Waiting", "In progress", "Done", "Couldn't finish"): preparing the image; improving the image for reading; looking for a QR code; reading the text; checking for warning signs. No percentage, no time promise, no looping animation. Cancel is offered from the start. Stages 1 to 4 run in the worker. Stage 5 (the rule-based check) is a synchronous call on the main thread, so Cancel may not respond during it; the spec says so rather than hiding it. The spec's pipeline facts came from code reading by Vera and Atlas (second-hand, **[UNCONFIRMED]**).

**Forge:** Cancel during stages 1 to 4 PASS; error-and-retry PASS; new scan released its canvases PASS (combined verification, section 2.6).

## QR visualization

The QR view shows where a QR code was found, drawn by OpenCV.js. Approved caption and alternative text: "Where a QR code was found (outline drawn by OpenCV.js)". **Forge:** QR view checks PASS for three synthetic QR fixtures (combined verification, section 2.4). One recorded wording observation (O-2 in that report): the note refers to "the QR line above", which does not exist for a decoded address QR. The owner's later decision replaced it (see D4, QR-note); the report was not edited.

## Sources

WR8 (progressive disclosure), WR10 (response times), WR11 (warning design), WR12 (phishing advice, archived page). All summary-level; see [sources.md](../sources.md).
