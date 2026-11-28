# Extraction pipeline (image processing worker)

> **Current status (2026-11-24), added by Quill. The banners and text below are the historical record and are not rewritten.**
>
> - The banner "implemented and UNTESTED ... never been run" about OCR is **out of date**. The OCR step has been run locally in Chrome headless, without a CSP, on synthetic fixtures. Status: **Tested, incomplete** (some cases passed, some failed in earlier rounds). Evidence: `docs/status/2026-11-22-ocr-local-smoke-test.md` (3 FAIL, 2 INCONCLUSIVE), `docs/status/2026-11-22-ocr-lifecycle-reverification.md` (E02, E03, E06 FAIL), `docs/status/2026-11-22-ocr-lifecycle-reverification-2.md` (E02, E03, E06 and normal scan PASS, four cases only).
> - Still **untested** (no recorded case targets them): stripping bidi and zero-width characters from OCR text, early release of the OCR image, `PROCESSING_FAILED` for an untracked worker, and ignoring late rejections. Also untested: any CSP, offline use, other browsers, the OCR timeout path and end-to-end truncation.
> - The line "`analysis/index.js` is still a stub" (section "Status rules as implemented") is **out of date**. `analyze()` is now implemented as the analysis engine. Status: **Tested** by Forge fixture runs; see `docs/architecture/analysis-engine.md` and `docs/status/2026-11-24-analysis-engine-fixtures-5.md`. How the current UI wires `complete` to the analysis is **not verified** by Quill.
> - The dates and file names in the smoke-test and Tier 1 paragraphs below refer to earlier code. Nothing in this file is **Verified**, and it supports no privacy claim.

Owner: Vera. Written 2026-11-22.

> **Status (OCR, added 2026-11-22): the Tesseract.js OCR step (`public/js/extraction/ocr.js`, the `ocrImage` field, the new status rules) is implemented and UNTESTED. It has never been run, with or without a CSP. The paragraph below describes the earlier OpenCV-only work.**
>
> **Status: smoke-tested once locally, without CSP; round 3 changes ran once in Forge's Tier 1; the latest `text()` change is untested.** An earlier version of the code was run once against the vendored OpenCV file in local Chrome with no CSP (evidence: `docs/status/2026-11-22-opencv-local-smoke-test.md`). That run was not a CSP test and not a privacy verification. The round 3 changes for security-review findings 3 to 8 (worker reply validation, header size check and reduced-size decode, abort during decode, terminating the worker after a result, evicting a crashed idle worker, strict reply id matching, `MAX_INPUT_PIXELS` 12e6) ran once in Forge's Tier 1 (`docs/status/2026-11-22-tier1-verification-evidence.md`); see that file for what it did and did not cover. The change after that, `text()` in `index.js` returning `''` for non-strings (with fallback messages for empty issue and error messages), is **untested**. Nothing is "verified" beyond Forge's recorded evidence. No privacy claim follows from this document. All numbers marked *provisional* are untuned guesses.

Files: `public/js/extraction/index.js` (page API, planner, worker session), `public/js/extraction/opencv-worker.js` (classic worker), `public/js/contracts/extraction.js` and `worker-protocol.js` (shapes).

## Overview

```
page (index.js)                                   classic worker (opencv-worker.js)
 decode file -> RGBA pixels (createImageBitmap)
 measure luminance, planPreprocessing()
 start worker, send {init} ------------------->   importScripts(one fixed same-origin path)
                       <-------------------------  {ready, capabilities}
 send {process, rgba (transferred), plan} ----->   Mat from pixels -> previews, QR, steps
                       <------ {progress}* ------
                       <------ {result} (preview buffers transferred) or {error}
 OpenCV worker is terminated; then the page runs OCR:
 ocr.js: load tesseract.min.js (<script src>, same-origin), PNG Blob from the full-size ocrImage,
         Tesseract worker (local paths only) -> recognize -> terminate (always)
 build ExtractionResult: 'complete' only if every stage really finished, else 'partial'
```

