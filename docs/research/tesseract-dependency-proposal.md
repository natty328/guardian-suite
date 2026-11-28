# Tesseract.js dependency proposal (DRAFT; Vera's integration section is now implemented, untested)

> **Current status (2026-11-24), added by Quill. The text below is the historical record from 2026-11-22 and is not rewritten. Where it disagrees with this note, this note is newer.**
>
> | Statement below | Current status | Evidence |
> |---|---|---|
> | "No Tesseract file has been downloaded, installed or run." | **Out of date.** Natty approved a local download on 2026-11-22. The six Tesseract files were downloaded with `curl` that day and npm integrity and shasum checks matched. They are local-development only: not publicly distributed, and the English language data licence is still unconfirmed. | `public/vendor/README.md` (section "Local development, approved by Natty 2026-11-22") |
> | "Nothing here is approved by Natty." | **Partly out of date.** The download was approved (above). Whether Natty approved this proposal as a whole, or the exact pins, is **not verified** by anything Quill read. | `public/vendor/README.md`; no separate approval record found |
> | Integration "implemented, untested" | **Tested, incomplete.** The OCR step has been run in Chrome headless, locally, without a CSP, on synthetic fixtures. Round 1 smoke test: 25 PASS, 3 FAIL (R-qr_text, E02, E03), 2 INCONCLUSIVE, 5 MEASURED (E04 reclassified by Forge). Lifecycle re-verification round 1: E02, E03, E06 FAIL; normal scan PASS. Round 2 (four cases only): E02, E03, E06 and the normal scan all PASS. | `docs/status/2026-11-22-ocr-local-smoke-test.md`, `docs/status/2026-11-22-ocr-lifecycle-reverification.md`, `docs/status/2026-11-22-ocr-lifecycle-reverification-2.md` |
> | Not covered by any recorded test | CSP behaviour; offline use; other browsers; the timeout path (E04) and end-to-end truncation; and the later changes: stripping bidi and zero-width characters, `PROCESSING_FAILED` for an untracked worker, ignoring late rejections, and early release of the OCR image. | Limitations sections of the round 2 file above |
> | Security review | A cipher-review of the OCR integration exists. It is a review opinion, not test evidence. | `docs/status/2026-11-22-security-review-ocr-integration.md` |
>
> Nothing about Tesseract is **Verified**: Quill found no Forge evidence that marks it so. The network claims remain held; the latest network check (old UI) ended REVIEW (`docs/status/2026-11-24-c2-network-check-baseline.md`). Note that the pinned versions (tesseract.js 7.0.0, core 7.0.0, `4.0.0_best_int` English data) match the downloaded files per the vendor README; the three-core file list matches the files present in `public/vendor/tesseract/`.

> **Status: DRAFT.** Nothing here is approved by Natty. No Tesseract file has been downloaded, installed or run. All code ideas are **untested**. All numbers marked *provisional* are untuned guesses. Atlas (2026-11-22) wrote every section except "Integration with the extraction contracts" (Vera).

## Version and source

Atlas, 2026-11-22. Sources R10-R18 in `knowledge/atlas/sources.md`. Nothing was downloaded; registry and GitHub metadata only.

| Item | Proposed pin | Official source |
|---|---|---|
| `tesseract.js` | **7.0.0** (GitHub tag `v7.0.0`, released 2025-12-15) | npm `tesseract.js@7.0.0`; GitHub `naptha/tesseract.js` release `v7.0.0` (the release has no downloadable assets, so npm is the only official file source) |
| `tesseract.js-core` | **7.0.0** (the exact version `tesseract.js@7.0.0` asks for with `^7.0.0`) | npm `tesseract.js-core@7.0.0` |
| English data | **`4.0.0_best_int/eng.traineddata.gz`** (LSTM-only "best" model, integer-quantized) | npm `@tesseract.js-data/eng@1.0.0` (GitHub `naptha/tessdata`) |

