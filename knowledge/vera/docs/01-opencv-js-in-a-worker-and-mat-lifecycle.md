# Note 01: OpenCV.js in a worker, and the Mat lifecycle

Owner: Vera. Date: 2026-11-21. Status: **Unverified** (see the README for what that means). Source IDs (V1 and so on) are in [sources.md](../sources.md). "Our runs" means Forge's recorded runs in [the evidence file](../../../docs/status/2026-11-21-opencv-feasibility-evidence.md): one machine, headless Chrome 157, a throwaway harness, no CSP.

## 1. Loading in a classic worker

- The official tutorial loads `opencv.js` with a script tag and waits for `Module.onRuntimeInitialized` (V1). It says nothing about workers.
- In our runs, a classic worker called `importScripts` on the file and OpenCV.js 5.1.0 initialized in about 162 to 173 ms (V6; T1). This answers the ADR-0001 open question for that one setup only.
- Readiness path actually taken (T1, `readinessPathTaken`): `self.cv` was a thenable, and `cv.then(callback)` fired. The callback's result also had a `then`, so the harness deleted `then` from it before resolving. Without that step, resolving a promise with a thenable that resolves to itself can loop. V1 also says `cv` may be promise-typed. The other two shapes (a factory function, a plain object) are handled in the examples but were never taken in our runs: **untested**.
- The harness also polled until `new cv.Mat()` worked before using anything.
- The file path passed to `importScripts` must be a local, bundled file (CLAUDE.md, ADR-0001). No such file is in the repo yet. Whether the 15.86 MB candidate is acceptable is ADR-0002's open question.

## 2. Mat allocation and deletion

- A `cv.Mat` lives in WebAssembly memory, outside the JavaScript garbage collector. You must call `.delete()` yourself. The same applies to `cv.MatVector`, `cv.QRCodeDetector` and every Mat you get back from a vector (V2; ADR-0001).
- Rule for ScamShield: create objects, then delete them in `finally`, so the error paths clean up too (ADR-0001, DECIDED).
- A `cv.Size` is a plain JS object and needed no delete in our runs.

## 3. The tracker pattern

Wrap every creation in `track(obj)`; call `disposeAll()` in `finally`. `disposeAll()` calls `delete()` on anything not already deleted, and `isDeleted()` can audit afterwards. In our runs (T6a) 1,050 iterations created 6,195 tracked objects with 0 left undeleted, including 210 runs that threw on purpose (real OpenCV errors and injected errors). Both examples in this folder use this pattern.

Limits: it only sees objects we pass to `track`. It cannot see objects OpenCV creates internally. A Mat created but never passed to `track` would not be noticed. Whether this becomes the project's required leak check is left to Vera and Forge (ADR-0001 checkpoint 3).

## 4. A stable heap does not prove there is no leak

In our runs the WASM heap stayed exactly 128 MiB (134,217,728 bytes) through 1,000 measured iterations (T6b). That sounds reassuring, but in the planted-leak test (T6c) we deliberately leaked 20 Mats of 1 MiB each, and the heap did not grow at all. The 128 MiB starting heap simply had room. The tracker flagged all 20 leaks; the heap size saw none. In the first run the test demanded heap growth and failed for that reason (run `20261121T222326Z`); the gate was removed afterwards by the harness author, with no second-party review recorded. Lesson: count creates and deletes. Treat heap size as a hint, never as evidence.

## 5. CSP caveat

Under the candidate strict CSP (`script-src 'self' 'wasm-unsafe-eval'`) OpenCV.js initialization threw `EvalError` (run `20261121T224448Z`). Inspection by cipher-review found `new Function` in the embind glue. So code in this folder assumes a worker whose own response headers allow what OpenCV.js needs, which is **not decided**: [ADR-0002](../../../docs/adr/0002-opencv-js-csp-strategy.md) is Proposed. Nothing in this note changes any CSP.

## 6. Not established

Other browsers or machines; large or real photos; whether the artifact is authentic; behavior of the examples here (never executed).
