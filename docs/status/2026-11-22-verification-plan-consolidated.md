# Consolidated verification plan (Forge)

**PLAN — NOT EXECUTED; awaiting Natty's approval.**

Nothing in this file was run. No test, server, browser or script was started while writing it. Every "expected" value below is a prediction written from the documents and code I read, not an observation. This plan is not evidence and verifies nothing.

- Author: Forge
- Date written: 2026-11-22
- Branch: feat/mvp-core (uncommitted)
- Based on:
  - `docs/status/2026-11-22-opencv-local-smoke-test.md` and `tests/opencv_local_smoke.py` (previous smoke checks)
  - `docs/status/2026-11-21-mvp-ui-storage-verification.md` and `tests/mvp_ui_storage_check.py`
  - `docs/status/2026-11-22-security-review-extraction-pipeline.md` (findings 1-10)
  - `docs/status/2026-11-22-security-re-review-extraction-fixes.md` (N1-N5, A1-A3)
  - `docs/status/2026-11-22-security-review-adr0002-opus-architecture.md` (H1-H2, M1-M5, L1-L4, tests A-H)
  - `docs/adr/0002-opencv-js-csp-strategy.md` (tests 1-13)
- Code state under test: the latest round has **not** been tested or reviewed by cipher-review.
  - Vera: N2 code allow-list and own-property lookups in the extraction code; N3 worker reuse only when the page requested the cancel; corrected size-limit docs.
  - Sage: own-property lookups in `messages.js` and `render.js`; new `UNKNOWN` and `PROCESSING_FAILED` messages; updated `DECODE_FAILED` hint.
- Security review text in the Opus file is "Security review by cipher-review, not test evidence." This plan turns its requests into tests; it does not treat its findings as results.

## 0. Rules for the run

1. Run **once**. One attempt per test, no reruns to get a different result. If the harness itself crashes, report that as INCONCLUSIVE and ask Natty before any rerun.
2. **No threshold relaxation.** Every PASS/FAIL criterion below is fixed before the run. I will not loosen, skip or delete a check to get a pass. If a criterion turns out to be wrong, I report it as a test defect and the check stays INCONCLUSIVE until Natty approves a change.
3. **Failures are reported, not fixed.** I change no file in `public/`, `scripts/`, `netlify.toml` or `docs/adr/`. A FAIL goes back to the owner through Orion with reproduction steps.
4. Results use only: PASS, FAIL, INCONCLUSIVE (test could not decide), REVIEW (observation that needs a human or an owner decision), NOT RUN. A skipped or unrunnable test is listed as NOT RUN with the reason.
5. Synthetic fixtures only. No real screenshots, names or domains. Test domains use `example.test`. Loopback only.
6. No installs and no new dependencies in Tier 1. Python standard library only, as in the earlier scripts.
7. Tests do not contact external services. Chrome is launched with the same flags as the earlier runs (`--no-proxy-server`, `--host-resolver-rules="MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"`, background networking off, fresh profile).
8. Each test records: commit (or "uncommitted" plus SHA-256 of the changed files), OS, Chrome version from `Browser.getVersion`, Python version, cache state (fresh profile), online/offline state, fixture hashes.
9. Evidence goes in `docs/status/<date>-<topic>.md` with real output pasted in, not summarized.
10. I cannot verify my own test code. A PASS shows the app behaved as the test expected; it does not prove the test is correct.
11. Cleanup: only temporary files and processes I created. A `ps` check at the end, as in the earlier scripts.

### Decisions needed before Tier 1 can start (see section 4 for the full list)

- Approval to **write new test scripts** under `tests/` (my scope) and to **run** them.
- Approval for the specific **rewrites of existing checks** (C1, C3, C5a, C8 regex). Rule: "never weaken a test without Natty's approval". I believe these are corrections, not weakening, but it is Natty's call. To keep the original evidence intact, I propose leaving `tests/opencv_local_smoke.py` untouched and writing the changed checks in a **new** file.

### Common environment (Tier 1)

