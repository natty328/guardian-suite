# Example 02: Mat tracker with a planted-leak control

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. The expected output below was derived by hand from the code, not by running it.

## What it shows

[mat-tracker.js](mat-tracker.js) demonstrates the test pattern behind skill draft `opencv-mat-lifecycle` ([note 01 of vision](../../../vera/docs/01-opencv-js-in-a-worker-and-mat-lifecycle.md), section 3 and 4):

- `track()` puts every created object in a **live set**; `disposeAll()` in `finally` deletes them, so success and error paths clean up.
- A **planted-leak control**: the same work with the cleanup removed. A leak detector must flag it. If it does not, the detector is not trustworthy.
- Why count creates and deletes, not heap size: in the old harness a planted leak of 20 x 1 MiB did not move a 128 MiB WASM heap at all (T6c in the [evidence](../../../../docs/status/2026-11-21-opencv-feasibility-evidence.md)). The fake stub reproduces the idea with a constant heap number.

## Inputs

No files. A fake `cv` object (a `Mat` class that only counts creates and deletes) is defined in the script. There is **no OpenCV and no real memory**: the stub shows the pattern, not real OpenCV behavior. The heap value is a constant standing in for the real 128 MiB (134,217,728 bytes) observed in T6b.

## Exact expected console output

```
good op x10: created=30 deleted=30 live=0
error-path op x5: created=10 deleted=10 live=0
planted leak x20: created=20 deleted=0 live=20
heap bytes before=134217728 after=134217728 growth=0
heap-size check detected leak: no
tracker check detected leak: yes
self-check: OK
```

Exit code 0. If the tracker missed the leak or the good paths left objects live, the last line would be `self-check: NOT OK` with exit code 1.

## Command (requires Natty's approval to run)

This project runs JavaScript examples in **headless Chrome through the existing Python + Chrome method** (Natty chose no Node; see [note 02](../../docs/02-network-monitoring-method.md)). The planned path:

1. A minimal local page (not written yet) loads `mat-tracker.js` with a script tag from the loopback server and shows the console lines as the result.
2. Headless Chrome opens that page and the output is captured, using the same driver approach as the other harness runs.
3. Compare the captured lines to the expected output above.

`mat-tracker.js` has been edited so it should run in a browser: the header now describes the headless Chrome method, and `process.exitCode` is guarded with `typeof process !== "undefined"`. The result is also exposed as `window.__matTrackerResult = { ok, exitCode }` so the page or driver can read it. The console output lines are unchanged. This edit has not been tested in Chrome.

Running this needs Natty's approval. Nothing was run, and the local page and driver step do not exist yet.

## Known gaps

- The stub proves nothing about OpenCV. Real objects (`MatVector`, `QRCodeDetector`, Mats returned from vectors) must also be tracked, and untracked creations are invisible to this pattern.
- Whether this becomes the project's required leak check is undecided (ADR-0001 checkpoint 3 is still open).
- Written by Forge, so the test itself needs independent review before anything is called verified.
