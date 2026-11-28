# Combined application verification, 2026-11-25
Status (as emitted): **mixed**. C2 application network check **OVERALL: FAIL** (cause: one phase, `pre`; see 2.1). Combined UI/storage/accessibility batch: **38 PASS, 6 FAIL, 1 INCONCLUSIVE (harness defect, since rerun), 5 REVIEW, 1 NOTRUN** in run 1; after test-defect fixes and reruns **5 FAIL remain** (3 target-size rows, 2 keyboard rows; see 2.7 and 3) plus the C2 FAIL. axe-core and any screen-reader check: **NOTRUN**. Nothing here is a privacy claim, and nothing is "Verified" beyond the exact rows marked PASS below, in this one environment.

**Forge cannot verify its own test code.** `tests/combined_verification.py` (new, written by Forge for this batch) and the existing `tests/privacy_network_check.py` are evidence about the app, not proof that the tests are correct. Product code in `public/**` was not edited by Forge (the C2 run records "served files unchanged during the run: True").

Authority: Natty's "I launch the milestone: yes." and her 2026-11-25 instruction (relayed by Orion): corrections first, harness checks once, one targeted independent review of G1/G2, then this combined verification if the review was non-blocking. Step 1 (saving that review verbatim) is `2026-11-25-security-review-c2-harness-rev4-g1g2.md` (Security review by cipher-review, not test evidence; Blocking: no). The 2026-11-24 combined run was interrupted after the frozen-hash check only: **recorded as interrupted, not as an attempt** (`2026-11-24-combined-verification-raw/frozen-start.txt`).

## 1. Environment
macOS 26.3 (Darwin 25.3.0), Python 3.14.6 standard library only, `python3 -I`. Chrome **158.0.8127.88** headless (`--headless=new`), fresh profile per launch (cold cache), machine **online**, the exact C2 switch list (every name except 127.0.0.1 fails to resolve, no proxy), `--remote-debugging-pipe`. Git HEAD `8b951a6` plus Natty's uncommitted work tree (nothing committed). Servers: 127.0.0.1:8781 (C2) and 127.0.0.1:8791 (combined), allow-list only (probe results in both outputs: all `ok`). Natty's own Chrome 156 was running and was not touched. Synthetic fixtures only (`tests/fixtures/ocr/*`, `tests/fixtures/qr_*.png`, `public/samples/demo-message.png`, a one-line `notes.txt`). Chrome profiles and NetLogs: `scratchpad/forge-combined2/`.

Frozen files (8), recomputed at start and end (`2026-11-25-combined-verification-raw/frozen-start.txt`, `frozen-end.txt`): **8 of 8 match the milestone record, unchanged.**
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
`tests/privacy_network_check.py` stayed `6dacf7fbfb0bf11d67a21bed23b3b4df34664ee740b477aa1904c08984f92262` (rev4, unedited). **M1 wording:** the harness contains no "avoided" text (the phrase exists only in the Interpretation of `2026-11-25-c2-harness-rev4.md`, which stays unchanged), so no harness edit was needed. In this document G1 is described only as "not observed in this run"; the app mode runs no controls, so G1 does not apply here and nothing is generalised from the controls run. **L3 (cipher-review) recorded as a limitation:** sends without an `address` key are judged only through a connect event on the same source; a send source with neither would be invisible to the C2 monitor (44 such events existed in the rev4 controls NetLog, none was checked here).

## 2. Results table (final status per check; "run" = which attempt gave the final status)
Legend: PASS / FAIL / REVIEW (needs a human decision, not a pass) / INCONCLUSIVE / NOTRUN. Full output for every row is in the raw files named in section 3.