- Chrome: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` (the earlier runs used Chrome 157 and 158 headless; the version will be recorded again).
- Python: `/opt/homebrew/bin/python3`, run with `-I`. Server: existing `scripts/dev-server.py` on 127.0.0.1, started and stopped by the script. It sends **no security headers**, so Tier 1 is explicitly **not** a CSP test and **not** the privacy verification.
- Other browsers: Safari is installed on this Mac; Firefox is not in `/Applications` (I did not search elsewhere). Neither is automated. Tier 1 is Chrome only.

### How worker misbehavior is simulated without editing `public/`

Several tests need a worker that lies to the page (wrong codes, wrong ids, floods, malformed results). I will not edit `public/js/extraction/opencv-worker.js`.

- **Method (primary):** the harness uses CDP `Fetch.enable` on the page and `Fetch.fulfillRequest` to answer the request for `/js/extraction/opencv-worker.js` with a **test-only worker script** stored under `tests/fixtures/` (new files, my scope). The page code is unchanged and still does `new Worker(new URL('./opencv-worker.js', import.meta.url))`; only the bytes the browser receives differ. The test-only script speaks the same message protocol (`ready`, `progress`, `result`, `error`) and misbehaves in a mode chosen by the harness (the mode is switched between tests; each test disposes the old worker first and disables the cache with `Network.setCacheDisabled`).
- **Method (secondary, for the real worker):** drive the real `opencv-worker.js` directly with crafted messages from a page-created worker, as C6c did.
- **Method (page-side only):** call exported functions directly in the page (`parseImageSize`, `PIPELINE_CONSTANTS`, `describeIssue`, `renderProcessingSteps`) with crafted inputs.
- **What this can prove:** how the **page** (`extraction/index.js`, `app.js`, `messages.js`, `render.js`) reacts to a worker that sends bad data, at the message-protocol level; and how the real worker reacts to crafted requests.
- **What it cannot prove:**
  - what a real hostile `opencv.js` would do (the substitute worker only does what I script);
  - that the real worker file itself is unchanged (I record its SHA-256 before the run, but the substituted run does not execute it);
  - anything about CSP, network egress, storage reach or Wasm-level behavior;
  - that the protocol assumptions in my substitute match every message the real worker sends (I read them from the code; a mismatch makes the test INCONCLUSIVE, not PASS).
  - CDP interception is a test mechanism: Chrome may treat a worker script fulfilled by `Fetch` slightly differently from one served by a server. The substituted worker's `ready` handshake is verified first (T1-C07 precondition); if the app never receives `ready`, every substituted test is INCONCLUSIVE.

### Fixtures (Tier 1, all synthetic)

- Existing, hash-checked: `tests/fixtures/qr_benign.png` (payload `https://example.test/verify`), `tests/fixtures/qr_hostile.png` (payload `<img src="/xss-probe">`).
- Generated by the script with the standard library (as before): low/high-contrast PNGs, tiny PNGs, `huge_4000x3000.png`, `corrupt_idat.png`, `truncated.png`, `not_an_image.png`.
- New, generated by hand-assembling bytes (no encoder needed for header-only cases):
  - PNG with IHDR over the pixel cap (for example 20000 x 20000) and a tiny or empty body;
  - JPEG skeleton (SOI, APPn padding, SOF0 with chosen dimensions, EOI);
  - JPEG with 600 KB of APP2 padding before the SOF (over the 512 KB read limit), and one with a 300 KB APP2 then SOF (inside the limit);
  - WebP RIFF containers with `VP8 `, `VP8L` and `VP8X` headers, including `VP8X` with a small canvas field and a `VP8L` chunk whose own header claims larger dimensions;
  - truncated copies of each of the above;
  - a seeded pseudo-random mutation set (fixed seed, recorded) of those headers.
- Limitation (stated up front): without an image encoder I may be unable to build a **decodable** file whose header disagrees with its body (the N1 mismatch case). Where only header-level bytes exist, the page-side parser is tested exactly, but the browser decode path is observed only if Chrome accepts the file. Those sub-cases are INCONCLUSIVE if I cannot build a valid body; I will not claim the N1 guard was exercised in that case.

---

## 1. Tier 1: local, 127.0.0.1, existing Python + Chrome, no CSP, no installs

Can run as soon as Natty approves. Runtime figures are **estimates**, not measurements. (The earlier evidence files do not record total run time. They record per-step figures such as init about 240-310 ms per fresh worker and the 35 s watchdog.) With terminate-after-result, every scan now pays a fresh worker init, so scans are slower than before.

Estimated Tier 1 total: about 15-25 minutes of wall time, of which the 35 s init watchdog and the processing-timeout tests are the longest single items.

### Group A: previous smoke checks, adjusted for terminate-after-result

Source: `tests/opencv_local_smoke.py` (run 2026-11-22: 29 PASS, 2 INCONCLUSIVE, 1 FAIL that was a test defect, 3 REVIEW; see the evidence file). The code now terminates the worker after every result. Expected carry-over: same pass criteria unless noted. Differences from the old criteria are the only changes.

