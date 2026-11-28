# Example 01: accessible upload component

**Status: Unverified -- not yet executed.** Forge has recorded nothing for these files. Nothing was run in a browser while writing them.

## What it shows

- [index.html](index.html), [upload.js](upload.js), [upload.css](upload.css): a native `<input type="file">` with a visible label, wrapped in a drop zone that follows the same rules (one `handleFiles()` function serves both).
- Accepts PNG, JPEG or WebP up to 5 MB (`5,000,000` bytes, a placeholder limit). Other types and larger files get an exact, calm error message tied to the input with `aria-describedby`; the input also gets `aria-invalid="true"`.
- "Processing…" is announced politely (`role="status"`), the error assertively (`role="alert"`). Both regions are in the HTML from the start and empty.
- After success, focus moves once to the result heading. After an error, focus returns to the input.
- No network, no `innerHTML`; the file name and all messages are set with `textContent`. No preview is made, so no object URL exists to release. Processing is a 400 ms timer standing in for Vera's pipeline.

See [note 01](../../docs/01-accessible-screenshot-upload.md).

## Inputs (synthetic files, built in script)

| Case | File | Built as |
|---|---|---|
| Valid | `sample.png`, 1000 bytes, type `image/png` | `new File([new Uint8Array(1000)], 'sample.png', {type: 'image/png'})` |
| Wrong type | `notes.txt`, 10 bytes, type `text/plain` | `new File([new Uint8Array(10)], 'notes.txt', {type: 'text/plain'})` |
| Too large | `big.png`, 5,000,001 bytes, type `image/png` | `new File([new Uint8Array(5000001)], 'big.png', {type: 'image/png'})` |

The file is placed in the input with a `DataTransfer` (`dt.items.add(file); input.files = dt.files`) and a `change` event is dispatched. The bytes are zeros, not real images; this example checks only the declared type and size.

## Expected state after each case settles

"Settled" means: for the valid case, after the 400 ms stand-in finished; for the others, immediately.

| Element or property | Valid file | Wrong type | Too large |
|---|---|---|---|
| `#upload-error` text | `""` | `This file type is not supported. Please choose a PNG, JPEG or WebP image.` | `This file is too large. The limit is 5 MB. Please choose a smaller image.` |
| `#file-input` `aria-invalid` | absent | `"true"` | `"true"` |
| `#file-input` `aria-describedby` | `upload-hint upload-error` | same | same |
| `#file-input` `files.length` | 1 | 0 (cleared) | 0 (cleared) |
| `#status` text, during processing | `Processing…` (U+2026) | `""` | `""` |
| `#status` text, settled | `Processing complete.` | `""` | `""` |
| `#result` `hidden` | `false` | `true` | `true` |
| `#result-heading` text | `Image received` | (hidden) | (hidden) |
| `#result-detail` text | `Selected file: sample.png (1.0 KB)` | `""` | `""` |
| `document.activeElement.id` | `result-heading` | `file-input` | `file-input` |
| Roles | `#status` has `role="status"`; `#upload-error` has `role="alert"` | same | same |

Further cases (same rules, not in the table): two files dropped at once give `Please choose one image at a time.`; a processor that rejects (via `window.uploadDemo.setProcessor`) gives `Processing did not finish. Please try again or choose a different image.` and focus returns to the input; selecting a second file while the first is processing makes only the second result appear.

## How Forge could verify it

The existing approach: a Python static server plus a headless Chrome driver (the harness described in the [vision example](../../../vera/examples/01-worker-qr-decode/README.md) and recorded in the [feasibility evidence](../../../../docs/status/2026-11-21-opencv-feasibility-evidence.md)). That harness lives outside the repo and may be gone. To check this example Forge would:

1. Serve this folder over loopback from a Python server (same method as the harness).
2. Add a driver step that loads `index.html`, builds each synthetic file as above, dispatches `change`, waits about 600 ms, and reads the properties in the table (`textContent`, `getAttribute`, `hidden`, `document.activeElement.id`). This driver code is new and untested.
3. Check that no request left the loopback address (NetLog method already in the harness).

**Requires Natty's approval to run.** This task did not run it.

Manual checks Forge would still need, because a script cannot confirm them: keyboard-only use (Tab, Space or Enter opens the picker), visible focus, at least one screen reader announcing "Processing…", the result and the error, 200 percent zoom, and a narrow phone width. Record who, method and result for each.

## Known gaps

- Type comes from the browser (`File.type`), not from file content. A real content check belongs to the pipeline.
- A 0-byte file with an allowed type passes; no message exists for it yet.
- No paste support, no image preview, no determinate progress bar, no drag-and-drop test on a real pointer.
- Contrast and the 24 by 24 pixel target size (SC 2.5.8) are set in CSS but were not measured.
- Focusing the input right after the alert may make some screen readers read the field as well; untested.
- The 5 MB limit is a placeholder (ADR-0001 leaves limits open). "Targets WCAG 2.2 AA" is the only claim; nothing is verified.
- It renders a user-controlled file name as text and handles dropped files, so it should get a cipher-review pass before it counts as done.
