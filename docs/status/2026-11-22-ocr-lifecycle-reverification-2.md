# OCR worker lifecycle re-verification, round 2 (Forge evidence)
> Sanitization notice (2026-11-24): personal filesystem paths were replaced with PROJECT_ROOT, USER_HOME, SCRATCH_ROOT or USER. No other change. Log: docs/status/2026-11-24-evidence-sanitization-log.md


Date: 2026-11-22. Author: Forge. One bounded run of 4 cases, approved by Natty. Follows `docs/status/2026-11-22-ocr-lifecycle-reverification.md` (unchanged; it recorded E02, E03, E06 as FAIL). Not a CSP test and not the final privacy verification: `scripts/dev-server.py` sends no security headers.

## What changed in the app since round 1 (as relayed by Orion; not independently reviewed by Forge)
- Vera, `public/js/extraction/ocr.js` and `index.js` (mtime Nov 22 17:19:03): resolved-URL worker capture; explicit `PROCESSING_FAILED` if the worker is not tracked; reject during load maps to `ASSET_LOAD_FAILED` and terminates the worker; an `errorHandler` that ignores rejections arriving after we stopped; bidi and zero-width characters stripped from OCR text; OCR image released early.
- Sage, `public/js/ui/messages.js` (mtime 17:19:29): wording "The extraction is incomplete."
- Forge changed no test code for this run. `tests/ocr_local_smoke.py` is as used in round 1 (syntax re-checked: `syntax ok`). Forge did not modify `public/` or `scripts/`.

## Environment
- macOS 26.3 (Darwin 25.3.0, arm64), Google Chrome 158.0.8127.37 headless (CDP over pipe), Python 3.14.6
- Commit ff73c0befd1318152c7cc2f8f03c208b9cd0d89a, branch feat/mvp-core, working tree with uncommitted changes
- Fresh Chrome profile, cache disabled, `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`, `--no-proxy-server`, port 8774
- Synthetic fixture `tests/fixtures/ocr/sms_main.png`

## Commands (each separate)
1. `shasum -a 256` of the 7 vendored files (start): all equal (see Hash check).
2. `python3 -B -c "import ast; ast.parse(open('tests/ocr_local_smoke.py').read()); print('syntax ok')"` -> `syntax ok`
3. **The run (once):** `python3 -B -I tests/ocr_local_smoke.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" <scratchpad>/ocr-lifecycle2 8774 --cases=E02,E03,E06,NORMAL > <scratchpad>/lifecycle-run2.txt 2>&1` -> exit code 0 (raw output 31,306,575 bytes)
4. Trimmed copy for this file: every line cut to 1800 characters, and base64 `data:` URLs (OpenCV wasm) cut after 60 characters (both marked). Nothing else edited.
5. `shasum -a 256` of the 7 vendored files (end): all equal.

Attempts of the browser run: 1. No files deleted. No thresholds changed. No commits.

## Per-case results

| Case | Result | Reason |
|---|---|---|
| E02 core blocked | PASS | `ASSET_LOAD_FAILED`, status partial, ocr null; worker `terminate()` called at 1873.6 ms (right after the reject at 1874 ms page time); CDP `worker.min.js` session no longer attached 0.8 s later; no external request. |
| E03 language data blocked | PASS | `ASSET_LOAD_FAILED` (not `TIMEOUT`); in-page wall 759 ms for the whole scan (round 1: 60.26 s). Worker terminated at 1897.5 ms, session detached. |
| E06 cancel during OCR | PASS | status `failed` + `CANCELLED`; worker terminated at 1942.6 ms, session detached; no page exception. |
| Normal scan (`sms_main`) | PASS | Exact text match, confidence 0.9, status `complete`; all requests 127.0.0.1:8774 (plus noted `blob:` image and `data:` OpenCV wasm); ST01 storage S0/S2/S3 identical (`idb: ['scamshield']` only; caches, localStorage, sessionStorage, OPFS empty). |

## Extra questions asked
- **Error reported twice?** No. In E02, E03 and E06 the result `errors` array contains exactly one entry (`ASSET_LOAD_FAILED`, `ASSET_LOAD_FAILED`, `CANCELLED`). Not tested beyond what the result object shows.
- **Uncaught console error?** None. The harness `console:` section is empty for E02, E03 and E06, and no `page EXCEPTION` line appears anywhere in the output (searched for `EXCEPTION`). Round 1 had one in each of the three cases.
- **E03 time to failure:** in-page scan wall 759.2 ms; the worker was terminated at page time 1897.5 ms, about 0.46 s after `createWorker` started (1433.6 ms).

## Observation (not a failure under the stated criteria)
In E02, E03 and E06 the page Proxy log shows `terminate()` called twice on the same worker (for example E02 at 1873.6 and 1873.7 ms). Calling terminate twice on a Worker is harmless in browsers, but it suggests two code paths both terminate; Vera may want to confirm this is intended. This is an observation from the Proxy log only.