## OCR step (implemented, untested)

- **Input:** the worker's `result` now carries an optional `ocrImage: {width, height, rgba}`, the same `ocrInput` image at full processed resolution (transferred, not shrunk like the preview; at most 16e6 pixels). The page validates it (integer sizes, pixel cap, `byteLength === w*h*4`) and keeps it page-internal. It is never put in `ExtractionResult`. If it is missing, `ocr` is `null` with a `PROCESSING_FAILED` error and the result is `partial`.
- **Loading `tesseract.min.js`:** `ocr.js` adds one `<script src="/vendor/tesseract/tesseract.min.js">` element the first time OCR runs (classic UMD script that sets the global `Tesseract`). No inline script, and `index.html` is not changed. It needs `script-src 'self'`, which the page already needs.
- **Worker options (all explicit, same-origin, absolute-from-origin paths, so they do not depend on the page URL; this assumes the site is served from the origin root):** `workerPath: '/vendor/tesseract/worker.min.js'`, `corePath: '/vendor/tesseract/core'` (a directory), `langPath: '/vendor/tesseract/lang'` (no trailing slash), `gzip: true`, `cacheMethod: 'none'`, `workerBlobURL: false`, `lstmOnly: true`, plus a `logger`. Language `'eng'`, `oem` 1 (LSTM only). Any unset path would fall back to jsDelivr, so all three are always passed. `lstmOnly` is also derived from `oem` inside tesseract.js 7.0.0 (read from the vendored file), so the explicit option and `oem` agree.
- **Termination:** `worker.terminate()` in tesseract.js 7.0.0 calls the raw `Worker.terminate()` synchronously (read from the vendored file). It is called in `finally` after every run, and on timeout, cancel (caller abort, dispose, supersede) and any error. If the abort comes while `createWorker` is still running, the worker is terminated as soon as it appears. A terminated Tesseract worker never answers its pending promises, so OCR races its work against its own timeout and abort promise.
- **Progress:** stage `'ocr'`. Wording is fixed by us from a lookup on Tesseract's status string ("Loading the text reading engine", "Loading the English language data", "Reading text"); unknown statuses are ignored; at most 50 messages, and only when the wording changes or the fraction moves by 0.05.

### Status rules as implemented

| Situation | `ocr` | `status` | Error / warning |
|---|---|---|---|
| Real OCR text, confidence at or above the threshold, not truncated, QR stage `found` or `none`, no errors | filled | `complete` | none from OCR |
| Confidence below threshold | filled | `partial` | warning `LOW_CONFIDENCE` |
| Text empty after trimming | `{text:'', confidence, language}` | `partial` | warning `NO_TEXT` |
| Text longer than the cap | filled (cut) | `partial` | warning `OCR_TEXT_TRUNCATED` |
| Assets missing, script or worker failed to start | `null` | `partial` | error `ASSET_LOAD_FAILED` |
| OCR watchdog fired | `null` | `partial` | error `TIMEOUT`, worker terminated |
| Recognition threw, or no OCR image | `null` | `partial` | error `PROCESSING_FAILED` |
| Abort, dispose or supersede during OCR | none | `failed` | error `CANCELLED`, worker terminated, no partial data |

`NOT_IMPLEMENTED` is no longer added. `QR_UNSUPPORTED` or `QR_FAILED` make the QR stage `failed`, so the result is `partial`. `IMAGE_DOWNSCALED` does not block `complete`.

**`complete` does not mean analysis exists.** `analysis/index.js` is still a stub that returns no signs. `complete` only says every extraction stage finished.

### Provisional thresholds (`OCR_CONSTANTS` in `ocr.js`, untuned guesses)

