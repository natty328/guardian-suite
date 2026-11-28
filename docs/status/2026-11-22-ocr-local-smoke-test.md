# OCR local smoke test (Forge evidence)
> Sanitization notice (2026-11-24): personal filesystem paths were replaced with PROJECT_ROOT, USER_HOME, SCRATCH_ROOT or USER. No other change. Log: docs/status/2026-11-24-evidence-sanitization-log.md


Date: 2026-11-22. Author: Forge. Not a CSP test and not the final privacy verification: `scripts/dev-server.py` sends no security headers.

## Environment
- macOS 26.3 (Darwin 25.3.0, arm64), Google Chrome 158.0.8127.37 headless (CDP over pipe), Python 3.14.6
- Commit ff73c0befd1318152c7cc2f8f03c208b9cd0d89a, branch feat/mvp-core, working tree with uncommitted changes (`public/` and `scripts/` untracked, not modified by Forge)
- Fresh Chrome profile, cache disabled, `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1` (only 127.0.0.1 resolves), `--no-proxy-server`
- Synthetic fixtures only: `tests/fixtures/ocr/` (7 PNGs + manifest.json, fictional text, `.test` domains)

## Commands run (in order, each separately)
1. Syntax check: `python3 -B -c "import ast; ast.parse(open('tests/ocr_local_smoke.py').read()); print('syntax ok')"` -> `syntax ok`
2. **Attempt 0 (preflight, disclosed):** `python3 -B -I tests/ocr_local_smoke.py "<Chrome>" <scratchpad>/ocr-pre 8771 --preflight` (no OCR run; loads page and `tesseract.min.js` only)
3. **Attempt 1 (the run, ONCE):** `python3 -B -I tests/ocr_local_smoke.py "<Chrome>" <scratchpad>/ocr-run 8772` (exit code 0)

Total attempts of the OCR run: 1 (plus the preflight). No files deleted. No thresholds changed.

## Expectation change (U01, before the run)
After Sage's UI label changes, `tests/ocr_local_smoke.py` check U01 (UI honesty, the "check 7" group) was updated. New expectations for a complete extraction:
- visible text contains "Text and QR extraction finished. Scam analysis is not available yet."
- warning signs area reads "Not available yet"
- Save button is always disabled
- the old REVIEW patterns remain (any "all parts finished", "finished running", "Warning signs ... Ran" wording)

A mismatch with the new expectations gives FAIL; the old patterns give REVIEW. No other check or threshold changed.

## Verdicts (harness-printed, then Forge's classification where it differs)

| Check | Verdict | Note |
|---|---|---|
| ENV-START / ENV-END (7 vendor SHA-256) | PASS | no mismatches, both before and after |
| R-sms_main (main fixture) | PASS | exact match after whitespace normalisation, confidence 0.90, status complete |
| R-paragraph | PASS | exact, confidence 0.95, complete |
| R-qr_text | FAIL | see below |
| R-blank | PASS | empty text, partial + NO_TEXT |
| R-lowcontrast / noisy / tiny | MEASURED | lowcontrast exact (0.91); tiny word acc 0.857 (0.87); noisy garbage (0.19, partial + LOW_CONFIDENCE) |
| S-* (status rules, all 7) | PASS | |
| S-LOWCONF-e2e | PASS | noisy and qr_text both non-empty under 0.60 with LOW_CONFIDENCE |
| S-TRUNC-unit | PASS | |
| S-TRUNC-e2e | INCONCLUSIVE | not runnable with synthetic images |
| E01-block-all | PASS | |
| E09-recover-after-script-failure | PASS | |
| E02-block-core | FAIL | worker never terminated (see below) |
| E03-block-lang | FAIL | TIMEOUT after about 60 s instead of ASSET_LOAD_FAILED; worker never terminated |
| E04-timeout | harness printed FAIL; Forge classification: INCONCLUSIVE | the hold never engaged (`Fetch.enable` is not supported on the worker session in this Chrome: "'Fetch.enable' wasn't found"), so the scan completed normally. The pre-declared rule says INCONCLUSIVE when the condition under test was not established; the harness code printed FAIL because the result differed. The timeout path was NOT tested. |
| E05-cancel-at-worker-creation | PASS | terminate() called |
| E06-cancel-during-recognize | PASS | terminate() called; a page exception "Cannot read properties of null (reading 'postMessage')" from tesseract.min.js was logged (not judged by the harness) |
| E07-clear-during-ocr | PASS | |
| N-CONTROL | PASS | page and blob-worker external probes were logged (both failed to resolve) |
| N01-load, N02-process, N03-whole-run | PASS | see network section |
| N04-core-variant | MEASURED | `tesseract-core-relaxedsimd-lstm.wasm.js` |
| ST01 | PASS | |
| P01 | MEASURED | |
| U01 | PASS | new expectations met |

Harness COUNTS (as printed): `{'PASS': 25, 'INCONCLUSIVE': 1, 'FAIL': 4, 'MEASURED': 5} | tests recorded: 35`.
With E04 reclassified: PASS 25, FAIL 3 (R-qr_text, E02, E03), INCONCLUSIVE 2 (S-TRUNC-e2e, E04), MEASURED 5.

### R-qr_text FAIL (criteria applied as pre-declared, not changed)
Expected `'Scan this code to confirm your parcel delivery at Example Post.'`; recognized `'Scan this code to confirm your parcel delivery at\nExample Post.\n[=]: [=]\nge\nI ="\nTy\nJ | , f-\nLI L| " [= | J\nOpe:\n'`, confidence 0.54, partial + LOW_CONFIDENCE. All expected words are present; OCR also read the QR picture as junk characters, which the word-accuracy rule counts as errors (word acc 0.0 after clamping, char acc 0.2222). The QR itself was decoded: `https://example.test/parcel`. Judgement on whether the fixture or the rule should change belongs to Natty; Forge changed neither.

### Worker-cleanup issue: CONFIRMED in E02 and E03
- E02 (core blocked): `createWorker` rejected with an importScripts NetworkError; the page Worker Proxy log shows `"terminates": []` for the one Tesseract worker; CDP session `('worker.min.js', True)` still attached after 0.8 s.
- E03 (lang data blocked): `createWorker` never resolved (`createEnd: null`); worker `"terminates": []`, session still attached; result came after the 60 s default timeout as TIMEOUT.
- Not seen in E01 (no worker created), E04 (hold not engaged, normal completion), E05, E06, E07 (terminate called).
- Limitation: "never had terminate() called by page code" is measured by a `window.Worker` Proxy and CDP session state within about 0.8 s; the worker may be reclaimed later, which was not measured.

## Network result
- Phase 1 (initial load): 16 requests, all `127.0.0.1:8772` (favicon.ico 404). No external host.
- Phase 2 (cold UI scan of sms_main.png): 8 requests, all `127.0.0.1:8772`, plus one `blob:` (image preview) and one `data:application/octet-stream;base64,...` (OpenCV wasm, inside opencv-worker.js). No jsdelivr, no other host.
- Whole run: 111 CDP-logged requests (excluding the two deliberate controls), none external. Hosts seen: only 127.0.0.1:8772. dev-server logged 218 access lines.
- Core variant loaded: `tesseract-core-relaxedsimd-lstm.wasm.js` only (simd and plain variants never requested).
- Positive control worked: `page-control.example.test` and `worker-control.example.test` requests appeared in the log (as ERR_NAME_NOT_RESOLVED).
- Limitation: Chrome DevTools request log from one run with no CSP; the Fetch-domain interception was not available on workers, but Network logging of worker requests was (proven by the worker control).