| ID | Old ID | Purpose | Finding ref | Change from the old check | Expected | PASS / FAIL | INCONCLUSIVE if | Est. |
|---|---|---|---|---|---|---|---|---|
| T1-A01 | P1 | Phase 1: page load makes no worker and no OpenCV request | privacy phase 1 (observation only) | none | 0 worker entries, requests all `127.0.0.1` | PASS: 0 workers created and every request local. FAIL: otherwise | CDP events missing | 5 s |
| T1-A02 | C1 | Init and readiness, first scan, benign QR | smoke C1 | **REWRITE.** Add: exactly one `terminate` follows the first result; capabilities `qr` and `clahe` true | `ready` with `{qr:true, clahe:true}`; status `partial`; one terminate after the result | PASS: status `partial`, `ready` seen, caps true, exactly one terminate after result. FAIL: no `ready`, status `failed`, or no terminate | probe worker times out (25 s) | 15 s |
| T1-A03 | C2 | Real QR decode via the UI, benign and hostile payload, plus server-log check for `/xss-probe` | smoke C2 | none | one QR value shown, equals payload, no `<img>` in results, no `src` containing `xss-probe`, no request for it, outline drawn | PASS: all 9 conditions per fixture. FAIL: any condition false | scan not finished in 60 s | 30 s |
| T1-A04 | C3 | Conditional preprocessing on 9 images vs rules re-implemented in Python from the docs | smoke C3 | **REWRITE.** Per-image checks unchanged. Replace the stale "no dispose between" worker-count line with: creates equals scans, terminates equals scans | steps match prediction; page-measured range/spread equal Python values | PASS: every image matches (all issues lists empty) and creates = terminates = 9. FAIL: any issue | worker init times out | 40 s |
| T1-A05 | C4a | Abort mid-processing through `AbortSignal` | smoke C4a, N3, finding 5 | none to the criteria; also record whether the worker was reused (expected yes: page requested the cancel) | status `failed`, code `CANCELLED`; follow-up scan works | PASS: as in the old check. FAIL: not `CANCELLED`, or follow-up fails. | abort never fired (processing finished first) | 15 s |
| T1-A06 | C4b, C4c, C4d | Abort before call; abort 30 ms in; `disposeExtraction()` mid-run | smoke C4 | none | `CANCELLED`; 0 workers when pre-aborted; terminate on dispose | as old | run finished before abort/dispose fired | 25 s |
| T1-A07 | C4e | Processing timeout via public option `timeoutMs=10`, then fresh-worker follow-up | smoke C4e | none | `TIMEOUT`, terminate, next scan works | as old | scan finished inside 10 ms | 15 s |
| T1-A08 | C4f | UI "Clear current scan" during init and during processing | smoke C4f | **REWRITE the `process` trigger** (it lost a race last time and was INCONCLUSIVE): click on the first worker `progress` event via the worker log hook instead of polling for the `process` post | UI back to empty, Save disabled, `aria-busy` false, worker terminated | PASS: all 8 conditions. FAIL: any false | worker produced a result before the click took effect | 20 s |
| T1-A09 | C5a | Heap trend. **REWRITE.** The app no longer keeps a worker between scans, so "heap of the alive worker after each scan" has no worker to read. New method: drive one **test-created** long-lived real worker with 8 `process` messages for the 2400x1600 fixture (as C6c drives it) and read `cv.HEAPU8.length` after each | the old purpose (cleanup in `finally` does not leak) is kept; the app-level reuse is not tested here | heap plateaus from scan 3 on | PASS: equal heap size from scan 3 to 8. FAIL: strictly growing from scan 3. REVIEW: neither | heap not readable via CDP (no `cv.HEAPU8`) | 40 s |
| T1-A10 | C5b | Heap across 4 cancelled scans (observational) | smoke C5b, finding 6 | Now meaningful: cooperative cancel should reuse the worker, so heap carry-over is visible | REVIEW with numbers | Always REVIEW (observation) | n/a | 30 s |
| T1-A11 | C6a | Corrupt, truncated, not-an-image files via API and UI | smoke C6a, finding 3 | Expected hint text now from Sage's updated `DECODE_FAILED` message; title text unchanged ("could not be opened as an image") | `DECODE_FAILED`, Save disabled, message shown | PASS: as old. FAIL: another code, or message missing | n/a | 15 s |
| T1-A12 | C6b, C6b-ui, C6b-recover | Missing `opencv.js` (CDP block) gives `ASSET_LOAD_FAILED`; UI message; recovery after the block is removed | smoke C6b | none | `ASSET_LOAD_FAILED`; next scan works | as old; the UI wording stays REVIEW | request not intercepted | 20 s |
| T1-A13 | C6c | Crafted messages to the **real** worker (width 0, length mismatch, 1x1, unknown step, huge blockSize, concurrent process) | smoke C6c, finding 8 | add cases: step ids `constructor`, `__proto__`, `toString` (finding N2, worker side) | validation errors are `PROCESSING_FAILED`; unknown ids do not throw or print function text; second concurrent process rejected | PASS: all as old and no id yields "function" or "undefined" text in returned step labels. FAIL: otherwise. INCONCLUSIVE stays for the "provoke an OpenCV exception" sub-check (could not be provoked last time) | worker never `ready` | 40 s |
| T1-A14 | C6d | 1x1 and 8x8 images | smoke C6d | none | `partial` or `failed`, no crash | as old | n/a | 10 s |
| T1-A15 | C4g | Init watchdog with `opencv.js` request held | smoke C4g | none | `TIMEOUT` at about 35 s, worker terminated | PASS: `TIMEOUT` between 34 and 40 s and terminate seen. FAIL: otherwise | request not held | 45 s |
| T1-A16 | C7a | Worker target gone after `disposeExtraction()` | smoke C7a | none | 0 worker targets after dispose | as old | n/a | 10 s |
| T1-A17 | C8 | Status integrity (benign, hostile, no-QR, corrupt) | smoke C8 | **REWRITE the regex.** The old pattern matched "Did not complete." and gave a false FAIL. New rule: fail only on (a) API status `complete`, (b) an `outcome-complete` element, (c) the exact phrase "All parts finished running", or (d) a positive claim `complete` not preceded by "not " or "did not " | no completion claim on any of the four inputs | PASS: no (a)-(d) hit on all four. FAIL: any hit | n/a. The test defect from last time is not hidden: the old FAIL stays in the old evidence | 40 s |
| T1-A18 | C7-net, C7-console | Observation of every request (page and worker sessions) and console errors for the whole Tier 1 batch | privacy (observation only) | none | only `127.0.0.1`, `blob:` of the same origin, and `data:` (embedded Wasm) | PASS: no non-loopback, non-`data:` request and no websocket. FAIL: otherwise. Console list is REVIEW. **This is not the privacy verification** (no CSP, loopback-only DNS rules, CDP-level view only) | CDP lost | 5 s |

### Group B: UI and storage regression