`MIN_CONFIDENCE` 0.60, `MAX_TEXT_LENGTH` 20000 characters, `TIMEOUT_MS` 60000 (`options.timeoutMs`, if given, is used for this stage too), `MAX_IMAGE_PIXELS` 16e6. Confidence is Tesseract's 0..100 divided by 100 and clamped; a missing value becomes 0 (never invented high). Text has control characters other than newline and tab removed.

### Not tested

Everything in this section: the script load, `createWorker` with these options, whether a 404 rejects `createWorker` or only hits the watchdog, Blob input, the confidence field, terminate-during-create, progress wording, behavior under any CSP, timings and memory, and cancel during OCR.

The page makes no network requests of its own. The worker makes none of its own either (no `fetch`/XHR). The one load is `importScripts` of a same-origin file. No inline or blob workers, no `eval`/`new Function` in our code.

## Messages

| Direction | Message | Payload | Transfer |
|---|---|---|---|
| page to worker | `init` | `timeoutMs?` (1000..300000, default 30000, provisional) | none |
| page to worker | `process` | `id`, `width`, `height`, `rgba` (ArrayBuffer, w*h*4), `plan?` | `rgba` is moved to the worker |
| page to worker | `cancel` | `id` | none |
| worker to page | `ready` | `capabilities?: {qr, clahe}` | none |
| worker to page | `progress` | `id?` (absent in init), `stage`, `message`, `fraction?` | none |
| worker to page | `result` | `id`, `preprocess:{plan, applied}`, `previews[]`, `qr`, `warnings?`, `timings` | every `previews[].rgba` buffer is moved to the page |
| worker to page | `error` | `id?`, `code`, `message` | none |

Transfer semantics: the page's pixel buffer is moved to the worker, so the page cannot read it afterwards (it keeps no copy). Preview buffers are fresh copies made inside the worker (never views into the Wasm heap) and are moved to the page. The page wraps them in `Uint8ClampedArray`, so `ExtractionResult.previews[].rgba` matches the contract Sage already renders.

Preview order and meaning (all real pipeline output, shrunk to at most 1280 px on the long side with `INTER_AREA`, provisional):

1. `original`: the pixels as they entered the pipeline (after the page's decode, white-flattened and downsized if over 3000 px).
2. `grayscale`: after `cvtColor` at original resolution.
3. `ocrInput`: the final image that text reading will receive (after any enlarge, contrast, threshold steps).
4. `qrOverlay`: only if a QR code was decoded. The original with a two-color outline (light halo plus magenta line) drawn around the detected corners.

Alt text is fixed wording with the image size and the steps applied. It never contains OCR or QR content.

## Init and readiness

1. The page creates `new Worker(new URL('./opencv-worker.js', import.meta.url))` (classic, same origin, no query string) and sends `init`.
2. The worker sets a `Module.onRuntimeInitialized` hook, then calls `importScripts(OPENCV_SCRIPT_PATH)`. The path is a constant at the top of the worker: `../../vendor/opencv/opencv.js`, relative to the worker file, so `public/vendor/opencv/opencv.js`. The page cannot override it. To change the location, edit that one constant.
3. Readiness styles handled:
   - `cv` is a Promise or thenable: uses `cv.then(callback)`. This is the style observed in the feasibility run. The worker does not `await cv` directly, and wraps the module before resolving its own promise, because a Module with a `then` can be assimilated by a Promise and loop.
   - `cv` is a factory function: it is called, and the result is treated as above. **Untested guess.**
   - `cv` is a plain Module: waits for `onRuntimeInitialized`. **Untested.**
   - `cv.Mat` already a function: ready immediately.
4. Any failure maps to `ASSET_LOAD_FAILED`: the file is missing, blocked, or the wrong type; `cv` is undefined; OpenCV throws or rejects during start (an `EvalError` adds a hint about ADR-0002); an unhandled rejection arrives during init.
5. Init timeout: worker side 30 s (`TIMEOUT`), page watchdog 35 s (terminates the worker). Both provisional. The timer cannot fire during the blocking `importScripts` itself, so the page watchdog covers a hung load.
6. A failed init terminates that worker. The next call creates a new one and tries again.

## Cancellation, timeout and the terminate-or-reuse decision

- `options.signal` abort: the page sends `{type:'cancel', id}`. The worker checks a flag at checkpoints between steps (it yields to the event loop at each checkpoint so the message can arrive), stops, deletes all Mats in `finally`, and replies `error: CANCELLED`. If no reply arrives within 1.5 s (provisional), for example during one long OpenCV call, the page terminates the worker. Either way the extraction resolves to `status: 'failed'` with `CANCELLED`.
- Abort during init cannot be cooperative (`importScripts` blocks), so the worker is terminated.
- `options.timeoutMs` (default 60 s, provisional) limits the processing stage. On expiry the worker is terminated and the result is `TIMEOUT`.
- `disposeExtraction()` cancels any run in progress (its promise settles with `CANCELLED`) and terminates the worker.

**Decision (updated, untested).** Terminate the worker as soon as a result has been received, so it does not sit idle holding the last image's pixels in its Wasm heap. Also terminate it on dispose, timeout, cancel grace expiry, init failure, a pipeline/OpenCV error, a worker crash (`onerror`/`onmessageerror`, including when idle) and a failed `postMessage`. Reuse it only after a cooperative cancel that the page itself requested (the caller's signal aborted, or the run was superseded or disposed). A `CANCELLED` error sent by the worker without such a request terminates the worker. Reasons: (1) terminate is the only way to stop a synchronous OpenCV call; (2) a Wasm heap never shrinks and freed memory is not wiped, so terminating is the only way to actually give pixels' memory back; (3) after an error, the Wasm state is not trusted.