### 2.1 (a) C2 application network check, `--mode app`, rev4, Strict
| Check | Result | Note |
|---|---|---|
| Self-test, 6 pages loaded, idle windows, 2 scans (sms_main.png, qr_text.png), Save, Undo save, Save, My assessments list, Reset, Resources (link not clicked), page close | flow completed: all 13 actions `ok`, both scans `done: true` | G6: no selector step failed, so the allowed adjusted rerun was **not needed** |
| **OVERALL (as emitted)** | **FAIL** | Cause is the `pre` phase only (below). Phases `p1-load` to `post` (8 phases): all **REVIEW** |
| Server log: 191 entries after the allow-list probes | all `[PASS]` (marker + exact allow-listed static paths) | no request reached server B, no other Host header |
| CDP non-local requests in `p1-load` to `post` | **0** in every phase | `pre`: 19 requests, 18 non-local |
| NetLog | 20228 events, complete JSON; 35 non-local observations in non-control phases, 8 browser_background; **35 of 35 match a baseline key** (reporting only) | all Chrome background lookups failed (`-105`), no `data_transferred`, no resolved external name |

Command (exact, from `combined-verification-raw/c2-app-command.txt`), run from the repository root, `CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`:
```
python3 -I tests/privacy_network_check.py "$CH" $S/c2app --mode app --pages /index.html,/scamshield.html,/assessments.html,/resources.html,/about.html,/how-it-works.html --fixtures sms_main.png,qr_text.png --baseline-json <rev4 baseline.json> --actions "clicktext:save,click:#save-confirm,wait:2,clicktext:undo save,wait:2,clicktext:save,click:#save-confirm,wait:2,goto:/assessments.html,wait:2,clicktext:reset,click:#reset-confirm,wait:2"
```
Verdict block, verbatim (`c2-app-run1.out` lines 1062-1074):
```
== VERDICT ==
  pre: FAIL
  p1-load: REVIEW
  p1b-idle: REVIEW
  p2-scan: REVIEW
  p2b-idle: REVIEW
  p3-actions: REVIEW
  p4-resources: REVIEW
  p5-pageclose: REVIEW
  post: REVIEW
  browser_background observations listed in full above (each keeps its phase at REVIEW): 8; all non-local observations in non-control phases: 35
  baseline comparison (REPORTING ONLY, never a verdict input): 35 of 35 observations match a baseline key
OVERALL: FAIL
```
The `pre` FAIL, verbatim components and the CDP rows that caused it (`c2-app-run1.out`):
```
  [pre] verdict FAIL   components: {'netlog': 'REVIEW', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  pre: 19 requests, non-local: 18
      NON-LOCAL (browser_ui) GET  Script     chrome://omnibox-popup.top-chrome/string
      NON-LOCAL (browser_ui) GET  Script     chrome://resources/js/load_time_data.js
      ... (all 18 rows are chrome:// resources or chrome://theme/colors.css, type browser_ui)
```
Annotated plan, run as emitted:
- **Observed:** 18 CDP rows of scheme `chrome://` (Chrome's own browser-UI pages, an omnibox popup WebUI) in the phase before the first marker, before any app page loaded. The harness counts any non-local CDP row as FAIL. In the rev4 browser-only baseline the `pre` phase had 0 requests (`2026-11-25-c2-harness-rev4-raw/baseline.out`), so this is new in this run. The NetLog component of `pre` was REVIEW (Chrome background lookups, all blocked).
- **Interpretation (Forge's reading, not confirmed):** these rows are Chrome-internal resource loads (the `chrome://` scheme is served from the browser binary, not the network) and are not app requests; the harness has no browser-UI exemption, so it reports FAIL. I did **not** change the harness (that would loosen a privacy check without Natty's "yes") and did **not** rerun (a rerun to obtain a different result is not allowed).
- **Unresolved / needs Natty:** (1) whether the harness should classify `chrome://` browser-UI targets separately; (2) a rerun decision. Until then the honest status of the app network check is **FAIL (harness classification; no app-attributed non-loopback request observed)**. Also unresolved: G3 (phase attribution of late events), G4, G7, no OS-level egress capture, one machine, one Chrome build. Saving, listing, Undo, Reset and Resources produced no loopback-external request in the phases p3 to p5.
- Coverage note: the inline row Delete (My assessments page) is **not** in the C2 flow (the harness steps cannot add a second scan, so Reset needed the record). It was exercised in launch L3 below (NetLog classification REVIEW, no non-loopback connection) and `storage.deleteOne` was exercised by Undo save in the C2 flow.

### 2.2 (b) Storage additions
| Check | Result | Run | Note |
|---|---|---|---|
| B-QR-SAVE: qr_text.png scan, then Save: nothing stored before Save; exactly one record with exactly 10 keys; `qr`, `qrKind` closed values; none of 19 needles (QR payload, OCR text, URL, file names) anywhere in IndexedDB/localStorage/sessionStorage/caches | **PASS** | 1 and 2 | record: `{"id": "b23c8749-…", "scannedAt": "2026-11-25T18:24:40.379Z", "assessmentState": "unable", "summaryCode": "U3", "findingIds": [], "schemaVersion": 2, "qr": "examined", "qrKind": null, "caveatCodes": ["LOW_CONFIDENCE", "PARTIAL_READ"], "appVersion": "0.0.0-skeleton"}` |
| B-QR-SAVE for qr_benign.png and qr_hostile.png (10 keys, closed values, no payload text) | **PASS** x2 | 1 and 2 | observed `(qr, qrKind)`: qr_text `('examined', None)`, qr_benign `('examined', None)`, qr_hostile `('unexamined', 'unsupported')` (B-QR-VALUES, REVIEW = information only; no expected values were specified) |
| B-D1-OPEN-TIMEOUT: v1 tab ignoring versionchange; first assessments page, then a second one | **PASS** | 3 | page 1 message after **0.11 s** (blocked event path); page 2 after **5.03 s** (the D1 5 s timer path); both show "Deletion is still waiting for other open copies of this app. Saved assessments can't be shown until it finishes."; Try again present; v1 data intact (3 records via holder) |
| B-D1-NO-STALE-CONNECTION: after the holder is released, DB is v2 and `deleteDatabase` from another tab is not blocked | **PASS** | 3 | `databases after release=['scamshield@v2']`, `deleteDatabase from probe tab: deleted` |

### 2.3 (c) Grader DevTools evidence (CDP IndexedDB/DOMStorage/Storage domains)
**C-DEVTOOLS-CAPTURE: PASS** (run 3). Captures and screenshots: `combined-verification-raw/run3/devtools-*.json`, `run3/shot-*.png`. (Run 1 and run 2 captures in the parent folder and `run2/` contain a harness error, `Could not get index`, from a wrong `indexName` parameter: **superseded, kept unchanged**.) Verbatim result lines:
```
baseline: no IndexedDB database, appearance=dark in localStorage: True
after scan, before Save: no scamshield database: True
after Save: database scamshield with store savedResults and 1 record: True
after Save: independent read (probe tab) shows one record with exactly 10 keys whose id equals the DevTools primary key: True
after reload: still 1 record (same primary key): True
after Reset: scamshield database gone: True
after Reset: appearance kept (dark): True
c2 saved record entry (as DevTools shows it): [{"key": {"type": "string", "value": "2a1f78b7-628e-4f06-9304-740784392199"}, ... "preview": {"overflow": true, "properties": [id, scannedAt, assessmentState, summaryCode, findingIds]}}]
c2 independent read of the same record: {"id": "2a1f78b7-…", "scannedAt": "2026-11-25T18:35:37.453Z", "assessmentState": "closer", "summaryCode": "W1", "findingIds": ["urgency-expiry", "urgency-time-limit"], "schemaVersion": 2, "qr": "none", "qrKind": null, "caveatCodes": ["LANG_UNCONFIRMED"], "appVersion": "0.0.0-skeleton"}
c4 databases=[] localStorage={'guardian-suite.appearance': 'dark'}
```
Limitation: this is CDP reading what the Application panel reads. **The DevTools window itself was not driven** (headless, no UI). The CDP value preview lists at most 5 properties (`overflow: true`), which is why the 10-key check uses an independent read.

**Manual DevTools steps for a grader** (Chrome, desktop; synthetic image only; "Application" panel):
1. Open the app (for example `http://127.0.0.1:8791/index.html` if a loopback server is running). Open DevTools (F12 or Cmd+Option+I) > **Application** > **Storage** > expand **IndexedDB**. Expected before any save: no `scamshield` entry (an empty or missing list). Under **Local storage** > the site, only `guardian-suite.appearance` may appear, and only after an appearance choice.
2. Go to **ScamShield**, choose an image file (for example `tests/fixtures/ocr/sms_main.png`), press **Check this image**, wait for the result. In DevTools press the refresh icon on **IndexedDB**: still no `scamshield` (nothing is stored before Save).
3. Press **Save assessment**, then **Save locally**. Refresh **IndexedDB**. Expand **scamshield** > **savedResults**. Expected: one row; click it. The value shows exactly 10 properties: `id`, `scannedAt`, `assessmentState`, `summaryCode`, `findingIds`, `schemaVersion`, `qr`, `qrKind`, `caveatCodes`, `appVersion`. There must be no text from the image, no web address, no file name and no image data.
4. Reload the page (Cmd+R). Refresh **IndexedDB**: the same row (same `id`) is still there. Open **My assessments** to see it listed.
5. On **My assessments** press **Reset app data**, then confirm. Refresh **IndexedDB**: `scamshield` is gone (or empty). **Local storage** still shows `guardian-suite.appearance` if you had chosen an appearance.
6. Record: the Chrome version, the steps, a screenshot of the row (step 3) and of the empty state (step 5).

### 2.4 (d) UI fixes
| Check | Result | Run | Observed (short) |
|---|---|---|---|
| D-BFCACHE-SAVE-DIALOG (Save dialog open, leave, come back) | **PASS** | 1 | **REAL** bfcache restore (page recorded `pageshow persisted=true`): dialog closed, upload stage shown, results and file facts cleared, records before = after (`['2222…']`) |
| D-BFCACHE-RESET-DIALOG | **PASS** | 1 | REAL restore: dialog closed, list reloaded (2 rows before, 1 after; a record was removed while away), storage change = only that removal |
| D-BFCACHE-INLINE-DELETE | **PASS** | 1 | REAL restore: inline confirmation gone, list reloaded, no other storage change |
| D-THEME-EARLY: `shell.js` blocked at the network layer, so only `theme-early.js` can act; 6 pages x (light, dark, absent, 'purple') | **PASS** | 1 | light/dark set; absent and invalid leave no attribute; no console errors; attribute set before first paint for light/dark |
| D-THEME-SYSTEM (emulated device scheme; explicit choice overrides device) | **PASS** | 1 | body background `rgb(250, 248, 245)` light, `rgb(18, 20, 23)` dark, explicit choices win |
| D-THEME-BLOCKED-STORAGE (getItem throws) | **PASS** | 1 | no attribute, no error, page renders |
| D-WHO-DOES-WHAT (4 labels with copy.js texts, 5 stage lines name their doer, applied steps say OpenCV.js) | **PASS** | 1 and 2 | e.g. `Preparing the image (the browser): Done` ... `Checking for warning signs (rule-based assessment logic): Done` |
| D-WHY-ONCE | **PASS** | 1 and 2 | one `H3`, once in page text |
| D-OUTLINE-STATIC (6 pages), D-OUTLINE-RESULTS, D-OUTLINE-RESULTS-QR | **PASS** x3 | 1 and 2 | one h1, no skipped level |
| D-ABOUT-LINKS | **PASS** | 1 and 2 | order: h1, h2 Our aim, intro p, `p` with link to how-it-works.html, h2 Resources + link to resources.html |
| D-RESOURCES-LINK (not clicked) | **PASS** | 1 and 2 | `rel` has noopener and noreferrer, `target=_blank`, no preload/iframe/remote element; no request to the guide host in the L1 NetLog (`requests to cvfinal host: []`) |
| D-QR-VIEW for qr_text, qr_benign, qr_hostile | **PASS** x3 | 2 | one `.qr-view` per result; canvas `role=img` and caption equal "Where a QR code was found (outline drawn by OpenCV.js)"; note equals the spec sentence; canvas drawn, not a single colour; original/grayscale/ocrInput still in the grid; outline not duplicated. For qr_hostile the QR status line (`QR code decoded — unsupported format.`) is the paragraph directly above the view. For the two address QR codes the engine gives no status line, so the view directly follows the "QR code" heading |
| D-QR-NONE (no QR in the image) | **PASS** | 1 and 2 | no `.qr-view`; section says "No QR code was found." |
| D-QR-DEDUPE (57 engine fixture cases through the real `renderResults`): no analyze() limitation lost, summary/caveats/sign explanations/recommendations equal analyze() output | **PASS** | 1 and 2 | **`cases with a removed duplicate: 0`**: the dedupe branch was never triggered by any engine output |
| D-QR-DEDUPE-SYNTHETIC (hand-built analysis object) | **PASS** | 2 | list is exactly the two unique limitations; removed caveat and QR status text still visible |

### 2.5 (e) Plain-text cases
**E-PLAINTEXT: PASS** (runs 1 and 2). 13 of 13 cases (T1 to T13, T6 restored) through `setPlainText` in a page: text equals the expected string (UTF-16 code units), 0 child elements, exactly one text node (`textEqual=True elements=0 nodes=1` for every case). The expected strings were transcribed by Cipher/Orion, not derived by Forge.

### 2.6 (f) Functional regression
| Check | Result | Run | Observed |
|---|---|---|---|
| F-SMS-FLOW (sms_main.png) | **PASS** | 1 and 2 | results reached; headline recorded (`Worth a closer look` in the C2 run's results head and in L2) |
| F-DEMO-file / F-DEMO-sample (demo-message.png) | **PASS** x2 | 1 and 2 | headline actual `'Strong warning signs'` both ways (Vera's expectation met); file upload offers Save; the sample shows "This is a practice assessment. Only assessments of your own images can be saved." |
| F-CANCEL-STAGE-1 to -4 | **PASS** x4 | 1 | Cancel fired while the stage was `progress` (states recorded, e.g. `["done","done","done","progress","waiting"]` for stage 4): back at the preview with the image still chosen, "Checking was stopped." announced, re-check reaches results |
| F-ERROR-RETRY (Worker construction failed by a test-injected wrapper; app unchanged) | **PASS** | 1 | error stage, plain message, `Error code:` line, focus on `h-error`; Try again reached results |
| F-NEW-SCAN-RELEASE | **PASS** | 1 and 2 | 3 canvases held before (1080x420), all 0x0 after, none in DOM; preview blob URL revoked and not fetchable (`created 1, revoked 1, others []`) |
| F-CONSOLE (6 pages) | **PASS** | 1 and 2 | no console error or exception on any page |

### 2.7 (g) Accessibility (scripted; no new tools)
| Check | Result | Run | Observed |
|---|---|---|---|
| G-CONTRAST: 57 pairs (Sable 3.3 L1-L17, D1-D10, hover/pressed) recomputed from `public/css/tokens.css`, light and dark | **PASS** | 1 | none below threshold; every value within 0.01 of Sable's hand-computed number (e.g. `L8 9.64`, `D6 border-strong on brand 3.60 need 3 ok`); dark token block equals the prefers-color-scheme block (27 tokens) |
| G-CONTRAST-FOCUS (focus ring vs adjacent colours) | **NOTRUN** | 1 | only listed token pairs were recomputed |
| G-LIVE-ROLES (status + alert regions, `lang`, 6 pages) | **PASS** | 1 and 2 | |
| G-LIVE-POLITE | **PASS** | 2 | step announcements 1 to 5 all present |
| G-LIVE-ALERT (rejected notes.txt) | **PASS** | 1 and 2 | alert region and visible message both set |
| G-OVERFLOW-STATIC (6 pages at 1280, 640 = 200% zoom equivalent, 320 px) | **PASS** | 1 and 2 | `scrollWidth <= clientWidth` everywhere |
| G-OVERFLOW-RESULTS | **FAIL** | 1 and 2 | **only** the sub-condition "320 px targets >= 44" failed; both overflow sub-conditions are True (`640px: scrollW 640 clientW 640`, `320px: scrollW 320 clientW 320`) |
| G-TARGETS-STATIC / G-TARGETS-RESULTS | **FAIL** | 1 and 2 | one element: `['a', 'Home', 41, 44, False]` on scamshield.html (breadcrumb "Home" link, 41 px wide, at 1280 px and at 320 px). Everything else measured is >= 44 x 44 (108 targets on static pages; 12 inline links in text are exempt and only reported). It meets WCAG 2.2 AA 2.5.8 (24 px) |
| G-REDUCED-MOTION | **PASS** | 1 and 2 | reduce: 0 elements with a transition or animation |
| G-KEYBOARD-UPLOAD-SAVE | **FAIL (one sub-assertion)** | 1 | 12 of 13 sub-assertions True; the failing one is "dialog focus trap: every Tab/Shift+Tab stop is inside the dialog" (see below) |
| G-KEYBOARD-ASSESSMENTS-DELETE-RESET | **FAIL (one sub-assertion)** | 1 | 14 of 15 True; the failing one is "reset dialog trap: all stops inside" |
| axe-core automated scan | **NOTRUN** | - | not obtained (no approval, not installed) |
| Screen-reader check (VoiceOver etc.) | **NOTRUN** | - | no tester was available; **accessibility verification is INCOMPLETE** |

Keyboard dialog stops, verbatim (`combined-run1.out`):
```
dialog trap stops: save-cancel[Cancel] > save-confirm[Save locally] > body[] > save-dialog[Save this assessment? ...] > save-cancel[Cancel] > save-confirm[Save locally] > save-dialog[...] > body[]
reset trap: reset-confirm > body > reset-cancel > reset-confirm
after Escape: {'tag': 'button', 'id': 'save-btn', ... 'vis': True, ...}   (focus returned to the opener)
```
- **Observed:** Tab cycles within the dialog's buttons and also passes through `body` (the document/browser UI) and the `<dialog>` element itself. No element of the page behind the dialog ever received focus. Escape closed the dialog and returned focus to the opener. All other keyboard sub-assertions were True (skip link first, file input reached by Tab with a visible ring on its label, Enter starts the check, focus on the result headline, Save dialog opens with focus on its title, Save locally saves, confirmation focused, inline confirmation focus on "Keep it", delete moves focus to the next row and announces "Assessment deleted.", Reset dialog focus on Cancel, focus lands on the empty-state heading after Reset, DB empty).
- **Interpretation:** the strict assertion ("every stop is inside the dialog") is stricter than the native modal `<dialog>` behaviour, which cycles to the browser UI. I think no real trap exists. I did **not** change the assertion (an accessibility check; Natty's "yes" is required to loosen it), so both rows stay **FAIL as emitted**. Decision needed from Natty: keep the strict assertion (then this is a finding to take to Sage) or adopt "no page element outside the dialog may take focus".
- **Not covered:** the native file picker cannot be driven; the file was injected with `DOM.setFileInputFiles` after the input was reached by Tab. Focus-ring contrast against adjacent colours, real browser zoom and text-only zoom (200% is emulated as a 640 px viewport), and any non-Chrome browser were not tested.

### 2.8 Network observation of the combined launches (simple classifier; not the C2 harness)
| Launch | Verdict as emitted | Notes |
|---|---|---|
| L1 (6 pages, 6 scans, 3 saves, probes) run 1 and 2 | **REVIEW** | only Chrome background attempts, all failed (`-105`): `clients2.google.com/time/1/current`, `accounts.google.com/ListAccounts`, `www.google.com/async/folae`, `www.gstatic.com/ohttp_gateway/...`; `nonloopback_tcp_or_send: {}`; no request to the Resources guide host; only server non-200: `GET /favicon.ico -> 404` |
| L2 (run 1 crash, run 2, run 3) | **REVIEW** | same background attempts, no non-loopback connection |
| L3 (theme, cancel, error, bfcache, keyboard incl. inline Delete and Reset) | **REVIEW** | same plus `tools.google.com/service/update2` (blocked, browser_background); no non-loopback connection |
REVIEW is not PASS. NetLog SHA-256 per launch: `combined-verification-raw/combined-netlog-sha256.txt`; the C2 app NetLog is kept gzipped (`c2-app-netlog.json.gz`, hashes in `c2-app-netlog-sha256.txt`).

## 3. Attempts, commands and test-code corrections
Every attempt is recorded; earlier files are unchanged.
| Attempt | What | Command / file | Outcome |
|---|---|---|---|
| C2 app run 1 | `--mode app` (above) | `combined-verification-raw/c2-app-run1.out` | FAIL (`pre`), once, no rerun |
| Combined run 1 | all: PURE, L1, L2, L3 | `python3 -I tests/combined_verification.py "$CH" $S/h1 docs/status/2026-11-25-combined-verification-raw --port 8791 > .../combined-run1.out` (harness sha256 `30c234c0c25a598b5f8a19daa0e15ba410b3604758ccd5a2b2ac07d2cbd0ad08`) | 38 PASS, 6 FAIL, 1 INCONCLUSIVE, 5 REVIEW, 1 NOTRUN |
| Combined run 2 | `--only L1,L2` after test-code fixes | `.../run2/combined-run2.out` (harness `14646c38140c3c76f0e9a374f791e0532e00487c520cdf5e563b042edc2f34ac`) | 31 PASS, 4 REVIEW, 5 FAIL (3 target-size rows that stay FAIL; 2 further test defects, C-DEVTOOLS and B-D1, see below) |
| Combined run 3 | `--only L2` after further test-code fixes | `.../run3/combined-run3.out` (harness `918085c5d5cb0d8ca93f47ea29a24013263e2aa6d3dc179c3e1d860e5fe6def4`) | 6 PASS, 1 REVIEW |
L1 was run twice and L2 three times (within the 3-rerun limit); L3 once. A PURE-only development run (contrast, no browser) was made on the first harness before run 1 and not saved; run 1 contains the formal PURE result.

Test-code corrections (all mine; **no privacy, security or accessibility check was loosened**):
1. **L2 crash (run 1):** `TypeError` reading DOMStorage items as dicts; CDP returns `[name, value]` pairs. Fixed. Run 1 recorded it as INCONCLUSIVE (test defect, not an app result).
2. **D-QR-VIEW (run 1 FAIL, test defect):** old assertion "a QR status paragraph directly precedes the view" for qr_text.png; for an address QR the engine gives no status line (`qrStatus` is empty), so the app was not at fault. New assertion: the view directly follows the status paragraph when the page shows a QR status, otherwise directly follows the heading; also run for qr_benign and qr_hostile (qr_hostile has a status line). Not weaker as a whole (two more cases).
3. **G-LIVE-POLITE:** old "at least 5 messages starting `Step `" (inflated by my own mutation observer recording each message twice); new "steps 1 to 5 all present" (stricter).
4. **C-DEVTOOLS-CAPTURE (run 2 FAIL, three test defects):** the `ls()` parsing (item 1), `requestData` called with an empty `indexName` (`Could not get index`, now omitted), and the independent record read taken after Reset instead of after Save (moved). Old "record has 10 properties via the CDP preview" (the preview caps at 5) became "an independent read shows one record with 10 keys whose id equals the DevTools primary key". Fix attempts used: 2 (run 2, run 3).
5. **B-D1-OPEN-TIMEOUT (run 2 FAIL, test defect):** selector `.notice` did not match; the app uses `.error-box` for load errors. Fixed in run 3 (1 fix attempt).

## 4. Defects and observations for Orion (product code is not edited by Forge)
| # | Item | Severity | Reproduction | Owner |
|---|---|---|---|---|
| D-1 | Breadcrumb "Home" link on `scamshield.html` is **41 x 44 px**, below the 44 px target (meets the 24 px WCAG minimum) | Low | open `scamshield.html` at 1280 px or 320 px; measure `nav[aria-label="Breadcrumb"] a` (`G-TARGETS-STATIC`, `combined-run1.out` and `run2/`) | Sage |
| O-1 | Unexamined-QR result shows a caveat and a limitation with the **same meaning but different strings** ("…not a web address, so its format was not assessed (for example…)" vs "…not a web address (for example…), so its format was not examined…"). The exact-match dedupe never removes anything on engine output (0 of 57 cases; qr_hostile shows both) | Info (design decision) | qr_hostile.png scan, `D-QR-VIEW-qr_hostile` detail in `run2/combined-run2.out` | Orion/Wren/Sage: is exact-match dedupe the intended scope? |
| O-2 | The QR view note says "...as described in the QR line above", but for a decoded address QR (qr_text, qr_benign) the engine gives no QR status line, and the sentence "A QR code was read..." comes **after** the view | Low (wording) | qr_benign.png, Layer 3 | Wren/Sage |
| O-3 | UX-003 (08-acceptance-criteria) says the footer contains How it works, Resources and About; rendered footers on all 6 pages have only How it works and Resources | Info | `UX-NAV-INFO`, `combined-run1.out` | Orion: superseded by Natty's D1? |
| O-4 | Modal dialog Tab order includes `body` and the `<dialog>` element (native behaviour). Strict focus-trap assertion FAILs (2.7) | Needs Natty | `G-KEYBOARD-*` stops above | Natty decides about the assertion |
| O-5 | C2 harness counts Chrome-internal `chrome://` browser-UI CDP rows in `pre` as FAIL (2.1) | Needs Natty | `c2-app-run1.out`, phase `pre` | Natty decides (harness change or rerun) |

## 5. Not run / not covered
axe-core (NOTRUN); screen reader (NOTRUN, no tester); focus-ring contrast vs adjacent colours; text-only zoom and real browser zoom; Firefox, Safari, any other Chrome version or OS; the native file picker; the DevTools window itself (CDP equivalent plus manual steps given); real-device bfcache in other browsers; OCR accuracy (not asserted); the C2 limitations G3, G4, G7, no OS-level egress capture; inline row Delete inside the C2 flow; whether all 44 address-less send events in a NetLog sit on sources with a connect event (L3). No OS capture or firewall exists, so whether any packet left the NIC is unknown for any run.

## 6. Files
- Raw: `docs/status/2026-11-25-combined-verification-raw/` (`c2-app-run1.out`, `c2-app-command.txt`, `c2-app-netlog.json.gz`, `combined-run1.out`, `combined-results.json`, `combined-server-log.json`, screenshots, `run2/`, `run3/` with `devtools-*.json` and `shot-*.png`, `frozen-start.txt`, `frozen-end.txt`, hash and command files).
- Harness: `tests/combined_verification.py` (final sha256 `918085c5…def4`). Not run in this batch: `tests/storage_v2_runtime_check.py`.
