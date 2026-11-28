# Note 01: untrusted OCR and QR text, plain rendering

Owner: Cipher. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md).

**Rule.** Text from OCR or a QR code is attacker-controlled data. A scammer chooses what the screenshot says. Treat it as a string to display, never as markup, code, a name, or a path.

## 1. Render with `textContent` only

- Setting `textContent` replaces all children with one text node; the string is not parsed as HTML, so `<b>` shows literally (S2).
- `innerHTML` runs the HTML parser and MDN warns of XSS (S2). Also avoid `insertAdjacentHTML`, `outerHTML`, `document.write`, and `DOMParser` output inserted into the page. Never use the text with `eval`, `new Function`, `setTimeout(string)`, or as an element id, class, or `href`/`src`.
- Sketch: [example 01](../examples/01-render-plain-text/README.md).

## 2. Links are not clickable

Detected URLs are shown as text in a normal element, not in `<a>`. No `href`, no `window.open`, no automatic fetch, prefetch, or link preview (project rule; previews are network behavior and need Natty's approval). If a copy action is ever added, it copies text only. Analysis of the string is local parsing: [note 02](02-url-warning-signs-with-whatwg-url.md).

## 3. Length limits

Cap what is rendered (the example uses 500 code points) and say it was cut, so a huge string cannot freeze the page or push other content off screen. The cap is a placeholder, not a tested number. Limit input before heavy work too (the URL example caps at 2,048 characters, also a placeholder).

## 4. Control and bidi characters shown visibly

Invisible characters can make text look different from what it is. For example U+202E (right-to-left override) can display `pay<U+202E>exe.txt` so the end reads backwards. Show such characters as visible markers like `<U+202E>` instead of passing them to the browser. The example covers C0 and C1 controls (including newline), the bidi controls U+200E, U+200F, U+061C, U+202A to U+202E, U+2066 to U+2069, and zero-width characters U+200B to U+200D and U+FEFF. This list is general background, **unsourced** (UAX #9 was not read) and probably incomplete. A visible marker also changes how legitimate text looks (for example a real newline in OCR output); that is a trade-off to review with Sage.

## 5. CSP is defense in depth, not the control

A strict Content Security Policy can limit damage if markup ever slips through (S3). It does not replace `textContent`. The CSP for this project is not decided: [ADR-0002](../../../docs/adr/0002-opencv-js-csp-strategy.md) is **Proposed**, and cipher-review found that OpenCV.js 5.1.0 needs `new Function` (S7), which conflicts with a strict `script-src`. Do not assume any CSP protects rendering until the ADR is accepted and Forge verifies it.

## 6. Not established

Behavior in browsers other than the ones Forge uses; whether the character list is complete; accessibility of the visible markers (screen readers read `<U+202E>` aloud); nothing here has been run.