**Retention window.** The pixels are in the worker from the `process` post until the `result` reply arrives (then the worker is terminated); in the page, the decoded buffer is transferred (moved) to the worker. After a cooperative cancel, the reused idle worker still holds its Wasm heap (Mats deleted, bytes not wiped) until the next run, `disposeExtraction()` or tab close. Previews returned to the UI stay in page memory for as long as the results are shown.

**Cost.** Every scan re-initializes OpenCV: about 240 to 310 ms measured once on one machine in the smoke test (browser-cached file; not a benchmark; one outlier of about 4.5 s). Terminating is idempotent: `terminate()` is called once per session.

A new `extractFromImage` call while one is running cancels the older one.

## Selective preprocessing

The page measures the decoded pixels (sampled, at most about one million samples) and calls `planPreprocessing`. The plan is sent to the worker, which executes it and returns the plan as run plus the `applied` list. The worker has no planner of its own: a classic worker cannot import the page's ES module, and one planner avoids two copies drifting apart. If a plan is missing, the worker runs grayscale only.

Every step appears in `preprocess.plan.steps` with `run` and a reason. Steps that ran appear in `preprocess.applied` with duration. If a step is skipped at runtime, its `run` is set to `false` with the reason.

All thresholds are in `PIPELINE_CONSTANTS` at the top of `index.js`. **All are provisional.**

| Step | Runs when | Constant (value) |
|---|---|---|
| grayscale | always | none |
| upscale (cubic) | width below 800 px. Factor 3 if width below 400, else 2. Skipped at runtime if the result would exceed 16 million pixels | `UPSCALE_BELOW_WIDTH` 800, `UPSCALE_STRONG_BELOW_WIDTH` 400, factors 2 and 3 |
| contrast (CLAHE) | measured brightness range (0.5th to 99.5th percentile of luminance) below 80 of 255. Falls back to global `equalizeHist` (warning `STEP_UNAVAILABLE`) if CLAHE is missing, and skips with the same warning if neither exists | `LOW_CONTRAST_RANGE` 80, clip limit 2.0, tile 8 |
| threshold (adaptive Gaussian) | contrast is low AND the mean brightness of a 4x4 grid of regions differs by more than 40 (uneven lighting). Otherwise skipped with a reason | `UNEVEN_BACKGROUND_SPREAD` 40, block = 3% of short side clamped 15..101 and made odd, C 10 |