## Hash check
Start and end, all 7 equal to the values the harness expects (the harness also printed ENV-START and ENV-END PASS):
```
000c27d9cd0def655f77b36c72a389c0ab13793aa31cb4d7aab56d09c0afbc7e  public/vendor/tesseract/tesseract.min.js
576b7df7e3393e137e51849357c9adb53fe7ac1bb69bfa06cf3d61520f182c6d  public/vendor/tesseract/worker.min.js
eef5f8b2f8e20e150680b20adaec4a60babafee3adbe8a94583c81fee46e8680  public/vendor/tesseract/core/tesseract-core-lstm.wasm.js
861a536cf9ef8e63cb644d57bab39c388f37f7d6b6f60024b741c5f6b39a59b3  public/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
c58b46a4c796c0b8afccf77591d5b875b6896b45d402bbce8caa6f5362447b38  public/vendor/tesseract/core/tesseract-core-simd-lstm.wasm.js
45b4cb346724ac1774f1c36f42f182b887bcdb28ebe63e6fff90ac41f3fcff91  public/vendor/tesseract/lang/eng.traineddata.gz
efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64  public/vendor/opencv/opencv.js
```

## Limitations
One run, one browser (Chrome headless), no flakiness data, no CSP, no offline/service-worker test, no manual or accessibility checks. Termination is judged by a `window.Worker` Proxy and CDP session state about 0.8 s after the scan. The "bidi/zero-width stripped", "PROCESSING_FAILED if untracked", "late rejection ignored" and "image released early" changes were NOT tested by this run (no case targets them). The "The extraction is incomplete." wording was not checked (no partial-result UI scan was run; E02/E03 used the direct API). Other harness lines in the raw output (S-TRUNC, N-CONTROL, N04, P01, U01, S-LOWCONF-e2e INCONCLUSIVE) are outside the four approved cases. E01, E04, E05, E07, E09 and the other fixtures were not run.