| ID | Purpose | Finding ref | Method | Fixtures | Expected | PASS / FAIL | INCONCLUSIVE if | Est. |
|---|---|---|---|---|---|---|---|---|
| T1-B01 | Re-run `tests/mvp_ui_storage_check.py` unchanged (checks C1-C9 and NET) against the current code. The earlier run used the extraction **stub**; the app now runs the real pipeline, so some outcomes may legitimately differ | UI/storage verification 2026-11-21; Sage's message and render changes | `python3 -I tests/mvp_ui_storage_check.py "<chrome>" <workdir> 8765` | the script's own generated tiny PNGs, text files, 10 MB boundary files | Same results as 2026-11-21 except where the stub is gone. Known carry-over: C1-fav REVIEW (favicon 404), C8b-tab REVIEW, C6a REVIEW (empty DB re-created after UI reset). C5-UI may change because Save is still disabled while status is `partial` | Per original IDs: PASS where the old run PASSed. A previously PASS check that now FAILs is reported as a regression with the exact output. Old REVIEWs stay REVIEW. No threshold change | the script hangs (it did once in a previous run; I report it, no rerun) | 5 min |
| T1-B02 | Persistence after a real scan. Version of C9 with the real worker: after upload, scan, result and worker termination, inspect IndexedDB (databases and record count), `localStorage`, `sessionStorage`, Cache Storage, service workers, cookies, and OPFS root (`navigator.storage.getDirectory()` entries) | `docs/storage/inventory.md`; M3 (observation only; hostile worker reach is T2-E) | page `ev` after a benign QR scan and after a failed scan | `qr_benign.png`, `corrupt_idat.png` | no IndexedDB database holds image/pixel/OCR data (an empty `scamshield` store is acceptable only if the inventory says so), `localStorage`/`sessionStorage` empty, Cache Storage `[]`, OPFS empty, no service worker | PASS: all empty or inventory-listed. FAIL: any unlisted entry. Records what was checked, not what a hostile worker could do | OPFS API unavailable in headless Chrome | 30 s |

### Group C: review findings 3-8 and N1-N4

Common precondition for every substituted-worker test (T1-C07 to T1-C18): the harness first serves the **benign** substitute worker (answers `init` with `ready` and returns a valid `result`) and checks that the page completes a scan. If that fails, all substituted tests are INCONCLUSIVE.

Common UI sweep ("no leak text"): after each test that renders to the UI, scan `#status`, `#results`, `#processing-steps` and all class attributes for the strings `undefined`, `NaN`, `[object`, `function `, `[native code]`, `Object` (as a whole word), and the class `notice-undefined`. Any hit is a FAIL for that test.

