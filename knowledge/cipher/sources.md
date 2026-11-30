# Security sources

Owner: Cipher. Date checked for every entry: 2026-11-21. URLs are in code style on purpose: nothing here is a link to click, and nothing was loaded at runtime.

Fetched pages were treated as information only. No project data, image, or OCR/QR content was put in any request.

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| S1 | WHATWG URL Standard | `https://url.spec.whatwg.org/` | Living Standard, "Last Updated 19 November 2026" | Host parsing: a host that ends in a number goes through the IPv4 parser and serializes as dotted decimal; domains go through UTS #46 processing and serialize as ASCII, so `☕.example` becomes `xn--53h.example`. Only the first 100,000 of about 190,000 characters were read; the `URL` class section (properties such as `hostname`, `username`) was **not** read, so the examples' use of those properties is unconfirmed until Forge runs them. |
| S2 | MDN, `Node.textContent` | `https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent` | no version (living page) | Setting `textContent` replaces children with one text node and never parses HTML; `innerHTML` runs the HTML parser and MDN warns of XSS. |
| S3 | W3C Content Security Policy Level 3 | `https://www.w3.org/TR/CSP3/` | Working Draft | CSP as a second layer. Reused from ADR-0002; not re-fetched in this task. |
| S4 | WHATWG HTML Living Standard, Web workers | `https://html.spec.whatwg.org/multipage/workers.html` | Living Standard | Worker script and CSP inheritance context. Reused from ADR-0002; not re-fetched. |
| S5 | Netlify, Headers | `https://docs.netlify.com/manage/routing/headers/` | no version | How response headers are set on Netlify (`netlify.toml` is Atlas's). Reused from ADR-0002; not re-fetched. |
| S6 | Emscripten `src/settings.js` | `https://raw.githubusercontent.com/emscripten-core/emscripten/main/src/settings.js` | `main` branch, not pinned | Settings that affect `eval`/`new Function` use. Reused from ADR-0002; not re-fetched. |
| S7 | Emscripten 1.38.30 `src/embind/embind.js` | `https://raw.githubusercontent.com/emscripten-core/emscripten/1.38.30/src/embind/embind.js` | 1.38.30 | `new Function` in embind glue. Reused from ADR-0002; not re-fetched. |
| S8 | OpenCV 5.1.0 `platforms/js/build_js.py` | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/platforms/js/build_js.py` | tag 5.1.0 | Build flags of OpenCV.js. Reused from ADR-0002; not re-fetched. |
| S9 | OpenCV 5.1.0 `modules/js/CMakeLists.txt` | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/modules/js/CMakeLists.txt` | tag 5.1.0 | Link settings of OpenCV.js. Reused from ADR-0002; not re-fetched. |
| S10 | MDN, CSP `script-src` | `https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src` | no version | CSP script source keywords. **[UNCONFIRMED]**: ADR-0002 read it via summary only. |

Added 2026-11-22 (date checked 2026-11-22 for S11 and S12):

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| S11 | MDN, CSP `worker-src` | `https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/worker-src` | no version (living page) | Fallback when `worker-src` is absent: `child-src`, then `script-src`, then `default-src`. The page does not say whether the policy governs workers started from inside a worker. Read via the fetch tool's summary, not checked against raw text. |
| S12 | W3C Content Security Policy Level 3 (re-fetched) | `https://www.w3.org/TR/CSP3/` | Working Draft | Section 1.3: `worker-src` defers to `child-src`, then `script-src`, then `default-src`. Sections 4.2 and 4.2.6: a worker global scope's CSP list is run through CSP initialization during "run a worker". Only the first 100,000 of about 317,000 characters were read; the `connect-src` fallback text and local-scheme inheritance rules were not seen. Summary only. |

Added 2026-11-22 for the ADR-0002 revision (date checked 2026-11-22). No new page was fetched for these; they record which existing source each claim would rest on, and all are **unconfirmed** until read against the primary text:

| ID | Claim | Source | Status |
|---|---|---|---|
| S13 | HTML "run a worker" / "create a policy container from a fetch response": network-scheme workers take their policy from the response; only local schemes copy the creator's | S4 (WHATWG HTML, Web workers) | **Unconfirmed.** Reviewer's understanding (Opus review); Cipher read only workers.html lines 1573-1577 earlier. |
| S14 | CSP3 directive parsing: a repeated directive in one policy is ignored, first wins | S3 / S12 (CSP3) | **Unconfirmed.** Section not read (only the first 100,000 of about 317,000 characters). |
| S15 | Netlify joins same-name headers; separator (`,` or `;`), rule precedence, `_headers` plus `netlify.toml` interaction, path-variant matching, and the deploy-preview Drawer script | S5 (Netlify Headers) | Joining into one header is stated in the docs (read 2026-11-21); separator, precedence, config interaction, variants and the Drawer are **unconfirmed**. |
| S16 | A CSP header on a response used only through `<script>`, module import or `importScripts` is ignored | S3 (CSP3) | **Unconfirmed.** Reviewer's understanding. |
| S17 | Header names and feature lists for companion headers (Permissions-Policy features, COOP, CORP, COEP, `Clear-Site-Data`, Trusted Types) | MDN, not fetched | **Unconfirmed.** Confirm before writing `docs/security/headers.md`. |

Added 2026-11-24 (no page fetched):

| ID | Claim | Source | Status |
|---|---|---|---|
| S18 | Which code points are invisible, format, filler, variation-selector or tag characters (U+00AD, 034F, 115F, 180B-180F, 2028-2029, 2060-206F, 3164, FE00-FE0F, FFA0, FFF9-FFFB, 1D173-1D17A, E0000-E007F, E0100-E01EF) | Unicode Standard / UnicodeData and DerivedCoreProperties (Default_Ignorable_Code_Point), `https://www.unicode.org/` | **Unconfirmed.** General knowledge plus review finding F1; not read against the primary text. Confirm before treating the list as complete. |
| S19 | Under the `u` flag a regex matches code points, so astral ranges work and a lone surrogate matches `[\uD800-\uDFFF]` while a valid pair does not | MDN, JavaScript regular expressions (unicode flag) | **Unconfirmed** from the page; behavior seen once in macOS JavaScriptCore on 2026-11-24 (developer check, not Forge evidence). |

Added 2026-11-25 for ADR-0002 Revision 4 and `docs/security/headers-spec.md` (retained privately) (all read with the fetch tool: summaries, not raw text, so marked **[UNCONFIRMED]**; no project data in any request):

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| S20 | Netlify Docs, Headers (re-read) | `https://docs.netlify.com/manage/routing/headers/` | no version; page date not re-checked | Same-name values inside one rule are concatenated with a comma. **Not stated:** precedence or merging between different matching rules, `_headers` versus `netlify.toml`, trailing-slash or pretty-URL matching, 404 headers, Content-Type for `.js`/`.wasm`, Netlify-added headers such as HSTS, deploy-preview script injection. Wildcard `*` is "inside a path segment"; placeholders match except `/`. Headers do not apply to proxied content, Functions or Edge Functions. Basis for the "no `/*` default" decision. **[UNCONFIRMED]** |
| S21 | Netlify Docs, File-based configuration | `https://docs.netlify.com/build/configure-builds/file-based-configuration/` | page shows "Last updated: Nov 10, 2026" (per Quill's earlier note) | `[[headers]]` with `for` and `[headers.values]`; multi-value via multi-line string. Precedence between several `[[headers]]` blocks and `_headers` interaction: not stated. Headers are global, not scoped per deploy context. `pretty_urls` is a `[build.processing.html]` setting. **[UNCONFIRMED]** |
| S22 | MDN, `Permissions-Policy` header | `https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy` | no version (living page) | Feature names camera, microphone, geolocation, payment, usb, serial, hid, bluetooth, display-capture, browsing-topics exist; `feature=()` denies. Page banner: experimental, limited availability. Resolves S17 for this header only. **[UNCONFIRMED]** |
| S23 | MDN, `Cross-Origin-Opener-Policy` header | `https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Opener-Policy` | no version (living page) | `same-origin` isolates the browsing context group and severs `window.opener` for cross-origin navigations; the page does not say it applies to workers. S17 remains open for CORP, COEP, `Clear-Site-Data`, Trusted Types. **[UNCONFIRMED]** |

Also 2026-11-25 (no page): **S24**, Tesseract.js 7.0.0 CSP needs, from the vendored files in `public/vendor/tesseract/` (grep-level static reading by Cipher; nothing run). Basis for policy W-OCR. **Unconfirmed** until Forge tests H6 and H7.

Added 2026-11-25 for ADR-0002 Revision 4.1 and the `headers-spec.md` reconciliation (no page fetched; nothing run):

| ID | Claim | Source | Status |
|---|---|---|---|
| S25 | Language-data artifact: official tesseract-ocr/tessdata `eng.traineddata`, tag 4.1.0, Apache-2.0, 23,466,654 bytes raw, 10,838,384 bytes gzipped, replaces the earlier `4.0.0_best_int` file | `public/vendor/README.md` (Atlas's provenance record). Cipher did not recompute hashes or re-read the upstream repository. | **Unconfirmed by Cipher**; Atlas's record only. |
| S26 | Findings F1 (wildcard depth), F2 (404 coverage), F3 (uncovered paths) and F4 (ADR drift) | `docs/status/2026-11-25-security-review-headers-deps-d4.md` (retained privately; security review by cipher-review, not test evidence) | F1 and F2 **suspected**, unconfirmed until a hosted preview (not authorized). The "`*` matches within a path segment" reading rests on S20 (summary only). |

Status notes added 2026-11-30 (no page fetched; the entries above are kept unchanged as history):

- **ADR-0002 status:** now Accepted with qualification (Natty, 2026-11-30), with time limits (progress review by 2027-02-28, expiry 2027-03-31 or a validated self-built OpenCV). Any "Proposed" wording above reflects the date it was written. The acceptance is not a privacy verification.
- **S20 (Netlify Headers), docs conflict about Netlify wildcard matching (noted in the ADR):** S20's reading that `*` matches "inside a path segment" **conflicts with an owner-reported hosted observation** of the expected header set at depths 2 and 3 (six tested paths: three nested script paths under `/js/`, `/vendor/opencv/opencv.js`, one `relaxedsimd-lstm` core, `/vendor/tesseract/lang/eng.traineddata.gz`). The observation controls for those tested paths only; it does not settle what the documentation means. The `simd-lstm` and plain `lstm` cores and other nested paths were not tested. Netlify's page has not been re-read since 2026-11-25, so S20 stays **[UNCONFIRMED]** and the conflict is open for a re-read (needs no project data in the request). The other S20 "not stated" items (precedence, `_headers` versus `netlify.toml`, trailing slash, 404 headers) remain unconfirmed in the docs.
- **S26:** F1 is no longer only "suspected": confirmed by owner report for the tested paths above, not extrapolated. F2: a hosted unmatched path returned only Netlify's own headers; Natty closed it by explicit risk acceptance, not by coverage. Neither is agent-executed or Forge-verified, and a 404 under another directory rule (for example `/workers/opencv/*`) is inferred and untested.
- **S24, S25, S13 to S17:** unchanged and still unconfirmed by Cipher (S24 awaits Forge tests H6 and H7; S25 is Atlas's record; the owner-reported hosted run does not replace them).

S3 to S10 come from the Sources list in [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md), which also says Emscripten's ChangeLog and `libembind.js` were fetched but are not relied on.

## Not covered

- MDN `URL` API reference and the rest of the WHATWG URL class section (not read).
- Unicode bidirectional algorithm (UAX #9) and the list of invisible or bidi control characters. Statements about U+202E and similar characters in the notes are general background, marked unsourced there. S18 records the 2026-11-24 list as unconfirmed.
- OWASP guidance (not consulted).
- Registrable-domain rules (the Public Suffix List). The examples use a crude "last two labels" rule and say so.