Why these:
- 7.0.0 is the current GitHub "latest" release. It adds a `relaxedsimd` core, which its notes say is 15-35% faster than v6 (R14, upstream claim, not measured by us). It drops only Node 14, which does not matter for a browser-only site.
- Core must match the main package. Pin both exactly (no `^`). Note: npm's `latest` tag for `tesseract.js-core` currently shows 6.1.2 (R11). Do not install "latest"; request `7.0.0` explicitly. Why the tag lags is unverified.
- Data variant, in plain words: *fast* models are smaller and quicker but less accurate; *best* models are the most accurate; the "standard" 4.0.0 file in the same package is about 3.7x larger (10.9 MB gzipped, probably carrying the extra legacy engine; unverified). The `best_int` file is what Tesseract.js itself picks by default when it runs LSTM-only (R17, `getLang`), so it is the best-tested pairing with the LSTM-only core. A true *fast* file exists in the separate `tesseract-ocr/tessdata_fast` repo but is not in this package; its size and fit were not checked. Whether `best_int` is a byte-for-byte conversion of upstream `tessdata_best` is unverified.

## Required files

Sizes are exact byte counts from the jsDelivr listing (R13), not measured by us.

| Purpose | Upstream file | Bytes | Proposed target under `public/vendor/tesseract/` |
|---|---|---|---|
| Main script (browser global `Tesseract`) | `tesseract.js@7.0.0/dist/tesseract.min.js` | 62,961 | `tesseract.min.js` |
| Worker script | `tesseract.js@7.0.0/dist/worker.min.js` | 111,307 | `worker.min.js` |
| Core, relaxed SIMD, LSTM-only (**what current Chrome/Edge should pick**) | `tesseract.js-core@7.0.0/tesseract-core-relaxedsimd-lstm.wasm.js` | 3,905,767 | `core/tesseract-core-relaxedsimd-lstm.wasm.js` |
| Core, SIMD, LSTM-only (fallback) | `.../tesseract-core-simd-lstm.wasm.js` | 3,899,472 | `core/tesseract-core-simd-lstm.wasm.js` |
| Core, plain, LSTM-only (last fallback) | `.../tesseract-core-lstm.wasm.js` | 3,896,484 | `core/tesseract-core-lstm.wasm.js` |
| English data | `@tesseract.js-data/eng@1.0.0/4.0.0_best_int/eng.traineddata.gz` | 2,952,873 | `lang/eng.traineddata.gz` (keep gzipped; see below) |
| Licenses | `LICENSE` from each package, plus `dist/*.LICENSE.txt` | small | `LICENSES/` (or listed in `public/vendor/README.md`) |

Notes:
- **The `.wasm.js` files embed the WebAssembly** (sizes match; the separate `.wasm` files are about the same size as the `.wasm.js` ones, which points to embedding, but I did not read the file: **unverified**). So the separate `.wasm` files and the non-`-lstm` cores (about 4.7 MB each) are **not** needed.
- **Why three cores, not one:** the worker picks a core at run time with feature detection: relaxedsimd first, then simd, then plain (R17, `getCore.js`; reported by fetch tool, unverified until the file is read). Chrome and Edge desktop with a recent version should pick relaxedsimd (support starts around Chrome 114; **unverified**, from general knowledge). Shipping all three costs about 11.7 MB of repo/deploy size but a user downloads only one (about 3.9 MB). A smaller option, relaxedsimd-only, would need a code path that names that single file in `corePath` and would fail on browsers without it; that is a decision for Natty (below).
- **Total a user downloads on first run:** about 62,961 + 111,307 + 3,905,767 + 2,952,873 = **about 7.03 MB** (before any compression Netlify may add; unverified).
- **Gzip:** keep `eng.traineddata.gz` gzipped and leave `gzip: true`. The worker appends `.gz` to the name and checks the gzip magic bytes before inflating (R17). Whether Netlify adds a `Content-Encoding: gzip` header to `.gz` files, which could double-decode, is **untested**; only a local run and a deploy preview can answer it. Forge should test with `scripts/dev-server.py` first.
- Do **not** ship source maps, ESM builds, the legacy-model data, or other languages.
- The older docs page (R16) says the core folder must hold four v5 file names. In v7 the names differ (relaxedsimd added). Trust the file list above over that page.

## Checksums and provenance

**What upstream publishes**

