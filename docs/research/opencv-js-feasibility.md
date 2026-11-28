# Research note: can OpenCV.js 5.1.0 run in a Web Worker for ScamShield?

Author: Quill (documentation). Date: 2026-11-21.

> **Status labels in this note.** Everything below is **Tested** at most, and several results are incomplete or failed. Nothing is **Verified**. This note supports **no privacy claim**: "images stay on the device" is still only a design goal (see [CLAUDE.md](../../CLAUDE.md)). Verdicts (PASS / REVIEW / FAIL / ERROR) are copied exactly as Forge recorded them. A cipher-review finding is a review opinion, not a test result, and is marked as such.

## 1. Question

ADR-0001 (Accepted) says OpenCV.js runs in a dedicated Web Worker, and lists an open question: does the chosen OpenCV.js file load in a classic worker via `importScripts`, and does it expose a working QR decoder? It also asks for a practical way to check that every `cv.Mat` (OpenCV's image object) is released. This note records how those questions were explored and what was found.

Candidate file: `https://docs.opencv.org/5.1.0/opencv.js`.

## 2. Method

All work used a **throwaway test harness** that lives outside the repository (in a temporary folder, which may be cleared on reboot). It is not ScamShield. Forge recorded the runs in [the feasibility evidence file](../status/2026-11-21-opencv-feasibility-evidence.md). Only file hashes of the raw outputs are kept in the repo.

### 2.1 Getting the file

- One HEAD request, then a single GET of the file above.
- SHA-256 recorded at download and recomputed later: `efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64`. Size 15,855,937 bytes (matches `content-length`).
- No official checksum or signature was found to compare against. The hash only pins what we downloaded. It is not proof the file is genuine.
- The harness server refuses to start if the file's hash or size differs.

### 2.2 Static inspection (cipher-review, read-only)

cipher-review searched the file with targeted text searches and ran nothing. This is **review, not test evidence**. See the draft review (security review retained privately) and the follow-up review (security review retained privately) (the follow-up may still be in progress when you read this).

### 2.3 Test images (fixtures)

- Two synthetic QR images were made with a small Swift program using Apple's Core Image QR generator (level M, scale 8, quiet zone 4).
- Each was decoded again by Apple's own detector (`CIDetector`) as an independent check. Both matched.
  - `qr_benign.png`: payload `https://example.test/verify`
  - `qr_hostile.png`: payload `<img src="/xss-probe">` (a fictional probe string, used to check that decoded text is shown as plain text)
- All names and domains are fictional. No real screenshots or personal data.
- The first Swift compile attempt failed with a standard-library error and succeeded when pointed at the macOS 15.2 SDK (Swift 6.0.3). The exact compile commands were not saved.

### 2.4 Worker start-up and QR decode

The harness page started a classic worker (`importScripts` of the file) in headless Chrome 157.0.8103.79 on macOS 26.3 (arm64), then ran tests T1 to T5:

- T1: initialize, record load time and heap size.
- T2: grayscale and edge-detect a synthetic shape.
- T3 and T4: decode the benign and hostile QR images and show the result with `textContent` only, checking that no page elements were created.
- T5: feed blank, black, noise and half-QR images and check that nothing decodes by accident.

### 2.5 Memory and disposal tests (T6a, T6b, T6c)

- **T6a (tracker):** a wrapper counted every `Mat` created and deleted across 1,050 runs, including runs that threw errors deliberately.
- **T6b (heap plateau):** after warm-up, 10 batches of 100 runs; record the WASM heap size after each batch.
- **T6c (planted leak):** deliberately leak 20 Mats of 1 MiB each (plus one 1 KiB leak) and check whether the tracker and the heap notice.

## 3. Findings

### 3.1 Artifact acquisition

**Observed**
- HTTP 200 from docs.opencv.org (served via Cloudflare); `last-modified` 2026-11-06.
- At runtime the file reported itself as OpenCV 5.1.0, built 2026-11-06T06:19:58Z on a Linux host, target "Emscripten".

**Interpretation**
- It is accurate to say: "a file served from docs.opencv.org that reports itself as 5.1.0." It is **not** established that it is an official, authentic build. cipher-review (a review, not a test) found:
  - The JavaScript glue code is old-style Emscripten, but OpenCV 5.1.0's own build files expect a much newer toolchain (Emscripten 3.1.54 or 4.0.20 and later). This is unexplained (finding F2, rated High for the provenance claim).
  - There is no integrity or authenticity anchor (F3, High).

**Unresolved**
- Which toolchain produced the file, and whether it is authentic. Options named by cipher-review: a maintainer statement, our own rebuild from the 5.1.0 tag, or an independent second copy with a matching hash.

### 3.2 Static inspection (review, not test)

**Observed (cipher-review)**
- Four sites in the file build code from strings with `new Function`. No `eval(` was found (F1, Info). All four are in Emscripten's "embind" glue, not in OpenCV's image algorithms.
- The loader code contains `fetch(` and XHR; whether they run when the WebAssembly is embedded as data is untested (F7, Low).

### 3.3 Fixtures

**Observed**: both QR images were created and both matched the independent Core Image decoder.

### 3.4 Worker initialization and QR decode (no CSP)

Latest run of this phase: `20261121T224055Z`, harness revision 3. Verdict as emitted: **REVIEW** (12 pass, 1 review). An earlier run of the same phase (`20261121T222326Z`) ended **FAIL**. See 3.5 for why.

**Observed (run `20261121T224055Z`)**
- T1 pass: the worker initialized in 173 ms (162 ms in the earlier run). Start-up used the `cv.then(callback)` ready path.
- T2 pass: the grayscale and edge results matched expectations for the synthetic shape.
- T3 pass: decoded `https://example.test/verify` exactly. Shown with `textContent`; 0 child elements created.
- T4 pass: decoded `<img src="/xss-probe">` exactly, shown as inert text; 0 elements created.
- T5 pass: blank, black, two noise images and a half QR all decoded to an empty string.
- The only REVIEW item is N1, the network check, caused by background Chrome attempts that failed or were blocked (see [network-monitoring-method.md](network-monitoring-method.md)). It is not a pass for the network question.

**Interpretation**
- On this one machine, in headless Chrome 157 with no CSP, OpenCV.js 5.1.0 can load in a classic worker, and its `QRCodeDetector` decoded two synthetic images. This answers the ADR-0001 open question about `importScripts` and QR support only for that setup.

**Unresolved**
- Other browsers, other machines, non-headless Chrome, real photos or screenshots, and larger images were not tested.
- Behaviour under a strict CSP is a separate result: see [csp-and-web-workers.md](csp-and-web-workers.md). Under the candidate CSP, initialization failed.

### 3.5 Memory and disposal

**Observed**
- T6a **pass**: 1,050 iterations, 6,195 Mats tracked, 0 left undeleted, including 210 runs that threw errors on purpose.
- T6b **pass** (revision 3): the WASM heap was exactly 134,217,728 bytes (128 MiB) in every batch; growth after warm-up was 0 bytes. The harness's own text says this is "ALLOCATION PLATEAU only ... NOT proof of no leak."
- T6c **pass** (revision 3): the tracker flagged all 20 planted 1 MiB leaks and the 1 KiB leak. **The heap did not grow at all** (growth 0 bytes).

**The planted-leak lesson.** In the first main run (`20261121T222326Z`) the T6c test required the heap to grow after the planted leaks. It did not grow, because the 128 MiB starting heap absorbed the 20 MiB of leaks. T6c therefore **failed**, T6b was marked **error** (invalidated because its control failed), and the overall verdict was **FAIL**. The lesson: **a stable WASM heap does not mean there is no leak.** A leak of 20 MiB was invisible to the heap measure. The tracker (counting creates and deletes) saw it; the heap size did not.

In revision 3 the harness author split the memory tests into T6a/T6b/T6c and made T6c pass on tracker detection. That test change was made after a failure, by the harness author, and the record shows no second-party review of it. Treat the T6b and T6c passes accordingly. The failed run is kept as recorded.

**Interpretation**
- T6a shows that the reference pipeline in the harness deletes every Mat it tracks, including on error paths. T6c shows the tracker can see leaks. T6b adds little leak discrimination on its own.
- This is a partial answer to the ADR-0001 "Mat cleanup check" open question: a tracking wrapper works in the harness. It has not been applied to ScamShield code, which does not exist yet.

**Unresolved**
- Whether the tracker approach should be the project's required method (ADR-0001 leaves this to Vera and Forge).
- The allocator usage metric was not available on the module, so heap internals were not observed.

## 4. Limitations

- One machine, one browser (Chrome 157.0.8103.79 headless, macOS 26.3 arm64). No Firefox, Safari, other OS or CPU.
- The harness was written and run in the same session. Runs were not independently re-run, and the harness has not been independently reviewed.
- The harness changed between runs. Hashes of earlier revisions were not kept.
- Exact driver commands and compile commands were not saved. Chrome command lines are in each run's `summary.json`.
- Raw files are in a temporary folder. Only their SHA-256 hashes are in the repo.
- Only synthetic data was used.
- No privacy claim is supported by any of this.

## 5. Sources

Checked 2026-11-21. Raw copies were kept locally and are not in the repo.

| Title | URL | Version | Date checked |
|---|---|---|---|
| OpenCV.js file under test | https://docs.opencv.org/5.1.0/opencv.js | 5.1.0 (self-reported) | 2026-11-21 |
| OpenCV `platforms/js/build_js.py` | https://raw.githubusercontent.com/opencv/opencv/5.1.0/platforms/js/build_js.py | tag 5.1.0 | 2026-11-21 |
| OpenCV `modules/js/CMakeLists.txt` | https://raw.githubusercontent.com/opencv/opencv/5.1.0/modules/js/CMakeLists.txt | tag 5.1.0 | 2026-11-21 |
| OpenCV `platforms/js/opencv_js.config.py` (QR exposure) | https://raw.githubusercontent.com/opencv/opencv/5.x/platforms/js/opencv_js.config.py | branch 5.x (not the tag) | 2026-11-21 |

The 5.x copy of the config was used, not the 5.1.0 tag, so QR exposure at the tag is not confirmed by that source.

## 6. Evidence and related files

- Forge evidence: [2026-11-21-opencv-feasibility-evidence.md](../status/2026-11-21-opencv-feasibility-evidence.md)
- Process observations: [2026-11-21-process-findings.md](../status/2026-11-21-process-findings.md)
- cipher-review (review, not test): draft review (security review retained privately), follow-up (security review retained privately)
- Decisions: [ADR-0001](../adr/0001-scamshield-mvp-architecture.md) (Accepted), [ADR-0002](../adr/0002-opencv-js-csp-strategy.md) (Proposed)
- Related notes: [csp-and-web-workers.md](csp-and-web-workers.md), [network-monitoring-method.md](network-monitoring-method.md)
