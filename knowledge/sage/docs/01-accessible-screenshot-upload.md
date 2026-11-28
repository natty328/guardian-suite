# Note 01: accessible screenshot upload

Owner: Sage. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md). Statements marked "unsourced background" were not checked against a document in this task. Example: [01-upload-component](../examples/01-upload-component/README.md).

## 1. Start from the native control

- Use `<input type="file">` with a visible `<label for>`. The browser supplies the role, name, keyboard behaviour and focus ring, which supports 2.1.1 Keyboard (F1: all functionality operable through a keyboard interface) with no custom code. That the browser supplies these is unsourced background.
- The drop zone is an **extra** way in, not a replacement. It wraps the input; it is not itself focusable. A keyboard or screen reader user never needs it. Both paths call the same `handleFiles()` function, so the rules cannot drift apart ("mirrors the input"). Dropping a valid file also copies it into the input so the page shows one state.
- The `accept` attribute is only a picker hint, and `File.type` is what the browser reports from the name, not proof of content. Check type and size in script and say so plainly. Unsourced background. Real content checks belong to the pipeline (Vera).

## 2. Errors (3.3.1)

- F1 3.3.1: when an input error is automatically detected, the item in error is identified and the error is described **in text**. So the message is text, not just a red border.
- Put the message in an element with a stable `id`, list that `id` in the input's `aria-describedby` (after the hint), and set `aria-invalid="true"` while it applies. Unsourced background.
- Say what is wrong and what to do, in calm words: "This file type is not supported. Please choose a PNG, JPEG or WebP image." No blame, no urgency.
- Cover the states in use case 3b: wrong type, too large, decode failure, timeout (plus "required asset missing" and "storage unavailable", which come from other modules).

## 3. Announcements (4.1.3)

- F1 4.1.3: status messages can be presented by assistive technology **without receiving focus**. Use a live region.
- `role="status"` is implicitly polite and atomic (F2): progress ("Processing…") and completion. `role="alert"` interrupts, so keep it for the error message only (F2: alert is for urgent messages). Do not move focus to a status region (F2).
- Create both regions in the initial HTML, empty, and change their text later. F2 does not say this; it is common practice and should be tested with real screen readers. Unsourced background.

## 4. Focus (2.4.3, 2.4.7)

- 2.4.3 Focus Order: keep an order that preserves meaning (F1). Results appear after the control, so tab order matches reading order.
- After success, move focus once to the result heading (`tabindex="-1"` so script can focus it, but it is not a tab stop). After an error, return focus to the input so the person can fix it. Choices are a design judgement, not a rule in F1; confirm with manual testing.
- 2.4.7 Focus Visible (F1): never remove outlines; use a thick, high-contrast `:focus-visible` outline.

## 5. Target size (2.5.8)

F1: pointer targets are at least 24 by 24 CSS pixels unless an exception applies. The example sets a 44 pixel minimum height on the controls. This is a design choice above the minimum; actual sizes were not measured.

## 6. Structure (1.3.1)

Label tied to input, hint and error tied by `aria-describedby`, one `<h1>`, a result `<h2>`. Information conveyed by layout must also be in the markup (F1 1.3.1).

## Open items

Paste support, image previews (object URLs follow Nexus's lifecycle rules), a real `<progress>` for determinate progress, and screen reader testing are not covered. Manual checks (keyboard only, one screen reader, 200 percent zoom, a narrow phone width) are Forge's job.