## Raw output (trimmed as described above)
```
ENV: OS: 26.3 | uname: Darwin 25.3.0 arm64
ENV: Chrome: Google Chrome 158.0.8127.37 | python: 3.14.6
ENV: commit: ff73c0befd1318152c7cc2f8f03c208b9cd0d89a | branch: feat/mvp-core (working tree has uncommitted changes)
ENV: git short status of public/ and scripts/: ?? public/ ; ?? scripts/
ENV: fixtures (sha256):
   sms_main.png       1080x420 bd3693d665917e5aa8b0657c7f6e2b68c2f6535b288a57751d0f6eeaac3a62e3
   paragraph.png      1080x620 9d677626edee3df2b75824057ae96d6b0ae6832b644f39d362c1d7a13b268272
   lowcontrast.png    1080x420 88789cbfbda44173bb31969d8d981ef24405d78ce4db55fbae14626b16839477
   noisy.png          1080x420 6651e7eef773c55b99e13cd93be8fa2210885eb4ae4c21f58c970916f492833a
   tiny.png           1080x200 ea50ccad63b73b52ab96019516fbe5e19dcafd489b2dc098eced7f6fd8d94d50
   blank.png          800x400 dee4cc23f9323888fb3b3405d61fae5735ee797cea7de87fd324107c143b48f9
   qr_text.png        1080x760 2fef50776377afee38ea80327019c80ce01b2b743633fc0aeabbd82c575cfb57

[ENV-START] PASS: vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value
    7 files checked; mismatches: none

PHASE 1 (initial app load, fresh profile, cache disabled, offline-equivalent host resolution: only 127.0.0.1 resolves): requests = 16
   1x [local] page Document http://127.0.0.1:8774/  status=200
   1x [local] page Stylesheet http://127.0.0.1:8774/css/base.css  status=200
   1x [local] page Other http://127.0.0.1:8774/favicon.ico  status=404
   1x [local] page Script http://127.0.0.1:8774/js/analysis/index.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/app.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/extraction/index.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/extraction/ocr.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/storage/db.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/storage/errors.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/storage/index.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/storage/schema.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/ui/dialogs.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/ui/messages.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/ui/preview.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/ui/render.js  status=200
   1x [local] page Script http://127.0.0.1:8774/js/ui/upload.js  status=200
instrument present: object function native-or-proxy

STORAGE S0 (after page load, before any scan): {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1958, "estimateDetails": {"indexedDB": 1958}, "cdp_usage_bytes": 1958, "cdp_usage_breakdown": {"indexeddb": 1958}}
MEMORY idle (after load): {"performance.memory.usedJSHeapSize": 1107340, "CDP Runtime.getHeapUsage.usedSize": 997500, "CDP Performance.getMetrics.JSHeapUsedSize": 997500, "chrome_group_rss_kb,procs": [994016, 11]}

PHASE 2 (screenshot processing: cold UI scan of sms_main.png) requests = 8
   1x [noted-blob] page Image blob:http://127.0.0.1:8774/530ba97f-00b1-4256-bf49-1aabececa58d  status=200
   1x [local] page Script http://127.0.0.1:8774/js/extraction/opencv-worker.js  status=None
   1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/tesseract.min.js  status=200
   1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/worker.min.js  status=None
   1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data URL truncated by Forge]  status=200
   1x [local] worker:opencv-worker.js Other http://127.0.0.1:8774/vendor/opencv/opencv.js  status=200
   1x [local] worker:worker.min.js Other http://127.0.0.1:8774/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
   1x [local] worker:worker.min.js Fetch http://127.0.0.1:8774/vendor/tesseract/lang/eng.traineddata.gz  status=200
COLD UI raw: {"e0": 124, "e1": 387, "t": {"uiStart": 1261, "uiEnd": 2337.199999809265, "scriptStart": 1605.0999999046326, "scriptResponseEnd": 1606.3999996185303, "tess": {"createStart": 1615.3999996185303, "createEnd": 2217.7999997138977, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger", "errorHandler"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 2217.7999997138977, "end": 2331.8999996185303, "rawConfidence": 90, "textLength": 101}]}, "workers": [{"url": "http://127.0.0.1:8774/js/extraction/opencv-worker.js", "t": 1278.5999999046326, "terminates": [1604.2999997138977]}, {"url": "http://127.0.0.1:8774/vendor/tesseract/worker.min.js", "t": 1615.7999997138977, "terminates": [2332.0999999046326]}]}, "peaks": {"page_heap_used": 1926176, "page_heap_total": 4456448, "worker[opencv-worker.js]_heap_used": 16523544, "worker[opencv-worker.js]_heap_total": 17416192, "chrome_group_rss_kb": 1055808, "worker[worker.min.js]_heap_used": 5289308, "worker[worker.min.js]_heap_total": 7487488, "samples": 9, "sample_errors": 4, "rss_process_count_max": 11}, "rss0": [994016, 11], "mem_after": {"performance.memory.usedJSHeapSize": 14358242, "CDP Runtime.getHeapUsage.usedSize": 1400996, "CDP Performance.getMetrics.JSHeapUsedSize": 1400996, "chrome_group_rss_kb,procs": [1048032, 11]}, "mem_after_gc": {"performance.memory.usedJSHeapSize": 6636983, "CDP Runtime.getHeapUsage.usedSize": 1019648, "CDP Performance.getMetrics.JSHeapUsedSize": 1019648, "chrome_group_rss_kb,procs": [103953 ...[line truncated by Forge]
COLD UI visible text:
  status: 'Text and QR extraction finished. Scam analysis is not available yet.' 
  results: 'Outcome\n\nText and QR extraction finished. Scam analysis is not available yet.\n\nText reading (OCR)\nRead, confidence about 90%\nQR code reading\nNo QR code found\nImage processing steps\nShown in Processing steps\nWarning signs\nNot available yet\n\nNote: No QR code was found\n\nIf the screenshot has a QR code, a closer or sharper image may help.\n\nTechnical details\nText found in the screenshot\nURGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n\nWarning signs\n\nScam analysis is not available yet, so no warning signs are reported. This is not a conclusion about the screenshot. See the limitations below.\n\nWhat this check cannot tell you\nTemporary stub: no analysis rules are implemented yet, so no signs are reported.' 
  steps: 'Grayscale: ran (1 ms)\nAlways done: text reading and QR detection work on brightness, not color.\nUpscale: skipped\nThe image is 1080 pixels wide, which is not small (limit for enlarging: 800), so it is not enlarged.\nContrast: skipped\nMeasured brightness range is 255 of 255, which is not low (limit 80), so contrast is left alone.\nThreshold: skipped\nContrast is not low, so thresholding is not needed.\nOriginal image\nGrayscale\nImage given to text reading (OCR)' 
  save button disabled: True | save hint: 'Saving will be available once scam analysis is added.'

--- scan sms_main: harness wall 0.94 s; in-page wall 936.5999999046326
    result: {"status": "complete", "ocr": {"text": "URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n", "confidence": 0.9, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 1, "ocrMs": 658, "qrMs": 30}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    tess: {"tess": {"createStart": 4236.299999713898, "createEnd": 4770.099999904633, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger", "errorHandler"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 4770.099999904633, "end": 4881.099999904633, "rawConfidence": 90, "textLength": 101}]}, "workers": [{"url": "http://127.0.0.1:8774/js/extraction/opencv-worker.js", "t": 3949.3999996185303, "terminates": [4223.5], "msgs": [{"t": 3953, "d": "{\"type\":\"progress\",\"stage\":\"init\",\"message\":\"Loading the image engine\",\"fraction\":0}"}, {"t": 4184, "d": "{\"type\":\"ready\",\"capabilities
    peaks: {"page_heap_used": 1689424, "page_heap_total": 3145728, "worker[opencv-worker.js]_heap_used": 935756, "worker[opencv-worker.js]_heap_total": 2834432, "chrome_group_rss_kb": 1020432, "worker[worker.min.js]_heap_used": 5333796, "worker[worker.min.js]_heap_total": 7487488, "samples": 10, "sample_errors": 4, "rss_process_count_max": 11}

STORAGE S2 (after cold UI scan + all fixture scans): {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1958, "estimateDetails": {"indexedDB": 1958}, "cdp_usage_bytes": 1958, "cdp_usage_breakdown": {"indexeddb": 1958}}

[S-TRUNC-unit] PASS: cleanOcrText unit checks run in the page (truncation at 20000, surrogate, control chars, non-string)
    {"MAX": 20000, "MIN_CONF": 0.6, "a": {"len": 20000, "truncated": true}, "b": {"len": 19999, "truncated": true, "lastCode": 97}, "c": {"text": "xyz\n\tw", "truncated": false}, "d": {"text": "", "truncated": false}}

[S-TRUNC-e2e] INCONCLUSIVE: end-to-end OCR_TEXT_TRUNCATED -> partial
    Not run: no synthetic image can make Tesseract return more than 20000 characters within the pixel and time limits; only the unit-level check above exists.

[E02-block-core] PASS: block /vendor/tesseract/core/* only (worker loads, core fails): expect ASSET_LOAD_FAILED + worker terminated
    problems: none
    options: {}; blocked=['*/vendor/tesseract/core/*']; hold=None; held requests=0
    result: {"status": "partial", "ocr": null, "qr": {"status": "none", "items": []}, "errors": [{"code": "ASSET_LOAD_FAILED", "message": "The text reading engine or its language data could not be loaded."}], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 2, "ocrMs": 0, "qrMs": 31}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    in-page wall 730.5999999046326 ms; progress msgs: ['Preparing the original image', 'Looking for a QR code', 'Preparing previews', 'Reading text', 'Loading the text reading engine', 'Loading the text reading engine']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8774/vendor/tesseract/worker.min.js", "t": 1421.4000000953674, "terminates": [1873.5999999046326, 1873.6999998092651], "msgs": [{"t": 1872, "d": "{\"jobId\":\"Job-0-642f4\",\"workerId\":\"Worker-0-56df8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":0}}"}, {"t": 1874, "d": "{\"jobId\":\"Job-0-642f4\",\"workerId\":\"Worker-0-56df8\",\"action\":\"load\",\"status\":\"reject\",\"data\":\"NetworkError: Failed to ex
    CDP worker.min.js sessions (new this test): [('worker.min.js', False)]  [still attached: []]
    tess hook log: {"createStart": 1421, "createEnd": 1873.6999998092651, "createErr": "NetworkError: Failed to execute 'importScripts' on 'WorkerGlobalScope': The script at 'http://127.0.0.1:8774/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js' failed to load.", "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger", "errorHandler"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none"
    Tesseract worker messages/events seen by the page (message data cut to 300 chars; first 40 messages):
       {"worker": "worker.min.js", "terminates": [1873.5999999046326, 1873.6999998092651], "msgs": [{"t": 1872, "d": "{\"jobId\":\"Job-0-642f4\",\"workerId\":\"Worker-0-56df8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":0}}"}, {"t": 1874, "d": "{\"jobId\":\"Job-0-642f4\",\"workerId\":\"Worker-0-56df8\",\"action\":\"load\",\"status\":\"reject\",\"data\":\"NetworkError: Failed to execute 'importScripts' on 'WorkerGlobalScope': The script at 'http://127.0.0.1:8774/vendor/tess...\"}"}], "evts": []}
    requests:
       1x [local] page Script http://127.0.0.1:8774/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data URL truncated by Forge] ...[truncated 15628886 chars]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8774/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8774/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=None FAILED=('', 'inspector')
    console:

[E03-block-lang] PASS: block /vendor/tesseract/lang/* only (language data fails): expect ASSET_LOAD_FAILED
    problems: none
    options: {}; blocked=['*/vendor/tesseract/lang/*']; hold=None; held requests=0
    result: {"status": "partial", "ocr": null, "qr": {"status": "none", "items": []}, "errors": [{"code": "ASSET_LOAD_FAILED", "message": "The text reading engine or its language data could not be loaded."}], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 1, "ocrMs": 0, "qrMs": 30}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    in-page wall 759.1999998092651 ms; progress msgs: ['Reading text', 'Loading the text reading engine', 'Loading the text reading engine', 'Loading the text reading engine', 'Loading the text reading engine', 'Loading the English language data']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8774/vendor/tesseract/worker.min.js", "t": 1433.5999999046326, "terminates": [1897.5, 1897.5], "msgs": [{"t": 1877, "d": "{\"jobId\":\"Job-0-f101a\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":0}}"}, {"t": 1884, "d": "{\"jobId\":\"Job-0-f101a\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\
    CDP worker.min.js sessions (new this test): [('worker.min.js', False)]  [still attached: []]
    tess hook log: {"createStart": 1433.4000000953674, "createEnd": null, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger", "errorHandler"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": []}
    Tesseract worker messages/events seen by the page (message data cut to 300 chars; first 40 messages):
       {"worker": "worker.min.js", "terminates": [1897.5, 1897.5], "msgs": [{"t": 1877, "d": "{\"jobId\":\"Job-0-f101a\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":0}}"}, {"t": 1884, "d": "{\"jobId\":\"Job-0-f101a\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":1}}"}, {"t": 1884, "d": "{\"jobId\":\"Job-0-f101a\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-14ed8\",\"status\":\"initializing tesseract\",\"progress\":0}}"}, {"t": 1896, "d": "{\"jobId\":\"Job-0-f101a\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-14ed8\",\"status\":\"initializing tesseract\",\"progress\":1}}"}, {"t": 1896, "d": "{\"jobId\":\"Job-0-f101a\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"load\",\"status\":\"resolve\",\"data\":{\"loaded\":true}}"}, {"t": 1897, "d": "{\"jobId\":\"Job-1-84798\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"loadLanguage\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-14ed8\",\"status\":\"loading language traineddata\",\"progress\":0}}"}, {"t": 1898, "d": "{\"jobId\":\"Job-1-84798\",\"workerId\":\"Worker-0-14ed8\",\"action\":\"loadLanguage\",\"status\":\"reject\",\"data\":\"TypeError: Failed to fetch\"}"}], "evts": []}
    requests:
       1x [local] page Script http://127.0.0.1:8774/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data URL truncated by Forge] ...[truncated 15628886 chars]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8774/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8774/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
       1x [local] worker:worker.min.js Fetch http://127.0.0.1:8774/vendor/tesseract/lang/eng.traineddata.gz  status=None FAILED=('', 'inspector')
    console:

[E06-cancel-during-recognize] PASS: abort the signal when recognize() starts: expect failed/CANCELLED, worker terminated, NO page exception
    problems: none
    options: {'abortOn': 'recognize'}; blocked=[]; hold=None; held requests=0
    result: {"status": "failed", "ocr": null, "qr": {"status": "failed", "items": []}, "errors": [{"code": "CANCELLED", "message": "Processing was cancelled."}], "warnings": [], "timings": {"preprocessMs": 0, "ocrMs": 0, "qrMs": 0}, "previews": [], "applied": []}
    in-page wall 804.9000000953674 ms; progress msgs: ['Loading the text reading engine', 'Loading the English language data', 'Loading the English language data', 'Loading the English language data', 'Loading the text reading engine', 'Loading the text reading engine']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8774/vendor/tesseract/worker.min.js", "t": 1422.5, "terminates": [1942.5999999046326, 1943], "msgs": [{"t": 1861, "d": "{\"jobId\":\"Job-0-c0fcf\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":0}}"}, {"t": 1868, "d": "{\"jobId\":\"Job-0-c0fcf\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":
    CDP worker.min.js sessions (new this test): [('worker.min.js', False)]  [still attached: []]
    tess hook log: {"createStart": 1422.2999997138977, "createEnd": 1942.5, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger", "errorHandler"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 1942.5999999046326}]}
    Tesseract worker messages/events seen by the page (message data cut to 300 chars; first 40 messages):
       {"worker": "worker.min.js", "terminates": [1942.5999999046326, 1943], "msgs": [{"t": 1861, "d": "{\"jobId\":\"Job-0-c0fcf\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":0}}"}, {"t": 1868, "d": "{\"jobId\":\"Job-0-c0fcf\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"status\":\"loading tesseract core\",\"progress\":1}}"}, {"t": 1868, "d": "{\"jobId\":\"Job-0-c0fcf\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-d3c78\",\"status\":\"initializing tesseract\",\"progress\":0}}"}, {"t": 1881, "d": "{\"jobId\":\"Job-0-c0fcf\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"load\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-d3c78\",\"status\":\"initializing tesseract\",\"progress\":1}}"}, {"t": 1881, "d": "{\"jobId\":\"Job-0-c0fcf\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"load\",\"status\":\"resolve\",\"data\":{\"loaded\":true}}"}, {"t": 1881, "d": "{\"jobId\":\"Job-1-7051d\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"loadLanguage\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-d3c78\",\"status\":\"loading language traineddata\",\"progress\":0}}"}, {"t": 1884, "d": "{\"jobId\":\"Job-1-7051d\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"loadLanguage\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-d3c78\",\"status\":\"loading language traineddata\",\"progress\":0.5}}"}, {"t": 1926, "d": "{\"jobId\":\"Job-1-7051d\",\"workerId\":\"Worker-0-d3c78\",\"action\":\"loadLanguage\",\"status\":\"progress\",\"data\":{\"workerId\":\"Worker-0-d3c78\",\"status\":\"loading language traineddata\",\"progress\":1}}"}, {"t": 1927, "d": "{\"jobId\":\"Job-1 ...[line truncated by Forge]
    requests:
       1x [local] page Script http://127.0.0.1:8774/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8774/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data URL truncated by Forge] ...[truncated 15628886 chars]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8774/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8774/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
       1x [local] worker:worker.min.js Fetch http://127.0.0.1:8774/vendor/tesseract/lang/eng.traineddata.gz  status=200
    console:

[N-CONTROL] PASS: positive control: a deliberate external request from the page and from a blob worker must appear in the log
    page-control seen: 1; worker-control seen (worker session): 1
    all rows in this control window:
       1x [noted-blob] page Script blob:http://127.0.0.1:8774/f2ba06ae-e9f8-45fd-8efa-03fe466ca4c9  status=None
       1x [EXTERNAL] page Fetch https://page-control.example.test/probe  status=None FAILED=('net::ERR_NAME_NOT_RESOLVED', None)
       1x [EXTERNAL] worker:f2ba06ae-e9f8-45fd-8efa-03fe466ca4c9 Fetch http://worker-control.example.test/probe  status=None FAILED=('net::ERR_NAME_NOT_RESOLVED', None)

STORAGE S3 (end of run): {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1958, "estimateDetails": {"indexedDB": 1958}, "cdp_usage_bytes": 1958, "cdp_usage_breakdown": {"indexeddb": 1958}}

================ RECOGNITION vs EXPECTED ================

[R-sms_main] PASS: recognition of clean fixture sms_main (exact=PASS, word acc>=0.90=REVIEW)
    EXPECTED : 'URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours'
    RECOGNIZED: 'URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n'
    status=complete confidence=0.9 warnings=['NO_QR'] errors=[] qr={"status": "none", "items": []}
    accuracy: {'exact': True, 'word_acc': 1.0, 'char_acc': 1.0, 'word_dist': 0, 'char_dist': 0}

[S-sms_main] PASS: status rules for sms_main: status=complete
    problems: none (status, warnings and confidence agree with the documented conditions)

[S-LOWCONF-e2e] INCONCLUSIVE: LOW_CONFIDENCE end to end (non-empty text with confidence < 0.60 -> partial + LOW_CONFIDENCE)
    a fixture with non-empty text under 0.60 occurred: False

[N01-load] PASS: PHASE 1 initial app/local-asset load: every request to 127.0.0.1
    16 requests; external: []
       1x [local] page Document http://127.0.0.1:8774/  status=200
       1x [local] page Stylesheet http://127.0.0.1:8774/css/base.css  status=200
       1x [local] page Other http://127.0.0.1:8774/favicon.ico  status=404
       1x [local] page Script http://127.0.0.1:8774/js/analysis/index.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/app.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/extraction/index.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/extraction/ocr.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/storage/db.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/storage/errors.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/storage/index.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/storage/schema.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/ui/dialogs.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/ui/messages.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/ui/preview.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/ui/render.js  status=200
       1x [local] page Script http://127.0.0.1:8774/js/ui/upload.js  status=200

[N02-process] PASS: PHASE 2 screenshot processing (cold UI scan): every request to 127.0.0.1; none to jsdelivr or any other host
    8 requests; external: []
    noted data/blob: ['blob:http://127.0.0.1:8774/530ba97f-00b1-4256-bf49-1aabececa', 'data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39']

[N03-whole-run] PASS: all requests of the whole run (loads, 7 fixtures + UI scan + error tests), excluding the deliberate controls: none external
    50 requests logged by CDP; external: []
    dev-server access log lines: 102

Tesseract core variant(s) requested over the whole run: ['tesseract-core-relaxedsimd-lstm.wasm.js'] | from CDP rows (worker sessions) and page rows
Distinct URLs requested over the whole run (CDP):
   [local] http://127.0.0.1:8774/
   [local] http://127.0.0.1:8774/css/base.css
   [local] http://127.0.0.1:8774/favicon.ico
   [local] http://127.0.0.1:8774/js/analysis/index.js
   [local] http://127.0.0.1:8774/js/app.js
   [local] http://127.0.0.1:8774/js/extraction/index.js
   [local] http://127.0.0.1:8774/js/extraction/ocr.js
   [local] http://127.0.0.1:8774/js/extraction/opencv-worker.js
   [local] http://127.0.0.1:8774/js/storage/db.js
   [local] http://127.0.0.1:8774/js/storage/errors.js
   [local] http://127.0.0.1:8774/js/storage/index.js
   [local] http://127.0.0.1:8774/js/storage/schema.js
   [local] http://127.0.0.1:8774/js/ui/dialogs.js
   [local] http://127.0.0.1:8774/js/ui/messages.js
   [local] http://127.0.0.1:8774/js/ui/preview.js
   [local] http://127.0.0.1:8774/js/ui/render.js
   [local] http://127.0.0.1:8774/js/ui/upload.js
   [local] http://127.0.0.1:8774/vendor/opencv/opencv.js
   [local] http://127.0.0.1:8774/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
   [local] http://127.0.0.1:8774/vendor/tesseract/lang/eng.traineddata.gz
   [local] http://127.0.0.1:8774/vendor/tesseract/tesseract.min.js
   [local] http://127.0.0.1:8774/vendor/tesseract/worker.min.js
   [noted-blob] blob:http://127.0.0.1:8774/530ba97f-00b1-4256-bf49-1aabececa58d
   [noted-data] data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data URL truncated by Forge]
dev-server log (distinct paths served): ['/', '/css/base.css', '/favicon.ico', '/js/analysis/index.js', '/js/app.js', '/js/extraction/index.js', '/js/extraction/ocr.js', '/js/extraction/opencv-worker.js', '/js/storage/db.js', '/js/storage/errors.js', '/js/storage/index.js', '/js/storage/schema.js', '/js/ui/dialogs.js', '/js/ui/messages.js', '/js/ui/preview.js', '/js/ui/render.js', '/js/ui/upload.js', '/vendor/opencv/opencv.js', '/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js', '/vendor/tesseract/lang/eng.traineddata.gz', '/vendor/tesseract/tesseract.min.js', '/vendor/tesseract/worker.min.js']

[N04-core-variant] MEASURED: which Tesseract core file was actually loaded
    core files requested: ['tesseract-core-relaxedsimd-lstm.wasm.js']

[ST01] PASS: storage unchanged by OCR: IndexedDB names, Cache Storage, localStorage, sessionStorage, OPFS (S0 vs S2 vs S3)
    problems: none
    S0: {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1958, "estimateDetails": {"indexedDB": 1958}, "cdp_usage_bytes": 1958, "cdp_usage_breakdown": {"indexeddb": 1958}}
    S2: {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1958, "estimateDetails": {"indexedDB": 1958}, "cdp_usage_bytes": 1958, "cdp_usage_breakdown": {"indexeddb": 1958}}
    S3: {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1958, "estimateDetails": {"indexedDB": 1958}, "cdp_usage_bytes": 1958, "cdp_usage_breakdown": {"indexeddb": 1958}}
    Note: estimateUsage/cdp usage are recorded for information; they can include non-OCR storage; judged only on the named stores above. opfs key is readable.

[P01] MEASURED: performance numbers (measured, not judged)
    COLD (fresh profile, cache disabled, first scan of the run, via the UI):
      tesseract.min.js request start -> createWorker resolved (worker ready): 613 ms  [script start=1605.0999999046326, script responseEnd=1606.3999996185303, createWorker start=1615.3999996185303, end=2217.7999997138977]  (performance.now() clock; method: resource timing + page wrapper)
      createWorker duration: 602 ms; recognize() entries: [{"start": 2217.7999997138977, "end": 2331.8999996185303, "rawConfidence": 90, "textLength": 101}]
      total UI scan (change event -> results aria-busy false): 1076 ms
      cold peaks: {"page_heap_used": 1926176, "page_heap_total": 4456448, "worker[opencv-worker.js]_heap_used": 16523544, "worker[opencv-worker.js]_heap_total": 17416192, "chrome_group_rss_kb": 1055808, "worker[worker.min.js]_heap_used": 5289308, "worker[worker.min.js]_heap_total": 7487488, "samples": 9, "sample_errors": 4, "rss_process_count_max": 11}
      memory idle before: {"performance.memory.usedJSHeapSize": 1107340, "CDP Runtime.getHeapUsage.usedSize": 997500, "CDP Performance.getMetrics.JSHeapUsedSize": 997500, "chrome_group_rss_kb,procs": [994016, 11]}
      memory right after: {"performance.memory.usedJSHeapSize": 14358242, "CDP Runtime.getHeapUsage.usedSize": 1400996, "CDP Performance.getMetrics.JSHeapUsedSize": 1400996, "chrome_group_rss_kb,procs": [1048032, 11]}
      memory after forced GC: {"performance.memory.usedJSHeapSize": 6636983, "CDP Runtime.getHeapUsage.usedSize": 1019648, "CDP Performance.getMetrics.JSHeapUsedSize": 1019648, "chrome_group_rss_kb,procs": [1039536, 11]}
    PER FIXTURE (direct extractFromImage call in the same page; script already loaded; worker created per scan):
      fixture      wall_ms  ocrMs(app)  preprocessMs  createWorker_ms  recognize_ms  rawConf  page_heap_peak_MB  worker_heap_peaks  chrome_group_rss_peak_MB
      sms_main         937         658             1 534              111           90       1.6  {'worker[opencv-worker.js]_heap_used': 0.9, 'worker[worker.min.js]_heap_used': 5.1}  997
    Caveats: worker JS heap via CDP Runtime.getHeapUsage on the worker session sampled every ~150 ms (can miss short peaks; WebAssembly memory is NOT part of the JS heap, so Tesseract's real memory is not captured by it); RSS is the SUM over every Chrome process in the browser's process group (browser, GPU, renderer, utility), sampled with ps every ~300 ms, not per worker; performance.memory is precise only because of --enable-precise-memory-info; CDP Debugger/Runtime/Network instrumentation adds overhead; headless Chrome on one machine, one run.

[U01] PASS: UI wording on a result (EXPECTATION CHANGE: new Sage labels): finished-extraction line, 'Not available yet' warning signs, Save disabled, no implication analysis ran
    patterns matched: []
    new-expectation mismatches: none
    cold UI scan extraction status per direct API run of the same fixture: complete
    status line: 'Text and QR extraction finished. Scam analysis is not available yet.'
    results text: 'Outcome\n\nText and QR extraction finished. Scam analysis is not available yet.\n\nText reading (OCR)\nRead, confidence about 90%\nQR code reading\nNo QR code found\nImage processing steps\nShown in Processing steps\nWarning signs\nNot available yet\n\nNote: No QR code was found\n\nIf the screenshot has a QR code, a closer or sharper image may help.\n\nTechnical details\nText found in the screenshot\nURGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n\nWarning signs\n\nScam analysis is not available yet, so no warning signs are reported. This is not a conclusion about the screenshot. See the limitations below.\n\nWhat this check cannot tell you\nTemporary stub: no analysis rules are implemented yet, so no signs are reported.'
    steps text: 'Grayscale: ran (1 ms)\nAlways done: text reading and QR detection work on brightness, not color.\nUpscale: skipped\nThe image is 1080 pixels wide, which is not small (limit for enlarging: 800), so it is not enlarged.\nContrast: skipped\nMeasured brightness range is 255 of 255, which is not low (limit 80), so contrast is left alone.\nThreshold: skipped\nContrast is not low, so thresholding is not needed.\nOriginal image\nGrayscale\nImage given to text reading (OCR)'
    Save button disabled: True

PROCESS CLEANUP: processes matching this run's work dir, dev-server.py on the port, or remote-debugging-pipe: ['58074 /bin/zsh -c source USER_HOME/.claude/shell-snapshots/snapshot-zsh-1795305129251-t5autw.sh 2>/dev/null || true && \\builtin setopt NO_EXTENDED_GLOB NO_BARE_GLOB_QUAL NO_BRACE_CCL NO_MAGIC_EQUAL_SUBST NO_EQUALS 2>/dev/null || true && { \\builtin unalias -- \'which\'; \\builtin unset -f -- \'which\'; } >/dev/null 2>&1 || true && { \\builtin unalias -- \'unsetenv\'; \\builtin unset -f -- \'unsetenv\'; } >/dev/null 2>&1 || true && eval \'python3 -B -I tests/ocr_local_smoke.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/ocr-lifecycle2 8774 --cases=E02,E03,E06,NORMAL > SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/lifecycle-run2.txt 2>&1; echo "exit=$?"\' < /dev/null && pwd -P >| /tmp/claude-3e8a-cwd', '58075 /opt/homebrew/Cellar/python@3.14/3.14.6/Frameworks/Python.framework/Versions/3.14/Resources/Python.app/Contents/MacOS/Python -B -I tests/ocr_local_smoke.py /Applications/Google Chrome.app/Contents/MacOS/Google Chrome SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/ocr-lifecycle2 8774 --cases=E02,E03,E06,NORMAL']

[ENV-END] PASS: vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value
    7 files checked; mismatches: none

SUMMARY
ENV-START                          PASS          vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value
S-TRUNC-unit                       PASS          cleanOcrText unit checks run in the page (truncation at 20000, surrogate, control chars, non-string)
S-TRUNC-e2e                        INCONCLUSIVE  end-to-end OCR_TEXT_TRUNCATED -> partial
E02-block-core                     PASS          block /vendor/tesseract/core/* only (worker loads, core fails): expect ASSET_LOAD_FAILED + worker terminated
E03-block-lang                     PASS          block /vendor/tesseract/lang/* only (language data fails): expect ASSET_LOAD_FAILED
E06-cancel-during-recognize        PASS          abort the signal when recognize() starts: expect failed/CANCELLED, worker terminated, NO page exception
N-CONTROL                          PASS          positive control: a deliberate external request from the page and from a blob worker must appear in the log
R-sms_main                         PASS          recognition of clean fixture sms_main (exact=PASS, word acc>=0.90=REVIEW)
S-sms_main                         PASS          status rules for sms_main: status=complete
S-LOWCONF-e2e                      INCONCLUSIVE  LOW_CONFIDENCE end to end (non-empty text with confidence < 0.60 -> partial + LOW_CONFIDENCE)
N01-load                           PASS          PHASE 1 initial app/local-asset load: every request to 127.0.0.1
N02-process                        PASS          PHASE 2 screenshot processing (cold UI scan): every request to 127.0.0.1; none to jsdelivr or any other host
N03-whole-run                      PASS          all requests of the whole run (loads, 7 fixtures + UI scan + error tests), excluding the deliberate controls: 
N04-core-variant                   MEASURED      which Tesseract core file was actually loaded
ST01                               PASS          storage unchanged by OCR: IndexedDB names, Cache Storage, localStorage, sessionStorage, OPFS (S0 vs S2 vs S3)
P01                                MEASURED      performance numbers (measured, not judged)
U01                                PASS          UI wording on a result (EXPECTATION CHANGE: new Sage labels): finished-extraction line, 'Not available yet' wa
ENV-END                            PASS          vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value
COUNTS: {'PASS': 14, 'INCONCLUSIVE': 2, 'MEASURED': 2} | tests recorded: 18
CDP handler log: ['handler send failed Performance.enable sid=5096C9B3: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=E07DA4C4: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=6768F121: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=18F9C4FC: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=084E180E: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=871055E6: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=DC212484: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=C83E6757: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=198AF8C1: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=D2E42AF3: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=C8CD5FC8: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}']

```