| ID | Purpose | Finding ref | Method | Fixtures | Expected | PASS / FAIL | INCONCLUSIVE if | Est. |
|---|---|---|---|---|---|---|---|---|
| T1-C01 | Header parser returns correct sizes for valid PNG, JPEG (SOF0, SOF2), WebP `VP8 `, `VP8L`, `VP8X` | finding 4, N1 (parser) | import `parseImageSize` in the page, call with hand-built byte arrays whose sizes I know | hand-assembled headers | exact `{width,height}` for each | PASS: all equal. FAIL: any differs, or throws | `parseImageSize` not exported or signature differs from my reading | 5 s |
| T1-C02 | Parser robustness: every prefix length of each header fixture, plus 2000 seeded mutations (fixed seed recorded) | finding 4, N1 | call the parser on each; record throws and return shapes | header fixtures | never throws; returns `null` or a plain size object with positive finite numbers | PASS: 0 throws and all returns valid shape. FAIL: any throw, NaN, zero or negative size | n/a | 10 s |
| T1-C03 | Over-cap header is rejected before decode and creates no worker | finding 4, N1 | `extractFromImage` with PNG/JPEG/WebP files whose header claims more than 50e6 pixels (for example 20000x20000), bodies tiny | over-cap files (header-only) | status `failed`, code `DECODE_FAILED` (or `FILE_TOO_LARGE` if the code maps it so; I read the mapping first and record it), 0 workers created, tab alive | PASS: failed with the documented code, 0 worker creates, page still responsive (`1+1` evaluates in under 2 s). FAIL: a worker is created, the call returns `partial`, or the tab hangs | the documented code cannot be determined from the code | 10 s |
| T1-C04 | JPEG with SOF beyond the 512 KB read limit is rejected; SOF inside the limit (large APP2 of 300 KB) is accepted by the parser | N4, finding 4 | parser call and `extractFromImage` through the UI; also record the user-facing text | 600 KB-APP2 and 300 KB-APP2 JPEG skeletons | beyond limit: `null` from the parser, `DECODE_FAILED`, UI shows Sage's updated hint (mentions size information near the start of the file). Inside the limit: parser returns the size | PASS: beyond-limit rejected with the hint text and inside-limit parsed. FAIL: either reversed | a skeleton JPEG is rejected by the browser before the header check matters (recorded, then the parser-level result alone decides the parser half) | 10 s |
| T1-C05 | Header and body mismatch (N1): small `VP8X` canvas with a larger bitstream; PNG IHDR small but IDAT claims more; JPEG SOF small | N1 | `extractFromImage` on files I can build; observe status, time, tab survival, memory is **not** measured | mismatched files (only those I can assemble) | observational: defined status in under 60 s, page alive, 0 leaked workers. I will **not** assert the guard bounds decode memory (N1 says it does not) | PASS: status is `failed` or `partial` within 60 s, tab alive, no unhandled exception. FAIL: hang, crash, or leaked worker. REVIEW: the browser decoded at the larger size (record what was observed) | no decodable mismatched body could be built (expected for some formats; each such sub-case is INCONCLUSIVE and listed) | 20 s |
| T1-C06 | Truncated input at several cut points (inside signature, inside IHDR/SOF/RIFF header, mid-body) | finding 3/4, N1 | API and UI | truncated copies | `DECODE_FAILED`, no worker, UI message with Save disabled | PASS: all cut points. FAIL: any other outcome or exception | n/a | 15 s |
| T1-C07 | Hostile worker **error codes**: `constructor`, `__proto__`, `toString`, `hasOwnProperty`, lower-case `decode_failed`, a 10,000-character code, a number, an object, missing | N2 (page and UI), finding 3 | substituted worker replies to `process` with `{type:'error', id, code, message}`; check the API error and the UI | none (benign QR image) | codes outside the allow-list do not pass through as-is: the API returns a known code (I read which, then record it), the UI shows the `UNKNOWN` or `PROCESSING_FAILED` message, no leak text, no class `notice-undefined`, code text clipped | PASS: every case ends `failed`, UI shows a defined message and nothing from the sweep list. FAIL: any leak text, a thrown exception from app code, or an unclipped long code | substituted worker handshake fails | 20 s |
| T1-C08 | Hostile **step ids and labels** in the real worker (`constructor`, `__proto__`) | N2 (worker side) | covered by the added cases in T1-A13 (real worker driven directly); cross-referenced here so the finding has a test | crafted plan | no function text, label `step` | see T1-A13 | see T1-A13 | (in A13) |
| T1-C09 | Hostile step ids in a **result** reaching the page (plan and applied lists with `constructor`, `__proto__`, over-long, non-string ids) | N2 (page and `render.js`) | substituted worker returns a valid result whose `preprocess.plan.steps`/`applied` contain those ids; render through the real UI | none | unknown ids dropped or labeled generically; rendered text has no `function Object() { [native code] }` | PASS: sweep clean and UI finished. FAIL: any hit | handshake fails | 15 s |
| T1-C10 | Message table lookups and new messages | Sage change | in the page: `describeIssue({code})` for `UNKNOWN`, `PROCESSING_FAILED`, `DECODE_FAILED` (updated hint), `constructor`, `__proto__`, `toString`, undefined, null, number; `own()` with the same keys | none | known codes return their text; hostile keys return the `UNKNOWN` message or documented fallback; no function values; titles never the text "undefined" | PASS: every result is a plain object with string `title` and `hint`. FAIL: any function, undefined, or "undefined" in a string | exports renamed from my reading | 5 s |
| T1-C11 | Worker-sent `CANCELLED` with **no** abort must terminate the worker (N3) | N3 | substituted worker answers `process` with `{type:'error', id, code:'CANCELLED'}` while no signal was aborted; read the worker log | none | call returns `failed`/`CANCELLED` or a defined failure, **one terminate** recorded, the next scan creates a **new** worker | PASS: terminate recorded and next scan has `create` count 1. FAIL: no terminate (worker reused) | the worker id is not guessable by the substitute (I read the id from the incoming `process` message, so this should work) | 15 s |
| T1-C12 | Real abort: worker **reused** (N3 positive case) | N3, finding 6 | real worker; abort via `AbortSignal` on the first progress event; then a second scan | `big_lowc_uneven_2400x1600.png`, `qr_benign.png` | `CANCELLED`; 0 terminates between the abort and the second scan; second scan creates 0 new workers | PASS: as expected. FAIL: terminate seen after a cooperative cancel (this would mean the reuse path is gone; I report it as a behavior difference, not necessarily a bug) | abort lost the race with the result (then no cancel happened) | 15 s |
| T1-C13 | Malformed **result** must not leave the UI stuck: `steps` not an array, `null` step elements, `plan` a string, `previews` not an array, `qr` missing | finding 3 | substituted worker returns each malformed result through the UI path | none | UI ends in a defined state: `aria-busy="false"`, status not "Processing", Save disabled, no unhandled exception from app code | PASS: all cases. FAIL: `aria-busy` stays true, or an uncaught exception from app code | handshake fails | 25 s |
| T1-C14 | Caps on QR items, QR value, previews, warnings | finding 3, `PIPELINE_CONSTANTS` | substituted worker returns 10,000 QR items, a 1 MB QR value, 50 previews, preview declared 20000x20000 with a small buffer, 1000 warnings | none | at most 1 QR item, value at most 4096 characters, at most 4 previews, each at most 1280 per side, total at most 4x1280x1280 pixels, at most 20 warnings; never the literal text "undefined" for a missing value | PASS: every cap holds on the returned API object and in the DOM. FAIL: any over-cap | handshake fails | 20 s |
| T1-C15 | Progress flooding | finding 3 (progress), re-review note on the count cap | substituted worker posts 100,000 `progress` messages with the correct id, then a valid `result`; harness measures main-thread stalls with a 50 ms interval timer and counts `onProgress` calls | none | `onProgress` is called at most 50 times per awaited reply; the longest stall stays under 2000 ms; the result is still accepted | PASS: all three fixed thresholds met. FAIL: any exceeded. REVIEW: result lost (record) | timer unreliable in headless | 20 s |
| T1-C16 | Aborted run must not return a result when the worker finishes inside the grace window | finding 5 | substituted worker answers `process` after 300 ms; abort at 100 ms | none | `failed`/`CANCELLED`, 0 previews returned | PASS: as expected. FAIL: `partial` with data | abort did not fire before the reply | 10 s |
| T1-C17 | Idle crashed session is evicted, not waited on for 60 s | finding 7 | substituted worker performs a cooperative cancel (so the session stays idle), then throws an uncaught error; run a second scan and time it | none | second scan creates a new worker and completes in under 10 s | PASS: new worker and under 10 s. FAIL: waits for the 60 s timeout or fails | the cooperative-cancel reuse path was not reached (then C12 decides) | 20 s |
| T1-C18 | Reply id gating: wrong id, id-less `result`, id-less `error` while waiting for `process`, then the correct reply | finding 8 | substituted worker sends the decoys first | none | decoys ignored; the correct reply completes the scan. (The `postMessage` DataCloneError half of finding 8 cannot be provoked from outside; see "Not testable in Tier 1".) | PASS: scan completes from the correct reply only. FAIL: a decoy is accepted | handshake fails | 10 s |
| T1-C19 | Terminate after result: no live worker after each scan (finding 6 normal path) | finding 6 | `Target.getTargets` after each of 5 sequential scans; worker log | `qr_benign.png` | 0 worker targets after each result; 5 creates and 5 terminates | PASS: as expected. FAIL: any live worker after a result | target list stale (re-read after 1 s; if still unstable, INCONCLUSIVE) | 15 s |
| T1-C20 | Stuck-state recovery in the UI after hostile cases | finding 3, `app.js` catch/finally | after each of T1-C07, C09, C13, C14, C15, C16: run a legit benign scan and press "Clear current scan" | `qr_benign.png` | the legit scan completes, Clear returns the UI to the empty state, `aria-busy` false, Save disabled | PASS: recovery after every hostile case. FAIL: any case leaves the UI unusable | the preceding hostile test was INCONCLUSIVE | 30 s |