| Package | npm `dist.integrity` (SHA-512, base64) | npm `dist.shasum` (SHA-1) | License |
|---|---|---|---|
| `tesseract.js@7.0.0` | `sha512-exPBkd+z+wM1BuMkx/Bjv43OeLBxhL5kKWsz/9JY+DXcXdiBjiAch0V49QR3oAJqCaL5qURE0vx9Eo+G5YE7mA==` | `4106fb6245efab40c57b94bc1798368807526be8` | Apache-2.0 |
| `tesseract.js-core@7.0.0` | `sha512-WnNH518NzmbSq9zgTPeoF8c+xmilS8rFIl1YKbk/ptuuc7p6cLNELNuPAzcmsYw450ca6bLa8j3t0VAtq435Vw==` | `596aa1ab5c130adab12f21059e6aa1a1cecc0bab` | Apache-2.0 |
| `@tesseract.js-data/eng@1.0.0` | `sha512-mbTumm6KQPUHyzTPQaF3ObXYnx0SqqfV2nabqFVQBwD6Kl7PhGSLSzOlfFTWy0P3BjghaSKA2W9GB19Jk+ZcTg==` | `285a3f1fb419e8e67bdee93ce288b02bb9097f0a` | MIT (package). The traineddata itself derives from Tesseract's trained models, which are Apache-2.0 upstream; for this converted file that is **unverified**. |

