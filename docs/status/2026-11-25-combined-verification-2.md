# Combined verification 2, 2026-11-25 (files written 2026-11-26 UTC, after midnight)
Status (as emitted, per part; nothing is rounded up):
- **C2 application network rerun (Strict, blank-page initialisation): OVERALL FAIL.** Phase `pre` is now **REVIEW** (the 18 `chrome://` rows are gone). Phase `p5-pageclose` is **FAIL**: 21 `chrome://` browser-UI rows appear when the harness creates its replacement page. No app-attributed non-loopback request was observed. The one approved rerun is used up. Stop-and-report: see section 8, item D-1.
- **Local header runtime + D4 + regressions (run 1): 51 PASS, 4 REVIEW, 2 NOTRUN, 1 FAIL** (58 rows). The FAIL is a **discrepancy report**: the blocked-Reset dialog does not show the approved P14 text (section 5.4).
- **Run 2 (storage unit group with the corrected MSG1): 6 PASS** (+ 2 frozen-hash rows).
- **Route-coverage check (Part A, new committed script): REVIEW** (documented known gaps only: `/.DS_Store`, `/index`, `/404`); planted-fault self-test: all 12 faults caught.
- **Not covered:** everything that needs a Netlify deploy preview (H2, H3, H4, Part B, real wildcard depth F1, real 404 headers F2), H11, axe-core, any screen-reader check. **No Netlify preview was authorized or used.**

Nothing here is a privacy claim. No D4 wording becomes release-ready because of this file; that is Natty's decision. **Forge cannot verify its own test code**: `tests/combined_verification_2.py`, `tests/header_coverage_check.py`, `tests/header_coverage_selftest.py`, `tests/c2_app_blank_init.py` and `tests/h_probes/*` were written by Forge for this batch and are evidence about the app, not proof that the tests are right. Product code (`public/**`, `netlify.toml`) was not edited by Forge. Earlier evidence files were not edited.

Authority: Natty's "I launch the milestone: yes." and her 2026-11-25 instructions as relayed by Orion (run the combined verification once; keep Strict; keep the approved blank-page initialisation; keep planted-fault detection and frozen-file checks; do not silently correct discrepancies; keep local verification apart from preview-only behaviour). Reused, not repeated: the combined run 2026-11-25 sections that later changes did not touch (storage, DevTools, UI fixes, plain text, contrast, functional regression) stay as recorded in [2026-11-25-combined-verification.md](2026-11-25-combined-verification.md).

## 1. Environment and fixed points
- macOS 26.3 (Darwin 25.3.0), Python 3.14.6 standard library only (`python3 -I`), **Google Chrome 158.0.8127.89** headless (`--headless=new`). The earlier runs used **158.0.8127.88**: Chrome updated itself between the runs (see D-2). Natty's own Chrome 156 was running and was not touched. Machine online; every launch used a new profile (cold cache) and the C2 switch list (every name except 127.0.0.1 fails to resolve, no proxy, NetLog on). Git HEAD `8b951a6` plus Natty's uncommitted work tree (nothing committed by Forge).
- Servers: 127.0.0.1:8781 (C2 harness), 127.0.0.1:8791 (combined harness); only one at a time; ports 8782/8790 not used by the combined harness. Chrome profiles and NetLogs: `scratchpad/forge-combined3/` (session scratchpad).
- Synthetic fixtures only: `tests/fixtures/ocr/*`, `tests/fixtures/qr_*.png`, `public/samples/demo-message.png`, copies named `canary-statement-2099.png`, `canary-other-2098.png`, `canary-third-2097.png`; addresses `example.test`.
- `netlify.toml` sha256 `cebe9a2ea7593a8dcc21f9532197a93b03b14bf72cb3c9ecd3ae29973528a564` (25 rules; the checkpoint-2 file quoted `f8bea4ea…`, so the file changed after the checkpoint: F3 added the notices rule). Test files, final sha256 (`2026-11-25-combined-verification-2-raw/harness-hashes-final.txt`): `combined_verification_2.py` `95e1c134…1134` (run 2), run 1 used `c4e57ad8b6663d77210d8257ce532b5ff5aca4c0852658281ae72c05627699f7`; `privacy_network_check.py` **`6dacf7fbfb0bf11d67a21bed23b3b4df34664ee740b477aa1904c08984f92262` (unchanged, rev4)**; `combined_verification.py` `918085c5…def4` (unchanged).
- **Frozen files, 8 of 8 unchanged at start and at end** (start `frozen-start.txt` 2026-11-25T22:55:58Z, end `frozen-end.txt` 2026-11-26T05:30:53Z; the harness also checked them at the start and end of run 1 and run 2: rows `FROZEN-start`, `FROZEN-end`, all PASS):
```
2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js
3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js
836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js
b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js
9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js
92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js
5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js
76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json
```

How to read the raw output: in `combined2-run1.out` each condition prints as `<name>: True|False`. For a few conditions the name is phrased negatively (for example `pages with a problem: True`); **True always means "the condition held", so that line means no page had a problem.** The row verdict is printed first in each block.

## 2. Results table
Legend: PASS, FAIL, REVIEW (needs a human decision, not a pass), INCONCLUSIVE, NOTRUN. "L" = local model only (see section 6).

