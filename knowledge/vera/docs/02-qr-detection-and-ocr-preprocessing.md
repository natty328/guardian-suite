# Note 02: QR detection and OCR preprocessing

Owner: Vera. Date: 2026-11-21. Status: **Unverified**. Source IDs are in [sources.md](../sources.md). "Our runs" means [Forge's recorded evidence](../../../docs/status/2026-11-21-opencv-feasibility-evidence.md) (one machine, headless Chrome 157, synthetic fixtures only).

## 1. QR detection with OpenCV.js

- API: `new cv.QRCodeDetector()`, then `detector.detectAndDecode(gray, pts)`. It takes an 8-bit grayscale Mat and an output Mat for the corner points, and returns a string. In our runs the `(gray, pts)` form worked every time and the fallback `(gray)` form was never needed (T3, T4, T5; run `20261121T224055Z`). Both `detector` and `pts` must be deleted.
- Results in our runs: two synthetic codes (`https://example.test/verify` and the inert probe string `<img src="/xss-probe">`) decoded exactly. Blank, black, two noise images and a half-covered code all returned `""` without throwing. So an empty string means "nothing decoded"; it is not an error and not a statement about the image being harmless.
- The QR class exposure at the 5.1.0 tag is not confirmed from source (V7 is the 5.x branch); our runs show it works in the one file we tested (V6).
- Fixtures: made with Apple's Core Image generator, level M, 8 pixels per module, quiet zone 4 modules, and cross-checked with an independent decoder. Sizes 312x312 and 280x280.
- Background, unsourced here (the QR standard was not read): a QR code needs a blank border (the quiet zone, usually 4 modules) and enough pixels per module to be readable. We have not measured the smallest module size this decoder accepts. That is a Vera and Forge task; do not state a number until it is measured.
- Only the decoded string is reported. A decoded string is untrusted text: pass it on as a plain string, never build HTML from it, never make it a link (CLAUDE.md).

## 2. Preprocessing for OCR (ADR-0001 plan)

Order planned in ADR-0001 and the use cases: grayscale, upscale if small, contrast or threshold. Example 02 implements one version:

1. `cv.cvtColor(..., cv.COLOR_RGBA2GRAY)`.
2. If the shorter side is under a minimum, enlarge by a whole-number factor with `cv.resize` and `cv.INTER_CUBIC`.
3. `cv.adaptiveThreshold` with a Gaussian-weighted local mean (V3): the input must be 8-bit single-channel and `blockSize` odd.

The minimum size, block size and constant `C` in the example are placeholders. They are **not tuned** and were not tried on real screenshots. Image size limits and timeouts are still open (ADR-0001). Whether thresholding helps or hurts Tesseract on a given image is not known; keep the original and grayscale paths available and report confidence, not a verdict.

## 3. Handing the image to Tesseract.js

- Tesseract.js (browser) accepts a `canvas`, `img`, `File`/`Blob`, data URI or buffer, but not a raw pixel buffer (V5). So a worker's `ImageData` has to become a canvas or Blob first.
- By default Tesseract.js loads its worker, core and language data from a CDN (V4). **Never use the defaults.** Set `workerPath`, `corePath` (a directory containing all four core files) and `langPath` (files are fetched as `langPath + langCode + '.traineddata.gz'`) to local bundled copies (V4). No such files exist in the repo and nothing has been installed. If they cannot be bundled, stop and escalate to Orion; remote fetching needs Natty's approval.
- ADR-0001 also calls for `cacheMethod: 'none'` and mentions `workerBlobURL: false` (from Atlas). Vera has not read the official option reference for either (see "Not covered" in sources.md), so treat both as unconfirmed.

## 4. Output shape

Return plain data only. Strings stay strings. Suggested fields follow `ExtractionResult` in ADR-0001, which is illustrative, not final: `qr.status` is `found`, `none` or `failed`; OCR `text` and `confidence` are separate; errors carry a code and a short message that never includes decoded text. Previews are `ImageData` returned from the worker. Rendering is Sage's job, with `textContent` only.
