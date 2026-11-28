# Example 02: preprocessing previews for the "Processing steps" panel

**Status: Unverified -- not yet executed.** Nothing here was run. Unlike example 01, no part of this pipeline (`cv.resize`, `cv.adaptiveThreshold`, `COLOR_GRAY2RGBA`) was exercised in Forge's earlier harness runs, and the harness never checked that those functions exist in the 5.1.0 file. Expect to find mismatches.

## What it shows

[preprocess-preview.js](preprocess-preview.js) is a classic worker (same loader as example 01) with a `preprocessPreview` function:

1. RGBA `ImageData` to grayscale (`COLOR_RGBA2GRAY`). This is preview 1, at the original size.
2. If the shorter side is below `minSide` (default 300), enlarge by a whole-number factor (at most 4) with `INTER_CUBIC`.
3. `adaptiveThreshold` (Gaussian local mean, `THRESH_BINARY`, `blockSize` 31, `C` 10). This is preview 2, at the processed size.
4. Each preview is copied into a new RGBA `ImageData` before the Mats are deleted. Every Mat is tracked and deleted in `finally`.

The defaults are placeholders, not tuned. The previews are real pipeline output, as ADR-0001 requires. Sage draws them; each canvas needs its own text alternative. See [note 02](../../docs/02-qr-detection-and-ocr-preprocessing.md).

Message in: `{cmd: 'preprocess', width, height, buffer, options?}`. Message out: `{status: 'ok' | 'error', previews, meta, error}`.

## Synthetic input

200x100 RGBA, opaque. Every pixel white `(255,255,255,255)` except a vertical stroke: columns `x = 98..101` (4 pixels wide), all 100 rows, black `(0,0,0,255)`. Default options. Generated in code, no file needed.

## Expected output (properties, not a full pixel dump)

| # | Property | Expected |
|---|---|---|
| 1 | reply | `status: 'ok'`, `error: null` |
| 2 | `meta` | `scale: 3`, `upscaled: true`, `original: {200, 100}`, `processed: {600, 300}` (shorter side 100 < 300, so `ceil(300/100) = 3`) |
| 3 | `previews.gray` size | 200 x 100 |
| 4 | `previews.gray` pixels | exactly `0` in columns 98 to 101 and `255` everywhere else; R = G = B and alpha 255 on every pixel |
| 5 | `previews.enhanced` size | 600 x 300 |
| 6 | `previews.enhanced` values | every pixel is R = G = B, alpha 255, and the value is only `0` or `255` (adaptive threshold output) |
| 7 | `previews.enhanced`, background | `255` for every pixel in columns 0 to 200 and 400 to 599, all rows (a pixel is set to 255 when it is above its local mean minus `C`, and a flat white area is its own mean) |
| 8 | `previews.enhanced`, stroke core | `0` for every pixel in columns 297 to 302, all rows (the stroke is about 12 px wide after upscaling, about columns 294 to 305; a few pixels at each edge blend and are not asserted) |

Why these are safe to assert: 4, 6 and 7 follow from how the functions are defined; 8 is reasoned from the filter size and was not computed numerically. If 8 fails, check it by hand before treating it as a code bug. A pure white or pure black region is not asserted because adaptive thresholding turns the inside of a large flat dark area white (the mean equals the pixel, which is above mean minus `C`).

Second check, error path: `blockSize: 30` must reply `status: 'error'` with `error: 'blockSize must be odd and greater than 1'`. No leak check is possible from the reply alone; see below.

## How Forge could verify it

The old harness (outside the repo, temporary, hash-pinned local `opencv.js`) has no page that runs this worker. Forge would have to write a small page script: build the synthetic input, post the message, then compute properties 1 to 8 on the returned `ImageData` and log the exact numbers. Running it needs headless Chrome and a local server: **requires Natty's approval to run**; this task did not run anything. Mat deletion needs a separate test build that counts creates and deletes (the tracker approach from note 01).

## Known gaps

- Function availability in the 5.1.0 file, and the 8 expectations above, are unconfirmed.
- Property 8 is reasoned, not computed.
- Thresholding quality on real screenshots, size limits, timings: not tested.
- Whether Tesseract.js reads the thresholded image better than the grayscale one is unknown.
- Needs cipher-review before it counts as done (it loads a script and handles image data).