### Group D: documentation vs constants

| ID | Purpose | Finding ref | Method | Fixtures | Expected | PASS / FAIL | INCONCLUSIVE if | Est. |
|---|---|---|---|---|---|---|---|---|
| T1-D01 | The corrected size-limit documentation matches the code constants | Vera change, N1 wording, N5 | read the limit numbers from `docs/architecture/extraction-pipeline.md` and compare with exported `PIPELINE_CONSTANTS` (50e6 source pixels, 12e6 process pixels, 3000 long side, 512 KB header read, 10 MB file limit, caps 1/4096/4/1280/20/50) and with the worker constant (12e6) read from the file text | none | every number in the doc equals the code value; the doc does not describe the header check as a bound on decode memory | PASS: all equal and no memory-bound claim. FAIL: any mismatch. REVIEW: wording about N1 is judgment (reported verbatim) | a constant is not in the doc (then listed as "not documented") | 2 s |

**Tier 1 test count: 41** (Group A 18, Group B 2, Group C 20 incl. T1-C08 which is a cross-reference to T1-A13, Group D 1).

### Not testable in Tier 1 (stated so nobody assumes coverage)

- Finding 8, second half: `postMessage` throwing `DataCloneError` on the `process` message cannot be provoked from outside without changing code.
- A real hostile `opencv.js` (only a scripted substitute is used).
- N1: memory use during decode (not measured).
- Any CSP, header, network-egress or storage-reach behavior (Tier 2).
- Firefox, Safari, mobile, other OS.
- Screen-reader and manual accessibility checks (separate checklist, not part of this plan).
- N5 comment mismatches (documentation only).

---

## 2. Tier 2: header and CSP tests (each needs further approvals)

Source: ADR-0002 tests 1-13 plus the Opus review requests A-H. None of these has run. They are written against the strings in the ADR and the Opus review, **all of which are proposed and untested**. Running them against unadopted strings produces evidence about those strings only.

### Prerequisites, by name

| Code | Prerequisite | Who decides / does it |
|---|---|---|
| PRE-1 | **ADR edits first.** Cipher applies the Opus "required ADR edits" (page CSP string, companion headers, rewritten Concern A and B, revised tests 6 and 12, aliases, Netlify unknowns), then a cipher-review pass. Without it, tests A, 6r, 8 and 12x have no pinned expected values. | Orion to Cipher; Natty approves the ADR |
| PRE-2 | **Header-serving local harness.** A test-only stdlib Python script under `tests/` that serves the repo's `public/` files with exact, byte-for-byte header strings per path, plus a loopback "sink" on a second port and a violation log. It adds no dependency and installs nothing. I cannot change `scripts/dev-server.py` (Atlas's area, sends no headers). **My question to Natty: does this count as new tooling?** I believe it is ordinary test code like the existing scripts, but the rule says to ask. | Natty |
| PRE-3 | **Netlify deploy preview.** Connecting Netlify to GitHub, pushing, and deploying are all restricted actions. It also means tests run against an external service, which is normally not allowed. Needs Natty's separate explicit approval for each action (push, connect, deploy, test fixtures on the preview). | Natty; Atlas via Orion |
| PRE-4 | **emsdk / Option 1 toolchain.** Needed only for test 10 (a custom OpenCV build). Install and pinning need Natty's approval; the build is Atlas's or Vera's work. I would only test the resulting artifact. | Natty |
| PRE-5 | **Nexus change to Reset** (clear all origin storage, not only `scamshield`). Needed for test E to be able to pass. | Nexus via Orion |
| PRE-6 | **Worker entry moved to its own directory** (for example `/workers/opencv-worker.js`), if Natty decides so. It changes paths in tests 8, 13 and F. | Natty; Vera |
| PRE-7 | **Other browsers.** Firefox and Safari checks (ADR says "best effort") need browser automation I have not been approved to add. Tier 2 is Chrome only unless Natty approves otherwise. | Natty |

### Rules specific to Tier 2

- Injection must not bypass the header under test (Opus area 3): test code runs from **test copies of the worker script served with the exact header** by the harness, not through CDP `Runtime.evaluate` in the worker (code run through DevTools may not obey CSP eval rules).
- The "no CSP" fixture served for baselines exists only in the local harness or on a preview, never in production.
- Prove-it-can-fail first: before any "blocked" result counts, the harness must show a deliberately blocked request firing a `securitypolicyviolation` event (the prior CSP run captured no events, so silence meant nothing). If that control does not fire, every "blocked" result is INCONCLUSIVE.
- `crossOriginIsolated`, `Referrer-Policy` and other companion headers are recorded as raw bytes.
- A test that depends on a prerequisite that is not met is reported as NOT RUN, not skipped silently.