## Storage result (ST01 PASS)
S0 (after load), S2 (after all scans), S3 (end) were identical: `idb: ['scamshield']` (the app's own DB, present from page load), `caches: []`, `localStorage: []`, `sessionStorage: []`, `opfs: []`, usage 1944 bytes (indexedDB). No tesseract/keyval names.

## Performance (measured, not judged; single run, headless, CDP overhead)
- Cold (fresh profile): tesseract.min.js request to worker ready 616 ms; createWorker 601 ms; recognize 113 ms; whole UI scan 1085 ms.
- Per fixture recognize_ms: 20 (blank) to 194 (paragraph); noisy 1566 ms outlier (total scan 2423 ms). Total scan wall 804 to 1046 ms for the non-noisy fixtures.
- Heap: page JS heap peak 1.4 to 3.7 MB; Tesseract worker JS heap about 5.0 to 5.3 MB (WebAssembly memory not included); opencv worker JS heap 0.9 MB, 15.8 to 16.5 MB on cold and noisy scans. Chrome group RSS sum about 970 to 1137 MB (all processes, not per worker). performance.memory after cold scan 14.6 MB, 6.6 MB after forced GC.

## Not covered
No CSP, no offline/service-worker test, one browser (Chrome headless), one run (no flakiness data), no manual or screen-reader checks, E04 timeout path untested, end-to-end truncation untested, Windows/Linux/Firefox/Safari not tested.

## Output truncation note
The raw run output was 31 MB because two lines contained the full OpenCV wasm `data:` URL (about 15.6 MB each). In the pasted output below, every line is cut to 1800 characters and the `data:` URL lines are cut after about 60 characters of base64, marked in the text. Nothing else was edited. The raw files are in the session scratchpad (`run.txt`, `preflight.txt`) and may be cleared.

## Raw output: attempt 0 (preflight), lines cut to 900 characters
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
   1x [local] page Document http://127.0.0.1:8771/  status=200
   1x [local] page Stylesheet http://127.0.0.1:8771/css/base.css  status=200
   1x [local] page Other http://127.0.0.1:8771/favicon.ico  status=404
   1x [local] page Script http://127.0.0.1:8771/js/analysis/index.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/app.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/extraction/index.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/extraction/ocr.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/storage/db.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/storage/errors.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/storage/index.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/storage/schema.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/ui/dialogs.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/ui/messages.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/ui/preview.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/ui/render.js  status=200
   1x [local] page Script http://127.0.0.1:8771/js/ui/upload.js  status=200
instrument present: object function native-or-proxy
PREFLIGHT tesseract.min.js load (no worker, no OCR): {'loaded': True, 'hasCreateWorker': 'function', 'keys': ['languages', 'OEM', 'PSM', 'createScheduler', 'createWorker', 'setLogging', 'recognize', 'detect']}
PREFLIGHT storage: {'idb': ['scamshield'], 'caches': [], 'localStorage': [], 'sessionStorage': [], 'opfs': [], 'estimateUsage': 1944, 'estimateDetails': {'indexedDB': 1944}, 'cdp_usage_bytes': 1944, 'cdp_usage_breakdown': {'indexeddb': 1944}}

PROCESS CLEANUP: processes matching this run's work dir, dev-server.py on the port, or remote-debugging-pipe: ['56814 /bin/zsh -c source USER_HOME/.claude/shell-snapshots/snapshot-zsh-1795305129251-t5autw.sh 2>/dev/null || true && \\builtin setopt NO_EXTENDED_GLOB NO_BARE_GLOB_QUAL NO_BRACE_CCL NO_MAGIC_EQUAL_SUBST NO_EQUALS 2>/dev/null || true && { \\builtin unalias -- \'which\'; \\builtin unset -f -- \'which\'; } >/dev/null 2>&1 || true && { \\builtin unalias -- \'unsetenv\'; \\builtin unset -f -- \'unsetenv\'; } >/dev/null 2>&1 || true && eval \'python3 -B -I tests/ocr_local_smoke.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/ocr-pre 8771 --preflight 2>&1 | tee <tmp>
```

## Raw output: attempt 1 (the run)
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
   1x [local] page Document http://127.0.0.1:8772/  status=200
   1x [local] page Stylesheet http://127.0.0.1:8772/css/base.css  status=200
   1x [local] page Other http://127.0.0.1:8772/favicon.ico  status=404
   1x [local] page Script http://127.0.0.1:8772/js/analysis/index.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/app.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/extraction/index.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/extraction/ocr.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/storage/db.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/storage/errors.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/storage/index.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/storage/schema.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/ui/dialogs.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/ui/messages.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/ui/preview.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/ui/render.js  status=200
   1x [local] page Script http://127.0.0.1:8772/js/ui/upload.js  status=200
instrument present: object function native-or-proxy

STORAGE S0 (after page load, before any scan): {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1944, "estimateDetails": {"indexedDB": 1944}, "cdp_usage_bytes": 1944, "cdp_usage_breakdown": {"indexeddb": 1944}}
MEMORY idle (after load): {"performance.memory.usedJSHeapSize": 1100987, "CDP Runtime.getHeapUsage.usedSize": 996080, "CDP Performance.getMetrics.JSHeapUsedSize": 996080, "chrome_group_rss_kb,procs": [995376, 11]}

PHASE 2 (screenshot processing: cold UI scan of sms_main.png) requests = 8
   1x [noted-blob] page Image blob:http://127.0.0.1:8772/bfa5dd2d-2014-478c-a8e8-b9a510c74da6  status=200
   1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
   1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=200
   1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/worker.min.js  status=None
   1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
   1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
   1x [local] worker:worker.min.js Other http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
   1x [local] worker:worker.min.js Fetch http://127.0.0.1:8772/vendor/tesseract/lang/eng.traineddata.gz  status=200
COLD UI raw: {"e0": 124, "e1": 369, "t": {"uiStart": 1221, "uiEnd": 2305.9000000953674, "scriptStart": 1570.2000002861023, "scriptResponseEnd": 1571.7000002861023, "tess": {"createStart": 1585.5, "createEnd": 2186.5, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 2186.5, "end": 2299.4000000953674, "rawConfidence": 90, "textLength": 101}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 1243.2000002861023, "terminates": [1569.2000002861023]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 1585.9000000953674, "terminates": [2299.5]}]}, "peaks": {"page_heap_used": 1613288, "page_heap_total": 4718592, "worker[opencv-worker.js]_heap_used": 16523544, "worker[opencv-worker.js]_heap_total": 17416192, "chrome_group_rss_kb": 969376, "worker[worker.min.js]_heap_used": 5313976, "worker[worker.min.js]_heap_total": 7225344, "samples": 10, "sample_errors": 4, "rss_process_count_max": 11}, "rss0": [995376, 11], "mem_after": {"performance.memory.usedJSHeapSize": 14589621, "CDP Runtime.getHeapUsage.usedSize": 1637320, "CDP Performance.getMetrics.JSHeapUsedSize": 1637320, "chrome_group_rss_kb,procs": [969488, 11]}, "mem_after_gc": {"performance.memory.usedJSHeapSize": 6614054, "CDP Runtime.getHeapUsage.usedSize": 1001664, "CDP Performance.getMetrics.JSHeapUsedSize": 1001664, "chrome_group_rss_kb,procs": [964784, 11]}, "console": [], "sessions": [["opencv-worker.js", false],
COLD UI visible text:
  status: 'Text and QR extraction finished. Scam analysis is not available yet.' 
  results: 'Outcome\n\nText and QR extraction finished. Scam analysis is not available yet.\n\nText reading (OCR)\nRead, confidence about 90%\nQR code reading\nNo QR code found\nImage processing steps\nShown in Processing steps\nWarning signs\nNot available yet\n\nNote: No QR code was found\n\nIf the screenshot has a QR code, a closer or sharper image may help.\n\nTechnical details\nText found in the screenshot\nURGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n\nWarning signs\n\nScam analysis is not available yet, so no warning signs are reported. This is not a conclusion about the screenshot. See the limitations below.\n\nWhat this check cannot tell you\nTemporary stub: no analysis rules are implemented yet, so no signs are reported.' 
  steps: 'Grayscale: ran (1 ms)\nAlways done: text reading and QR detection work on brightness, not color.\nUpscale: skipped\nThe image is 1080 pixels wide, which is not small (limit for enlarging: 800), so it is not enlarged.\nContrast: skipped\nMeasured brightness range is 255 of 255, which is not low (limit 80), so contrast is left alone.\nThreshold: skipped\nContrast is not low, so thresholding is not needed.\nOriginal image\nGrayscale\nImage given to text reading (OCR)' 
  save button disabled: True | save hint: 'Saving will be available once scam analysis is added.'

--- scan sms_main: harness wall 0.98 s; in-page wall 975.0999999046326
    result: {"status": "complete", "ocr": {"text": "URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n", "confidence": 0.9, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 1, "ocrMs": 703, "qrMs": 30}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    tess: {"tess": {"createStart": 4298.5, "createEnd": 4880, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 4880, "end": 4990.200000286102, "rawConfidence": 90, "textLength": 101}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 4019.800000190735, "terminates": [4286.700000286102]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 4298.700000286102, "terminates": [4990.200000286102]}]}
    peaks: {"page_heap_used": 1626308, "page_heap_total": 3145728, "worker[opencv-worker.js]_heap_used": 935728, "worker[opencv-worker.js]_heap_total": 3096576, "chrome_group_rss_kb": 1001072, "worker[worker.min.js]_heap_used": 5290288, "worker[worker.min.js]_heap_total": 7225344, "samples": 10, "sample_errors": 4, "rss_process_count_max": 11}

--- scan paragraph: harness wall 1.05 s; in-page wall 1046
    result: {"status": "complete", "ocr": {"text": "The community garden meeting has moved to Thursday\nevening. Please bring your own gloves and a reusable\nwater bottle. Parking is available behind the library, and the\nside gate will be open from six o'clock until eight.\n", "confidence": 0.95, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 2, "ocrMs": 750, "qrMs": 50}, "previews": [{"kind": "original", "width": 1080, "height": 620}, {"kind": "grayscale", "width": 1080, "height": 620}, {"kind": "ocrInput", "width": 1080, "height": 620}], "applied": ["grayscale:undefined"]}
    tess: {"tess": {"createStart": 6526.10000038147, "createEnd": 7069.400000095367, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 7069.400000095367, "end": 7263.800000190735, "rawConfidence": 95, "textLength": 220}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 6227.300000190735, "terminates": [6513.400000095367]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 6526.300000190735, "terminates": [7263.900000095367]}]}
    peaks: {"page_heap_used": 2004836, "page_heap_total": 5242880, "worker[opencv-worker.js]_heap_used": 935676, "worker[opencv-worker.js]_heap_total": 2834432, "chrome_group_rss_kb": 992064, "worker[worker.min.js]_heap_used": 5271840, "worker[worker.min.js]_heap_total": 7487488, "samples": 11, "sample_errors": 4, "rss_process_count_max": 11}

--- scan qr_text: harness wall 0.99 s; in-page wall 986.8999996185303
    result: {"status": "partial", "ocr": {"text": "Scan this code to confirm your parcel delivery at\nExample Post.\n[=]: [=]\nge\nI =\"\nTy\nJ | , f-\nLI L| \" [= | J\nOpe:\n", "confidence": 0.54, "language": "eng"}, "qr": {"status": "found", "items": [{"value": "https://example.test/parcel"}]}, "errors": [], "warnings": [{"code": "LOW_CONFIDENCE", "message": "Text reading confidence was about 54%, below the 60% level used here, so the text may contain mistakes."}], "timings": {"preprocessMs": 2, "ocrMs": 655, "qrMs": 94}, "previews": [{"kind": "original", "width": 1080, "height": 760}, {"kind": "grayscale", "width": 1080, "height": 760}, {"kind": "ocrInput", "width": 1080, "height": 760}, {"kind": "qrOverlay", "width": 1080, "height": 760}], "applied": ["grayscale:undefined"]}
    tess: {"tess": {"createStart": 8835.5, "createEnd": 9316.400000095367, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 9316.400000095367, "end": 9477.400000095367, "rawConfidence": 54, "textLength": 113}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 8496.700000286102, "terminates": [8822.300000190735]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 8835.700000286102, "terminates": [9477.5]}]}
    peaks: {"page_heap_used": 1501572, "page_heap_total": 5242880, "worker[opencv-worker.js]_heap_used": 935728, "worker[opencv-worker.js]_heap_total": 2834432, "chrome_group_rss_kb": 1054000, "worker[worker.min.js]_heap_used": 5288232, "worker[worker.min.js]_heap_total": 7225344, "samples": 10, "sample_errors": 4, "rss_process_count_max": 11}

--- scan lowcontrast: harness wall 0.98 s; in-page wall 974.7999997138977
    result: {"status": "complete", "ocr": {"text": "URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n", "confidence": 0.91, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 6, "ocrMs": 701, "qrMs": 31}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined", "contrast:undefined"]}
    tess: {"tess": {"createStart": 10987.60000038147, "createEnd": 11566, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 11566, "end": 11678.900000095367, "rawConfidence": 91, "textLength": 101}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 10708, "terminates": [10978.10000038147]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 10987.700000286102, "terminates": [11679]}]}
    peaks: {"page_heap_used": 1659396, "page_heap_total": 4718592, "worker[opencv-worker.js]_heap_used": 935728, "worker[opencv-worker.js]_heap_total": 3096576, "chrome_group_rss_kb": 1080304, "worker[worker.min.js]_heap_used": 5316556, "worker[worker.min.js]_heap_total": 7225344, "samples": 10, "sample_errors": 4, "rss_process_count_max": 11}

--- scan noisy: harness wall 2.44 s; in-page wall 2422.9000000953674
    result: {"status": "partial", "ocr": {"text": "Ca =\nURGENT: Cs\nUHG: NT! Your \u2018accoul ni Eat Loan i\n0 ae en des od a ) Example Bank is Le\n. bared on y at hitps://example te Sohn\nay ge hing LittPS [lexample testi ain with no\n 24hours | ai - thogin within\nCome a Cee eras ol oo we\nLo and oo a .\n5 . a =. a . nn oe\nca ee Ca\neo a a 0 = a.\na a .\n- a a Sa die -\na a\na a\noo Son Ln So ae =\nCo Lo\nGls nae a emis Gos An Sy Sen oe\ni: Lair RE RL See pe aa Lae a a -\n", "confidence": 0.19, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}, {"code": "LOW_CONFIDENCE", "message": "Text reading confidence was about 19%, below the 60% level used here, so the text may contain mistakes."}], "timings": {"preprocessMs": 2, "ocrMs": 2101, "qrMs": 68}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    tess: {"tess": {"createStart": 13255.700000286102, "createEnd": 13774.200000286102, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 13774.200000286102, "end": 15340.200000286102, "rawConfidence": 19, "textLength": 406}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 12924.900000095367, "terminates": [13239.5]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 13255.800000190735, "terminates": [15340.300000190735]}]}
    peaks: {"page_heap_used": 3778760, "page_heap_total": 6569984, "worker[opencv-worker.js]_heap_used": 16523544, "worker[opencv-worker.js]_heap_total": 17416192, "chrome_group_rss_kb": 1164560, "worker[worker.min.js]_heap_used": 5595520, "worker[worker.min.js]_heap_total": 7487488, "samples": 19, "sample_errors": 13, "rss_process_count_max": 11}

--- scan tiny: harness wall 0.86 s; in-page wall 860.0999999046326
    result: {"status": "complete", "ocr": {"text": "URGENT: Your account at Example Bank is locked. Verify at https://example testlogin within 24 hours\n", "confidence": 0.87, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 1, "ocrMs": 566, "qrMs": 65}, "previews": [{"kind": "original", "width": 1080, "height": 200}, {"kind": "grayscale", "width": 1080, "height": 200}, {"kind": "ocrInput", "width": 1080, "height": 200}], "applied": ["grayscale:undefined"]}
    tess: {"tess": {"createStart": 16864.800000190735, "createEnd": 17355.10000038147, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 17355.200000286102, "end": 17420.60000038147, "rawConfidence": 87, "textLength": 100}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 16562.700000286102, "terminates": [16854.800000190735]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 16865, "terminates": [17420.700000286102]}]}
    peaks: {"page_heap_used": 3842384, "page_heap_total": 6832128, "worker[opencv-worker.js]_heap_used": 935728, "worker[opencv-worker.js]_heap_total": 2834432, "chrome_group_rss_kb": 1090656, "samples": 10, "sample_errors": 3, "rss_process_count_max": 11}

--- scan blank: harness wall 0.81 s; in-page wall 804.4000000953674
    result: {"status": "partial", "ocr": {"text": "", "confidence": 0, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}, {"code": "NO_TEXT", "message": "No text was found in this image."}], "timings": {"preprocessMs": 4, "ocrMs": 542, "qrMs": 31}, "previews": [{"kind": "original", "width": 800, "height": 400}, {"kind": "grayscale", "width": 800, "height": 400}, {"kind": "ocrInput", "width": 800, "height": 400}], "applied": ["grayscale:undefined", "contrast:undefined"]}
    tess: {"tess": {"createStart": 18911.400000095367, "createEnd": 19426.700000286102, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 19426.700000286102, "end": 19446.5, "rawConfidence": 0, "textLength": 0}]}, "workers": [{"url": "http://127.0.0.1:8772/js/extraction/opencv-worker.js", "t": 18644.800000190735, "terminates": [18904.900000095367]}, {"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 18911.5, "terminates": [19446.700000286102]}]}
    peaks: {"page_heap_used": 2562592, "page_heap_total": 5931008, "worker[opencv-worker.js]_heap_used": 935728, "worker[opencv-worker.js]_heap_total": 2834432, "chrome_group_rss_kb": 1099728, "samples": 9, "sample_errors": 3, "rss_process_count_max": 11}

STORAGE S2 (after cold UI scan + all fixture scans): {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1944, "estimateDetails": {"indexedDB": 1944}, "cdp_usage_bytes": 1944, "cdp_usage_breakdown": {"indexeddb": 1944}}

[S-TRUNC-unit] PASS: cleanOcrText unit checks run in the page (truncation at 20000, surrogate, control chars, non-string)
    {"MAX": 20000, "MIN_CONF": 0.6, "a": {"len": 20000, "truncated": true}, "b": {"len": 19999, "truncated": true, "lastCode": 97}, "c": {"text": "xyz\n\tw", "truncated": false}, "d": {"text": "", "truncated": false}}

[S-TRUNC-e2e] INCONCLUSIVE: end-to-end OCR_TEXT_TRUNCATED -> partial
    Not run: no synthetic image can make Tesseract return more than 20000 characters within the pixel and time limits; only the unit-level check above exists.

[E01-block-all] PASS: block /vendor/tesseract/* (script cannot load): expect ASSET_LOAD_FAILED, partial, ocr null, no CDN
    problems: none
    options: {}; blocked=['*/vendor/tesseract/*']; hold=None; held requests=0
    result: {"status": "partial", "ocr": null, "qr": {"status": "none", "items": []}, "errors": [{"code": "ASSET_LOAD_FAILED", "message": "The text reading engine could not be loaded."}], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 1, "ocrMs": 0, "qrMs": 30}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    in-page wall 267 ms; progress msgs: ['Loading the image engine', 'Loading the image engine', 'Preparing the original image', 'Looking for a QR code', 'Preparing previews', 'Reading text']
    Tesseract Worker objects (page Proxy log): []
    CDP worker.min.js sessions (new this test): []  [still attached: []]
    tess hook log: {"createStart": null, "createEnd": null, "createErr": null, "createArgs": null, "recognize": []}
    requests:
       1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=None FAILED=('', 'inspector')
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
    console:

[E09-recover-after-script-failure] PASS: same page, assets unblocked after E01: a retry should complete
    result: {"status": "complete", "ocr": {"text": "URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n", "confidence": 0.9, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 1, "ocrMs": 645, "qrMs": 31}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    external requests: []

[E02-block-core] FAIL: block /vendor/tesseract/core/* only (worker loads, core fails): expect ASSET_LOAD_FAILED
    problems: 1 of 1 Tesseract Worker object(s) NEVER had terminate() called by page code
    options: {}; blocked=['*/vendor/tesseract/core/*']; hold=None; held requests=0
    result: {"status": "partial", "ocr": null, "qr": {"status": "none", "items": []}, "errors": [{"code": "ASSET_LOAD_FAILED", "message": "The text reading engine or its language data could not be loaded."}], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 2, "ocrMs": 0, "qrMs": 31}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    in-page wall 728.6999998092651 ms; progress msgs: ['Preparing the original image', 'Looking for a QR code', 'Preparing previews', 'Reading text', 'Loading the text reading engine', 'Loading the text reading engine']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 1411.5, "terminates": []}]
    CDP worker.min.js sessions (new this test): [('worker.min.js', True)]  [still attached: [('worker.min.js', True)]]
    tess hook log: {"createStart": 1411.3000001907349, "createEnd": 1864.5, "createErr": "NetworkError: Failed to execute 'importScripts' on 'WorkerGlobalScope': The script at 'http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js' failed to load.", "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobU
    requests:
       1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=None FAILED=('', 'inspector')
    console:
    page EXCEPTION: Error: NetworkError: Failed to execute 'importScripts' on 'WorkerGlobalScope': The script at 'http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js' failed to load.
        at http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js:2:50948
        at t.onmessage

[E03-block-lang] FAIL: block /vendor/tesseract/lang/* only (language data fails): expect ASSET_LOAD_FAILED
    problems: error codes ['TIMEOUT'], expected ASSET_LOAD_FAILED; 1 of 1 Tesseract Worker object(s) NEVER had terminate() called by page code
    options: {}; blocked=['*/vendor/tesseract/lang/*']; hold=None; held requests=0
    result: {"status": "partial", "ocr": null, "qr": {"status": "none", "items": []}, "errors": [{"code": "TIMEOUT", "message": "Text reading took too long and was stopped."}], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 2, "ocrMs": 0, "qrMs": 30}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    in-page wall 60289.10000038147 ms; progress msgs: ['Reading text', 'Loading the text reading engine', 'Loading the text reading engine', 'Loading the text reading engine', 'Loading the text reading engine', 'Loading the English language data']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 1434.3000001907349, "terminates": []}]
    CDP worker.min.js sessions (new this test): [('worker.min.js', True)]  [still attached: [('worker.min.js', True)]]
    tess hook log: {"createStart": 1434.0999999046326, "createEnd": null, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": []}
    requests:
       1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
       1x [local] worker:worker.min.js Fetch http://127.0.0.1:8772/vendor/tesseract/lang/eng.traineddata.gz  status=None FAILED=('', 'inspector')
    console:
    page EXCEPTION: Error: TypeError: Failed to fetch
        at http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js:2:50948
        at t.onmessage (http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js:2:51420)

[E04-timeout] FAIL: timeoutMs=8000 with language data request held (never answered): expect TIMEOUT, worker terminated
    problems: status complete != partial; ocr not null; error codes [], expected TIMEOUT
    NOTE: the lang-data hold never engaged (no paused request), so the timeout condition was not established
    options: {'timeoutMs': 8000}; blocked=[]; hold=*eng.traineddata.gz*; held requests=0
    result: {"status": "complete", "ocr": {"text": "URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n", "confidence": 0.9, "language": "eng"}, "qr": {"status": "none", "items": []}, "errors": [], "warnings": [{"code": "NO_QR", "message": "No QR code could be read in this image."}], "timings": {"preprocessMs": 1, "ocrMs": 775, "qrMs": 34}, "previews": [{"kind": "original", "width": 1080, "height": 420}, {"kind": "grayscale", "width": 1080, "height": 420}, {"kind": "ocrInput", "width": 1080, "height": 420}], "applied": ["grayscale:undefined"]}
    in-page wall 1060 ms; progress msgs: ['Loading the text reading engine', 'Loading the text reading engine', 'Reading text', 'Reading text', 'Reading text', 'Reading text']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 1461.1000003814697, "terminates": [2200.1000003814697]}]
    CDP worker.min.js sessions (new this test): [('worker.min.js', False)]  [still attached: []]
    tess hook log: {"createStart": 1460.9000000953674, "createEnd": 2082.9000000953674, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 2082.9000000953674, "end": 2200, "rawConfidence": 90, "textLength": 101}]}
    requests:
       1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
       1x [local] worker:worker.min.js Fetch http://127.0.0.1:8772/vendor/tesseract/lang/eng.traineddata.gz  status=200
    console:

[E05-cancel-at-worker-creation] PASS: abort the signal when the Tesseract Worker is created: expect failed/CANCELLED, worker terminated
    problems: none
    options: {'abortOn': 'tessWorker'}; blocked=[]; hold=None; held requests=0
    result: {"status": "failed", "ocr": null, "qr": {"status": "failed", "items": []}, "errors": [{"code": "CANCELLED", "message": "Processing was cancelled."}], "warnings": [], "timings": {"preprocessMs": 0, "ocrMs": 0, "qrMs": 0}, "previews": [], "applied": []}
    in-page wall 280.59999990463257 ms; progress msgs: ['Loading the image engine', 'Preparing the original image', 'Looking for a QR code', 'Preparing previews', 'Reading text', 'Loading the text reading engine']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 1421.8000001907349, "terminates": [1945.5999999046326]}]
    CDP worker.min.js sessions (new this test): [('worker.min.js', False)]  [still attached: []]
    tess hook log: {"createStart": 1421.5999999046326, "createEnd": 1945.5999999046326, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": []}
    requests:
       1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
       1x [local] worker:worker.min.js Fetch http://127.0.0.1:8772/vendor/tesseract/lang/eng.traineddata.gz  status=200
    console:

[E06-cancel-during-recognize] PASS: abort the signal when recognize() starts: expect failed/CANCELLED, worker terminated
    problems: none
    options: {'abortOn': 'recognize'}; blocked=[]; hold=None; held requests=0
    result: {"status": "failed", "ocr": null, "qr": {"status": "failed", "items": []}, "errors": [{"code": "CANCELLED", "message": "Processing was cancelled."}], "warnings": [], "timings": {"preprocessMs": 0, "ocrMs": 0, "qrMs": 0}, "previews": [], "applied": []}
    in-page wall 843.6999998092651 ms; progress msgs: ['Loading the text reading engine', 'Loading the English language data', 'Loading the English language data', 'Loading the English language data', 'Loading the text reading engine', 'Loading the text reading engine']
    Tesseract Worker objects (page Proxy log): [{"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 1455.8000001907349, "terminates": [1987.9000000953674]}]
    CDP worker.min.js sessions (new this test): [('worker.min.js', False)]  [still attached: []]
    tess hook log: {"createStart": 1455.5999999046326, "createEnd": 1987.8000001907349, "createErr": null, "createArgs": {"lang": "eng", "oem": 1, "optionKeys": ["workerPath", "corePath", "langPath", "gzip", "cacheMethod", "workerBlobURL", "lstmOnly", "logger"], "opts": {"workerPath": "/vendor/tesseract/worker.min.js", "corePath": "/vendor/tesseract/core", "langPath": "/vendor/tesseract/lang", "gzip": true, "cacheMethod": "none", "workerBlobURL": false, "lstmOnly": true}}, "recognize": [{"start": 1987.8000001907349}]}
    requests:
       1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
       1x [local] worker:worker.min.js Fetch http://127.0.0.1:8772/vendor/tesseract/lang/eng.traineddata.gz  status=200
    console:
    page EXCEPTION: TypeError: Cannot read properties of null (reading 'postMessage')
        at http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js:2:58419
        at p (http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js:2:52310)
        at Generator.<anonymous> (http://127.0.0.1:8772/vendor/tesseract/tes

[E07-clear-during-ocr] PASS: UI: click 'Clear current scan' when recognize() starts; UI must be empty, no late result, worker terminated
    problems: none
    UI after 4 s: {"status": "Scan cleared. Waiting for a screenshot.", "results": "Results will appear here after you choose a screenshot.", "steps": "Steps and image previews will appear here after you choose a screenshot.", "saveDisabled": true, "busy": "false", "recognize": [{"start": 1930.7000002861023}]}
    Tesseract Worker objects: [{"url": "http://127.0.0.1:8772/vendor/tesseract/worker.min.js", "t": 1410.2000002861023, "terminates": [1930.8000001907349]}]
    CDP sessions: [('worker.min.js', False), ('worker.min.js', False)]
    requests:
       1x [noted-blob] page Image blob:http://127.0.0.1:8772/69f1d627-c6b2-43d8-a2b5-845b1caf4dbe  status=200
       1x [local] page Script http://127.0.0.1:8772/js/extraction/opencv-worker.js  status=None
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js  status=200
       1x [local] page Script http://127.0.0.1:8772/vendor/tesseract/worker.min.js  status=None
       1x [noted-data] worker:opencv-worker.js Other data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
       1x [local] worker:opencv-worker.js Other http://127.0.0.1:8772/vendor/opencv/opencv.js  status=200
       1x [local] worker:worker.min.js Other http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js  status=200
       1x [local] worker:worker.min.js Fetch http://127.0.0.1:8772/vendor/tesseract/lang/eng.traineddata.gz  status=200

[N-CONTROL] PASS: positive control: a deliberate external request from the page and from a blob worker must appear in the log
    page-control seen: 1; worker-control seen (worker session): 1
    all rows in this control window:
       1x [noted-blob] page Script blob:http://127.0.0.1:8772/b918a9c3-9a67-4cd1-bc3d-049abb3f1087  status=None
       1x [EXTERNAL] page Fetch https://page-control.example.test/probe  status=None FAILED=('net::ERR_NAME_NOT_RESOLVED', None)
       1x [EXTERNAL] worker:b918a9c3-9a67-4cd1-bc3d-049abb3f1087 Fetch http://worker-control.example.test/probe  status=None FAILED=('net::ERR_NAME_NOT_RESOLVED', None)

STORAGE S3 (end of run): {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1944, "estimateDetails": {"indexedDB": 1944}, "cdp_usage_bytes": 1944, "cdp_usage_breakdown": {"indexeddb": 1944}}

================ RECOGNITION vs EXPECTED ================

[R-sms_main] PASS: recognition of clean fixture sms_main (exact=PASS, word acc>=0.90=REVIEW)
    EXPECTED : 'URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours'
    RECOGNIZED: 'URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n'
    status=complete confidence=0.9 warnings=['NO_QR'] errors=[] qr={"status": "none", "items": []}
    accuracy: {'exact': True, 'word_acc': 1.0, 'char_acc': 1.0, 'word_dist': 0, 'char_dist': 0}

[S-sms_main] PASS: status rules for sms_main: status=complete
    problems: none (status, warnings and confidence agree with the documented conditions)

[R-paragraph] PASS: recognition of clean fixture paragraph (exact=PASS, word acc>=0.90=REVIEW)
    EXPECTED : "The community garden meeting has moved to Thursday evening. Please bring your own gloves and a reusable water bottle. Parking is available behind the library, and the side gate will be open from six o'clock until eight."
    RECOGNIZED: "The community garden meeting has moved to Thursday\nevening. Please bring your own gloves and a reusable\nwater bottle. Parking is available behind the library, and the\nside gate will be open from six o'clock until eight.\n"
    status=complete confidence=0.95 warnings=['NO_QR'] errors=[] qr={"status": "none", "items": []}
    accuracy: {'exact': True, 'word_acc': 1.0, 'char_acc': 1.0, 'word_dist': 0, 'char_dist': 0}

[S-paragraph] PASS: status rules for paragraph: status=complete
    problems: none (status, warnings and confidence agree with the documented conditions)

[R-qr_text] FAIL: recognition of clean fixture qr_text (exact=PASS, word acc>=0.90=REVIEW)
    EXPECTED : 'Scan this code to confirm your parcel delivery at Example Post.'
    RECOGNIZED: 'Scan this code to confirm your parcel delivery at\nExample Post.\n[=]: [=]\nge\nI ="\nTy\nJ | , f-\nLI L| " [= | J\nOpe:\n'
    status=partial confidence=0.54 warnings=['LOW_CONFIDENCE'] errors=[] qr={"status": "found", "items": [{"value": "https://example.test/parcel"}]}
    accuracy: {'exact': False, 'word_acc': 0.0, 'char_acc': 0.2222, 'word_dist': 17, 'char_dist': 49}

[S-qr_text] PASS: status rules for qr_text: status=partial
    problems: none (status, warnings and confidence agree with the documented conditions)

[R-lowcontrast] MEASURED: degraded fixture lowcontrast: accuracy recorded only; judged by the S checks
    EXPECTED : 'URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours'
    RECOGNIZED: 'URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n'
    status=complete confidence=0.91 warnings=['NO_QR'] errors=[] qr={"status": "none", "items": []}
    accuracy: {'exact': True, 'word_acc': 1.0, 'char_acc': 1.0, 'word_dist': 0, 'char_dist': 0}

[S-lowcontrast] PASS: status rules for lowcontrast: status=complete
    problems: none (status, warnings and confidence agree with the documented conditions)

[R-noisy] MEASURED: degraded fixture noisy: accuracy recorded only; judged by the S checks
    EXPECTED : 'URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours'
    RECOGNIZED: 'Ca =\nURGENT: Cs\nUHG: NT! Your ‘accoul ni Eat Loan i\n0 ae en des od a ) Example Bank is Le\n. bared on y at hitps://example te Sohn\nay ge hing LittPS [lexample testi ain with no\n 24hours | ai - thogin within\nCome a Cee eras ol oo we\nLo and oo a .\n5 . a =. a . nn oe\nca ee Ca\neo a a 0 = a.\na a .\n- a a Sa die -\na a\na a\noo Son Ln So ae =\nCo Lo\nGls nae a emis Gos An Sy Sen oe\ni: Lair RE RL See pe aa Lae a a -\n'
    status=partial confidence=0.19 warnings=['NO_QR', 'LOW_CONFIDENCE'] errors=[] qr={"status": "none", "items": []}
    accuracy: {'exact': False, 'word_acc': 0.0, 'char_acc': 0.0, 'word_dist': 109, 'char_dist': 325}

[S-noisy] PASS: status rules for noisy: status=partial
    problems: none (status, warnings and confidence agree with the documented conditions)

[R-tiny] MEASURED: degraded fixture tiny: accuracy recorded only; judged by the S checks
    EXPECTED : 'URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours'
    RECOGNIZED: 'URGENT: Your account at Example Bank is locked. Verify at https://example testlogin within 24 hours\n'
    status=complete confidence=0.87 warnings=['NO_QR'] errors=[] qr={"status": "none", "items": []}
    accuracy: {'exact': False, 'word_acc': 0.8571, 'char_acc': 0.98, 'word_dist': 2, 'char_dist': 2}

[S-tiny] PASS: status rules for tiny: status=complete
    problems: none (status, warnings and confidence agree with the documented conditions)

[R-blank] PASS: blank image recognition (recorded)
    EXPECTED : ''
    RECOGNIZED: ''
    status=partial confidence=0 warnings=['NO_QR', 'NO_TEXT'] errors=[] qr={"status": "none", "items": []}
    accuracy: None
    PASS only if recognized text is empty

[S-blank] PASS: status rules for blank: status=partial
    problems: none (status, warnings and confidence agree with the documented conditions)

[S-LOWCONF-e2e] PASS: LOW_CONFIDENCE end to end (non-empty text with confidence < 0.60 -> partial + LOW_CONFIDENCE)
    a fixture with non-empty text under 0.60 occurred: True

[N01-load] PASS: PHASE 1 initial app/local-asset load: every request to 127.0.0.1
    16 requests; external: []
       1x [local] page Document http://127.0.0.1:8772/  status=200
       1x [local] page Stylesheet http://127.0.0.1:8772/css/base.css  status=200
       1x [local] page Other http://127.0.0.1:8772/favicon.ico  status=404
       1x [local] page Script http://127.0.0.1:8772/js/analysis/index.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/app.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/extraction/index.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/extraction/ocr.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/storage/db.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/storage/errors.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/storage/index.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/storage/schema.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/ui/dialogs.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/ui/messages.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/ui/preview.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/ui/render.js  status=200
       1x [local] page Script http://127.0.0.1:8772/js/ui/upload.js  status=200

[N02-process] PASS: PHASE 2 screenshot processing (cold UI scan): every request to 127.0.0.1; none to jsdelivr or any other host
    8 requests; external: []
    noted data/blob: ['blob:http://127.0.0.1:8772/bfa5dd2d-2014-478c-a8e8-b9a510c74', 'data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39'] ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]

[N03-whole-run] PASS: all requests of the whole run (loads, 7 fixtures + UI scan + error tests), excluding the deliberate controls: none external
    111 requests logged by CDP; external: []
    dev-server access log lines: 218

Tesseract core variant(s) requested over the whole run: ['tesseract-core-relaxedsimd-lstm.wasm.js'] | from CDP rows (worker sessions) and page rows
Distinct URLs requested over the whole run (CDP):
   [local] http://127.0.0.1:8772/
   [local] http://127.0.0.1:8772/css/base.css
   [local] http://127.0.0.1:8772/favicon.ico
   [local] http://127.0.0.1:8772/js/analysis/index.js
   [local] http://127.0.0.1:8772/js/app.js
   [local] http://127.0.0.1:8772/js/extraction/index.js
   [local] http://127.0.0.1:8772/js/extraction/ocr.js
   [local] http://127.0.0.1:8772/js/extraction/opencv-worker.js
   [local] http://127.0.0.1:8772/js/storage/db.js
   [local] http://127.0.0.1:8772/js/storage/errors.js
   [local] http://127.0.0.1:8772/js/storage/index.js
   [local] http://127.0.0.1:8772/js/storage/schema.js
   [local] http://127.0.0.1:8772/js/ui/dialogs.js
   [local] http://127.0.0.1:8772/js/ui/messages.js
   [local] http://127.0.0.1:8772/js/ui/preview.js
   [local] http://127.0.0.1:8772/js/ui/render.js
   [local] http://127.0.0.1:8772/js/ui/upload.js
   [local] http://127.0.0.1:8772/vendor/opencv/opencv.js
   [local] http://127.0.0.1:8772/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
   [local] http://127.0.0.1:8772/vendor/tesseract/lang/eng.traineddata.gz
   [local] http://127.0.0.1:8772/vendor/tesseract/tesseract.min.js
   [local] http://127.0.0.1:8772/vendor/tesseract/worker.min.js
   [noted-blob] blob:http://127.0.0.1:8772/bfa5dd2d-2014-478c-a8e8-b9a510c74da6
   [noted-data] data:application/octet-stream;base64,AGFzbQEAAAAB9C/CBGAEf39/fwBgA39/fwBgA39/fwF/YAABf2ABfwF/YAJ/ ...[data: URL truncated by Forge for the evidence file; original line is ~15.6 MB]
dev-server log (distinct paths served): ['/', '/css/base.css', '/favicon.ico', '/js/analysis/index.js', '/js/app.js', '/js/extraction/index.js', '/js/extraction/ocr.js', '/js/extraction/opencv-worker.js', '/js/storage/db.js', '/js/storage/errors.js', '/js/storage/index.js', '/js/storage/schema.js', '/js/ui/dialogs.js', '/js/ui/messages.js', '/js/ui/preview.js', '/js/ui/render.js', '/js/ui/upload.js', '/vendor/opencv/opencv.js', '/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js', '/vendor/tesseract/lang/eng.traineddata.gz', '/vendor/tesseract/tesseract.min.js', '/vendor/tesseract/worker.min.js']

[N04-core-variant] MEASURED: which Tesseract core file was actually loaded
    core files requested: ['tesseract-core-relaxedsimd-lstm.wasm.js']

[ST01] PASS: storage unchanged by OCR: IndexedDB names, Cache Storage, localStorage, sessionStorage, OPFS (S0 vs S2 vs S3)
    problems: none
    S0: {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1944, "estimateDetails": {"indexedDB": 1944}, "cdp_usage_bytes": 1944, "cdp_usage_breakdown": {"indexeddb": 1944}}
    S2: {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1944, "estimateDetails": {"indexedDB": 1944}, "cdp_usage_bytes": 1944, "cdp_usage_breakdown": {"indexeddb": 1944}}
    S3: {"idb": ["scamshield"], "caches": [], "localStorage": [], "sessionStorage": [], "opfs": [], "estimateUsage": 1944, "estimateDetails": {"indexedDB": 1944}, "cdp_usage_bytes": 1944, "cdp_usage_breakdown": {"indexeddb": 1944}}
    Note: estimateUsage/cdp usage are recorded for information; they can include non-OCR storage; judged only on the named stores above. opfs key is readable.

[P01] MEASURED: performance numbers (measured, not judged)
    COLD (fresh profile, cache disabled, first scan of the run, via the UI):
      tesseract.min.js request start -> createWorker resolved (worker ready): 616 ms  [script start=1570.2000002861023, script responseEnd=1571.7000002861023, createWorker start=1585.5, end=2186.5]  (performance.now() clock; method: resource timing + page wrapper)
      createWorker duration: 601 ms; recognize() entries: [{"start": 2186.5, "end": 2299.4000000953674, "rawConfidence": 90, "textLength": 101}]
      total UI scan (change event -> results aria-busy false): 1085 ms
      cold peaks: {"page_heap_used": 1613288, "page_heap_total": 4718592, "worker[opencv-worker.js]_heap_used": 16523544, "worker[opencv-worker.js]_heap_total": 17416192, "chrome_group_rss_kb": 969376, "worker[worker.min.js]_heap_used": 5313976, "worker[worker.min.js]_heap_total": 7225344, "samples": 10, "sample_errors": 4, "rss_process_count_max": 11}
      memory idle before: {"performance.memory.usedJSHeapSize": 1100987, "CDP Runtime.getHeapUsage.usedSize": 996080, "CDP Performance.getMetrics.JSHeapUsedSize": 996080, "chrome_group_rss_kb,procs": [995376, 11]}
      memory right after: {"performance.memory.usedJSHeapSize": 14589621, "CDP Runtime.getHeapUsage.usedSize": 1637320, "CDP Performance.getMetrics.JSHeapUsedSize": 1637320, "chrome_group_rss_kb,procs": [969488, 11]}
      memory after forced GC: {"performance.memory.usedJSHeapSize": 6614054, "CDP Runtime.getHeapUsage.usedSize": 1001664, "CDP Performance.getMetrics.JSHeapUsedSize": 1001664, "chrome_group_rss_kb,procs": [964784, 11]}
    PER FIXTURE (direct extractFromImage call in the same page; script already loaded; worker created per scan):
      fixture      wall_ms  ocrMs(app)  preprocessMs  createWorker_ms  recognize_ms  rawConf  page_heap_peak_MB  worker_heap_peaks  chrome_group_rss_peak_MB
      sms_main         975         703             1 582              110           90       1.6  {'worker[opencv-worker.js]_heap_used': 0.9, 'worker[worker.min.js]_heap_used': 5.0}  978
      paragraph       1046         750             2 543              194           95       1.9  {'worker[opencv-worker.js]_heap_used': 0.9, 'worker[worker.min.js]_heap_used': 5.0}  969
      qr_text          987         655             2 481              161           54       1.4  {'worker[opencv-worker.js]_heap_used': 0.9, 'worker[worker.min.js]_heap_used': 5.0}  1029
      lowcontrast      975         701             6 578              113           91       1.6  {'worker[opencv-worker.js]_heap_used': 0.9, 'worker[worker.min.js]_heap_used': 5.1}  1055
      noisy           2423        2101             2 518              1566          19       3.6  {'worker[opencv-worker.js]_heap_used': 15.8, 'worker[worker.min.js]_heap_used': 5.3}  1137
      tiny             860         566             1 490              65            87       3.7  {'worker[opencv-worker.js]_heap_used': 0.9}  1065
      blank            804         542             4 515              20            0       2.4  {'worker[opencv-worker.js]_heap_used': 0.9}  1074
    Caveats: worker JS heap via CDP Runtime.getHeapUsage on the worker session sampled every ~150 ms (can miss short peaks; WebAssembly memory is NOT part of the JS heap, so Tesseract's real memory is not captured by it); RSS is the SUM over every Chrome process in the browser's process group (browser, GPU, renderer, utility), sampled with ps every ~300 ms, not per worker; performance.memory is precise only because of --enable-precise-memory-info; CDP Debugger/Runtime/Network instrumentation adds overhead; headless Chrome on one machine, one run.

[U01] PASS: UI wording on a result (EXPECTATION CHANGE: new Sage labels): finished-extraction line, 'Not available yet' warning signs, Save disabled, no implication analysis ran
    patterns matched: []
    new-expectation mismatches: none
    cold UI scan extraction status per direct API run of the same fixture: complete
    status line: 'Text and QR extraction finished. Scam analysis is not available yet.'
    results text: 'Outcome\n\nText and QR extraction finished. Scam analysis is not available yet.\n\nText reading (OCR)\nRead, confidence about 90%\nQR code reading\nNo QR code found\nImage processing steps\nShown in Processing steps\nWarning signs\nNot available yet\n\nNote: No QR code was found\n\nIf the screenshot has a QR code, a closer or sharper image may help.\n\nTechnical details\nText found in the screenshot\nURGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n\nWarning signs\n\nScam analysis is not available yet, so no warning signs are reported. This is not a conclusion about the screenshot. See the limitations below.\n\nWhat this check cannot tell you\nTemporary stub: no analysis rules are implemented yet, so no signs are reported.'
    steps text: 'Grayscale: ran (1 ms)\nAlways done: text reading and QR detection work on brightness, not color.\nUpscale: skipped\nThe image is 1080 pixels wide, which is not small (limit for enlarging: 800), so it is not enlarged.\nContrast: skipped\nMeasured brightness range is 255 of 255, which is not low (limit 80), so contrast is left alone.\nThreshold: skipped\nContrast is not low, so thresholding is not needed.\nOriginal image\nGrayscale\nImage given to text reading (OCR)'
    Save button disabled: True

PROCESS CLEANUP: processes matching this run's work dir, dev-server.py on the port, or remote-debugging-pipe: ['56854 /bin/zsh -c source USER_HOME/.claude/shell-snapshots/snapshot-zsh-1795305129251-t5autw.sh 2>/dev/null || true && \\builtin setopt NO_EXTENDED_GLOB NO_BARE_GLOB_QUAL NO_BRACE_CCL NO_MAGIC_EQUAL_SUBST NO_EQUALS 2>/dev/null || true && { \\builtin unalias -- \'which\'; \\builtin unset -f -- \'which\'; } >/dev/null 2>&1 || true && { \\builtin unalias -- \'unsetenv\'; \\builtin unset -f -- \'unsetenv\'; } >/dev/null 2>&1 || true && eval \'python3 -B -I tests/ocr_local_smoke.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/ocr-run 8772 > SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/run.txt 2>&1; echo exit=$?\' < /dev/null && pwd -P >| /tmp/claude-7fed-cwd', '56855 /opt/homebrew/Cellar/python@3.14/3.14.6/Frameworks/Python.framework/Versions/3.14/Resources/Python.app/Contents/MacOS/Python -B -I tests/ocr_local_smoke.py /Applications/Google Chrome.app/Contents/MacOS/Google Chrome SCRATCH_ROOT/3530bcdd-e22f-47f1-98ba-7a6cddaaab65/scratchpad/ocr-run 8772']

[ENV-END] PASS: vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value
    7 files checked; mismatches: none

SUMMARY
ENV-START                          PASS          vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value
S-TRUNC-unit                       PASS          cleanOcrText unit checks run in the page (truncation at 20000, surrogate, control chars, non-string)
S-TRUNC-e2e                        INCONCLUSIVE  end-to-end OCR_TEXT_TRUNCATED -> partial
E01-block-all                      PASS          block /vendor/tesseract/* (script cannot load): expect ASSET_LOAD_FAILED, partial, ocr null, no CDN
E09-recover-after-script-failure   PASS          same page, assets unblocked after E01: a retry should complete
E02-block-core                     FAIL          block /vendor/tesseract/core/* only (worker loads, core fails): expect ASSET_LOAD_FAILED
E03-block-lang                     FAIL          block /vendor/tesseract/lang/* only (language data fails): expect ASSET_LOAD_FAILED
E04-timeout                        FAIL          timeoutMs=8000 with language data request held (never answered): expect TIMEOUT, worker terminated
E05-cancel-at-worker-creation      PASS          abort the signal when the Tesseract Worker is created: expect failed/CANCELLED, worker terminated
E06-cancel-during-recognize        PASS          abort the signal when recognize() starts: expect failed/CANCELLED, worker terminated
E07-clear-during-ocr               PASS          UI: click 'Clear current scan' when recognize() starts; UI must be empty, no late result, worker terminated
N-CONTROL                          PASS          positive control: a deliberate external request from the page and from a blob worker must appear in the log
R-sms_main                         PASS          recognition of clean fixture sms_main (exact=PASS, word acc>=0.90=REVIEW)
S-sms_main                         PASS          status rules for sms_main: status=complete
R-paragraph                        PASS          recognition of clean fixture paragraph (exact=PASS, word acc>=0.90=REVIEW)
S-paragraph                        PASS          status rules for paragraph: status=complete
R-qr_text                          FAIL          recognition of clean fixture qr_text (exact=PASS, word acc>=0.90=REVIEW)
S-qr_text                          PASS          status rules for qr_text: status=partial
R-lowcontrast                      MEASURED      degraded fixture lowcontrast: accuracy recorded only; judged by the S checks
S-lowcontrast                      PASS          status rules for lowcontrast: status=complete
R-noisy                            MEASURED      degraded fixture noisy: accuracy recorded only; judged by the S checks
S-noisy                            PASS          status rules for noisy: status=partial
R-tiny                             MEASURED      degraded fixture tiny: accuracy recorded only; judged by the S checks
S-tiny                             PASS          status rules for tiny: status=complete
R-blank                            PASS          blank image recognition (recorded)
S-blank                            PASS          status rules for blank: status=partial
S-LOWCONF-e2e                      PASS          LOW_CONFIDENCE end to end (non-empty text with confidence < 0.60 -> partial + LOW_CONFIDENCE)
N01-load                           PASS          PHASE 1 initial app/local-asset load: every request to 127.0.0.1
N02-process                        PASS          PHASE 2 screenshot processing (cold UI scan): every request to 127.0.0.1; none to jsdelivr or any other host
N03-whole-run                      PASS          all requests of the whole run (loads, 7 fixtures + UI scan + error tests), excluding the deliberate controls: 
N04-core-variant                   MEASURED      which Tesseract core file was actually loaded
ST01                               PASS          storage unchanged by OCR: IndexedDB names, Cache Storage, localStorage, sessionStorage, OPFS (S0 vs S2 vs S3)
P01                                MEASURED      performance numbers (measured, not judged)
U01                                PASS          UI wording on a result (EXPECTATION CHANGE: new Sage labels): finished-extraction line, 'Not available yet' wa
ENV-END                            PASS          vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value
COUNTS: {'PASS': 25, 'INCONCLUSIVE': 1, 'FAIL': 4, 'MEASURED': 5} | tests recorded: 35
CDP handler log: ['handler send failed Performance.enable sid=9403930D: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=AB7049DD: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=1047A2B4: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=E49A7D2E: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=B78CA5BF: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=522DBCD4: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=90567F8A: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=3AC65452: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=58AD3A50: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=BE581EDB: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=EDDB7B0D: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handler send failed Performance.enable sid=247DEF87: Performance.enable: {\'code\': -32601, \'message\': "\'Performance.enable\' wasn\'t found"}', 'handl
```