Percentiles rather than standard deviation are used so a mostly-white page with sparse text is not mistaken for low contrast. Image order is grayscale, then upscale, then contrast, then threshold (grayscale first is cheaper than upscaling color). QR detection runs on the grayscale image at original resolution, before the enlarge step, so the outline coordinates match the original.

`denoise` and `deskew` exist as ids in the contract but are not implemented and not listed in plans.

The CLAHE API shape in OpenCV.js (`new cv.CLAHE(clip, size)` / `cv.createCLAHE`) is feature-detected and **untested**.

## QR detection

Uses `cv.QRCodeDetector` only if it exists in the loaded build. `detectAndDecode(gray, pts)` is tried first (the signature recorded in the feasibility run), then `(gray)`. If the detector is missing: `qr.status: 'failed'` and warning `QR_UNSUPPORTED`. If it throws: `failed` and `QR_FAILED`. If nothing decodes: `none` and the existing `NO_QR` warning. Only one QR code per image is read. No QR library is added.

QR text is returned as a plain string in `qr.items[].value`. It is never used to build HTML, code, or links.

## Mat cleanup

Everything with `.delete()` (Mat, QRCodeDetector, CLAHE) is created through a tracker in the worker and removed in one `finally` (`deleteAll`, newest first, never throws, skips already-deleted objects). Large intermediates are freed early with `tracker.free`. Preview pixels are copied out before deletion. `cv.Size`, `cv.Point` and `cv.Scalar` are plain objects and need no delete. **Not yet tested**: the feasibility run tested a similar tracker in a throwaway harness, not this code.

## Error and warning codes

Existing codes the UI already has wording for: `DECODE_FAILED`, `ASSET_LOAD_FAILED`, `TIMEOUT`, `NO_QR`, `NOT_IMPLEMENTED`.

**New codes (this change):**

| Code | Kind | Meaning |
|---|---|---|
| `CANCELLED` | error | Aborted by signal or dispose. The UI ignores results from replaced scans, but Sage may add wording |
| `PROCESSING_FAILED` | error | Invalid request, OpenCV exception, worker crash, or unexpected failure |
| `QR_UNSUPPORTED` | warning | Loaded build has no `QRCodeDetector` |
| `QR_FAILED` | warning | Detector threw |
| `IMAGE_DOWNSCALED` | warning | Image longer than 3000 px (provisional) was shrunk before processing |
| `STEP_UNAVAILABLE` | warning | A planned step used a fallback or was skipped because the build lacks a function |

| `OCR_TEXT_TRUNCATED` | warning | OCR text was cut at the length cap (provisional 20000) |

`NO_TEXT` and `LOW_CONFIDENCE` (listed earlier in the contract without a kind) are used as **warnings** on a `partial` result. `NOT_IMPLEMENTED` is no longer produced by the extractor.

The UI shows unknown codes with generic wording, so nothing breaks until Sage adds text.

Error messages from OpenCV exceptions are capped at 200 characters and describe the exception, not the image.

## Progress

`extractFromImage(file, { onProgress })` is optional and backward compatible. The callback receives `{stage, message, fraction?}` with `stage` one of `decode`, `plan`, `init`, `preprocess`, `qr`, `previews`, `ocr`. Messages are fixed wording. Exceptions the callback throws are swallowed. `app.js` does not pass it yet; Sage wires it later. (`app.js` and the UI were not edited.)

## Remaining integration requirements

