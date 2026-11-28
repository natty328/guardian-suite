# Example 01: render untrusted text as plain text

**Status: Unverified.** Forge has recorded nothing for this file. On 2026-11-24 Cipher ran the pure functions (`showHiddenChars`, the caps) once in macOS JavaScriptCore (`jsc`) with ten synthetic strings and they matched the table below. That is a developer check, not evidence. The DOM part (`renderPlainText` on a real element, `renderPlainTextChecks`) was **not run**.

Revision 2026-11-24 answers review finding F1 (Low, hidden characters) and F2 (Info, line count) in `docs/status/2026-11-24-security-review-ui-shell-scamshield.md`. It needs a new cipher-review pass.

## What it shows

[render-plain-text.js](render-plain-text.js) defines `renderPlainText(container, value, maxChars, maxLines)`:

- sets `container.textContent` only (one text node, never parsed as HTML; source S2). No `innerHTML`, no `<a>`;
- cuts at 5000 code points (placeholder) and appends ` [truncated, N more characters]`;
- cuts at 50 lines (placeholder, display only) and appends ` [N more lines not shown]`;
- replaces hidden or confusable characters with visible markers such as `<U+202E>` (class below);
- keeps U+000A (newline) and U+0009 (tab) as real characters; marks everything else below U+0020, so U+000D is marked;
- makes no network call and changes nothing that is stored or sent: the caller keeps the original string.

## Character class (decision 2026-11-24)

Marked (regex needs the `u` flag): U+0000-0008, 000B-001F, 007F-009F, 00AD, 034F, 061C, 115F-1160, 17B4-17B5, 180B-180F, 200B-200F, 2028-202E, 2060-206F, 3164, FE00-FE0F, FEFF, FFA0, FFF9-FFFB, FFFE-FFFF, lone surrogates D800-DFFF, 1BCA0-1BCA3, 1D173-1D17A, E0000-E007F, E0100-E01EF.

Deliberately **not** marked:

- U+00A0 and U+2000-200A, U+202F, U+205F, U+3000, U+1680 (blank-looking spaces). OCR output contains them often and marking them would bury real text in markers. Cost: a blank-looking space can still be used to pad or imitate spacing. This is a judgement, not a proven safe choice.
- Variation selectors **are** marked (FE00-FE0F). Cost: emoji with a presentation selector show as `❤<U+FE0F>`. OCR text rarely has emoji, so the noise is accepted; Natty/Sage may revisit.

The marker uses `codePointAt`, not `charCodeAt`, so astral characters give `<U+E0041>` rather than a surrogate half. Hex is upper case, at least 4 digits.

F2 decision: add a display-only cap of 50 lines (placeholder). Order is cap characters, cap lines, then mark. After marking, `\n` is the only line break (CR, U+2028, U+2029 are marked), so counting `\n` is enough.

## Inputs and exact expected results

For every case, `elementCount` must be `0`.

| Case | Input (escapes) | childCount | textContent (exact) |
|---|---|---|---|
| A | `<img src=x onerror=alert(1)>` | 1 | same text |
| B | `javascript:alert(1)` | 1 | same text, nothing clickable |
| C | `pay‮exe.txt` | 1 | `pay<U+202E>exe.txt` |
| D | 5001 times `a` | 1 | 5000 times `a` + ` [truncated, 1 more characters]` |
| E | empty string | 0 | empty string |
| F | `a b c­d⁠e᠎f͏gᅟhㅤi` | 1 | `a<U+2028>b<U+2029>c<U+00AD>d<U+2060>e<U+180E>f<U+034F>g<U+115F>h<U+3164>i` |
| G | `x` + U+1F600 + `y` + U+E0041 + `z` | 1 | `x` + U+1F600 + `y<U+E0041>z` (emoji kept, tag character marked) |
| H | `one\ntwo\tthree\nfour` | 1 | unchanged (newline and tab kept) |

Also checked by hand in `jsc`: lone `\uD800` gives `<U+D800>`; `a b c` is unchanged; `❤️` gives `❤<U+FE0F>`; 53 lines give the first 50 plus ` [3 more lines not shown]`.

## How Forge could verify it

Serve a blank page that loads `render-plain-text.js` from a loopback server, call `renderPlainTextChecks(document)`, compare exactly, save command and output in `docs/status/`. Requires Natty's approval to run (or an approved milestone).

## Known gaps

- Caps (5000 characters, 50 lines) are placeholders, not tested numbers.
- The class is from general Unicode knowledge, not a primary source read (see sources.md, S18). It cannot cover every confusable character; homoglyphs (for example Cyrillic letters that look Latin) are NOT detected here. That is the URL-signs job for hosts and is not solved for plain text.
- Screen-reader output of the markers is not checked.
- Production port is `public/js/ui/plaintext.js` (Sage). It must be changed to match; this file is not the production helper.
- Needs a cipher-review pass. Cipher wrote it and may not review it.
