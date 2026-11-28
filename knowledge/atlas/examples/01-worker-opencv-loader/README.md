# Example 01: worker OpenCV loader with readiness detection and a timeout

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. It was not run, linted or loaded in a browser when written.

## What it shows

[worker-opencv-loader.js](worker-opencv-loader.js) is a classic Web Worker that:

- loads OpenCV.js with `importScripts` from the fixed local path `./vendor/opencv.js` (not in the repo yet; ADR-0002 is Proposed). The path is a constant, not taken from a message;
- recognizes four readiness shapes: already usable, thenable (`cv.then`, the shape our earlier runs took), factory function, and `onRuntimeInitialized` (with polling as backup). Only the thenable shape was seen in Forge's recorded runs; the others are **untested**;
- always finishes with a proof: a `cv.Mat` can be created and deleted;
- gives up after a timeout (default 60 s) with a fixed error string;
- posts plain data only. No DOM, no `innerHTML`, no network call of its own.

Background: [runtime note 01](../../docs/01-serving-library-assets-locally.md), [vision note 01](../../../vera/docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md).

## Inputs and expected output

Message: `{cmd: 'init', timeoutMs?}`. Reply shape: `{status, ms, version}` plus `error` on failure. `ms` is a whole number of milliseconds and varies per run, so it is checked as a range, not an exact value.

To exercise each branch without the 15.86 MB file, Forge would place one of these tiny **synthetic stub** scripts at `vendor/opencv.js` (each defines a fake `cv`; the stubs are not OpenCV and prove only the loader logic):

```js
// stub A: thenable
const fake = { Mat: function () { this.delete = () => {}; }, getBuildInformation: () => 'General configuration for OpenCV 0.0.1 =====' };
self.cv = { then: (cb) => setTimeout(() => cb(fake), 20) };
```
```js
// stub B: onRuntimeInitialized hook
self.cv = {};
setTimeout(() => {
  self.cv.Mat = function () { this.delete = () => {}; };
  self.cv.getBuildInformation = () => 'General configuration for OpenCV 0.0.2 =====';
  if (self.cv.onRuntimeInitialized) self.cv.onRuntimeInitialized();
}, 20);
```
```js
// stub C: already ready
self.cv = { Mat: function () { this.delete = () => {}; }, getBuildInformation: () => 'General configuration for OpenCV 0.0.3 =====' };
```
```js
// stub D: never ready
self.cv = {};
```

| Case | `vendor/opencv.js` | Message | Expected reply |
|---|---|---|---|
| A | stub A | `{cmd:'init'}` | `{status:'ready', ms:<integer 20..500>, version:'0.0.1'}` |
| B | stub B | `{cmd:'init'}` | `{status:'ready', ms:<integer 20..500>, version:'0.0.2'}` |
| C | stub C | `{cmd:'init'}` | `{status:'ready', ms:<integer 0..200>, version:'0.0.3'}` |
| D | stub D | `{cmd:'init', timeoutMs:300}` | `{status:'error', ms:<integer 300..800>, version:null, error:'timeout'}` |
| E | file missing | `{cmd:'init'}` | `{status:'error', ms:<integer>, version:null, error:'script load failed'}` |
| F | any | `{cmd:'init', timeoutMs:0}` | `{status:'error', ms:<integer>, version:null, error:'bad timeout'}` |
| G | the real 5.1.0 candidate | `{cmd:'init'}` | `{status:'ready', ms:<integer>, version:'5.1.0'}` if `getBuildInformation()` reports that format (**unconfirmed**; otherwise `'unknown'`) |

Each case needs a fresh worker, because the worker keeps one load result. Stub timing bounds are loose guesses, not measurements.

## How Forge could verify it

Using the existing Python server plus headless Chrome approach (the old harness lives outside the repo, may be gone after a reboot, and does not load this file today):

1. Serve a temporary folder on `127.0.0.1` only (for example with [example 02](../02-local-static-server/README.md)) holding this worker and one stub at a time as `vendor/opencv.js`.
2. A small page script creates `new Worker('worker-opencv-loader.js')`, posts the message, and records the reply and any worker error. This page script is new and itself untested.
3. Compare each reply with the table; check from the browser's request log that nothing left the loopback address.

Command form (**requires Natty's approval to run**; not run in this task):

```
python3 -I driver.py --phases main --chrome "<Chrome path>" --out-dir <results-dir>
```

`driver.py` and its options come from the old harness and would need adapting. Record command and output under `docs/status/`.

## Known gaps

- Real OpenCV.js was never run through this file; shapes B to D and the factory shape are untested.
- The version regexp assumes a build-information format that was not confirmed.
- No CSP was applied. Under ADR-0002's strict worker policy the real file may fail (`EvalError`), which this loader would report as `'init failed'` or `'timeout'`.
- Needs a cipher-review pass before it counts as done (it loads a script).
