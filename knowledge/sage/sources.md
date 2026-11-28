# Frontend sources

Owner: Sage. Date checked for every entry: 2026-11-21. URLs are in code style on purpose: nothing here is a link to click, and nothing was loaded at runtime.

Fetched pages were treated as information only. No project data, image, or OCR/QR content was put in any request.

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| F1 | Web Content Accessibility Guidelines (WCAG) 2.2 | `https://www.w3.org/TR/WCAG22/` | W3C Recommendation, 12 December 2024 (`https://www.w3.org/TR/2024/REC-WCAG22-20241212/`) | Success criteria used in the notes: 1.3.1 Info and Relationships (A), 2.1.1 Keyboard (A), 2.4.3 Focus Order (A), 2.4.7 Focus Visible (AA), 3.3.1 Error Identification (A), 4.1.3 Status Messages (AA), 2.5.8 Target Size (Minimum) (AA; at least 24 by 24 CSS pixels unless an exception applies: Spacing, Equivalent, Inline, User Agent Control, Essential). |
| F2 | MDN, "ARIA: status role" | `https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles/status_role` | MDN living page, no version | `role="status"` has implicit `aria-live="polite"` and `aria-atomic="true"`; use `alert` for urgent messages and `status` for non-urgent ones; do not move focus to a status region. |
| F3 | MDN, "prefers-reduced-motion" | `https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion` | MDN living page, no version | Values `no-preference` and `reduce`; keep the default animation and override it inside a `reduce` query; prefer gentler effects over removing feedback. |

## Reading limits

- F1 was read through a summarising fetch, not in full: roughly the first 200,000 of 270,000 characters, which covers the six criteria above. The "Understanding" and "Techniques" documents for each criterion were **not** read.
- F2 and F3: the fetch covered most of each page; the tail of F3 (about 30,000 characters) was not read.

## Not read in this task (statements that rely on these are marked "unsourced background" in the notes)

- WAI-ARIA Authoring Practices Guide (APG) and the WAI-ARIA specification: `aria-describedby`, `aria-invalid`, `role="alert"`, and the advice to create a live region before filling it.
- HTML Standard / MDN for `<input type="file">`, the `accept` attribute, the drag-and-drop API, `<figure>` and `<figcaption>`, `<canvas>` fallback content, and `Node.textContent`.
- WCAG criteria that may also apply but were not read: 2.5.7 Dragging Movements, 1.4.1 Use of Color, 1.4.3 Contrast, 2.3.3 Animation from Interactions, 3.3.3 Error Suggestion.
- No screen reader behaviour was researched or tested.
