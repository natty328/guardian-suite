# Note 02: auditing CSP, artifact provenance and untrusted text

Owner: cipher-review. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md). Items marked (general) are background knowledge with no recorded source. Use them as grep checklists, not as authority.

## A. CSP and header review

1. **List every path rule** from `_headers` or `netlify.toml`. For each real URL (each HTML path, the exact worker entry file, adjacent files), list which rules match. At most one rule that sets CSP should match each URL.
2. **No CSP on `/*`.** Same-name headers are concatenated (SR3, line 275), multiple policies are each enforced (SR2, line 1622), and precedence is undocumented. A global policy plus a worker rule may leave the strict policy in force and still block eval, or a loose glob may leak the relaxed policy. Non-CSP headers on `/*` are not the problem. ADR-0002 test 8 decides on a deploy preview.
3. **Loose globs.** Treat any `*` as wider than intended (SR3, lines 261-264 define wildcard and placeholder behavior). A relaxed policy belongs on the exact worker file path.
4. **Worker entry policy.** The worker's policy comes from its own script response (SR1, lines 1573-1577), not from the page. A header-less worker response appears not to be covered by the page CSP (Suspected; ADR test 3). The entry script response needs a full strict policy: `default-src 'none'`, `script-src 'self' 'wasm-unsafe-eval'` (plus `'unsafe-eval'` only for ADR Option 2), `connect-src 'none'`, `base-uri 'none'`, `form-action 'none'` (ADR-0002 mandatory design 1). `importScripts` targets run under that policy; check they are same-origin.
5. **Keyword semantics.** `'wasm-unsafe-eval'` allows Wasm compilation only. `'unsafe-eval'` allows JS eval and Wasm (SR4, **UNCONFIRMED**). When grepping, quote the keyword: `unsafe-eval` unquoted also matches `'wasm-unsafe-eval'`. `'unsafe-eval'` must never appear in the page policy.
6. **connect-src.** Check it is explicit. If absent, requests fall back to `default-src` (general), so `default-src 'self'` quietly allows same-origin requests. On the worker the ADR requires `'none'`.
7. **Match what the site loads.** Compare each directive against what the HTML and code reference (scripts, styles, images, fonts, frames, forms). Flag anything broader than needed: `*`, `https:`, `data:` or `blob:` in script-src or worker-src, `'unsafe-inline'`, missing `base-uri` and `form-action`. A `blob:` in `img-src` for previews is acceptable only if needed (ADR-0001, line 169).
8. **Reporting.** A `report-to` or `report-uri` pointing off-origin is itself a network leak. Report-only headers do not enforce (general).

## B. Artifact provenance

- **Hash is not authenticity.** A SHA-256 pins the bytes we downloaded. It shows later tampering, not that the file is legitimate (ADR-0002; draft review F3).
- **Independent anchors** (each must be out-of-band from the file's own server): a maintainer statement or CI log naming the toolchain; our own rebuild from a pinned tag, comparing the glue's Emscripten version and the Wasm exports (bit-identical output is unlikely); a second independent copy with a matching hash. One download from one host is not an anchor.
- **Consistency checks.** Does the self-reported version fit the glue's era and the documented toolchain (SR8 versus the artifact, draft F2)? Header metadata that agrees with itself is not independent evidence (F4).
- **Wording.** Write "file served from X, self-reports Y, provenance unverified". Never "official build".
- **Risk grading.** An unsigned binary running with a relaxed CSP in the worker that handles user pixels grades higher than one running under the strict policy.
- **Dependencies.** Check pinned exact versions, lockfile diffs, install scripts, and defaults that fetch remote assets (for example Tesseract.js CDN defaults, SR12). A new package needs Natty's approval.

## C. Untrusted OCR/QR text

Trace data from its source (OCR result, QR value, worker message) to every sink. Also check helpers and template functions between them.

- **HTML sinks to grep (general):** `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `srcdoc`, `createContextualFragment`, `DOMParser`, framework escapes (`dangerouslySetInnerHTML`, `v-html`, `{@html`), and HTML built in template literals. Only `textContent` is the allowed way to show this text (SR10).
- **Link sinks:** `<a `, `createElement('a')`, `.href =`, `.src =`, `setAttribute('href'`, `location` assignments, `window.open`. Detected links must not be clickable by default.
- **Code sinks:** `eval(`, `new Function`, string arguments to `setTimeout` or `setInterval`. Under a worker `'unsafe-eval'`, OCR/QR text must never reach these.
- **Wording:** grep UI strings for verdict words (safe, fraud, scam, legit, trusted, verified). The tool reports signs, not verdicts.
- **URL analysis:** local parsing only. No fetch, resolve, preview or reputation lookup.

## D. Network leak and persistence indicators

Grep for: `fetch(`, `XMLHttpRequest`, `sendBeacon`, `WebSocket`, `EventSource`, `new Image`, `importScripts(` or `import(` with a URL, `http://`, `https://` and `//host` in HTML, CSS (`url(`, `@import`) and JS, `<link rel="preconnect|prefetch|dns-prefetch">`, `navigator.serviceWorker`, `caches.`, `localStorage`, `sessionStorage`, `indexedDB`, `document.cookie`. Compare persistence hits with `docs/storage/inventory.md` (if it exists; if not, report that) and check that deletion covers every copy.

Grep hits are indicators only, and no hits is not proof. Runtime behavior (for example a request log under CSP) is a Forge test: label it Untested concern.
