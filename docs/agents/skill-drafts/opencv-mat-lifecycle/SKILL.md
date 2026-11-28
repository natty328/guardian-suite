---
name: opencv-mat-lifecycle
description: Use when writing, reviewing, or testing OpenCV.js code that creates cv.Mat objects, or when checking that OpenCV runs only inside a Web Worker and frees all memory.
---

<!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->

# OpenCV.js Mat lifecycle (worker, cleanup, tracking)

OpenCV.js objects live in WebAssembly memory. JavaScript garbage collection does not free them. Each one must be freed by hand.

## Rules (ADR-0001, Accepted)
1. OpenCV.js runs only in a dedicated Web Worker. The page never loads it.
2. Every `cv.Mat` (also `MatVector`, `QRCodeDetector`, and similar objects) is released with `.delete()` inside `try/finally`, including error paths and early returns.
3. Previews come from real pipeline output returned from the worker as image data (for example `ImageData` or a transferred buffer). Never imitation or CSS effects.
4. Do not assume the OpenCV.js file loads in a classic worker with `importScripts` for any other build. Check each artifact.

## Pattern (untested sketch)
```js
// untested
const tracker = makeTracker();          // test-only wrapper counts create/delete
let src, gray;
try {
  src = tracker.track(cv.matFromImageData(imageData));
  gray = tracker.track(new cv.Mat());
  cv.cvtColor(src, gray, cv.COLOR_RGBA2GRAY);
  // ... work, build the result as plain data ...
} finally {
  if (gray) gray.delete();
  if (src) src.delete();
}
```

## Tracker pattern
- A test-only wrapper records every created Mat and every `.delete()`. At the end of a run, created minus deleted must be 0.
- Run it on the success path and on forced-error paths (bad image, thrown error midway, timeout).
- Keep the wrapper out of production code, or make it a no-op there.

## Planted-leak lesson
In the feasibility run, a planted-leak test expected the heap to grow, and it did not. The first run FAILED. A stable heap did not mean no leak, because the allocator can reuse memory. The tests were redesigned and the rerun ended REVIEW. Lesson: prove a leak detector can catch a deliberately planted leak before trusting a clean result. Do not rely on heap size alone. Read the recorded evidence, do not restate it from memory.

## Checklist
- [ ] OpenCV is loaded only in the worker.
- [ ] Each Mat has a `.delete()` in `finally`.
- [ ] Error-path test exists.
- [ ] The detector was shown to catch a planted leak.
- [ ] Previews are real worker output.

## Inputs and outputs
- In: pipeline code, or a test plan.
- Out: checklist result. Forge records command and real output in docs/status/ (evidence-recording).

## Links
- ADR-0001 "Temporary data handling" and checkpoint 3 (Mat cleanup check is still an OPEN QUESTION)
- docs/status/2026-11-21-opencv-feasibility-evidence.md, docs/research/opencv-js-feasibility.md
- knowledge/vera/, knowledge/forge/, knowledge/atlas/