| # | Item | Result | Where |
|---|---|---|---|
| 1 | C2 application network, rev4, Strict, blank-page initialisation | **FAIL** (`pre` REVIEW; `p5-pageclose` FAIL, chrome:// browser_ui only; no app-attributed non-loopback request) | 3.1, `c2-app-rerun.out` |
| 3 | Header route coverage, Part A (`tests/header_coverage_check.py`) | **REVIEW** (known gaps only) | 3.3 |
| 3 | Same script, planted-fault self-test (12 faults + unmodified) | PASS (all caught; unmodified not FAIL) | 3.3 |
| 2 | SRV-PROBES (allow-list server, 404 everywhere else) | PASS (L) | 3.2 |
| 2 | H1 (13 URLs under their real header sets; no violation; theme before paint; H9 page) | PASS (L) | 3.2 |
| 2 | H1b (violation listener can fail, 7 pages) | PASS (L) | 3.2 |
| 2 | H5b-pages (eval blocked on 7 pages, control allows) | PASS (L) | 3.2 |
| 2 | H1-core (full flow under headers, practice example, QR) | PASS (L) | 3.2 |
| 2 | H5-real (real OpenCV worker under W-OPENCV; QR decoded) | PASS (L) | 3.2 |
| 2 | H6 (real OCR worker under W-OCR, new language data) | PASS (L) | 3.2 |
| 2 | H7 (no eval in Tesseract; canary) | PASS (L) | 3.2 |
| 2 | OCR-sms (sms_main.png vs expected) | PASS (exact) | 3.2 |
| 2 | OCR-demo (demo-message.png vs expected lines) | PASS (word recall 1.0; rule defined here) | 3.2 |
| 2 | H5 (OpenCV probe worker under exact W-OPENCV header) | PASS (L) | 3.2 |
| 2 | H8 (nested workers; weaker baseline can fail) | PASS (L) | 3.2 |
| 2 | H6b + H5b-ocr (OCR policy probes; header-copy path) | PASS (L) | 3.2 |
| 2 | H8b + H5b-inert (page-started script from an INERT path) | PASS (L) | 3.2 |
| 2 | H8b-real (real files started as workers) | REVIEW (information) | 3.2 |
| 2 | H10 (script in directly opened SVG blocked; control runs) | PASS (L) | 3.2 |
| 2 | H9 (`crossOriginIsolated`) | PASS (false in pages, OpenCV probe, OCR copy, inert worker) | within H1, H5, H6b, H8b |
| 2 | H11; H2, H3, H4, Part B | NOTRUN | 3.2 |
| 4 | W-STATIC (approved wording, static pages, light and dark) | PASS | 4 |
| 4 | W-SAVE-FLOW (P5, buttons, Save dialog, P4, P4b, practice result) | PASS | 4 |
| 4 | P3-where2 (same profile, new session) | PASS (scope-limited) | 4 |
| 4 | P14-A blocked Reset (dialog and My assessments) | **FAIL** (discrepancy) | 5.4 |
| 4 | P14-B load-blocked state and recovery | PASS | 5.4 |
| 4 | P11-3-A/B/C and summary | PASS | 4 |
| 4 | P9blocked (P9-E2E-BLOCKED) | PASS | 5 |
| 4 | P4c, P4c-RECOVER | PASS | 4 |
| 4 | P9b-MESSAGE, P9b-ANALYSIS | PASS | 4 |
| 4 | Res-intro | PASS | 4 |
| 5 | P9-MAP, P9-E2E x5, P9-RECOVER x5, P9-DUP (artificial) | PASS (see section 5 for what they mean) | 5 |
| 5 | P9-BLOCKED-FOLLOW | **REVIEW** (discrepancy for a decision) | 5 |
| 6 | P5-after-save | **REVIEW** (behaviour recorded) | 4 |
| 7 | R-FOCUS-SAVE, R-FOCUS-RESET (strict assertion unchanged) | PASS | 7 |
| 7 | R-TARGETS (44 px incl. Home breadcrumb, 1280 and 320 px) | PASS | 7 |
| 7 | R-QRNOTE x3 (exact approved note text) | PASS | 7 |
| 7 | R-404 | PASS (L) | 7 |
| 7 | R-OUTLINE-CONSOLE | PASS | 7 |
| 8 | UNIT-MSG1, UNIT-MSG2 (+ T15a-d) in run 2 | PASS | 8 |
| - | FROZEN-start / FROZEN-end (run 1, run 2) and manual start/end | PASS | 1 |
| - | NetLog of each launch (simple classifier): LA **FAIL** (planted baselines, section 3.2), LB, LC1-3, UNIT REVIEW | as emitted | 3.2 |
| - | axe-core, screen reader | NOTRUN (unchanged) | 9 |

## 3. Item 1 to 3
### 3.1 C2 application network rerun (the one approved rerun)
Command (`2026-11-25-combined-verification-2-raw/c2-app-command.txt`; full output `c2-app-rerun.out`, NetLog gzipped `c2-app-netlog.json.gz`, sha256 `b3432e35e168ae17d39f0d1e890435d40ef7c828b2760616c9211097b7ea60a5`):
```
python3 -I tests/c2_app_blank_init.py "$CH" $S/c2app --mode app --pages /index.html,/scamshield.html,/assessments.html,/resources.html,/about.html,/how-it-works.html --fixtures sms_main.png,qr_text.png --baseline-json docs/status/2026-11-25-c2-harness-rev4-raw/baseline.json --actions "clicktext:save,click:#save-confirm,wait:2,clicktext:undo save,wait:2,clicktext:save,click:#save-confirm,wait:2,goto:/assessments.html,wait:2,clicktext:reset,click:#reset-confirm,wait:2"
```
**What the "blank-page initialisation" is here (Forge's reading; the exact wording of the approval was not in the files I was given, flagged for Orion).** The harness already starts Chrome on `about:blank` (last switch). In the 2026-11-25 run the `chrome://` rows appeared in `pre` because the harness's first `Tab()` calls `Target.createTarget`, which makes Chrome load its omnibox-popup WebUI. The launcher `tests/c2_app_blank_init.py` loads `privacy_network_check.py` **unedited after checking its sha256 (printed first: `match=True`)** and changes one thing at run time: the first `Tab()` adopts the existing `about:blank` page instead of creating a second one. Nothing is filtered, exempted or reclassified; every later `Tab()` is the harness's own code. Launcher output: `[launcher] about:blank page targets at first Tab(): 1` and `[launcher] first Tab adopted the initial about:blank page (no Target.createTarget in the pre phase)`.

Verdict block as emitted (`c2-app-rerun.out` lines 1071-1083):
```
== VERDICT ==
  pre: REVIEW
  p1-load: REVIEW
  p1b-idle: REVIEW
  p2-scan: REVIEW
  p2b-idle: REVIEW
  p3-actions: REVIEW
  p4-resources: REVIEW
  p5-pageclose: FAIL
  post: REVIEW
  browser_background observations listed in full above (each keeps its phase at REVIEW): 8; all non-local observations in non-control phases: 35
  baseline comparison: none (no accepted --baseline-json)
OVERALL: FAIL
```
- **Observed.** Flow completed: 6 pages loaded, 2 scans (`sms_main.png` 1.6 s, `qr_text.png` 1.0 s, both `done: true`), 13 actions all `ok`, Resources page loaded with its links not clicked, Chrome closed by `browser.close`, served files unchanged (`True`), server-log entries 191, all `[PASS]` (marker plus exact allow-listed static paths); server probes PASS; no request reached server B. `pre` is **REVIEW** (Chrome background lookups that all failed with `-105`, as before; no `chrome://` rows). In `p5-pageclose` the CDP component is `cdp-non-local: FAIL` because of **21 rows, all of scheme `chrome://` and type `browser_ui`** (`chrome://omnibox-popup.top-chrome/...`, `chrome://resources/...`, `chrome://theme/colors.css`), emitted when the harness creates its replacement page after closing the scan page. `grep "NON-LOCAL" | grep -v browser_ui` returns nothing: no other non-local CDP row exists in any phase. NetLog complete (21325 events), 35 non-local observations in non-control phases, 8 `browser_background`, all failed lookups.
- **Interpretation (not confirmed).** The `chrome://` rows are loaded from the browser binary when any new page target is created; the correction moved them from `pre` to `p5-pageclose` because the harness creates a page there as well. They are not app requests. I did not filter or reclassify them and I did not run again: the approved rerun is used, and a different result obtained by a second change would not be a fair rerun.
- **No app-attributed non-loopback request was observed** (CDP, server log and NetLog agree). This is encouraging evidence for one run, one browser build, one machine; it is **not** a guarantee and not a privacy claim.
- **Baseline refused.** `BASELINE REFUSED: baseline chrome Chrome/158.0.8127.88 != this chrome Chrome/158.0.8127.89`. The "35 of 35 match a baseline key" line of the earlier run therefore does not exist here (reporting only; never a verdict input).
- **Unresolved / needs Natty:** (a) whether to accept the harness's treatment of `chrome://` browser-UI rows or to approve one more rerun with the same launcher extended so the `p5-pageclose` step also avoids `Target.createTarget`; (b) a new browser-only baseline for Chrome .89 (a separate run); (c) the same limits as before: G3 phase attribution of late events, no OS-level egress capture, one machine, one Chrome build.

### 3.2 Local header runtime (run 1; the model of Netlify is local)
Server and matching assumption: `tests/combined_verification_2.py` serves every non-dot file of `public/`, `/`, and the extensionless aliases of the HTML pages except `/index` and `/404`; response headers are those of the `[[headers]]` rule of `netlify.toml` (parsed with `tomllib`) that matches the path under the spec's assumption (exact, or `dir/*` at **any depth**). **This is Forge's model. Netlify's real wildcard depth (F1) and real behaviour for a 404 response (F2) can only be confirmed on a hosted preview.** Unknown paths return status 404 with the body of `public/404.html` and **no headers** (the spec's most likely F2 reading). Test-only routes: probe files whose URLs deliberately fall under a real rule (`/workers/opencv/h5-probe.js` under `/workers/opencv/*`, `/js/__forge-inert-probe.js` under `/js/*`, `/assets/__forge-script.svg` under `/assets/*`), one path that carries a **copy of the W-OCR header strings** (`/__forge/ocr-probe.js`, because the real OCR rule is an exact path), and `/__forge/weak-*` paths with **no header** as deliberately weaker baselines. Command:
```
python3 -I tests/combined_verification_2.py "$CH" $S/run1 docs/status/2026-11-25-combined-verification-2-raw --port 8791        (run 1, 2026-11-26T05:22:23Z to 05:27:09Z, output combined2-run1.out)
```
Key output (verbatim excerpts; everything else is in the raw file):
- **SRV-PROBES** PASS: `GET /nope`, `/.DS_Store`, `/index`, `/404`, `/vendor/new.js`, `/../netlify.toml`, `/netlify.toml`, `/tests/header_coverage_check.py` all 404 with `csp=no`; POST and PUT 404; `GET /index.html`, `/about` 200 with CSP; `Host: evil.test` 404.
- **H1** PASS: for each of `/`, `/index.html`, `/about(.html)`, `/how-it-works(.html)`, `/assessments(.html)`, `/resources(.html)`, `/scamshield(.html)`, `/404.html`: `status=200 ... csp==spec:True one-value:True all-rule-headers-seen:True violations=0 console-errors=0 dark-before-paint=True crossOriginIsolated=False`. The CSP strings were compared with the spec's policy classes (parsed from `headers-spec.md`), and the browser-side view (CDP `Network.responseReceived`) was used.
- **H1b** PASS (planted faults): on all 7 documents an inline script, an off-origin image, an off-origin fetch and an inline style attribute each produced their own event: `[('script-src-elem','inline'), ('connect-src','https://example.test/forge'), ('img-src','https://example.test/forge-i'), ('style-src-attr','inline')]`; `inline-script-ran=0`. Nothing external was contacted by these (CSP blocks first).
- **H5b-pages** PASS: on all 7 documents `new Function` and `eval` throw `EvalError`, `setTimeout(string)` never runs (`ran=False`), 3 `script-src eval` violations each; the no-CSP control page allows all three. *Test-assertion correction, recorded here:* the first development run asserted that `setTimeout(string)` throws synchronously; Chrome accepts it and blocks it when the timer fires. Old: `r.setTimeoutString startswith "blocked"`. New: `window.__stRan` unset and at least 3 eval violations (and the control must run the string). A test defect, not a loosening: the app-side property tested (the string does not execute) is the same or stronger.
- **H1-core** PASS: scan `sms_main.png` (1.8 s), Save, practice example `demo-message.png` (1.9 s, `Strong warning signs`), scan `qr_text.png` (1.8 s, QR view present, "A QR code was read. Its web address is shown below as text."), My assessments 2 rows, reload 2 rows, inline Delete of one -> 1 row, Reset -> "No saved assessments yet"; no page-level violation; no console error except the documented ADR-0002 Concern B entries: **6 entries for 3 OpenCV inits** (`Connecting to 'data:application/octet-stream;base64,...' violates ...` and `Fetch API cannot load data:...`, source `worker`). Static pages have 0 console errors; the scan flow shows these 2 entries per scan (expected by the spec, but visible in the console).
- **H5-real** PASS: worker session `http://127.0.0.1:8791/workers/opencv/opencv-worker.js`; the worker script response carried exactly `default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; worker-src 'none'`; `CSPV lines: 3; connect-src data: lines: 3` (one per init, nothing else, no eval violation); 3 scans reached results.
- **H6** PASS: worker `/workers/tesseract/worker.min.js` carried `default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; worker-src 'none'`; the harness installed its violation listener and Function canary through CDP **before the worker script ran** (`INSTALLED listener`, `INSTALLED Function canary`); zero violations; requests: `/vendor/tesseract/tesseract.min.js`, `/workers/tesseract/worker.min.js`, `/vendor/tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js`, `/vendor/tesseract/lang/eng.traineddata.gz` (200, three times). Scan durations with the new 10.8 MB language data on a cold profile: 1.8 s, 1.9 s, 1.8 s (single machine, not a benchmark).
- **H7** PASS: `canary lines: []`; limitation: only `self.Function` is wrapped.
- **OCR-sms** PASS: expected `'URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours'`; got `'URGENT: Your account at Example Bank is\nlocked. Verify at https://example.test/login within\n24 hours\n'`; `accuracy: {'exact': True, 'word_acc': 1.0, 'char_acc': 1.0}`.
- **OCR-demo** PASS: all 9 expected bubble lines present in the text (`word recall of expected words: 1.0`), plus phone-chrome text (`9:41`, `555-0142`, `Practice example. All content is fictional.`). The recall rule is defined in the harness (there is no earlier expected text for this image).
- **H5** PASS (probe copy under the real rule): init 209 ms, QR decoded `https://example.test/verify`; external fetch, XHR, WebSocket, importScripts and a same-origin fetch all blocked; 9 violations (`connect-src` data/external/same-origin sink, `script-src-elem`, `worker-src` x3); sink hits `[]`; `eval` and `new Function` allowed there (the scoped exception).
- **H8** PASS: baseline (same probe, no header, OpenCV skipped): the no-CSP fixture worker started and reached the sink (`sink hits (baseline): ['...probe=fetch-same-origin', '...probe=nested-worker-ran']`, 0 violations); proposed: all 3 nested workers got an error event, `worker-src` violations present, sink hits `[]`. `SharedWorker` and `navigator.serviceWorker` are "not exposed in dedicated workers (N/A)": **not a pass**.
- **H6b + H5b-ocr** PASS: with the copied W-OCR strings: off-origin fetch, importScripts and nested worker blocked; `new Function` and `eval` throw `EvalError`; `WebAssembly.compile` allowed; the same-origin fetch `/x?probe=synthetic` is **allowed** (status 404, server saw `['/x', '/x']`: the known residual); 5 violations. Baseline allows `new Function`.
- **H8b + H5b-inert** PASS: a script started from `/js/__forge-inert-probe.js` gets `default-src 'none'`: fetch, nested worker, `eval`, `new Function` blocked, sink `[]`; baseline allows them (2 sink hits).
- **H8b-real** REVIEW (information): `new Worker('/vendor/opencv/opencv.js')` -> `error event: Uncaught EvalError ...` (INERT header applies); `new Worker('/js/app.js')` -> `Uncaught SyntaxError: await is only valid in async functions and the top level bodies of modules`.
- **H10** PASS: the SVG with a script under `/assets/*` (`default-src 'none'; sandbox`) did not run (`title=''`); the control without a header did (`title='svg-script-ran'`, one sink hit).
- **H9** `crossOriginIsolated` is `false` in all 13 pages and in the OpenCV probe, OCR copy and inert worker (no COEP set).
- **NOTRUN:** H11 (needs a header change between visits); H2, H3, H4 and Part B (need a hosted preview).
- **NetLog of launch LA (simple classifier, not the C2 harness): FAIL, and the cause is the planted no-header baselines.** The non-local rows attributed to the page are exactly `https://example.test/` x2, `https://example.test/x` x2, `https://example.test/x.js` x2, `wss://example.test/` x1, all `attempted_blocked_or_failed` with `-105` (name resolution fails by design): they equal the external probes issued by the three **weak** workers (OpenCV: fetch, XHR, importScripts, WebSocket; OCR: fetch, importScripts; inert: fetch). The same probes in the proposed (CSP) runs produced no NetLog request. No connection was established and no data was sent (`nonloopback_tcp_or_send: {}`). Browser-background rows: `clients2.google.com`, `accounts.google.com`, `www.google.com`, `www.gstatic.com`, all `-105`. **This is the monitor catching a deliberately planted request, not an application finding;** it is still "a test observed a non-loopback request" and is reported as such (D-3).

### 3.3 Route-coverage check (Part A), committed and repeatable
Release-verification requirement (Natty): run on every change to `netlify.toml` or `public/`:
```
python3 -I tests/header_coverage_check.py              # exit 0 PASS, 1 REVIEW (only documented known gaps), 2 FAIL
python3 -I tests/header_coverage_selftest.py <workdir> # planted faults; every one must be caught
```
Output (`header-coverage-check.out`, full):
```
netlify.toml sha256 cebe9a2ea7593a8dcc21f9532197a93b03b14bf72cb3c9ecd3ae29973528a564
[[headers]] blocks: 25  (spec: 25)
duplicate `for` patterns: none     '/*' rule present: False
spec paste block rules: 25; netlify.toml rules: 25
spec paste block == netlify.toml (every rule, every header value, exact strings): True
URLs checked: 76   (every URL: exactly one rule and its spec class, except the three known gaps below)
  /.DS_Store   /404   /index      KNOWN-GAP (no rule; documented in the spec)
rules with 'unsafe-eval': ['/workers/opencv/*']
rules with 'wasm-unsafe-eval': ['/workers/opencv/*', '/workers/tesseract/worker.min.js']
/workers/opencv/ files: ['opencv-worker.js']; no _headers, _redirects, netlify/; no [redirects], [edge_functions], [functions]
unmatched probes: ['/x', '/workers/other/x.js', '/vendor/new.js', '/.DS_Store', '/index', '/404', '/.well-known/x', '/about/', '/ABOUT.html', '//about.html', '/vendor/tesseract/other.js', '/workers/tesseract/other.js']
OVERALL: REVIEW  (local, documented-glob assumption; says nothing about Netlify's real behaviour)     exit=1
```
Self-test (`header-coverage-selftest.out`): `M0` unmodified exit 1 (not FAIL); `M1` extra `/*` rule, `M2` one changed character in a CSP, `M3` removed rule, `M4` `'unsafe-eval'` added to the OCR worker rule, `M5` overlapping `/js/ui/*` rule, `M6` dead rule, `M7` wrong CSP class for the scan page, `M8` Permissions-Policy removed from an HTML rule, `M9` `data:` source added, `M10` `[[redirects]]`, `M11` new HTML page without a rule, `M12` second file in `/workers/opencv/` all `caught ... exit=2`; `SELFTEST: all planted faults caught and the unmodified file did not FAIL`.
- **Known gaps (reported, not hidden):** `/.DS_Store` (git-ignored local file; a folder deploy would publish it uncovered), `/index` and `/404` (aliases that match no rule), plus unlisted names and `/about/`, `/ABOUT.html`, `//about.html`. The script treats exactly these three URLs as known gaps and returns REVIEW, never PASS; any other uncovered or overlapping URL returns FAIL.
- **Unconfirmed until a hosted preview:** wildcard depth for each `dir/*` rule (F1), headers on a real 404 response (F2), pretty-URL and trailing-slash behaviour. The script cannot settle these; its glob rule is our reading.
- Note: the spec's step 6 still names the old `/vendor/tesseract/worker.min.js` path; the script uses the reconciled `/workers/tesseract/worker.min.js` (spec text to be updated by Cipher).

## 4. Item 4 and 6: D4 conditional checks and wording (run 1, section LB)
Method: Chrome with the real headers; fault injection by CDP-installed scripts that run before the page (listed in `FAULT_JS` in the harness: a thrown `QuotaExceededError` or other error in `IDBObjectStore.add`, an abort after `add`, a thrown error in `delete`, a `SecurityError` from `indexedDB`); other-copy blocks use a second tab that holds the database open and ignores `versionchange` (the technique of the earlier B-D1 check). Expected wording strings in the harness are transcribed from `docs/privacy/d4-owner-decision-2026-11-25.md` and checked against that file (`W-SELF` PASS: 40 strings found verbatim; decision file sha256 `02554d27…f2563`), **not** taken from `copy.js`.

| Condition | Result | What was observed |
|---|---|---|
| **W-STATIC** wording in intended places, light and dark | PASS | About (P11-1 x3, P11-2, P11-3 x2 conditional, P11-4 x2), Resources (Res-intro, second sentence in a `conditional-d4` span), Upload (P1a), My assessments list (P6, T16, O5 directly under T16 and above Reset; row detail P8; inline delete T17), Reset dialog (O5; focus opens on Cancel), P13 plural ("2 saved items couldn't be read, so they aren't shown. Reset app data removes both ...") and singular ("1 saved item couldn't be read, so it isn't shown. ..."). Each text found with the expected marker, visible, rendered contrast 6.93 to 16.4 (light) and 8.97 to 16.18 (dark) (harness-computed from computed styles). |
| **W-SAVE-FLOW** | PASS | P5 above the actions; button `Save assessment`; Save dialog buttons `['Save locally', 'Cancel']`; the two lists equal the decision text; where1 approved, where2 `conditional-d4`; P4 after Save; P4b after Undo; practice result: no P5, no Save, notice shown. |
| **P3-where2** | PASS | Session 1 (profile A): Scan, Save, 1 row. Session 2 (a **new Chrome process on the same profile directory**): same id `5ff4eb4e-ed2e-491f-9d9b-18c15a4b6732` listed and its detail opens, no credential asked. Session 3 (fresh profile C): empty state (information only). **Establishes only** that Guardian Suite shows saved assessments to anyone who opens it in the same profile. It says nothing about other profiles, other browsers, other OS accounts, or profile security boundaries; no such claim is supported. |
| **P11-3** (A New scan, B replace, C remove) | PASS (see disclosure) | For each transition: DOM (hidden or not) has none of the needles (file name, "confirm your parcel delivery", "example.test/parcel", "Example Bank is locked"); the **page JS heap after a forced GC contains none of the text needles**; preview blob URLs: `created 1 revoked 1 live 0` (A), `created 3 revoked 3 live 0` (C); canvases `collected`; results, file facts and steps emptied; live File objects 0 after Remove (1 after Replace = the current image); no worker targets alive; **saved records before and after identical (1/1)**. **Controls:** the same text IS found in the heap while results are shown, and a deliberately planted retained copy IS found by the same search (detector can fail). The file name cannot be found in the JS heap even while shown (it lives in Blink memory): that needle is judged by the DOM search only. **Scope:** the page's DOM, JS heap, URLs, canvases and File objects; not the workers' heaps (terminated), not browser caches or memory below the JS heap. The wording claims no secure erasure and none is claimed here. **Disclosure:** development run 4 reported a FAIL for A, B and C. A heap retainer-path analysis showed the retainer was the harness itself (a strong `window.__cv` canvas list and an un-released `Runtime.queryObjects` result kept the detached results tree and its closures alive). Fixed in the harness (WeakRef list; object group released), development run 5 and run 1 pass. Old: strong list + unreleased query. New: WeakRef + `releaseObjectGroup`. Not a loosening: the same strings are searched, the controls are stronger. |
| **P9blocked** | PASS | Section 5. |
| **P4c** | PASS | With the delete injected to fail: note `We couldn't remove this saved assessment. You can check My assessments and try deleting it there.` (`conditional-d4`), confirmation still shown, Save button not restored, no "Removed." anywhere, record still stored (1 before and after), announced in the polite live region; contrast 7.39 (light) and 10.06 (dark). After the fault is removed the same Undo shows P4b, restores Save, stores 0 records. |
| **P9b** | PASS | `indexedDB` access throws `SecurityError`: My assessments shows exactly `We couldn't open your saved assessments. Your browser may be preventing access to saved data. You can still check images without saving an assessment.` (`conditional-d4`, Try again, not the empty state, no word about deletion; contrast 6.93 and 8.97). A scan still reaches results (`Worth a closer look`); Save then shows P9c (code UNSUPPORTED) and the result stays on screen. |
| **Res-intro** | PASS | Four fixtures (OCR URL in `sms_main`, QR address in `qr_text` and `qr_benign`, non-address QR text `<img src="/xss-probe">` in `qr_hostile` after pressing "Show the text inside the QR code"): each address-bearing block is a `<p class="evidence-block">`, not inside an `<a>`, no `role=link`, no `onclick`, cursor `default`, zero attributes carrying the address, zero `<a>` in the results except the internal "Open My assessments"; a click on the text left the location unchanged, created no target, called no `window.open`. Resources: the 2 external links (`www.w3.org`, `cvfinal-doc-scanner.netlify.app`) have `target=_blank rel="noopener noreferrer"`; **attributes checked, links not clicked, no external navigation**. Re-run whenever link rendering changes. |
| **P5-after-save** (item 6) | REVIEW | After a successful Save, P5 (`This result is not saved automatically. If you want to keep a summary for later, choose Save assessment.`) **stays visible** next to the P4 confirmation (`Saved in this browser...`), and is still there after Undo. The code never hides it after Save. Recorded behaviour; whether it is acceptable is Natty's / Wren's decision. |

## 5. Item 5: P9 / F8 five points
### 5.1 Actual error-code to message mapping (`P9-MAP` PASS, `messages.js`; checked against the approved strings)
| Code | Text shown | Open My assessments link |
|---|---|---|
| QUOTA, ABORTED, INVALID_RECORD | P9 "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen." | no |
| BLOCKED | P9c, a space, then P9blocked (one paragraph; P9c `approved-d4`, P9blocked `conditional-d4`) | yes |
| UNSUPPORTED, UNKNOWN, NOT_FOUND, no code, any other code | P9c "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again." | yes |

End to end (`P9-E2E-*`, all PASS): each injected code showed exactly the text above, a **Try again** button, the dialog still open, the result still on screen, focus on the dialog title, error text contrast 6.93 (light) and 8.97 (dark). The link is `href=assessments.html target=_blank rel="noopener noreferrer"` with the visually hidden text " (opens in a new tab)". Time to message: 0.0 to 0.26 s.

### 5.2 What each code establishes about the save outcome
From the code (`storage/index.js`, `db.js`) **and** from the runs: `save()` resolves only on the transaction's `complete` event; an IndexedDB transaction ends in `complete` or `abort`, never both, and every rejection path is an abort, a failure to open, or no transaction at all. After each injected failure the database held **0 records** (QUOTA, ABORTED, UNKNOWN, UNSUPPORTED: `records after failure: 0`; BLOCKED: the other copy's v1 database unchanged, version 1, 3 records, no v2 write). So:
- QUOTA, ABORTED, INVALID_RECORD: rolled back / never started: **established not written** (P9 is accurate).
- BLOCKED: `openDb()` rejected (blocked event, the 5 s timer, or a pending Reset), so **no transaction was ever created**: also **established not written**, although it is worded P9c ("couldn't confirm").
- UNSUPPORTED, UNKNOWN: storage unavailable, damaged, newer version, or an unexpected error inside the transaction (caught, then `tx.abort()`): not written in every path I could construct. The "unconfirmed" label is a **category decision**, not something storage cannot know. (Injected QUOTA/UNKNOWN errors were thrown synchronously from `add()`; real browsers usually raise quota errors as a transaction abort. Same outcome, different timing; stated as a limit.)