1. **Vendored OpenCV file.** `public/vendor/opencv/opencv.js` must be added with Natty's approval and recorded in the `public/vendor/README.md` provenance table (name, version, source URL, licence, SHA-256, date, approval reference). The candidate in the feasibility notes self-reports 5.1.0 but its provenance is unverified (ADR-0002). Until it exists, every scan ends `failed` with `ASSET_LOAD_FAILED`, by design.
2. **ADR-0002 headers.** ADR-0002 is Proposed. The worker file `public/js/extraction/opencv-worker.js` must get its own CSP response header (Option 1: no eval; Option 2: worker-only `'unsafe-eval'`), set by path-specific Netlify rules without overlap. The page CSP stays strict. Nothing in this code depends on which option is chosen: it only feature-detects what the build provides. The worker file path must stay stable for the header rule.
3. **Tesseract.js (implemented, untested).** See "OCR step" above. Still open: the vendored files are local-development only (README), the `@tesseract.js-data/eng` license is unconfirmed, ADR-0002 has no Tesseract worker CSP yet (`worker-src 'self'`, worker `connect-src 'self'`, `'wasm-unsafe-eval'`, a path-specific header for `/vendor/tesseract/worker.min.js`), and cipher-review has not seen the OCR code.
4. **UI progress wiring (Sage).** Pass `onProgress` from `app.js` into a live region, and add wording for `CANCELLED`, `PROCESSING_FAILED`, `QR_UNSUPPORTED`, `QR_FAILED`, `IMAGE_DOWNSCALED`, `STEP_UNAVAILABLE`, and wording for `OCR_TEXT_TRUNCATED`. UI wording that now overstates a `complete` result: see the Sage list in the OCR report (analysis is still a stub).
5. **Image limits.** Max file size, dimension limits and timeouts are still open in ADR-0001; the values here are provisional.
6. **Review and testing.** Needs Forge tests (including a missing-file run, cancel, timeout, Mat tracking on error paths, network guard) and a cipher-review pass (worker, rendering of QR text, headers) before anything is called done.

## Resource limits and reply validation (added for security-review findings 3 to 8; untested)

All values are provisional and live in `PIPELINE_CONSTANTS` (`public/js/extraction/index.js`).

- **Before decoding**, the page reads the image size from the first 512 KB of the file (PNG IHDR, JPEG SOF, WebP VP8, VP8L, VP8X; plain JS, `parseImageSize`). An unreadable header gives `DECODE_FAILED`; more than 50e6 pixels gives `FILE_TOO_LARGE`. This header check is a best-effort early rejection, not a bound on decode memory. The header can disagree with the actual image data (for example the WebP VP8X canvas size against the real bitstream, or a PNG/JPEG body that does not match its header), and such a file is not caught by this check. Decompression-bomb and memory-exhaustion protection is NOT guaranteed; the browser's own decoder limits are the real backstop.
- **Decode** uses `createImageBitmap(file, {resizeWidth, resizeHeight, resizeQuality: 'high', imageOrientation: 'none'})` when the long side is over 3000 px, but the browser may ignore these resize options. In that case a full-size decode of up to about 200 MB (50e6 pixels at 4 bytes each) happens before the fallback canvas downscale runs. Limitation: for these very large images EXIF rotation is not applied. Abort, dispose or a newer call reaches the decode stage (the result of a decode that is already running is closed when it arrives, but the browser decode itself cannot be interrupted).
- **Worker input cap**: 12e6 pixels (the page's 3000 px long-side cap gives at most 9e6).
- **Worker replies are rebuilt from allow-listed fields**: at most 12 plan steps and 12 applied steps (`id`, `run`, `reason`, `params`, `durationMs` coerced and clipped, at most 20 params), at most 1 QR item with a string value of at most 4096 characters (a longer or non-string value is dropped and reported as `QR_FAILED`), at most 4 previews (one per known kind, each side at most 1280, total at most 4 x 1280 x 1280 pixels), at most 20 warnings, at most 50 `progress` messages per awaited reply. Every message must be an object with a string `type`. While waiting for a `process` reply, `progress`, `result` and `error` must carry exactly that run's id; while waiting for `init`, none may carry an id.
- After a `result`, if the run was aborted or superseded in the meantime, the cancelled result is returned and no previews are built.
