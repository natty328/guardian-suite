# C2 third-party request check, reference baseline on the OLD UI, 2026-11-24
Status: **REVIEW** (as emitted by the harness; exit code 2). Not PASS. Not the final privacy verification. Supports no user-facing claim.

Milestone: `docs/milestones/2026-11-24-guardian-suite-scamshield-implementation-brief.md`, criterion C2. Run by Forge.
**Forge cannot verify its own test code.** This harness is new, was not independently reviewed, and its result is evidence about the app only to the extent the harness is correct.

## What was tested
- The app currently in `public/` (the OLD UI, before the milestone's redesign), git HEAD `8b951a6` (working tree has uncommitted doc changes only; `public/` hashes are in the output below and the 8 frozen files match record section 3, see `2026-11-24-milestone-start-frozen-hash-check.md`).
- Harness: `tests/privacy_network_check.py` (new file), sha256 `29548bd976509eb81fbf418642e51a336dd183717ac377df41dca2a8b8de1159` at the time of the run.
- Phases tested separately (split by marker requests to the local server, which appear in the server log, CDP and NetLog):
  - `pre`: browser start, before any app page.
  - `p1-load`: initial app and local-asset loading: `/index.html`, then `/resources.html`, then `/index.html` again (cold profile).
  - `p2-scan`: UI scan (file input, real pipeline, OpenCV worker, Tesseract worker) of two synthetic fixtures from `tests/fixtures/ocr/`: `sms_main.png` then `qr_text.png`, with "Clear current scan" between them.
  - `p3-controls`: DELIBERATE external requests (positive control), excluded from the app verdict.
  - `post`: shutdown window.
- Three independent observation sources: the loopback server's log, CDP `Network.requestWillBeSent` from the page and every attached worker session, and Chrome's own NetLog (`--log-net-log`, parsed after a clean close).

## How the check can fail (design)
- Request origin must equal `http://127.0.0.1:8781` (or `data:`, `about:`, or a `blob:` of that origin). Another loopback port counts as a different origin.
- Verdict rule (network-guard-check skill): PASS = zero external observations; REVIEW = only failed/blocked attempts that are not page-attributed; FAIL = page-attributed attempt, established connection, transferred data, or a resolved external name; ERROR = unreadable/incomplete NetLog, unknown tier, scan not completed, control not caught, server probe or artifact-hash failure, harness exception. Exit code 0 PASS, 1 FAIL, 2 REVIEW, 3 ERROR.
- Analyzer self-test on synthetic NetLogs runs first (9 cases plus a malformed-log case; all matched, see output).
- Positive control: the page fetches `http://c2-control-page.test/probe`, a blob Worker fetches `http://c2-control-worker.test/probe`, and the page fetches `http://127.0.0.1:1/c2-control-port` (a different loopback origin). All three must be seen in CDP and in the NetLog, must not reach the local server, and the analyzer must classify that phase FAIL. Otherwise overall ERROR.
- Server allow-list: computed from the files under `public/`; exact string match, no decoding; everything else, and every method except GET/HEAD, returns 404. Probe results are in the output.

## Commands (exact)
```
cd ~/Documents/guardian-suite
shasum -a 256 tests/privacy_network_check.py && git rev-parse --short HEAD
python3 -I tests/privacy_network_check.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" <tmp>/scratchpad/forge-c2/run1 > .../forge-c2/run1.out 2>&1
```
Reported at the time: harness sha256 `29548bd9...e1159` (full value above), HEAD `8b951a6`, exit code 2, output file sha256 `ebbdd1cd756e087ff21d25882f76a5ecc97e67a014ef97e7bcb26c2c78469a62` (282 lines; pasted below).
Afterwards: nothing listening on 127.0.0.1:8781 (`lsof` empty), no Chrome process for the run folder.

## Environment
macOS (Darwin 25.3.0, Intel-style user agent string), Google Chrome 158.0.8127.88 headless (`--headless=new`), Python 3.14.6 (standard library only), fresh Chrome profile in `.../scratchpad/forge-c2/run1/profile` (cold cache), online machine but every name except 127.0.0.1 forced to fail by `--host-resolver-rules`, no proxy, no CSP and no security headers (the harness server sends only Content-Type, Content-Length, Cache-Control: no-store). Fixtures: `tests/fixtures/ocr/sms_main.png`, `qr_text.png` (synthetic, `.test` domains). Raw run artifacts (NetLog, profile, stdout) are in the scratchpad folder `.../scratchpad/forge-c2/run1/` and may be cleared; the NetLog sha256 is in the output.

## Attempts and harness history (all recorded)
1. Analyzer self-test alone: ok (9 synthetic cases plus a malformed-log case).
2. **Preflight 1** (`--preflight`, harness debugging only: server probes, page loads, controls, NO scan): overall REVIEW; controls caught. Output kept at `.../forge-c2/preflight1.out`. Not a result.
3. **Harness changes after preflight 1** (not fixes to the app, and none loosens a check): (a) requests whose initiator is "not an origin" are now labelled `browser_background` instead of `unattributed` (both give REVIEW; verdict logic unchanged); (b) a dead expression `or cdp_real_ext and False` was removed; (c) Chrome noise-reduction switches added: `--no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4`. These can only reduce what Chrome itself attempts; every non-local request is still counted.
4. **Preflight 2** (same flags as the run, no scan): overall REVIEW; controls caught; the `post` phase background probe disappeared, the 5 start-up probes remained. Output kept at `.../forge-c2/preflight2.out`. Not a result.
5. **Run 1 (the planned reference run, once)**: output below. No rerun was made. Between preflight 2 and run 1 the harness was not changed.

## Output (verbatim, run 1)
```
== ANALYZER SELF-TEST (synthetic NetLogs; documentation-range addresses, .test names) ==
  ok    case='empty log' expected=PASS got=PASS
  ok    case='local requests only' expected=PASS got=PASS
  ok    case='background DNS failure, no initiator' expected=REVIEW got=REVIEW
  ok    case='page-initiated request that failed' expected=FAIL got=FAIL
  ok    case='established TCP connection to documentation address' expected=FAIL got=FAIL
  ok    case='data sent to external host (no initiator)' expected=FAIL got=FAIL
  ok    case='external request with no outcome (unknown tier)' expected=ERROR got=ERROR
  ok    case='external name resolved' expected=FAIL got=FAIL
  ok    case='different loopback port counts as external origin' expected=FAIL got=FAIL
  ok    case='truncated/not a NetLog' expected=ValueError got=ValueError
  selftest: ok

== ARTIFACT HASHES BEFORE SERVING: 34 files under public/ (allow-list) ==
  aggregate sha256 over sorted 'path sha256' lines: 728d1489efc9df1dc5ce952a53d8f400cce32e19d126bcd4dae560cbaa51380d
  c4b2ddb1980a617e453e98d0864c83d45c7a68664433ca6ab921d276cfd51d2e  /css/base.css
  4ddcfba7bb7dbb2e9b631fcc7f9be1e5a25730775c76e10c43dc94ee0d41f0ae  /index.html
  2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  /js/analysis/assess.js
  3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  /js/analysis/index.js
  836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  /js/analysis/rules.js
  b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  /js/analysis/signs.js
  9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  /js/analysis/text.js
  92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  /js/analysis/url.js
  081aec3b222f47c3039142b46f3bd80acfeee19fd806dbe5df5fa9424756a7d8  /js/app.js
  5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  /js/contracts/analysis.js
  bc3e08f21ae808e8a90cf6de6aca9da87c8006e3ee19e7dc43eb0a7aeb36294e  /js/contracts/extraction.js
  059a241fbae7c5481d6715558ad32b7415c096f8628f6e56ea2444cb13439c53  /js/contracts/storage.js
  9cc38dc05102811cb0dd3fbcde1ee972a554ed2c5c18cfdc38422e225cec7457  /js/contracts/worker-protocol.js
  f262aed7d5e92aed5654cf9608ba411eb69dee626d4cfc255012fb1b3484398f  /js/extraction/index.js
  85bb465ff421d6b29d035089c5ce9967554c359815705c6001838bcc9597abf5  /js/extraction/ocr.js
  cae5e220a947d4bedfc4eff329c7d56734a729cdd2af901b47b73cd1f2189552  /js/extraction/opencv-worker.js
  6208c61994adf004e160ee5c16da5ea382b08ebe57f55c71a6374fe7044be76a  /js/storage/db.js
  ca8ac07bcb538b9f8ac9685649ac589365a537338d83c3309d4a312b5c10e223  /js/storage/errors.js
  074615d782133715fd12062f7094c3d2a16923c6c67ebb60096ca4a9cb2e16db  /js/storage/index.js
  c9f36fab326e3f87928338f94fc5d8f22f04365ceb6e4c6c1e0f0b81bd6cea2f  /js/storage/schema.js
  3ed02dfa4bbc939001408d2c4c72b4422def8fa5ed46769cad04bb841898e8ae  /js/ui/dialogs.js
  de17ea0924e375bfc8b2337f2f93d4107339d31471a2d9df4d8f6d405d5f324a  /js/ui/messages.js
  fb88dbdda1b7bc888a5bc0f2a674054d427b27020c7ceba1b15ac47c58ebe1c7  /js/ui/preview.js
  9bda1a172718e0742646da6dc393e4d36a7127124747b2b071179fac1a339fc4  /js/ui/render.js
  f0d335f2a9d2a05e204db024e710960f03727f71fa0177882314c23678fcad88  /js/ui/upload.js
  ace3e53896daab76b28c73b10cc159f630f714647234791bc8e874e6b8e20dac  /resources.html
  ea92136df7bda00138416facde85a35428507bb68ad123427085cdb17565b3b9  /vendor/README.md
  efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64  /vendor/opencv/opencv.js
  eef5f8b2f8e20e150680b20adaec4a60babafee3adbe8a94583c81fee46e8680  /vendor/tesseract/core/tesseract-core-lstm.wasm.js
  861a536cf9ef8e63cb644d57bab39c388f37f7d6b6f60024b741c5f6b39a59b3  /vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
  c58b46a4c796c0b8afccf77591d5b875b6896b45d402bbce8caa6f5362447b38  /vendor/tesseract/core/tesseract-core-simd-lstm.wasm.js
  45b4cb346724ac1774f1c36f42f182b887bcdb28ebe63e6fff90ac41f3fcff91  /vendor/tesseract/lang/eng.traineddata.gz
  000c27d9cd0def655f77b36c72a389c0ab13793aa31cb4d7aab56d09c0afbc7e  /vendor/tesseract/tesseract.min.js
  576b7df7e3393e137e51849357c9adb53fe7ac1bb69bfa06cf3d61520f182c6d  /vendor/tesseract/worker.min.js

== SERVER: bound ('127.0.0.1', 8781) (loopback only) ==

== SERVER ALLOW-LIST PROBES (before Chrome starts) ==
  ok    GET     /                                             expected=200 got=200
  ok    GET     /index.html                                   expected=200 got=200
  ok    GET     /resources.html                               expected=200 got=200
  ok    GET     /js/app.js                                    expected=200 got=200
  ok    GET     /css/base.css                                 expected=200 got=200
  ok    GET     /nonexistent                                  expected=404 got=404
  ok    GET     /../scripts/dev-server.py                     expected=404 got=404
  ok    GET     /%2e%2e/scripts/dev-server.py                 expected=404 got=404
  ok    GET     /..%2fscripts%2fdev-server.py                 expected=404 got=404
  ok    GET     /js/../../tests/fixtures/ocr/manifest.json    expected=404 got=404
  ok    GET     /.git/config                                  expected=404 got=404
  ok    GET     /tests/fixtures/ocr/sms_main.png              expected=404 got=404
  ok    GET     /scripts/dev-server.py                        expected=404 got=404
  ok    GET     /docs/                                        expected=404 got=404
  ok    GET     /js/                                          expected=404 got=404
  ok    GET     /js                                           expected=404 got=404
  ok    GET     //etc/hosts                                   expected=404 got=404
  ok    GET     /vendor/../../CLAUDE.md                       expected=404 got=404
  ok    GET     /CLAUDE.md                                    expected=404 got=404
  ok    GET     /index.html/                                  expected=404 got=404
  ok    GET     /%69ndex.html                                 expected=404 got=404
  ok    GET     /js/app.js%00.png                             expected=404 got=404
  ok    GET     /__forge_marker_/x                            expected=404 got=404
  ok    POST    /index.html                                   expected=404 got=404
  ok    PUT     /index.html                                   expected=404 got=404
  ok    DELETE  /index.html                                   expected=404 got=404
  ok    OPTIONS /index.html                                   expected=404 got=404
  server probes: PASS

== ENVIRONMENT ==
  browser: Chrome/158.0.8127.88 | revision @0cefb18236a23db1ebb6b2bc040fbbaf8cbe759e
  userAgent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36
  python: 3.14.6 | platform: darwin | fresh profile: <tmp>/scratchpad/forge-c2/run1/profile
  chrome switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --log-net-log=<tmp>/scratchpad/forge-c2/run1/netlog.json --net-log-capture-mode=Default --user-data-dir=<tmp>/scratchpad/forge-c2/run1/profile --remote-debugging-pipe about:blank
  loaded /index.html: title='ScamShield - Guardian Suite'
  loaded /resources.html: title='Resources - Guardian Suite'
  scan: {"fixture": "sms_main.png", "sha256": "bd3693d665917e5aa8b0657c7f6e2b68c2f6535b288a57751d0f6eeaac3a62e3", "done": true, "seconds": 1.0, "status_text": "Text and QR extraction finished. Scam analysis is not available yet.", "results_text_head": "Outcome\n\nText and QR extraction finished. Scam analysis is not available yet.\n\nText reading (OCR)\nRead, confidence about 90%\nQR code reading\nNo QR code found\nImage processing steps\nShown in Processing steps\nWarning signs\nNot available yet\n\n", "steps_text_head": "Grayscale: ran (2 ms)\nAlways done: text reading and QR detection work on brightness, not color.\nUpscale: skipped\nThe image is 1080 pixels wide, which is not sma"}
  scan: {"fixture": "qr_text.png", "sha256": "2fef50776377afee38ea80327019c80ce01b2b743633fc0aeabbd82c575cfb57", "done": true, "seconds": 0.9, "status_text": "The extraction is incomplete. Ran: image previews, QR code reading. Not available yet: analysis of warning signs. See the results below.", "results_text_head": "Outcome\n\nIncomplete. Some parts finished and some did not. What is shown below is not a full analysis.\n\nText reading (OCR)\nRead, confidence about 54%\nQR code reading\n1 found\nImage processing steps\nShown in Processing steps\nWarning signs\nNot", "steps_text_head": "Grayscale: ran (2 ms)\nAlways done: text reading and QR detection work on brightness, not color.\nUpscale: skipped\nThe image is 1080 pixels wide, which is not sma"}
  control script result: {"page": "rejected:TypeError", "worker": "rejected:TypeError", "port": "rejected:TypeError"}

== SHUTDOWN ==
  chrome closed via: browser.close

== ARTIFACT HASHES AFTER RUN ==
  public/ files unchanged during the run: True

== SERVER LOG (what the loopback server received, after the allow-list probes) ==
  phase-at-server=marker:p1-start: 44 requests; non-200/204: [('GET', '/favicon.ico', 404)]
  phase-at-server=marker:p2-start: 12 requests; non-200/204: []
  phase-at-server=marker:p3-start: 1 requests; non-200/204: []
  phase-at-server=marker:end: 1 requests; non-200/204: []
  requests with a Host header other than 127.0.0.1:8781: []
  control requests that reached the local server (expected none): []
  all server requests (path, status, phase):
    GET  /__forge_marker__/p1-start                                   204 marker:p1-start
    GET  /index.html                                                  200 marker:p1-start
    GET  /css/base.css                                                200 marker:p1-start
    GET  /js/app.js                                                   200 marker:p1-start
    GET  /js/analysis/index.js                                        200 marker:p1-start
    GET  /js/extraction/index.js                                      200 marker:p1-start
    GET  /js/storage/index.js                                         200 marker:p1-start
    GET  /js/ui/upload.js                                             200 marker:p1-start
    GET  /js/ui/render.js                                             200 marker:p1-start
    GET  /js/ui/messages.js                                           200 marker:p1-start
    GET  /js/ui/preview.js                                            200 marker:p1-start
    GET  /js/ui/dialogs.js                                            200 marker:p1-start
    GET  /js/analysis/text.js                                         200 marker:p1-start
    GET  /js/analysis/signs.js                                        200 marker:p1-start
    GET  /js/analysis/rules.js                                        200 marker:p1-start
    GET  /js/analysis/url.js                                          200 marker:p1-start
    GET  /js/analysis/assess.js                                       200 marker:p1-start
    GET  /js/extraction/ocr.js                                        200 marker:p1-start
    GET  /js/storage/errors.js                                        200 marker:p1-start
    GET  /js/storage/db.js                                            200 marker:p1-start
    GET  /js/storage/schema.js                                        200 marker:p1-start
    GET  /favicon.ico                                                 404 marker:p1-start
    GET  /resources.html                                              200 marker:p1-start
    GET  /css/base.css                                                200 marker:p1-start
    GET  /index.html                                                  200 marker:p1-start
    GET  /css/base.css                                                200 marker:p1-start
    GET  /js/app.js                                                   200 marker:p1-start
    GET  /js/extraction/index.js                                      200 marker:p1-start
    GET  /js/storage/index.js                                         200 marker:p1-start
    GET  /js/analysis/index.js                                        200 marker:p1-start
    GET  /js/ui/upload.js                                             200 marker:p1-start
    GET  /js/ui/preview.js                                            200 marker:p1-start
    GET  /js/ui/dialogs.js                                            200 marker:p1-start
    GET  /js/ui/render.js                                             200 marker:p1-start
    GET  /js/ui/messages.js                                           200 marker:p1-start
    GET  /js/extraction/ocr.js                                        200 marker:p1-start
    GET  /js/storage/errors.js                                        200 marker:p1-start
    GET  /js/storage/schema.js                                        200 marker:p1-start
    GET  /js/storage/db.js                                            200 marker:p1-start
    GET  /js/analysis/text.js                                         200 marker:p1-start
    GET  /js/analysis/signs.js                                        200 marker:p1-start
    GET  /js/analysis/rules.js                                        200 marker:p1-start
    GET  /js/analysis/url.js                                          200 marker:p1-start
    GET  /js/analysis/assess.js                                       200 marker:p1-start
    GET  /__forge_marker__/p2-start                                   204 marker:p2-start
    GET  /js/extraction/opencv-worker.js                              200 marker:p2-start
    GET  /vendor/opencv/opencv.js                                     200 marker:p2-start
    GET  /vendor/tesseract/tesseract.min.js                           200 marker:p2-start
    GET  /vendor/tesseract/worker.min.js                              200 marker:p2-start
    GET  /vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js 200 marker:p2-start
    GET  /vendor/tesseract/lang/eng.traineddata.gz                    200 marker:p2-start
    GET  /js/extraction/opencv-worker.js                              200 marker:p2-start
    GET  /vendor/opencv/opencv.js                                     200 marker:p2-start
    GET  /vendor/tesseract/worker.min.js                              200 marker:p2-start
    GET  /vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js 200 marker:p2-start
    GET  /vendor/tesseract/lang/eng.traineddata.gz                    200 marker:p2-start
    GET  /__forge_marker__/p3-start                                   204 marker:p3-start
    GET  /__forge_marker__/end                                        204 marker:end

== CDP NETWORK EVENTS (page + worker sessions) ==
  sessions attached: {"00B37956": {"type": "page", "url": "about:blank", "phase": "pre"}, "E2A0CDA1": {"type": "worker", "url": "http://127.0.0.1:8781/js/extraction/opencv-worker.js", "phase": "p2-scan"}, "5AC6941A": {"type": "worker", "url": "http://127.0.0.1:8781/vendor/tesseract/worker.min.js", "phase": "p2-scan"}, "5FD134B8": {"type": "worker", "url": "http://127.0.0.1:8781/js/extraction/opencv-worker.js", "phase": "p2-scan"}, "5DB57B73": {"type": "worker", "url": "http://127.0.0.1:8781/vendor/tesseract/worker.min.js", "phase": "p2-scan"}, "02F2D7DC": {"type": "worker", "url": "blob:http://127.0.0.1:8781/797f381e-53ef-4046-901f-13cd333c06a1", "phase": "p3-controls"}}
  pre: 0 requests, non-local: 0
  p1-load: 44 requests, non-local: 0
  p2-scan: 16 requests, non-local: 0
  p3-controls: 5 requests, non-local: 3
      NON-LOCAL (page): http://c2-control-page.test/probe
      NON-LOCAL (worker): http://c2-control-worker.test/probe
      NON-LOCAL (page): http://127.0.0.1:1/c2-control-port
  post: 1 requests, non-local: 0
  CDP request URLs by phase (query strings dropped), local ones:
    p1-load      page    http://127.0.0.1:8781/__forge_marker__/p1-start
    p1-load      page    http://127.0.0.1:8781/index.html
    p1-load      page    http://127.0.0.1:8781/css/base.css
    p1-load      page    http://127.0.0.1:8781/js/app.js
    p1-load      page    http://127.0.0.1:8781/js/extraction/index.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/index.js
    p1-load      page    http://127.0.0.1:8781/js/storage/index.js
    p1-load      page    http://127.0.0.1:8781/js/ui/render.js
    p1-load      page    http://127.0.0.1:8781/js/ui/upload.js
    p1-load      page    http://127.0.0.1:8781/js/ui/preview.js
    p1-load      page    http://127.0.0.1:8781/js/ui/dialogs.js
    p1-load      page    http://127.0.0.1:8781/js/ui/messages.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/text.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/signs.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/rules.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/url.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/assess.js
    p1-load      page    http://127.0.0.1:8781/js/extraction/ocr.js
    p1-load      page    http://127.0.0.1:8781/js/storage/errors.js
    p1-load      page    http://127.0.0.1:8781/js/storage/db.js
    p1-load      page    http://127.0.0.1:8781/js/storage/schema.js
    p1-load      page    http://127.0.0.1:8781/favicon.ico
    p1-load      page    http://127.0.0.1:8781/resources.html
    p1-load      page    http://127.0.0.1:8781/css/base.css
    p1-load      page    http://127.0.0.1:8781/index.html
    p1-load      page    http://127.0.0.1:8781/css/base.css
    p1-load      page    http://127.0.0.1:8781/js/app.js
    p1-load      page    http://127.0.0.1:8781/js/extraction/index.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/index.js
    p1-load      page    http://127.0.0.1:8781/js/storage/index.js
    p1-load      page    http://127.0.0.1:8781/js/ui/render.js
    p1-load      page    http://127.0.0.1:8781/js/ui/upload.js
    p1-load      page    http://127.0.0.1:8781/js/ui/preview.js
    p1-load      page    http://127.0.0.1:8781/js/ui/dialogs.js
    p1-load      page    http://127.0.0.1:8781/js/ui/messages.js
    p1-load      page    http://127.0.0.1:8781/js/extraction/ocr.js
    p1-load      page    http://127.0.0.1:8781/js/storage/errors.js
    p1-load      page    http://127.0.0.1:8781/js/storage/db.js
    p1-load      page    http://127.0.0.1:8781/js/storage/schema.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/text.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/signs.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/rules.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/url.js
    p1-load      page    http://127.0.0.1:8781/js/analysis/assess.js
    p2-scan      page    http://127.0.0.1:8781/__forge_marker__/p2-start
    p2-scan      page    blob:http://127.0.0.1:8781/d495011e-67a6
    p2-scan      page    http://127.0.0.1:8781/js/extraction/opencv-worker.js
    p2-scan      worker  http://127.0.0.1:8781/vendor/opencv/opencv.js
    p2-scan      worker  data:application/octet-stream;base64
    p2-scan      page    http://127.0.0.1:8781/vendor/tesseract/tesseract.min.js
    p2-scan      page    http://127.0.0.1:8781/vendor/tesseract/worker.min.js
    p2-scan      worker  http://127.0.0.1:8781/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
    p2-scan      worker  http://127.0.0.1:8781/vendor/tesseract/lang/eng.traineddata.gz
    p2-scan      page    blob:http://127.0.0.1:8781/f0003d53-acb8
    p2-scan      page    http://127.0.0.1:8781/js/extraction/opencv-worker.js
    p2-scan      worker  http://127.0.0.1:8781/vendor/opencv/opencv.js
    p2-scan      worker  data:application/octet-stream;base64
    p2-scan      page    http://127.0.0.1:8781/vendor/tesseract/worker.min.js
    p2-scan      worker  http://127.0.0.1:8781/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js
    p2-scan      worker  http://127.0.0.1:8781/vendor/tesseract/lang/eng.traineddata.gz
    p3-controls  page    http://127.0.0.1:8781/__forge_marker__/p3-start
    p3-controls  page    blob:http://127.0.0.1:8781/797f381e-53ef
    post         page    http://127.0.0.1:8781/__forge_marker__/end

== NETLOG ==
  file: <tmp>/scratchpad/forge-c2/run1/netlog.json | bytes: 1216941 | sha256: c240e8e6baca5cfcdb5d52a86d599af36252352b3279f3c499f8c6a2885e7a42
  parsed OK (complete JSON). events: 8723 | markers seen in NetLog order: ['p1-start', 'p2-start', 'p3-start', 'end']

  [pre] analyzer verdict: REVIEW   (5 non-local observations)
      url_request  dest=http://clients2.google.com/time/1/current               tier=attempted_blocked_or_failed  attribution=browser_background net_errors=[-105, -105] initiator=not an origin
      url_request  dest=https://accounts.google.com/ListAccounts                tier=attempted_blocked_or_failed  attribution=browser_background net_errors=[-105, -105] initiator=not an origin
      url_request  dest=https://www.google.com/async/folae                      tier=attempted_blocked_or_failed  attribution=browser_background net_errors=[-105, -105] initiator=not an origin
      url_request  dest=https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod tier=attempted_blocked_or_failed  attribution=browser_background net_errors=[-105, -105] initiator=not an origin
      url_request  dest=https://accounts.google.com/ListAccounts                tier=attempted_blocked_or_failed  attribution=browser_background net_errors=[-105, -105] initiator=not an origin

  [p1-load] analyzer verdict: REVIEW   (1 non-local observations)
      url_request  dest=https://accounts.google.com/ListAccounts                tier=attempted_blocked_or_failed  attribution=browser_background net_errors=[-105, -105] initiator=not an origin

  [p2-scan] analyzer verdict: REVIEW   (1 non-local observations)
      url_request  dest=https://accounts.google.com/ListAccounts                tier=attempted_blocked_or_failed  attribution=browser_background net_errors=[-105, -105] initiator=not an origin

  [p3-controls] analyzer verdict: FAIL   (3 non-local observations)
      url_request  dest=http://c2-control-page.test/probe                       tier=attempted_blocked_or_failed  attribution=page         net_errors=[-105, -105] initiator=http://127.0.0.1:8781
      url_request  dest=http://c2-control-worker.test/probe                     tier=attempted_blocked_or_failed  attribution=page         net_errors=[-105, -105] initiator=http://127.0.0.1:8781
      url_request  dest=http://127.0.0.1:1/c2-control-port                      tier=attempted_blocked_or_failed  attribution=page         net_errors=[-312, -312] initiator=http://127.0.0.1:8781

  [post] analyzer verdict: PASS   (0 non-local observations)

== POSITIVE CONTROL (deliberate external requests in p3-controls) ==
  cdp_page_host: True
  cdp_worker_host: True
  cdp_port: True
  netlog_page_host: True
  netlog_worker_host: True
  netlog_port: True
  not_at_server: True
  analyzer_verdict_p3: FAIL
  control result: CAUGHT (monitor can see page, worker and other-loopback-port requests)

== VERDICT ==
  pre: REVIEW
  p1-load: REVIEW
  p2-scan: REVIEW
  post: PASS
OVERALL: REVIEW
```

## Observed
- Verdict as emitted: **OVERALL: REVIEW**, exit code 2. Per phase: `pre` REVIEW, `p1-load` REVIEW, `p2-scan` REVIEW, `post` PASS. `p3-controls` was FAIL by design.
- Every non-local observation outside the controls is a request to a Google host (`clients2.google.com`, `accounts.google.com`, `www.google.com`, `www.gstatic.com`) with initiator "not an origin", outcome `net_error -105` (name not resolved, forced by the resolver rule), no connection, no data. 5 in `pre`, 1 in `p1-load`, 1 in `p2-scan`. All are failed attempts; none is page-attributed.
- CDP saw zero non-local requests from the page or from any worker session in `pre`, `p1-load`, `p2-scan` and `post` (44 and 16 requests in the load and scan phases, all to `127.0.0.1:8781`, plus `data:` and `blob:` of that origin). Five worker sessions were attached during the scans (two `opencv-worker.js`, two Tesseract `worker.min.js`) plus the control worker.
- Server log: the scan phase fetched `opencv-worker.js`, `vendor/opencv/opencv.js`, `vendor/tesseract/*` (tesseract.min.js, worker.min.js, one core, `eng.traineddata.gz`) from the local server only. The only non-200 was `/favicon.ico` 404 (no favicon exists). No control request reached the local server. No request carried a Host header other than `127.0.0.1:8781`.
- Hosts seen outside the local origin, outside the deliberate controls: only the Google names above.
- Positive control: all three deliberate requests were seen by CDP (page and worker) and by the NetLog, did not reach the server, and the analyzer classified that phase FAIL. This shows the monitor sees page, worker and other-loopback-port requests that fail at name resolution or connect.
- Server allow-list probes: 5 of 5 allowed paths gave 200; 22 of 22 probes (traversal, encoded traversal, `.git`, `tests/`, `scripts/`, `CLAUDE.md`, directory paths, non-GET methods, NUL, double slash) gave 404.
- `public/` files (34) had identical SHA-256 before and after the run.
- The scans ran to completion (the UI's `aria-busy` cycled): `sms_main.png`: status "Text and QR extraction finished. Scam analysis is not available yet."; `qr_text.png`: "The extraction is incomplete. Ran: image previews, QR code reading..." (OCR confidence about 54 percent). That is the app's own result and not a network finding.

## Interpretation (Forge)
- In this run, with this old UI, no request from the app (page or workers) left `http://127.0.0.1:8781`. The only external attempts were Chrome's own start-up probes to Google hosts, which failed at name resolution. That is why the harness says REVIEW and not PASS. Following the verdict rule, REVIEW needs a human look and is not a pass.
- The REVIEW is browser noise, not an app finding, but the harness cannot prove that from first principles: attribution rests on the NetLog `initiator` field ("not an origin" versus the page origin). One of these probes (`accounts.google.com/ListAccounts`) landed inside the `p1-load` window and one inside `p2-scan`; the timing coincidence is explained by Chrome's background timer, not by the page, but the NetLog does not name a cause beyond "not an origin".
- No CSP was in force, so a page that tried an external request was not blocked by CSP; the resolver rule is what made any external attempt fail. The harness would still have recorded it (the control shows this).

## Unresolved
- Whether the remaining Chrome start-up probes can be removed with other switches (not pursued; the earlier feasibility evidence also ended REVIEW for the same reason). Natty decides whether a REVIEW caused only by browser-initiated failed attempts is acceptable for the final C2 result.
- Not re-run against the new UI (this is a baseline only). The harness takes `--pages`, `--fixtures`, `--file-input` and `--clear-btn` options for that.

## Limitations (what this does NOT show)
- OLD UI only. Save, delete, reset and the saved-results phase were not exercised (Save is disabled in this UI), so the "save/delete/reset" phase of the network-guard-check skill is not covered. The new Resources and How-it-works pages are not covered.
- No CSP and no security headers: this is not a CSP test and says nothing about ADR-0002.
- One machine, one browser (Chrome 158.0.8127.88 headless), one profile, one run. Cold profile only; no warm-cache or offline run. No Firefox or Safari.
- NetLog sees Chrome's network stack only, not OS-level traffic. IPv6 untested. IP-literal requests are detected but not prevented by the resolver rule (a request to a literal external IP would still be recorded by CDP and NetLog; no such control was run).
- Only 2 fixtures (one SMS-style image, one QR image), scanned once each. Default NetLog capture mode (no byte contents).
- The `p3` positive control proves the monitor sees failed external attempts to unresolvable names and a closed loopback port. It did not prove detection of a request that actually connects, because no external connection can be made in this setup. The analyzer's treatment of established and data-transferring requests is covered only by the synthetic self-test cases.
- Harness is unreviewed new code; the server allow-list is its own (not `scripts/dev-server.py`), so server behavior differs from the dev server (for example directory listings are 404 here).
- Phase boundaries depend on marker request ordering in the NetLog; a request that straddles a marker could be assigned to a neighbouring phase.
- This result supports no public or in-app privacy claim. CLAUDE.md: the architectural requirement stays a design goal until Forge's final verification of the new UI.
