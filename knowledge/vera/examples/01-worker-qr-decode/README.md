# Example 01: decode a QR code in a worker

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. The code was written from API shapes observed in Forge's earlier harness runs ([evidence](../../../../docs/status/2026-11-21-opencv-feasibility-evidence.md)), not by running it.

## What it shows

[worker-qr-decode.js](worker-qr-decode.js) is a classic Web Worker that:

- loads OpenCV.js with `importScripts` from a local path (`./vendor/opencv.js`, not in the repo yet);
- waits for readiness the way our runs did (`cv.then(callback)`, then a Mat probe);
- converts RGBA pixels to grayscale and calls `detectAndDecode(gray, pts)`;
- tracks every OpenCV object and deletes it in `finally`, success or error;
- replies with plain data `{status, value, error}`. It never builds HTML and does no network call.

See [note 01](../../docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md) and [note 02](../../docs/02-qr-detection-and-ocr-preprocessing.md).

## Inputs

Message: `{cmd: 'decode', width, height, buffer}`; `buffer` is an `ArrayBuffer` of `width * height * 4` RGBA bytes. Synthetic fixtures only.

| Case | Input | Expected reply (exact) |
|---|---|---|
| A | the QR fixture `qr_benign.png` (312x312, SHA-256 `b8f45fad...3a36c`, full hash in the evidence file), payload `https://example.test/verify` | `{status: 'found', value: 'https://example.test/verify', error: null}` |
| B | the fixture `qr_hostile.png` (280x280), payload `<img src="/xss-probe">` | `{status: 'found', value: '<img src="/xss-probe">', error: null}` (the value is only data; the check page must show it with `textContent`) |
| C | a 400x400 all-white RGBA image | `{status: 'none', value: '', error: null}` |
| D | a `buffer` of the wrong length (for example `width: 10, height: 10`, 399 bytes) | `{status: 'error', value: '', error: 'buffer length does not match width * height * 4'}` |

Cases A to C mirror results already seen with the old harness worker (T3, T4, T5), which is why they are expected, not why they are verified. Case D is new and untested.

## How Forge could verify it

The existing approach: a Python server plus headless Chrome driver, with a hash-pinned `opencv.js` served locally. That harness lives outside the repo in a temporary folder and may be gone after a reboot. It does **not** load this file today: its page posts messages to its own `worker.js`. To check this example Forge would need to:

1. Copy the harness, put this file in place of `web/worker.js`, and set `OPENCV_PATH` to the path the harness serves (for example `./opencv.js`).
2. Add a small page script that decodes each fixture PNG to RGBA, posts the message, and records the reply and any worker error. This is new harness code and is itself untested.
3. Compare each reply with the table above, and check that no request left the loopback address (NetLog method already in the harness).

Command form documented in the old harness (**requires Natty's approval to run**; this task did not run it):

```
python3 -I driver.py --phases main --chrome "<Chrome path>" --out-dir <results-dir> --qr-dir <qr-dir>
```

Deletion of every Mat on error paths is covered by the tracker pattern but would need its own check (for example, a test build that counts creates and deletes, as the old harness did).

## Known gaps

- `./vendor/opencv.js` does not exist; the artifact choice and CSP are undecided (ADR-0001, ADR-0002).
- Factory-function and plain-object readiness branches were never taken in any run.
- `MAX_PIXELS` is a placeholder. No real screenshots or photos were tested.
- Needs a cipher-review pass before it counts as done (it handles decoded text and loads a script).