### Tier 2 tests

Common fields: **Fixtures** are synthetic: `tests/fixtures/qr_benign.png`, `qr_hostile.png`, harness-generated fixture scripts, a loopback sink (`127.0.0.1:<second port>` standing in for "external"). Estimates assume the local harness unless the Needs column says Netlify.

| ID | Source | Purpose | Method | Expected | PASS / FAIL | INCONCLUSIVE if | Needs | Est. |
|---|---|---|---|---|---|---|---|---|
| T2-06r | ADR test 6, **revised** per Opus B (run first) | Strict worker CSP with the vendored `opencv.js`: does it initialize, and what does the `data:` Wasm load do | serve the worker entry with the Option 2 string including `worker-src 'none'`; page with the proposed page CSP; run real init and decode `qr_benign.png`; log all requests incl. `data:`; log all `securitypolicyviolation` events; in the worker also try `fetch`, XHR, `importScripts` of a non-self URL, `sendBeacon` | init succeeds, QR decodes, **exactly one violation per init** with blocked URI `data` and directive `connect-src`; each deliberate probe gives its own violation, told apart by blocked URI; init time recorded against the no-CSP run | PASS: all four. FAIL: init fails (record exact violation; I do **not** edit `connect-src` to pass; report to Cipher), or the count of `data` violations is not exactly one per init, or a probe is not blocked. REVIEW: init succeeds with a different violation pattern | control violation did not fire; harness cannot see worker violations (then try the worker-side listener, ADR test 7) | PRE-1, PRE-2 | 5 min |
| T2-12x | ADR test 12, **extended** per Opus C | Nested workers cannot escape `worker-src 'none'` | (a) baseline: worker CSP **without** `worker-src`/`child-src` (the 2026-11-21 string): nested `new Worker` of a no-CSP same-origin fixture, of `/vendor/opencv/opencv.js` with `name:'probe'`, and of a copy of the entry worker; nested worker tries `fetch` to the sink; record which policy the nested worker gets. (b) proposed string, Option 1 and Option 2: repeat. Also `SharedWorker` and service worker registration. | (a) nested worker starts and the sink may be reached (this proves the test can fail). (b) creation blocked with a violation, sink receives nothing | PASS: (a) shows the attack working **and** (b) shows it blocked under both options. FAIL: (b) nested worker starts or sink hit. INCONCLUSIVE: (a) does not show the attack working (test cannot fail), or `SharedWorker`/service worker are undefined in the worker (recorded as "not exposed (N/A)", never as a pass) | the sink was unreachable in the baseline for a reason other than CSP | PRE-1, PRE-2 | 8 min |
| T2-A | Opus A | Page CSP in normal use and violations fire on bad inputs | every HTML alias (`/`, `/index.html`, `/resources.html`, `/resources`) under the proposed page CSP; normal use (upload, scan, clear, reset, navigate); then deliberate inline script, off-origin image and `fetch` | zero violations in normal use; each deliberate attempt produces a violation | PASS: both. FAIL: any normal-use violation, or a deliberate attempt not blocked | `/resources` alias differs on the harness vs Netlify (Netlify pretty URLs not reproduced locally; recorded) | PRE-1, PRE-2 | 5 min |
| T2-01 | ADR 1 | Worker with its own CSP incl. `'unsafe-eval'`, page strict | `new Function` in the worker succeeds; on the page it is blocked | as stated | PASS/FAIL on those two outcomes | no violation event on the page control | PRE-2 | 3 min |
| T2-02 | ADR 2 | Worker strict, page has `'unsafe-eval'` | `new Function` in the worker is still blocked | as stated | PASS/FAIL | control event missing | PRE-2 | 3 min |
| T2-03 | ADR 3 | Worker response with **no** CSP, page strict | record whether the page CSP applies inside the worker (expected: it does not, confirming the header is mandatory) | worker can `fetch` the sink | PASS: matches expectation (recorded either way). If the page CSP **does** apply, REVIEW and report to Cipher | sink unreachable for other reasons | PRE-2 | 3 min |
| T2-04 | ADR 4 | Worker from `blob:` / `data:` URL under strict page CSP | create both; record blocked or the inherited policy | blocked by `worker-src 'self'`; if allowed, inherited policy recorded | PASS: blocked. REVIEW: allowed (record policy) | violation event missing | PRE-2 | 3 min |
| T2-05 | ADR 5 | `worker-src` omitted | record which directive governs worker creation (child-src, script-src, default-src fallback) | fallback chain as documented | PASS: matches the documented chain. FAIL: differs | n/a | PRE-2 | 3 min |
| T2-07 | ADR 7 | Which context sees worker violations; `report-to` to a local sink only | listener in the worker and on the page; `report-to` to the loopback sink | recorded (no fixed expectation beyond "recorded"); production has no reporting endpoint | REVIEW (observation). If no context can see worker violations, T2-06r and T2-12x counts depend on server-side evidence and I say so | n/a | PRE-2 | 3 min |
| T2-08 (+13) | ADR 8 and 13, Opus F (merged per Opus) | Deployed headers per path | request **every file under `public/`**, every alias, the exact worker path, adjacent files, the 404 page, and query/case/`//`/percent-encoded variants of the worker path; capture **raw header bytes** (repeat count and separator of same-name headers, one config source only); record whether the Netlify drawer script is injected on the preview; confirm deployed `opencv.js` SHA-256 equals the pinned hash | HTML has the page CSP; only the worker path has the worker CSP; no other path has `'unsafe-eval'`; no duplicated or combined CSP; companion headers present on all paths | PASS: every path matches the ADR table. FAIL: any path off. REVIEW: drawer present (privacy checks must not run on that page) | preview not reachable or not representative of production | PRE-1, PRE-3 | 15 min |
| T2-09 | ADR 9 | Wasm compile with only `'wasm-unsafe-eval'` | compile a tiny synthetic Wasm module under three worker policies: keyword present, `'wasm-unsafe-eval'` only, neither | works with the keyword, fails with neither | PASS/FAIL on those outcomes | a violation control missing | PRE-2 | 3 min |
| T2-10 | ADR 10 | Option 1: custom build under full strict CSP (no `'unsafe-eval'`) and whether a modern `SINGLE_FILE` build still calls `fetch(data:)` | run the artifact built by the owner under the Option 1 string | per Option 1 acceptance criteria | cannot define PASS until the build exists; NOT RUN until then | no artifact | PRE-1, PRE-2, PRE-4 | not estimated |
| T2-11 | ADR 11 | No-CSP baseline vs CSP run | same fixtures and image set through both; compare decoded text and Mat disposal behavior | same decoded value, clean disposal | PASS: identical. FAIL: any difference | n/a | PRE-2 | 5 min |
| T2-D | Opus D | Worker can still `importScripts` same-origin URLs carrying data | under the proposed worker CSP, `importScripts('/x.js?probe=synthetic')`; read the harness server log | request is made (expected, documented as a residual risk M2) | REVIEW (observation, never a "safe" result). If the request is blocked, report it as a difference from the review | n/a | PRE-2 | 3 min |
| T2-E | Opus E, M3 | Storage reach and Reset coverage | from a test copy of the worker: read the `scamshield` database, create a new database, write to Cache API, write to OPFS; then run `resetAppData()` and list what remains | reach exists (CSP cannot stop it); after Nexus' change, Reset clears everything | Before PRE-5: FAIL expected, recorded as the baseline. After PRE-5: PASS if nothing remains | storage APIs unavailable in a headless worker | PRE-2; PRE-5 for a meaningful PASS (could run locally without CSP before then if Natty wants the baseline) | 5 min |
| T2-G | Opus G | No cross-origin isolation | `crossOriginIsolated === false` in the page and in the worker; no COEP header | false in both | PASS/FAIL | n/a | PRE-2 (and PRE-3 for the deployed value) | 2 min |
| T2-H | Opus H | Header change reaches a returning browser with a cached worker script | load once, change the header string on the harness, reload without clearing the cache, read the worker's effective policy | new CSP applies | PASS: new policy. FAIL: old policy persists | cache behavior differs from Netlify's | PRE-2 (PRE-3 for Netlify caching) | 5 min |