### 5.3 Exact combined wording and order for BLOCKED (verbatim from the run)
`We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again. Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again.` Order: P9c first, then P9blocked, in one paragraph; the link follows; then Try again / Cancel.

### 5.4 Are the recovery instructions clear and actionable?
Mixed. Observed (`P9-RECOVER-*` PASS): once the other copy is closed, **Try again saves exactly once** for BLOCKED (records afterwards 1), and for QUOTA, ABORTED, UNKNOWN, UNSUPPORTED with the fault removed (each 1 record). The problems are in the BLOCKED text:
1. The two sentences ask for opposite things: "open My assessments in a new tab" (opens another copy) and "close any other Guardian Suite tabs or windows".
2. **`P9-BLOCKED-FOLLOW` (REVIEW):** following P9c's own instruction while the other copy is still open, the new tab shows (after 5.1 s) `Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes.` (the approved **P14** text) with a Try again button and **no list**. In this situation no deletion is pending (a v1 copy blocks the upgrade the Save needs). So P14 appears for a blocked **open**, not only a blocked **delete**.
3. For BLOCKED storage already knows nothing was written (5.2), so "check whether it was saved" is unnecessary.

**P14 and the blocked Reset (item 4 discrepancy; `P14-A` FAIL, `P14-B` PASS).** With another copy holding the database: pressing Reset app data -> Reset dialog message (verbatim) `Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet.`, buttons `Try again` / `Close`, dialog stays open. **The approved P14 text is not on the page** (`present anywhere ... False`); behind the dialog the old list is unchanged (1 row, no error box, no live announcement of waiting). Closing the dialog leaves the stale list. Recovery works: after the other copy closed, Try again in the dialog reached the empty state ("No saved assessments yet", status "Saved scan data was deleted. Your appearance setting was kept."). The approved P14 wording does appear in the **load-blocked** state: reload while the Reset is still queued -> after **5.09 s** `Deletion is waiting for other open copies of Guardian Suite to close. ...` (`conditional-d4`, Try again, polite announcement, contrast 6.93 / 8.97); after the other copy closed, Try again reached the empty state. Sage shows P14 only in that state (`assessments.js` `renderLoadError`); the blocked-Reset dialog uses the older `A.resetBlocked`. **Not fixed (not Forge's area); a decision is needed whether P14 should also (or instead) be used in the Reset dialog.**

### 5.5 Can retrying after an unconfirmed outcome create duplicates?
- **No natural path found.** A rejection always means no commit (5.2); `save()` creates a new random id per call (`newId()`), and the dialog blocks a second activation while busy (`if (busy) return`).
- **But the app is not idempotent.** `P9-DUP` (PASS means "reproduced"): with an **artificial fault** that makes the browser report an abort after a real commit, the app showed P9 ("it was not added") while the record existed (1 record), and Try again then stored a second record with a different id (2 records, 2 distinct ids). If an outcome were ever truly unconfirmed (browser crash after commit, a future code path), retry would duplicate.
- **Recommendation (targeted, only because the evidence supports it; no code changed):** (a) treat BLOCKED as established-not-written: P9 + P9blocked, **without** the "Open My assessments" link and without the "check first" sentence, so the instructions no longer conflict (needs Natty's approval: it changes approved wording); (b) tell Sage/Wren whether P14 should be neutral or split by cause (delete vs open) because it currently appears for a blocked open; (c) if a true unconfirmed class is wanted, pass a stable id into `save()` so retry replaces rather than duplicates (needs Nexus and an ADR check).

## 6. Local verification versus preview-only behaviour
| Established locally (this machine, Chrome 158.0.8127.89, a local model of the rules) | Only a Netlify preview can establish |
|---|---|
| Each real worker and page works under the exact header strings of `netlify.toml`; the policies block what they should (H1, H5 to H10) | That Netlify applies each rule to each real path (wildcard depth F1), to aliases, trailing-slash and case variants, and `//` |
| The 404 page renders and does not echo the URL | What headers a **real** 404 response carries (F2); whether the `/404.html` rule applies to it |
| Part A static coverage and the paste-block equality | Part B raw headers, H2, H3 (HSTS, drawer script, content types, pinned `opencv.js` hash), H4 precedence |
| The server model returns one CSP per response | Whether Netlify ever concatenates or reorders headers |

## 7. Item 7: targeted regressions (run 1)
- **Dialog focus loop** (`R-FOCUS-SAVE`, `R-FOCUS-RESET`, PASS; the strict assertion of the earlier FAIL is unchanged): 8 Tab and 8 Shift+Tab presses visit only `save-cancel` and `save-confirm` (resp. `reset-confirm` and `reset-cancel`), never body or the dialog element, focus ring visible on every stop, Escape closes, focus returns to `save-btn` / `reset-btn`, Cancel also returns focus there.
- **Home breadcrumb and targets** (`R-TARGETS` PASS): `Home` is 44 x 44 at 1280 and 320 px; no control under 44 x 44 on 7 pages at both widths, on the results and in the open Save dialog (the earlier D-1 FAIL, 41 x 44, is gone).
- **QR note** (`R-QRNOTE-qr_text`, `-qr_benign`, `-qr_hostile`, PASS): note equals exactly `The outline shows where a QR code was detected and read. It is not a warning by itself. The contents of the QR code are considered separately in your assessment, when they can be checked.`; caption and `aria-label` equal `Where a QR code was found (outline drawn by OpenCV.js)`; "QR line above" absent; contrast >= 4.5 both appearances.
- **404 page** (`R-404` PASS, L): `/definitely-missing/%3Cscript%3E...?q=secret-token-123` -> status 404, title `Page not found - Guardian Suite`, one `h1` (`404: Page not found`), links `Return to home` (`/`) and `About Guardian Suite` (`/about.html`) both navigate, **no echo** of the path, query or script text, no violation, contrast >= 4.5 in light and dark for the two paragraphs and both links (light 15.47, 15.47, 11.75, 9.1; dark 16.18, 16.18, 11.75, 11.75); **the h1 contrast was not measured** (the harness could not match its text because of the visually hidden "404: " prefix). One console entry exists: Chrome's own `Failed to load resource: ... 404` for the document itself; the harness ignores only that entry, matched by source, text and URL. *Test-assertion correction:* old, no console entry at all; new, none except that single browser line (every other entry still fails). Direct `/404.html`: status 200 with the exact P-STATIC CSP.
- **Heading outline and console** (`R-OUTLINE-CONSOLE` PASS): one h1 and no skipped level on 6 pages, `404.html` and two results states; no console error and no violation (apart from the Concern B entries during scans, which the check ignores and section 3.2 reports).

## 8. Item 8: test-reference corrections (old and new)
| File | Old | New | Reason |
|---|---|---|---|
| `tests/tier1_verification.py` (8 places: 3 `new Worker('/js/extraction/opencv-worker.js')`, the Fetch-interception test `base.endswith(...)` and URL pattern, the static step-id parse path, the hashed file list, the file read at line 1926) | `/js/extraction/opencv-worker.js` | `/workers/opencv/opencv-worker.js` | The worker moved (checkpoint 2, section 4). Only the path string changed; no assertion, count or threshold changed. Compiles (`py_compile`); **not rerun** (not requested). |
| `tests/opencv_local_smoke.py` (1 place) | same | same | same |
| `tests/storage_v2/unit_tests.mjs`, check **MSG1** | `blockedText.includes('Another open copy of this app may be in the way.') && !saveFailure('QUOTA').text.includes('Another open copy')` | `blockedText === "<P9c> <P9blocked>"` (the exact approved BLOCKED text, section 5.3) `&& !saveFailure('QUOTA').text.includes('Another open Guardian Suite')` | Natty replaced the P9blocked wording on 2026-11-25; `grep "Another open copy" public` returns nothing now. The new assertion is **stricter** (exact equality, not `includes`). |
The diff of the two Python files is in `test-reference-corrections.diff`. **Run 1 did not exercise MSG1:** the harness called `groupF8`, but MSG1 and MSG2 live in `groupC` (a harness defect, recorded here as an INCONCLUSIVE-equivalent gap, no row was produced). **Run 2** (`--only UNIT`, `run2/combined2-run2.out`, harness sha256 `95e1c134…1134`): `UNIT-T15a` PASS, `T15b` PASS, `T15c` PASS, `T15d` PASS, **`UNIT-MSG1` PASS** (mapping `{"QUOTA":"P9","ABORTED":"P9","INVALID_RECORD":"P9","BLOCKED":"P9c",...}`, BLOCKED text as in 5.3), **`UNIT-MSG2` PASS** (BLOCKED reset text says "Nothing has been confirmed deleted yet."). Frozen rows PASS.

## 9. Attempts, development runs, defects found in my own tests
- C2 app network: **1 run** (the approved rerun). Earlier evidence unchanged.
- Combined harness: **run 1** (formal, 58 rows) and **run 2** (`--only UNIT`, to repair the missing MSG1 row). 2 attempts of one batch; no third.
- **Development runs 1 to 6** (plumbing and defect-finding, **not evidence**, outputs kept unchanged in `2026-11-25-combined-verification-2-raw/dev-runs/`; dev run 1 output was not saved): they found these defects **in my tests**, each fixed once: (1) `setTimeout(string)` assertion (3.2); (2) a wrong wait in the H1-core delete step and an unfiltered documented Concern B console entry; (3) a baseline worker that imported `opencv.js` adopted that file's INERT header (observed: a worker whose own response has no CSP header took the CSP header of the first script it `importScripts`ed; the baseline now skips OpenCV; recorded as an observation about Chrome 158 from development output only, not from formal evidence) and nested-worker errors that bubbled up and hid the results; (4) the heap-retention artefact (section 4); (5) the 404 console line (7). No check was weakened to obtain a pass; where an assertion changed, old and new are stated above.
- Fix attempts per check: at most 2 for any check.

## 10. Defects, discrepancies and open decisions (for Orion; Forge does not fix product code)
| # | Item | Severity | Reproduction | Owner |
|---|---|---|---|---|
| D-1 | **C2 app network = FAIL (harness classification).** `chrome://` browser-UI rows moved from `pre` to `p5-pageclose`; no app-attributed non-loopback request. Needs Natty: accept the `browser_ui` treatment or approve one more rerun with the launcher also avoiding `Target.createTarget` in the page-close step. | Needs Natty | `c2-app-rerun.out`, phase `p5-pageclose` | Natty / Forge |
| D-2 | Chrome updated 158.0.8127.88 -> .89 between runs; the rev4 baseline was refused (a baseline for .89 does not exist). | Info | `c2-app-rerun.out` line 320 | Forge (needs a baseline run) |
| D-3 | The simple NetLog classifier reported **FAIL for launch LA** because the planted weak baselines made external attempts (name resolution failed; nothing connected). By design, but it is a test-origin non-loopback request. | Info, report | section 3.2 | Natty: keep or drop the no-CSP baselines that attempt external names |
| D-4 | **P14 not shown in the blocked-Reset dialog**; the dialog shows the older `A.resetBlocked`; P14 only in the load-blocked state. | Medium (wording discrepancy) | Hold another tab's connection to `scamshield` v2; My assessments -> Reset app data -> Reset app data (`P14-A`) | Sage / Wren, Natty to decide |
| D-5 | **BLOCKED Save wording conflicts** (open a new tab vs close other tabs) and following it shows the **delete** wording P14 for a blocked **open**. | Medium (wording) | v1 tab holding the database, Save in the app, press the link (`P9-BLOCKED-FOLLOW`) | Wren / Sage, Natty to decide |
| D-6 | P5 stays visible after a successful Save, alongside P4. | Low (design decision) | Scan, Save | Natty / Wren |
| D-7 | Console shows 2 error entries per OpenCV init (`data:` connect-src violation, documented Concern B). | Info | any scan under the real header | Cipher / Atlas |
| D-8 | The save is not idempotent (new random id per call); only reachable under an artificial fault. | Low | `P9-DUP` | Nexus (only if an unconfirmed class is wanted) |
| D-9 | Spec text drift: `headers-spec.md` step 6 names `/vendor/tesseract/worker.min.js`. | Info | grep | Cipher |

## 11. Not run and limitations
NOTRUN: H2, H3, H4, Part B and F1/F2 (no preview), H11, axe-core, any screen reader (accessibility verification **remains INCOMPLETE**), the native file picker (the chooser was intercepted by CDP), a real zoom test, Firefox and Safari, other Chrome builds or OS, OS-level egress capture, `tests/tier1_verification.py` and `tests/opencv_local_smoke.py` after the path correction (compile only), the workers' own heaps for P11-3, error-state contrast other than the P9/P4c/P9b/P14 texts, a C2 baseline for Chrome .89. One machine, one Chrome build. The P9 injected faults approximate real browser errors; quota errors were thrown synchronously. `P9-DUP` uses an artificial fault. Heap findings cover only the page's JS heap after a forced GC. **No result here says images or data never leave the device; P1b and P12 remain held.**

## 12. Files
Raw, in `docs/status/2026-11-25-combined-verification-2-raw/`: `c2-app-command.txt`, `c2-app-rerun.out`, `c2-app-netlog.json.gz`, `c2-app-netlog-sha256.txt`, `combined2-run1.out`, `combined2-results.json`, `combined2-server-log.json`, `combined2-command-run1.txt`, `combined2-run1-started.txt`, `combined2-run1-ended.txt`, `combined2-netlog-sha256.txt`, `run2/`, `header-coverage-check.out`, `header-coverage-selftest.out`, `test-reference-corrections.diff`, `frozen-start.txt`, `frozen-end.txt`, `harness-hashes-before-run.txt`, `harness-hashes-final.txt`, `dev-runs/`.
New test files: `tests/combined_verification_2.py`, `tests/header_coverage_check.py`, `tests/header_coverage_selftest.py`, `tests/c2_app_blank_init.py`, `tests/h_probes/` (6 files). Edited test files: `tests/tier1_verification.py`, `tests/opencv_local_smoke.py`, `tests/storage_v2/unit_tests.mjs`.