- These hashes are of the **npm tarballs**, not of the individual files we would copy. Upstream publishes **no per-file checksums** and no GitHub release assets (R14).
- jsDelivr's listing (R13) shows a per-file SHA-256 (base64). It is computed by the CDN, not by upstream, so it is a **cross-check only**, not a trust root. Expected values for our files (base64 SHA-256): `tesseract.min.js` `AAwn2c0N72Vfd7NscqOJwKsTeTqjHLTXqrVtCcCvvH4=`; `worker.min.js` `V2t99+M5PhN+UYSTV8mttT/nrBu2m/oGzz1hUg8YLG0=`; relaxedsimd-lstm `hhpTbPnvjmPLZE1XurOcOI8399a29gAkt0HF9rOaWbM=`; simd-lstm `xYtGpMeWwLivzPd1kdW4dbaJa0XUArvOjKpvU2JEezg=`; lstm `7vX4svjiDhUGgLIK2uxKYLq6/uOtvoqUWDyB/uRuhoA=`; `eng.traineddata.gz` (best_int) `RbTLNGckrBd08cNvQvGCuIe82yjr5j5v/5CsQfP8/5E=`.
- Dependencies bundled inside `dist/*.min.js` (for example `bmp-js`, `zlibjs`, `idb-keyval`, `regenerator-runtime`, `wasm-feature-detect`, `is-url`) carry their own licenses; they were not reviewed. `LICENSE.txt` files beside the dist files (149 and 466 bytes) list what the bundler kept. Cipher/Quill should review before release. **Unverified.**
- Tesseract.js also lists `node-fetch` and `opencollective-postinstall` as dependencies. Neither goes into `public/`; the postinstall script is a reason to install with scripts disabled (a recommendation for Natty's approval, untested).

**What cannot be known without downloading:** the SHA-256 of each file as it really is (the jsDelivr values above are only expected values), whether `best_int` matches upstream `tessdata_best`, bundled-dependency licenses, and the uncompressed size of the traineddata.

**How the hash gets recorded (after Natty approves a download; all steps untested)**
1. In a fresh empty directory outside the repo, fetch the three tarballs at the exact versions (for example `npm pack tesseract.js@7.0.0`, `tesseract.js-core@7.0.0`, `@tesseract.js-data/eng@1.0.0`) with install scripts disabled. Nothing is run from inside that folder.
2. Check each tarball's SHA-512 (base64) against `dist.integrity` above, and its SHA-1 against `dist.shasum`. Stop if either differs.
3. Extract, copy **only** the files in "Required files" into `public/vendor/tesseract/`, and compute `shasum -a 256` for each.
4. Compare to the jsDelivr cross-check values (convert base64 to hex). Mismatch: stop and report.
5. Add a Tesseract section to `public/vendor/README.md`: file, bytes, SHA-256 (hex), package and version, tarball integrity, license, date, and the command used.

## Local loading and `cacheMethod: 'none'`

Proposed options (**untested**; names from R15 and R17, to be confirmed against the real v7 files):

```js
// createWorker(langs, oem, options)
const worker = await Tesseract.createWorker('eng', 1 /* LSTM_ONLY */, {
  workerPath: '/vendor/tesseract/worker.min.js',
  corePath:   '/vendor/tesseract/core',      // a directory: worker picks the variant
  langPath:   '/vendor/tesseract/lang',      // no trailing slash; loads eng.traineddata.gz
  cacheMethod: 'none',      // no IndexedDB read or write
  workerBlobURL: false,     // load worker.min.js directly; no blob: worker
  gzip: true,               // default; file is eng.traineddata.gz
  logger: (m) => { /* map to fixed wording; see Vera's section */ },
});
```

- Use absolute-from-origin paths (starting with `/`). Whether relative paths resolve against the page or the worker script is **unverified**.
- `oem` is passed as `1` explicitly so the LSTM-only core and the LSTM-only data are always a matched pair.
- `cacheMethod: 'none'` replaces the cache read with a no-op and never writes (R17). Effect: the traineddata is fetched from our own server on every worker start, and nothing from OCR lands in IndexedDB. This is a privacy and storage-simplicity choice. Cost: the 2.95 MB file is fetched each time unless the browser's normal HTTP cache serves it.
- `workerBlobURL: false` means the worker runs from `workerPath` directly. With the default (`true`) the library builds a `blob:` URL that calls `importScripts(workerPath)` (R17), which would force a `blob:` worker-src exception. Upstream says the option is slated for removal (R17 comment); if v8 removes it this pin must not move without review.

**Defaults that would otherwise reach a CDN (all jsDelivr):**

| Option | Default if not set |
|---|---|
| `workerPath` | `https://cdn.jsdelivr.net/npm/tesseract.js@v7.0.0/dist/worker.min.js` (R17) |
| `corePath` | `https://cdn.jsdelivr.net/npm/tesseract.js-core@v7...` (R17, `getCore.js`) |
| `langPath` | jsDelivr `@tesseract.js-data/eng/4.0.0` (or `4.0.0_best_int` when LSTM-only) (R17, `getLang`) |

**No CDN fallback stays active, as far as the docs and source say:** the code uses a CDN URL only when the option is unset; I found no retry-to-CDN path on failure (R17; the fetch tool summarized files, so **unverified until the real files are read**). A missing file throws a network error with the status code. Therefore all three paths must always be set, and Forge's test must fail on any request to another origin (also catches an unset option). Vera's section already says the page must not start Tesseract if a path is missing.

## Browser compatibility and resource costs

Target: Chrome and Edge desktop, current versions (Natty's MVP). Other browsers: not evaluated.

- **Needs:** Web Workers, `WebAssembly`, and `fetch` in workers (all present in current Chrome/Edge). The relaxedsimd core needs Wasm relaxed SIMD (roughly Chrome/Edge 114+; **unverified**); older builds fall back to simd or plain automatically. The page should show a clear message if `WebAssembly` or `Worker` is missing (Sage wording).
- No `SharedArrayBuffer`, no cross-origin isolation expected: v7's core is not named as multithreaded and the library uses separate workers instead (**unverified**; check with Forge's test `crossOriginIsolated === false` from ADR-0002).

**Estimates. None measured by us. Ranges are rough guesses unless a source is named.**

| Cost | Estimate | Basis |
|---|---|---|
| Download on first OCR | about 7.0 MB (exact bytes in "Required files") | computed from R13 sizes; compression by Netlify unverified |
| Memory | guess 150-500 MB peak for a 3000 px screenshot, on top of the page and OpenCV worker (which is already terminated before OCR) | **no source**. R18 says only that each worker "uses a lot of memory" with no number. Forge should measure |
| Init time (worker, core, data) | guess 1-4 s on a recent desktop | **no source**. R18 says setup can exceed recognition time in some apps |
| OCR time per image | guess 2-15 s for 1-3 megapixels | **no source**; v7 says 15-35% faster than v6 (R14, upstream claim) |

How to measure later (untested): in Chrome, `performance.now()` around `createWorker` and `recognize`; peak memory with the Chrome Task Manager or DevTools Memory panel, or `performance.measureUserAgentSpecificMemory()` (needs cross-origin isolation, so it will not work here). Record the command or method, image size and machine with each number. Vera's 60 s OCR watchdog (provisional) fits the top of this guess, not a measurement.

Offline: the worker, core and data would all be same-origin files, so OCR needs no connection once the page is loaded; **untested** (Forge must run the page with the network disabled before anyone claims offline support).

## CSP implications

All of this is analysis from docs and source (R6, R7, R17), **untested**. ADR-0002 stays Proposed. Nothing here changes `netlify.toml`.

- **Core loading is `importScripts`, not `fetch`.** The Tesseract worker calls `importScripts()` on the core `.wasm.js` file (R17, `getCore.js`). So the core must be allowed by the **worker's** `script-src` (`'self'` is enough). Because the WebAssembly is embedded in that `.js` file (unverified), no separate `.wasm` request is made.
- **Traineddata is loaded with `fetch` from inside the worker** (R17, `getLang`). That is governed by the worker's `connect-src`. It therefore needs **`connect-src 'self'`**. This differs from the OpenCV worker rule in ADR-0002, which uses `connect-src 'none'`. The two workers need separate header paths and separate policies; the OpenCV path must stay at `'none'`.
- **A worker's policy comes from its own script response** (R6, R7), so `/vendor/tesseract/worker.min.js` needs its own header rule. The page's CSP also needs `worker-src 'self'` for it. With `workerBlobURL: false`, **no `blob:` source is needed**; the default (`true`) would need `blob:` and is rejected.
- **`'wasm-unsafe-eval'`: yes, expected.** The core is compiled WebAssembly, and compiling it under a CSP without `'unsafe-eval'` needs `'wasm-unsafe-eval'` in the worker's `script-src`. It does not allow JS `eval`.
- **`'unsafe-eval'`: not expected, but unverified.** Emscripten builds can use `eval` or `new Function` depending on settings (R8, the same `DYNAMIC_EXECUTION` question ADR-0002 raised for OpenCV). I did not read the core file for `eval` or `new Function`. Forge must test the worker with `'wasm-unsafe-eval'` and no `'unsafe-eval'`. If it fails, stop and escalate to Cipher and Natty; do not add `'unsafe-eval'` quietly.
- **Page CSP:** the page itself should need no `connect-src` change if only the worker fetches. The main script `tesseract.min.js` is a same-origin `<script>` (`script-src 'self'`). The main thread must not touch the network; the Forge test that fails on any third-party request covers this.
- **Fit with ADR-0002's "Future Tesseract worker" (I2):** that paragraph anticipated "some `connect-src` for language data (or self-hosted data with `'self'`), possibly `'wasm-unsafe-eval'`, and maybe multithreading." This proposal matches the self-hosted option: `connect-src 'self'`, `'wasm-unsafe-eval'`, **no multithreading**, so the COEP/COOP exclusion stays as written. ADR-0002 still says it needs another revision and its own review before any of this is wired; that is Cipher's work.
- Any `netlify.toml` header change for the Tesseract path needs Cipher's rule first and a cipher-review pass.

## Integration with the extraction contracts

**Update 2026-11-22: implemented, UNTESTED.** Natty approved the three contract additions and the OCR extraction. `public/js/extraction/ocr.js` now exists, `opencv-worker.js` sends the optional `ocrImage`, and `index.js` applies the status rules below. Differences from this plan: `tesseract.min.js` is loaded by a script element that `ocr.js` adds (no `index.html` change); `lstmOnly: true` is passed as well as `oem` 1 (tesseract.js 7.0.0 derives it from `oem` too); the 'timeout' row is `partial` with a `TIMEOUT` error (not `failed`); a recognition error or missing OCR image gives `PROCESSING_FAILED` on a `partial` result. Details: `docs/architecture/extraction-pipeline.md`. The planning text below is kept as written.

Written by Vera. Based on `public/js/contracts/extraction.js`, `public/js/contracts/worker-protocol.js`, `public/js/extraction/index.js` and ADR-0001. Untested.

### Where OCR runs

- Tesseract.js runs in **its own worker**, separate from the OpenCV worker (ADR-0001). The page (`index.js`) coordinates both. The two workers never talk to each other.
- Order: OpenCV worker preprocesses and finds the QR code, then it is terminated (it already is, after a result). Then the Tesseract worker is created, reads the text, and is terminated. One heavy worker alive at a time keeps memory down.
- OCR must read the **`ocrInput` image at full processed resolution** (up to the 3000 px long side the page already decodes to, within `MAX_PROCESS_PIXELS`), not the 1280 px preview. A downsized preview would lower accuracy.
- **Contract addition needed (flag for Natty): yes, one additive field.** Today the worker returns `ocrInput` only as a preview capped at `MAX_PREVIEW_SIDE`. To carry the full image, the `result` message in `worker-protocol.js` needs one new optional field, for example `ocrImage: { width, height, rgba: ArrayBuffer }`, transferred (not copied). This is a change to the page-to-worker protocol only.
- The **public `ExtractionResult` and `ExtractOptions` shapes need no change.** The full-resolution buffer stays **page-internal**: `index.js` validates it (same size checks as previews), passes it to the Tesseract worker, and drops all references afterwards. It is never put into `ExtractionResult`.
- A new worker file and a new message type for it are also page-internal, but they are new architecture surface. Atlas and Cipher should see them in the dependency proposal.

### How `ExtractionResult.ocr` is filled

`ocr` is `{ text, confidence, language }` or `null`. Planned rules (confidence is 0..1; Tesseract reports 0..100, so divide by 100 and clamp):

| Situation | `ocr` | Overall `status` | Error / warning |
|---|---|---|---|
| OCR finished, text non-empty, confidence at or above threshold, QR stage finished | filled | `complete` | none |
| OCR finished, text non-empty, confidence below threshold | filled | `partial` | warning `LOW_CONFIDENCE` |
| OCR finished, text empty after trimming | `{ text: '', confidence, language }` | `partial` | warning `NO_TEXT` |
| OCR assets missing or worker failed to start | `null` | `partial` (QR and previews still returned) | error `ASSET_LOAD_FAILED` |
| OCR timed out | `null` | `partial` | error `TIMEOUT`; worker terminated |
| Caller aborts (signal), or run disposed or superseded | none | `failed` | error `CANCELLED`; worker terminated; no partial data (as today) |
| OpenCV stage failed | none | `failed` | as today |

- `complete` is allowed **only if every part really finished**: preprocessing done, QR stage answered (`found` or `none`, not `failed`), OCR returned text at or above the confidence threshold. This keeps the current rule in `index.js` ("never `complete` until real OCR exists") true in spirit.
- `LOW_CONFIDENCE` and `NO_TEXT` are warnings, not errors: the caller still gets what was read. The UI may keep Save disabled for `partial` (Sage and Nexus decide). Note the contract lists them under "Known" codes without saying error or warning; using them as warnings on a `partial` result is my reading and should be confirmed.
- `language` is the language code we asked for (first demo: `'eng'`), taken from our own constant, not from Tesseract output.
- `timings.ocrMs` is filled with a bounded number, as `preprocessMs` is now.
- **Timeout and cancel:** OCR gets its own watchdog (provisional: 60000 ms, separate from the OpenCV one, and `timeoutMs` stays "per processing stage"). On timeout, cancel, dispose or any Tesseract error, the page calls `worker.terminate()` directly (not only Tesseract's own `terminate()`, which is cooperative) because a running recognition cannot be stopped any other way. The terminated worker is never reused. The `AbortSignal` listener is checked before and after each await, as in the existing code.

### Progress through `onProgress`

- The Tesseract logger callback is mapped to the existing `onProgress({ stage, message, fraction })`. Stage `'ocr'`. Messages are **fixed wording written by us** (for example "Reading text"), chosen from Tesseract's status by lookup. Tesseract's own status strings are never forwarded as-is.
- `fraction` is clamped to 0..1. The existing cap (`MAX_PROGRESS_MESSAGES`, 50) applies per stage, so a chatty logger cannot flood the UI. Progress callbacks stay wrapped in `safeProgress`.
- No contract change: `onProgress` already carries `stage`, `message`, `fraction`.

### Limits

- **Text length cap:** `MAX_OCR_TEXT_LENGTH`, provisional 20000 characters. Longer text is cut and a warning is added (new warning code, for example `OCR_TEXT_TRUNCATED`; the UI shows unknown codes generically). Naming a new code is a small contract addition: **flag for Natty**.
- **Confidence threshold:** `OCR_MIN_CONFIDENCE`, **provisional 0.60**. It is a guess, not tuned on any data. It will be tuned only on synthetic fixtures.
- Text is sanitized as data only: `typeof` string check (same as `text()`), length clip, control characters other than newline and tab removed. It is never turned into HTML or a link.
- Other limits reused: input size limits from the existing `C` constants. Tesseract word boxes are **not** returned in the first demo (the contract has no field for them).

### Missing OCR assets (`ASSET_LOAD_FAILED`)

- Tesseract is configured with local paths only (`workerPath`, `corePath`, `langPath`), `cacheMethod: 'none'`, `workerBlobURL: false`, so it never falls back to a CDN default. If any path is missing, the page does not start Tesseract at all and never lets library defaults apply. (Exact option names and behavior: Atlas to confirm from official docs.)
- A failed load, 404, wrong type, or init failure gives error `ASSET_LOAD_FAILED` with fixed wording (no URL, no library message). The result is `partial`, with `ocr: null`, and QR and previews are still returned. No retry to another location.
- A small same-origin check (HEAD or load result) is not needed; the failure surfaces from the worker's own load error.

### How the "fake OCR" rule is preserved

- `ocr` is non-null **only** when it holds text that came out of a real Tesseract recognition in this run. No placeholder text, no sample text, no cached text.
- Any failure path gives `ocr: null`, never an empty-looking success. An empty read is reported as `NO_TEXT`, not as a result with invented text.
- `complete` requires real OCR (see table). The `NOT_IMPLEMENTED` warning is **removed only when** the OCR code path is really wired and enabled. Until then, the current behavior stays.
- Test fixtures are synthetic images with known fictional text. A test that mocks Tesseract must be labeled as a mock and cannot count as OCR evidence (Forge).

### Smallest code change for a first working demo (untested plan)

1. Worker: in `opencv-worker.js`, add the optional `ocrImage` field (full-resolution `ocrInput` RGBA, transferred) to the `result` message. Update `worker-protocol.js` (contract change, needs approval).
2. New `public/js/extraction/ocr.js` (page side): create the Tesseract worker with local paths, `eng` only, run one `recognize` on the `ocrImage`, return `{ text, confidence, language }`; own timeout; `terminate()` always in `finally`; fixed progress wording.
3. `index.js`: after the OpenCV result, call `ocr.js` if `ocrImage` is present; apply the status table above; keep `NOT_IMPLEMENTED` only when OCR is off.
4. Prerequisites that are **not** mine: Natty approves the dependency, Atlas vendors the files under `public/vendor/tesseract/` with checksums, Cipher reviews CSP (worker-src, `wasm-unsafe-eval`).
5. Then Forge runs it on synthetic fixtures, and Cipher reviews (OCR text rendering and the new worker are security-sensitive).

### Contract changes needing Natty's approval (none made)

1. `worker-protocol.js`: one additive optional `ocrImage` field on the `result` message.
2. `extraction.js`: documenting `LOW_CONFIDENCE`, `NO_TEXT` as warnings, and a possible new warning code `OCR_TEXT_TRUNCATED` (wording only; no shape change).
3. New dependency, new worker file, vendored files, and any CSP change (the dependency proposal; separate approvals).

`ExtractionResult`, `ExtractOptions` and `onProgress` shapes stay unchanged.

## Decision requested from Natty

1. Approve pinning `tesseract.js@7.0.0`, `tesseract.js-core@7.0.0`, `@tesseract.js-data/eng@1.0.0` (exact versions).
2. Choose the English data: `4.0.0_best_int` (recommended, 2.95 MB gz), or a `tessdata_fast` file (needs another look), or the larger standard file (10.9 MB gz).
3. Ship three LSTM cores (about 11.7 MB in the repo, about 3.9 MB per user, works on older browsers) or relaxedsimd-only (smaller repo, may fail on some browsers).
4. Allow one download step: fetch the three tarballs into a temporary folder with install scripts disabled, verify them, and copy only the listed files into `public/vendor/tesseract/`.
5. Accept that Tesseract needs `connect-src 'self'` in its own worker policy (different from OpenCV's `'none'`), subject to Cipher's rule and review.
6. Separately, the three contract changes already listed in Vera's section.

## Shortest path to a working OCR demo

1. **Natty** answers the decisions above (one explicit "yes" per action).
2. **Orion** records the approved versions; **Atlas** drafts the dependency decision if Natty wants it as an ADR (no approval needed for a draft).
3. **Atlas** downloads, verifies and vendors the files, writes `public/vendor/README.md` entries. Needs: Natty's approval of the download (step 4 above).
4. **Cipher** writes the Tesseract worker CSP rule and updates ADR-0002 (still Proposed); **cipher-review** reviews it. Needs: Natty's approval before ADR-0002 is accepted.
5. **Atlas** wires the approved header rule into `netlify.toml` and reports the change. Needs: Cipher's rule plus a cipher-review pass.
6. **Vera** adds `ocr.js`, the `ocrImage` field and the status logic. Needs: Natty's approval of the contract changes (and the new worker file).
7. **Forge** runs synthetic fixtures with the CSP on and a failing-on-third-party-request check, records exact commands and output under `docs/status/`, and measures size, time and memory. Needs: no extra approval.
8. **cipher-review** reviews OCR text rendering and the final network behavior. Needs: none; Natty then decides whether to merge.
