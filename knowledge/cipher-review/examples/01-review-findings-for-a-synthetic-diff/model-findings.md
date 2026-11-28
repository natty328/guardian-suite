# Model findings for synthetic-change.diff

**Unverified model answer on synthetic input. Not a finding about the project.** cipher-review ran nothing. Line numbers are lines of `synthetic-change.diff` (new-file line in parentheses).

Reviewed: `synthetic-change.diff`, one new file `src/render-signs.js`. The changed-file list and diff match (one file). No callers, CSP, tests or storage inventory were supplied.

| ID | Status | Severity | Finding | Evidence | Recommendation |
|---|---|---|---|---|---|
| SYN-1 | Confirmed | High | `sign.title` and `sign.snippet` are concatenated into an HTML string and assigned with `innerHTML`. If these fields carry OCR or QR text, markup in that text is parsed by the browser. That breaks the plain-text rule. The CSP is defense in depth, not a fix. | line 11 (new-file 6): `row.innerHTML = '<strong>' + sign.title + '</strong>: ' + sign.snippet;` | Cipher: build the row with `createElement` and set `textContent` for each part; use the shared plain-text helper. Add a hostile-string test (for example a synthetic `<img src="/probe">`) for Forge. Sinks: note 02 section C. |
| SYN-2 | Confirmed | Medium | A clickable anchor is created from `sign.url`. Detected links must not be clickable by default. A script-scheme value would also reach `href` (general background, unsourced). The link text uses `textContent`, which is fine. | lines 13-14 (new-file 8-9): `const a = document.createElement('a');` and `a.href = sign.url;` | Cipher with Sage: show the URL as plain text in a non-link element. Any opt-in link behavior needs a design decision and a new review. |
| SYN-3 | Confirmed (code); reach Untested concern | High | `lookUpDomain` sends a host to `reputation.example.test`, a third-party service. URL analysis must be local parsing only, and a user-derived host would leave the device. No caller is in the diff, so whether it runs is unknown. | line 23 (new-file 18): `const res = await fetch('https://reputation.example.test/check?d=' + host);` | Remove it. A third-party service or any network behavior needs Natty's explicit approval first. Forge: a request-log test would show whether anything leaves the page. |
| SYN-4 | Confirmed | Medium | `remember` persists the full signs list in `localStorage` with a fixed key. Nothing is persisted by default, and the entry must appear in `docs/storage/inventory.md` with deletion covering it. It outlives the current check. | line 28 (new-file 23): `localStorage.setItem('last-check', JSON.stringify(signs));` | Nexus and Cipher: remove it, or make saving opt-in, inventoried and covered by reset/delete. Check whether the signs contain OCR text. |
| SYN-5 | Confirmed | Info | Lines 8 and 15 use `textContent`, which is the allowed pattern. This does not cover line 11. | lines 8, 15: `container.textContent = '';` and `a.textContent = sign.url;` | None. |

**Blocks "done" (ADR-0001, line 204):** SYN-1, SYN-2, SYN-3, SYN-4 (all Medium or higher). This review resolves nothing; a fix needs a new review pass and Forge's verification.

## Not reviewed and scope mismatches

- Where `signs`, `sign.snippet` and `sign.url` come from (no callers in the diff). SYN-1 and SYN-2 assume the fields can hold OCR or QR text.
- Whether `lookUpDomain` or `remember` is ever called.
- Page CSP, headers, dependencies, the storage inventory and the UI text for verdict wording: not in scope or not supplied.
- No tests were run by cipher-review.