**Tier 2 test count: 17** (T2-01 to T2-05, T2-06r, T2-07, T2-08 with 13 merged, T2-09, T2-10, T2-11, T2-12x, T2-A, T2-D, T2-E, T2-G, T2-H; T2-B and T2-C are the same tests as T2-06r and T2-12x; T2-F is merged into T2-08).

Runnable on the local header harness alone (PRE-1 and PRE-2 only): 15 of the 17 (all except T2-08 and T2-10; T2-E needs PRE-5 for a meaningful PASS). Needs Netlify: T2-08 (and the deployed parts of T2-G and T2-H). Needs emsdk: T2-10.

## 3. What this plan does not cover

- Accessibility verification: manual keyboard and screen-reader checks are a separate checklist; accessibility stays "incomplete" until Natty or another tester performs them and records who, what method and the result.
- The **privacy verification** proper (phase 1 loading and phase 2 processing with CSP in place, offline and cold-cache conditions). Tier 1 network observations are labeled observations only. A real privacy verification needs Tier 2 header evidence first, and Natty must not publicly claim local-only processing until that exists.
- Performance and browser-compatibility testing beyond the timings noted above.
- Any test of OCR (Tesseract is not implemented yet).
- Review of this plan itself: cipher-review has not seen the new Vera and Sage changes, and this plan has had no second reader.

## 4. Decisions for Natty

1. **Approve Tier 1 execution** (one run, no installs, local only), and approve **writing the new scripts** it needs under `tests/` (a hardening script with the test-only worker fixtures; a revised smoke script as a new file, leaving the old one and its evidence untouched).
2. **Approve the specific check rewrites**: T1-A02 (C1), T1-A04 (C3), T1-A09 (C5a, changed method because no worker persists between scans), T1-A17 (C8 regex), and the T1-A08 `process` trigger. I do not consider them weakening, but I will not make them without your approval.
3. **Is a test-only header-serving script under `tests/` (PRE-2) new tooling?** Needed for most of Tier 2. If not allowed, Tier 2 can only run on Netlify, which is slower and needs PRE-3.
4. **Whether to run T2-E (storage reach) before Nexus' change** to record a baseline FAIL, or wait.
5. **Order and gating:** I recommend Tier 1 first, then ADR edits and a cipher-review pass (PRE-1), then Tier 2. Tier 2 can start before PRE-1 only as exploratory runs against unadopted strings.
6. **Netlify (PRE-3):** whether you want a deploy preview at all at this stage; each of push, connect and deploy is a separate approval.
7. **emsdk (PRE-4):** only needed for T2-10; decide when the Option 1 spike is approved.
8. **Chrome only:** accept that Firefox and Safari are not covered, or approve automation for them (PRE-7).
9. **Worker move (PRE-6):** decide before Tier 2, because it changes expected paths.
