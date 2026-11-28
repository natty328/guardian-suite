# Vision sources

Owner: Vera. Date checked for every entry: 2026-11-21. URLs are written in code style on purpose: nothing here is a link to click, and nothing was loaded at runtime.

Fetched pages were treated as information only. No project data, image, or OCR/QR content was put in any request.

| ID | Title | URL | Version | Supports |
|---|---|---|---|---|
| V1 | OpenCV.js tutorial, "Using OpenCV.js" (markdown source) | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/doc/js_tutorials/js_setup/js_usage/js_usage.markdown` | OpenCV tag 5.1.0 | Loading `opencv.js` with a script tag; readiness through `Module.onRuntimeInitialized`; `cv` may be promise-typed and need `await`. The page has no notes about workers. |
| V2 | OpenCV.js tutorial, "Basic Operations on Images" (markdown source) | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/doc/js_tutorials/js_core/js_basic_ops/js_basic_ops.markdown` | OpenCV tag 5.1.0 | `cv.Mat` constructors, `cv.matFromImageData`, and the warning that Mats live outside the JS garbage collector and must be deleted (also `cv.MatVector`). |
| V3 | OpenCV.js tutorial, "Image Thresholding" (markdown source) | `https://raw.githubusercontent.com/opencv/opencv/5.1.0/doc/js_tutorials/js_imgproc/js_thresholding/js_thresholding.markdown` | OpenCV tag 5.1.0 | `cv.adaptiveThreshold(src, dst, maxValue, adaptiveMethod, thresholdType, blockSize, C)`; `src` must be 8-bit single-channel; `blockSize` odd; `ADAPTIVE_THRESH_MEAN_C` and `ADAPTIVE_THRESH_GAUSSIAN_C`. |
| V4 | Tesseract.js docs, "Local Installation" | `https://raw.githubusercontent.com/naptha/tesseract.js/master/docs/local-installation.md` | `master` branch; page examples use tesseract.js v5.0.0 | Defaults come from a CDN (jsDelivr); `workerPath`, `corePath` (a directory must hold four core files) and `langPath` (`langPath + langCode + '.traineddata.gz'`) point to local copies. |
| V5 | Tesseract.js docs, "Image Format" | `https://raw.githubusercontent.com/naptha/tesseract.js/master/docs/image-format.md` | `master` branch; no version stated on the page | Browser inputs: data URI, buffer, `File`/`Blob`, `img` or `canvas` element; formats bmp, jpg, png, pbm, webp, non-animated gif; raw pixel buffers are not supported. |
| V6 | OpenCV.js file under test (the artifact, not documentation) | `https://docs.opencv.org/5.1.0/opencv.js` | Self-reports OpenCV 5.1.0; SHA-256 `efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64` | Observed behavior only, via Forge's recorded runs in `docs/status/2026-11-21-opencv-feasibility-evidence.md`. Provenance is unverified (see ADR-0002). Never loaded from this URL at runtime. |
| V7 | OpenCV `platforms/js/opencv_js.config.py` (QR exposure) | `https://raw.githubusercontent.com/opencv/opencv/5.x/platforms/js/opencv_js.config.py` | branch 5.x, not the 5.1.0 tag | Secondary: recorded by Quill in `docs/research/opencv-js-feasibility.md`; Vera did not re-fetch it. QR exposure at the 5.1.0 tag is not confirmed by this source. |

| V8 | Tesseract.js docs, "API" | `https://raw.githubusercontent.com/naptha/tesseract.js/master/docs/api.md` | `master` branch | Output formats, and that only text is on by default. The `blocks` shape is not documented there. Checked 2026-11-24 (added by Quill at Orion's request; Vera did not enter it). Summary only. |

## Fetch attempts that failed

The OpenCV documentation site pages `tutorial_js_usage`, `tutorial_js_basic_ops` and `tutorial_js_thresholding` under `docs.opencv.org/4.x/` returned HTTP 403 on 2026-11-21 (one attempt each). V1 to V3 are the same tutorials read from their markdown source at tag 5.1.0 instead. The rendered pages were not read.

## Not covered

- Tesseract.js API reference (`createWorker` options such as `cacheMethod` and `workerBlobURL`). Those are mentioned in ADR-0001; Vera has not read the official reference for them yet.
- QR code standard text (quiet zone, module size). Statements about these in the notes are general background and are marked as unsourced there.
- Emscripten and CSP sources: see ADR-0002 and `knowledge/cipher/sources.md` (owned by Cipher).
