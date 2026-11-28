# Example 02: signs list renderer

**Status: Unverified -- not yet executed.** Forge has recorded nothing for these files. Nothing was run in a browser while writing them, so the expected strings below were derived by reading the code, not by observing output.

## What it shows

[signs.js](signs.js) defines `renderSigns(container, analysisResult)`. It clears the container and builds an `<h2>`, `<ul>` and `<li>` structure from an `AnalysisResult` (ADR-0001 shape, illustrative, not final):

- every dynamic string (category, explanation, evidence, URLs, limitations) is set with `textContent`. No `innerHTML`, no `insertAdjacentHTML`, no `<a>`, no `href`;
- evidence snippets are shown as text; URLs are in `<code>` with the words "(shown as text only; not a link)";
- the `level` field is not displayed (its scale is still open, Cipher);
- an empty list says what was checked and "That is not a judgment about the screenshot."; missing or malformed input says "The results could not be shown." and never an empty "all clear" look;
- the signs `<h2>` has `tabindex="-1"` so the page can move focus to it once after rendering (`check.js` does this for the demo).

Other files: [index.html](index.html) (demo page), [sample-input.js](sample-input.js) (synthetic input), [check.js](check.js) (self-check that compares exact output), [signs.css](signs.css) (minimal; each sign has a border and a text label, so color is not the only cue). No network, no external assets. See [note 02](../../docs/02-presenting-signs-and-previews.md).

## Inputs

Case A is `window.SAMPLE_RESULT` from [sample-input.js](sample-input.js): two signs (an OCR sign, and a QR sign whose evidence is the hostile-looking string `<img src=x onerror=alert(1)> Act now & verify`), one URL `https://short.example.test/a1b2`, two limitations. Case B is `{signs: [], urls: [], limitations: []}`. Case C is `null` (and also `{}`).

## Expected DOM output for case A

Shown as a tree. `renderSigns` creates no whitespace text nodes except one single space between the `<strong>` and `<span>` in each sign head, and between `<code>` and `<span class="note">` in each URL item.

```
h2#signs-heading[tabindex=-1]   "Signs noticed"
ul.signs
  li[data-sign-id=s1]
    p.sign-head      strong "Urgent wording", " ", span.sign-source "(from text read in the image)"
    p.sign-why       "Messages that press you to act right away leave little time to think. Pausing to check is a reasonable step."
    p.sign-evidence  span.label "Evidence shown as text: ", span.evidence "“Act now or your account will be closed”"
  li[data-sign-id=s2]
    p.sign-head      strong "Shortened web address", " ", span.sign-source "(from a QR code)"
    p.sign-why       "A shortened address hides where it leads until it is opened. Looking at the full address first can help."
    p.sign-evidence  span.label "Evidence shown as text: ", span.evidence "“<img src=x onerror=alert(1)> Act now & verify”"
p.next-step   "A sign is a reason to look more closely, not a conclusion. If you are unsure, consider checking with the sender in a way you already trust."
h2#urls-heading   "Web addresses found"
ul.urls
  li  code "https://short.example.test/a1b2", " ", span.note "(shown as text only; not a link)"
h2#limits-heading "What this check cannot tell you"
ul.limits
  li "Text reading can misread characters, which can add or hide signs."
  li "ScamShield cannot confirm who sent a message."
```

Note the hostile string is a **text node**: the `<` and `&` are characters in the node, not markup. In the serialized `innerHTML` (reading it back is fine) they appear escaped as `&lt;img src=x onerror=alert(1)&gt; Act now &amp; verify`.

Exact one-line `innerHTML` strings for A, B and C are the `EXPECTED_*` constants in [check.js](check.js).

| Case | Expected container content |
|---|---|
| A | the tree above |
| B | `h2#signs-heading[tabindex=-1]` "Signs noticed", then `p.notice` "ScamShield did not notice any of the signs it looks for. That is not a judgment about the screenshot." (no URL or limitation sections, because those arrays are empty) |
| C | `h2#signs-heading[tabindex=-1]` "Signs noticed", then `p.notice` "The results could not be shown." |

Additional assertions in `check.js` for case A: zero `img`, `script`, `a` and `[href]` elements; the second `.evidence` span's `textContent` equals the literal hostile string with curly quotes; exactly one `code` under `.urls`.

## How Forge could verify it

The existing approach: a Python static server plus a headless Chrome driver (see the [vision example](../../../vera/examples/01-worker-qr-decode/README.md) and the [feasibility evidence](../../../../docs/status/2026-11-21-opencv-feasibility-evidence.md); that harness lives outside the repo and may be gone). Steps:

1. Serve this folder over loopback.
2. Load `index.html` in headless Chrome, wait until `document.body.dataset.checkDone === 'true'`, and read `#check-output`.text. Expected: seven lines, each starting `PASS`.
3. Separately dump `#results` and compare with the tree above (a second, independent check of the same output), and confirm no request left the loopback address.

**Requires Natty's approval to run.** This task did not run it.

Manual checks a script cannot do: heading list and list item counts announced by a screen reader, reading order, 200 percent zoom and narrow-width wrapping of long strings, and contrast.

## Known gaps

- `check.js` compares against strings written by hand without running them; a typo there would show as FAIL and would need a fix, not a loosened test.
- Uses inline logic instead of Cipher's rendering helpers (none was available to read). Needs a cipher-review pass before it counts as done: it renders OCR and QR text.
- No sign-level display, no partial-result banner (that needs the `ExtractionResult` status, see note 02), no canvas previews.
- The static next-step and "not a judgment" wording is draft and needs Quill and Natty's review.
- Control characters and look-alike characters in extracted text are not handled (Cipher's area).
- "Targets WCAG 2.2 AA" is the only claim; nothing is verified.
