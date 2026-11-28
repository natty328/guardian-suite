# Security review sources

Owner: cipher-review (saved by Forge). Date checked for every entry: 2026-11-21, the date recorded in the cited file. URLs are in code style on purpose: nothing here is a link to click, and nothing is loaded at runtime. cipher-review cannot fetch the web and fetched nothing for this folder.

Every entry below was already recorded in the repo. The **Read?** column says what cipher-review did:

- **Read earlier** means targeted lines of a local raw copy were read in an earlier review pass. The record is the draft review (security review retained privately) and the follow-up (security review retained privately). The raw copies were in temporary scratch space and may be gone. They were not re-read for this folder.
- **Cited via X** means not read by cipher-review. The entry is repeated from file X.

| ID | Title | URL | Version | Read? | Supports |
|---|---|---|---|---|---|
| SR1 | WHATWG HTML Living Standard, Web workers | `https://html.spec.whatwg.org/multipage/workers.html` | Living Standard | Read earlier (lines 1573-1577); also cited via `knowledge/cipher/sources.md` S4 and `knowledge/atlas/sources.md` R6 | A worker's policy container comes from its own script response. The no-header case is not stated in the text read. |
| SR2 | W3C Content Security Policy Level 3 | `https://www.w3.org/TR/CSP3/` | Working Draft | Read earlier (lines 1622, 1625-1627, 2281, targeted); cited via S3 and R7 | Multiple policies on one resource are each enforced. Local-scheme inheritance is described, but its exact algorithm is in `browsers.html`, which was not read. |
| SR3 | Netlify, Headers (custom headers) | `https://docs.netlify.com/manage/routing/headers/` | live page, no version | Read earlier (lines 261-264, 275); cited via S5 and R1 | Wildcards and placeholders in paths. Same-name headers in `_headers` are concatenated. Precedence between overlapping rules is not stated. |
| SR4 | MDN, CSP `script-src` | `https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/script-src` | no version | **Not read.** Cited via ADR-0002 and S10, which read it via summary | Keyword semantics of `'unsafe-eval'` and `'wasm-unsafe-eval'`. **[UNCONFIRMED]** against raw text. |
| SR5 | Emscripten `src/settings.js` | `https://raw.githubusercontent.com/emscripten-core/emscripten/main/src/settings.js` | `main`, not pinned | Read earlier (lines 1351-1379) | `DYNAMIC_EXECUTION` setting; default 1. |
| SR6 | Emscripten 1.38.30 `src/embind/embind.js` | `https://raw.githubusercontent.com/emscripten-core/emscripten/1.38.30/src/embind/embind.js` | 1.38.30 | Read earlier (lines 197, 850, 916, 1045) | `#if DYNAMIC_EXECUTION == 0` branches. Newer embind versions were not analysed. |
| SR7 | OpenCV 5.1.0 `platforms/js/build_js.py` | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/platforms/js/build_js.py` | tag 5.1.0 | Read earlier (lines 171-174, 188, 197-198) | How build flags reach CMake. |
| SR8 | OpenCV 5.1.0 `modules/js/CMakeLists.txt` | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/modules/js/CMakeLists.txt` | tag 5.1.0 | Read earlier (lines 77-79, 127-132) | Emscripten versions 3.1.54 and 4.0.20 expected; `LINK_FLAGS`. |
| SR9 | OpenCV.js file under test (an artifact, not documentation) | `https://docs.opencv.org/5.1.0/opencv.js` | self-reports 5.1.0; 15,855,937 bytes; SHA-256 `efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64` | Read earlier (tight Grep only) | Example of an artifact with no integrity anchor beyond our own hash. Provenance unverified. Never loaded from this URL at runtime. |
| SR10 | MDN, `Node.textContent` | `https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent` | no version | **Not read.** Cited via `knowledge/cipher/sources.md` S2 | `textContent` never parses HTML; `innerHTML` runs the HTML parser. |
| SR11 | WHATWG URL Standard | `https://url.spec.whatwg.org/` | Living Standard, "Last Updated 19 November 2026" | **Not read.** Cited via S1 (only the first part was read there) | Local host parsing background for URL-analysis review. |
| SR12 | Tesseract.js docs, "Local Installation" | `https://raw.githubusercontent.com/naptha/tesseract.js/master/docs/local-installation.md` | `master`; examples use v5.0.0 | **Not read.** Cited via `knowledge/vera/sources.md` V4 and R5 | Defaults load from a CDN; local `workerPath`, `corePath`, `langPath` avoid it. Relevant to the network leak checklist. |

## Repo records used (not external sources)

[ADR-0001](../../docs/adr/0001-scamshield-mvp-architecture.md) (line 204: "Medium or higher findings block done"; line 169: CSP proposal); [ADR-0002](../../docs/adr/0002-opencv-js-csp-strategy.md) (mandatory header design, tests 1-11); the two review files linked above.

## Not covered

- Browser behavior for a worker served with no CSP header. ADR-0002 test 3 is the deciding test.
- Whether `connect-src` falls back to `default-src` when absent. This is general CSP knowledge, **unsourced here**. The ADR's test 5 covers `worker-src` fallback only.
- Netlify path-rule precedence and how `/` maps to `/index.html`. Not in SR3; only a deploy preview answers them.
- `browsers.html` (policy-container initialization), OWASP guidance, Subresource Integrity, and the Public Suffix List. None were consulted.
- The sink list and leak-indicator list in note 02 are general web-security background. Only the `textContent` versus `innerHTML` point is sourced (SR10, not read by cipher-review). Treat the lists as checklists to grep with, not as authority.
