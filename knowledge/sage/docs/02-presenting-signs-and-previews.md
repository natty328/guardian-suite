# Note 02: presenting signs and processing-step previews

Owner: Sage. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md). "Unsourced background" means not checked against a document in this task. Example: [02-signs-list](../examples/02-signs-list/README.md).

## 1. Structure for signs (1.3.1)

- F1 1.3.1: structure and relationships conveyed visually must be programmatically determinable. So: a heading for the results area, a real list (`<ul>`/`<li>`) for the signs, and a heading for each further group (web addresses found; what this check cannot tell you). Screen reader users can then jump by heading and hear "list, 2 items". Unsourced background for the navigation behaviour.
- Each sign says three things in plain language: what was noticed (category), **why it can matter** (explanation), and the evidence as text. A fixed, neutral next-step line follows the list. The `AnalysisResult` shape in ADR-0001 has no next-step field, so the example's line is static wording and needs review by Quill and Natty.
- Signs, not verdicts. The words "safe", "fraud" and "scam confirmed" never appear. An empty list says what was checked, not that anything is fine: "ScamShield did not notice any of the signs it looks for. That is not a judgment about the screenshot."
- Do not add numbers or colors that read as a score (use-cases 3d: combined signs are a list, not a total). The `level` scale in ADR-0001 is still open (Cipher); when it is decided, show it as words, never as color alone.

## 2. Color is not the only cue (1.4.1)

Use text labels, borders or icons drawn in CSS shapes alongside any color. Palette stays calm: dark text on a pale neutral background, no red. 1.4.1 and 1.4.3 contrast were not read in this task (see sources.md); the example's contrast ratios were not measured.

## 3. Text alternatives for previews

ADR-0001 plans canvas previews of processing steps (original, grayscale, thresholded). A `<canvas>` has no text content of its own, so give each one a text alternative (unsourced background):

```html
<figure>
  <canvas width="320" height="200" role="img" aria-label="Grayscale preview of your screenshot"></canvas>
  <figcaption>Grayscale step: colour removed so text is easier to read.</figcaption>
</figure>
```

- Describe the **step and purpose**, not the pixels. Do not put OCR text in the label.
- If a step fails, show the figure with a text note ("This step did not finish.") instead of a blank canvas. A preview of a failed step must not look like a result.
- Partial results: the page may show the parts that worked, but it must say which parts worked, which failed, and that the overall analysis is incomplete, in text (not only an icon). Never label a partial result as a completed check.

## 4. Reduced motion

F3: keep default animation, override inside `@media (prefers-reduced-motion: reduce)`, and prefer a gentler effect over none. For ScamShield: no spinners that must move to convey progress; the text status ("Processing…") carries the meaning, and any animation is a bonus. Avoid scaling or panning large objects (F3 names vestibular triggers).

## 5. Displaying OCR and QR text

- Build nodes with `createElement` and `textContent`. Never `innerHTML`, `insertAdjacentHTML` or `outerHTML` for extracted text (CLAUDE.md). Use Cipher's helpers when they exist; the example does the same thing inline because none were available to read.
- URLs go in `<code>`, not `<a>`. There is no `href` anywhere in the output. Add the words "shown as text only; not a link" so the reason is visible.
- Long strings: let them wrap (`overflow-wrap: anywhere`, `white-space: pre-wrap`) so nothing forces horizontal scrolling on a phone.
- Control characters and look-alike letters in extracted text are Cipher's area; this note does not cover them.

## Open items

Wording of the static lines, the final `level` display, real screen reader testing, and contrast measurement. Forge owns the manual and automated checks; an automated checker such as axe-core needs Natty's approval first (ADR-0001).
