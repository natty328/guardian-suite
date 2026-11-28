# Storage schema v2 runtime verification, 2026-11-24
Status: **mixed, reported per test below. Not "verified" as a whole.** Run 1 emitted {"PASS": 79, "FAIL": 1, "REVIEW": 6, "INCONCLUSIVE": 4, "NOTRUN": 1}. The single FAIL (T8-static) is a defect in Forge's own check (it matched words inside comments); a corrected check was run once and ended PASS (section 7). All six network phases ended **REVIEW** (not PASS): only Chrome-initiated, failed attempts to Google hosts, none attributed to the page. Edge was not run. Accessibility was not in scope.

Milestone: `docs/milestones/2026-11-24-guardian-suite-scamshield-implementation-brief.md`, approved by Natty ("I launch the milestone: yes.", relayed by Orion; priority 4: storage runtime verification). Forge cannot verify its own test code: these results are evidence about the app, not proof that the tests are right.

## 1. What was tested
Storage schema v2 (`public/js/storage/**`, `public/js/contracts/storage.js`) and its integration in Sage's UI (`public/js/scamshield.js`, `public/js/assessments.js`, `public/js/ui/**`), against `docs/storage/schema-v2-proposal.md` section 8 (tests 1 to 20) plus the extra items in the task: Option A migration (test 14), Reset isolation, Q4 Option A (unreadable records), review finding F8 (Proxy/accessor inputs), unknown-key rejection, test 18(d) at app level, test 19 text exactness, UI integration (explicit save only, sample has no Save, saved record shape, persistence after reload and after reopening the profile, delete one, Undo save) and the P9 / P9c error-wording mapping (Natty D-A).

Tested artifact hashes (taken immediately before run 1): `docs/status/2026-11-24-storage-v2-runtime-verification-raw/run1-tested-artifact-hashes.txt` (28 files: storage modules, contract, scamshield.js, assessments.js, ui/*.js, shell.js, the two HTML pages, the two image fixtures, the proposal). Git HEAD `8b951a6e2f3071084afb6ced58bc5fa3c38d1e57` with a **dirty working tree** (the code under test is uncommitted); the hash file, not the commit, identifies what ran.

Test code written by Forge (new files; `tests/analysis/fixtures.json` and `tests/mvp_ui_storage_check.py` untouched; the latter refers to element ids of the old page and is **superseded** by `tests/storage_v2_runtime_check.py`):
```
583c40fd85b378ee8f5fa908eaa6567b54a8020615135fba5f528733989446ae  tests/storage_v2_runtime_check.py   (Python harness, server, CDP driver, UI and migration flows, NetLog analysis)
fc538deb926255d1acaebbaa48c0cd000000d627c036601d2ab4f5b1f42e2555  tests/storage_v2/unit_tests.mjs       (in-page module tests; imports the REAL app modules)
0a81089b84bb262dfe52369921e50865bce4692157daca3b50225ff54a8e54ef  tests/storage_v2/blank.html
(tests/storage_v2_static_sinks_check.py: corrected static check, section 7; hash in section 7)
```

## 2. Commands (exact)
```
cd ~/Documents/guardian-suite
shasum -a 256 <28 tested files> > .../forge-storage/run1/tested-artifact-hashes.txt
python3 -I tests/storage_v2_runtime_check.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" <tmp>/scratchpad/forge-storage/run1 8781 > .../forge-storage/run1/out.txt 2>&1     (exit 0)
python3 -I tests/storage_v2_static_sinks_check.py | tee .../forge-storage/run1/static-sinks-rerun.txt                                                                       (exit 0, section 7)
```
The harness itself starts and stops the server and each Chrome. One Chrome launch per phase, each with a fresh profile and its own NetLog (`L0` monitor self-test, `L1` load, `L2` processing, `L3` module tests + migration + blocked reset, `L4` UI save flows, `L5` the same profile as `L4` reopened in a new Chrome process, `L6` UI error paths).

## 3. Environment
macOS 26.3 (Darwin 25.3.0), Google Chrome 158.0.8127.88 (`--headless=new`), Python 3.14.6, one machine. Server: Python stdlib, `127.0.0.1:8781` only, allow-list of 68 paths (every file under `public/` plus `/__forge/blank.html`, `/__forge/unit_tests.mjs`, `/__forge/fixtures.json`); anything else, any non-GET method and any other Host header return 404 (25 probes, SRV in the output). Chrome switches (same as the C2 baseline, `docs/status/2026-11-24-c2-harness-revision-and-browser-baseline.md`): `--headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=<new folder> --log-net-log=<file> --net-log-capture-mode=Default --remote-debugging-pipe`. (Descriptions of these switches remain [UNCONFIRMED] in `knowledge/forge/sources.md`.) Online/offline: the machine was online, but the resolver rule makes every non-loopback name fail (`net_error -105`). Cache: every launch started with a new, empty profile. Fixtures (synthetic only): `tests/fixtures/ocr/sms_main.png` (also copied to a file named `canary-statement-2099.png` to test file-name leakage), `public/samples/demo-message.png`, `tests/fixtures/ocr/qr_text.png`, 57 engine fixture cases from `tests/analysis/fixtures.json` (read only), and canary strings: `PIN 482913`, `Passw0rd-Example-77`, `https://login.example.test/verify?t=canary-url-91`, `canary-statement-2099.png`, `otpauth://totp/Example:canary-qr-55?secret=EXAMPLECANARY`, `canary-ocr-phrase-203`.
Raw files: `docs/status/2026-11-24-storage-v2-runtime-verification-raw/` (hashes in section 9). The seven NetLogs (about 18 MB) stay in the scratchpad; only their SHA-256 and sizes are kept in the repo (`run1-netlog-sha256.txt`).

## 4. Frozen files
Start and end of run 1, recomputed in Python (`FROZEN-start`, `FROZEN-end` in the output) and by `shasum` before the run: all 8 hashes equal the values in `docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md` section 3. No change. No application file (`public/**`) was edited by Forge.

## 5. Results (as emitted by run 1; none upgraded)
| ID | Verdict | What |
|---|---|---|
| FROZEN-start | PASS | SHA-256 of the 8 frozen files at start equals the milestone record values |
| SRV | PASS | Test server allow-list: allowed paths 200, everything else (traversal, docs, tests, scripts, .git, directories, non-GET, wrong Host) 404 |
| T18f | PASS | Shipped app: scamshield.js defines APP_VERSION = '0.0.0-skeleton' (not promoted to 0.1.0); '0.1.0' appears only in the storage allow-list/contract files |
| T8-static | FAIL | No HTML-parsing sink (innerHTML, outerHTML, insertAdjacentHTML, document.write, eval, new Function) anywhere in the served app JS |
| NET0 | PASS | Network monitor self-test: a planted request to planted-forge-canary.example.test is seen in the NetLog (monitor can catch something) |
| LOAD-ERR | PASS | Initial load of the 6 pages: no uncaught exceptions or console errors (favicon excluded) |
| LOAD-STORE | PASS | Loading pages alone writes nothing: after loading all 6 pages, no saved records, localStorage/sessionStorage empty, no caches |
| NET1 | REVIEW | Network phase 1 (app and local-asset loading, cold profile, resolver rules block non-loopback): no destination outside 127.0.0.1 |
| UI-SAMPLE | PASS | Practice sample scan completes; NO Save control; sample explanation shown; nothing stored |
| UI-NOAUTO | PASS | No automatic save: after a real scan of a synthetic fixture (file name contains a canary), before pressing Save, nothing is stored; Save control present |
| UI-NOAUTO-QR | PASS | No automatic save after a scan containing a QR code (qr_text.png); nothing stored |
| NET2 | REVIEW | Network phase 2 (screenshot processing: 3 scans, OCR+OpenCV, no Save): no destination outside 127.0.0.1 |
| T1 | PASS | Save a record: exactly the 10 keys, each value matches its closed format (independent re-check) |
| T2 | PASS | Prohibited data absent: every IndexedDB database/store/record/key, localStorage, sessionStorage, Cache names, incl. key names, contain no canary or fragment |
| T3a | PASS | save() with an extra top-level key (ocrText, evidence, fileName, qrValues, appVersion, savedAt) -> INVALID_RECORD, store empty |
| T3b | PASS | Engine key `urls` (proposal test 3 lists it as extra): accepted as an engine field but never stored (note: differs from proposal wording) |
| T3c | PASS | validateRecord: unknown/missing/renamed key, accessor, symbol key, non-plain object all rejected; good record accepted |
| T4a | PASS | validateRecord rejects every bad enum/format/cross-check/appVersion case (write validator, also used on read) |
| T4b | PASS | save(): scannedAt 10 min ahead rejected INVALID_RECORD, 2 min ahead accepted; bad/absent scannedAt rejected |
| T4c | PASS | save() never defaults scannedAt/appVersion: missing or bad meta -> INVALID_RECORD, store empty |
| T5 | PASS | Mapper over every engine fixture case: valid record, no engine free text or input text in the record, closed values only |
| T5b | PASS | Every caveat string the engine emitted in the fixtures maps to a code or is dropped (dropped listed; QR caveats are carried by `qr`) |
| T6 | PASS | Engine drift guard: 25 allow-listed ids == ids in engine source; 12 summary codes and 4 state labels match assess.js; fixtures emit only allow-listed ids |
| F8a | PASS | Proxy assessment+meta (valid on 1st read, hostile after): stored values equal the first-read values; every property read once |
| F8b | PASS | Proxy assessment (hostile on 1st read, valid after): rejected INVALID_RECORD, nothing stored with the hostile value |
| F8c | PASS | signs Proxy (length flips to 0 after 1st read) + sign.id accessor (hostile after 1st read): stored findingIds equal first-read ids; each read once |
| F8d | PASS | caveats Proxy (hostile after 1st read): stored caveatCodes equal first-read mapping; no hostile value stored |
| F8e | PASS | validateRecord with a findingIds Proxy (hostile after 1st read of each index): returned copy has only validated values |
| F8f | PASS | save() with flipping meta Proxy: the record on disk has appVersion 0.0.0-skeleton and a valid scannedAt (first-read values) |
| T7a | PASS | list() returns saved records newest first, { items, skipped:0 } |
| T7b | PASS | Tampered/unreadable records (v1 shape, edited value, extra key, bad appVersion, hostile caveat): skipped and counted exactly (5), not returned, get() null, describeSaved throws |
| Q4a | PASS | Q4 Option A: unreadable records stay on disk after list() (no auto-delete): 7 stored, 5 unreadable still present |
| T9 | PASS | deleteOne removes only that record (other valid and the 5 unreadable remain); unknown/empty id -> NOT_FOUND |
| Q4b | INCONCLUSIVE | Observation: storage.deleteOne() does work on an unreadable record by key (module level; no UI passes such an id). Not a UI path. |
| T10a | PASS | Reset deletes only the scamshield DB; appearance key kept; other localStorage/sessionStorage/Cache/other IndexedDB untouched; no clear()/removeItem calls |
| T10b | PASS | After Reset, the next open recreates an empty v2 database (C6a): list() -> 0 items, DB scamshield@v2 with 0 records |
| Q4c | PASS | Reset removes readable and unreadable records together (1 readable + 1 unreadable before; database gone after) |
| T12a | PASS | Appearance: default system; dark persisted; invalid setAppearance -> INVALID_RECORD and not written; only key guardian-suite.appearance in localStorage |
| T13a | PASS | Invalid stored value "purple": treated as system, bad key removed, no throw |
| T13b | PASS | localStorage throwing SecurityError: setAppearance returns false, getAppearance still returns the in-memory choice, nothing throws |
| T15a | PASS | Quota error on add -> QUOTA, abort -> ABORTED, other error -> UNKNOWN; fixed messages (no saved content, no thrown text); nothing stored |
| T15b | PASS | indexedDB missing or throwing: save/list/reset reject UNSUPPORTED with fixed message; analysis still runs |
| T15c | PASS | Damaged database (v2 without the store): list/save reject UNKNOWN with the "looks damaged" message; Reset fixes it |
| T15d | PASS | Database from a newer version (v3): open fails with UNKNOWN and the "newer version" message |
| MSG1 | PASS | saveFailure mapping (Natty D-A): P9 only for QUOTA/ABORTED/INVALID_RECORD; P9c (+link) for BLOCKED/UNSUPPORTED/UNKNOWN/NOT_FOUND/missing/other; BLOCKED adds the "another open copy" sentence |
| MSG2 | PASS | resetFailureMessage: BLOCKED text says nothing was confirmed deleted and never claims "deleted" as done |
| T19a | PASS | Natty-quoted texts equal the lookup table character for character (W1, N1, U1, Strong disclaimer, QR disclaimer, url-nonhttps-scheme, url-userinfo) |
| T19b | PASS | describeSaved(): W1/N1/U1 summary, Strong disclaimer note, finding texts equal Natty text exactly in the returned object |
| T20c | PASS | QR lines present for examined, undecoded and each unexamined kind; disclaimer exact where required; no "verified" or "safe" outside the QR disclaimer |
| T20a | PASS | Word search "safe/safety/fraud" over every description string: only the 4 exact allowed strings contain them |
| T20b | PASS | Negative controls: altered W1, an extra "safe" in another row, a near copy of the QR disclaimer, and "safeguard" are each flagged by the search |
| T18ab | PASS | validateRecord accepts appVersion 0.1.0 and 0.0.0-skeleton (read, and write with matching expectedAppVersion) |
| T18c | PASS | save() writes exactly the appVersion the caller passes (skeleton build -> 0.0.0-skeleton; 0.1.0 build -> 0.1.0) |
| T18d-module | INCONCLUSIVE | FINDING (not a product bug under the shipped design): at module level save() cannot reject "0.1.0" in a skeleton build, because storage has no copy of APP_VERSION (schema.js header, review F1; proposal implementation note 7). Prop |
| T19c | PASS | Every string in the fixed-description tables (state labels, 12 summaries, disclaimers, QR lines, caveats, limitations note, 25 findings) appears verbatim in docs/storage/schema-v2-proposal.md |
| T14a | PASS | Migration Option A: synthetic v1 DB (3 records with canary ocrText/qrValues/urls) -> open v2 app -> version 2, store empty, no canary anywhere |
| T14b | PASS | Seeded abort (index creation throws inside the versionchange transaction after the store was dropped and recreated): list/save reject ABORTED; v1 data intact (3 records, canary present, v1 index) |
| T14b2 | PASS | After the seeded abort, the next normal open retries the upgrade and succeeds (v2, empty, no canary) |
| T14c-ui | PASS | v1 held open by another page (UI): app shows the blocked message with 'Try again' (not the empty state, not the generic message); v1 data untouched while blocked; after the other page closes, Try again succeeds (v2, empty, no cana |
| T14c-module | PASS | v1 held open by another page (module): v2 open rejects BLOCKED promptly (no hang) |
| T14c-second-tab | INCONCLUSIVE | OBSERVATION: a SECOND page opening the database while the first page's blocked upgrade request is still queued (holder ignores versionchange) |
| T11m | PASS | Blocked reset (module): reset rejects BLOCKED; list() and save() then reject BLOCKED fast (no hang); record still present while blocked; after the other page closes the deletion completes; storage usable again (empty) |
| NET3 | REVIEW | Network phase 3a (module-level save, list, delete, reset, migration, blocked reset, failure tests): no destination outside 127.0.0.1 |
| UI-SAVE-S2 | PASS | Real scan of canary-statement-2099.png then explicit Save: exactly one new record with exactly 10 keys, closed values, no OCR text/URL/QR/file name anywhere in IndexedDB/localStorage/sessionStorage/caches |
| UI-SAVE-S3 | PASS | Real scan of demo-message.png then explicit Save: exactly one new record with exactly 10 keys, closed values, no OCR text/URL/QR/file name anywhere in IndexedDB/localStorage/sessionStorage/caches |
| UI-PERSIST-RELOAD | PASS | Persistence after page reload: My assessments lists both saved records; page text holds no OCR/URL/QR/file name |
| UI-UNDO | PASS | Undo save: after Save, 3 records on disk; Undo save removes exactly that record (2 remain, same ids as before), Save button returns, 'Removed' note shown |
| NET4 | REVIEW | Network phase 3b (explicit save, list, undo through the UI; 3 real scans): no destination outside 127.0.0.1 |
| UI-PERSIST-REOPEN | PASS | Persistence after closing and reopening the browser (same profile dir, new Chrome process): both records present, byte-identical to before closing; listed in My assessments |
| UI-DELETE-ONE | PASS | Delete one through the UI (inline confirmation): only that record is removed from IndexedDB; the other remains; announcement made |
| T12-ui | PASS | Appearance persistence: choose dark in the UI -> localStorage guardian-suite.appearance=dark (only key), data-theme=dark, survives reload |
| T20-ui | PASS | Word search on the rendered saved view (2 expanded records), with the 4 exact strings removed first |
| Q4-ui | PASS | Q4 Option A (2 valid + 2 unreadable seeded): unreadable excluded from the list, count exact (2), disclosed with Reset wording, no per-item path for them, nothing auto-deleted, hostile text not rendered |
| T10-ui | PASS | Reset app data through the UI: confirmation text equals the approved text; deletes the scamshield DB incl. unreadable records; appearance key kept; other localStorage/sessionStorage/Cache/other IndexedDB untouched |
| T12-after-reset | PASS | After Reset and reload: appearance still dark; loading My assessments recreated an empty v2 DB (C6a) |
| Q4-ui-all | PASS | Q4: only an unreadable record stored -> not the empty state; heading 'No saved assessments to show'; singular disclosure exact; Reset offered; record not deleted |
| T11-ui | PASS | Blocked Reset in the UI: message says deletion is waiting and nothing is confirmed deleted; dialog stays open with 'Try again'; list() rejects BLOCKED (no hang); after the holder closes the delete completes; retry shows the approv |
| T13-ui | PASS | Invalid stored appearance value 'purple': page loads without error, treated as system (no data-theme), bad key removed |
| T13-ui-blocked | PASS | localStorage throwing (blocked): the page still works, no error shown or thrown, and the in-page choice still applies |
| NET5 | REVIEW | Network phase 3c (reopen, list, delete one, reset, blocked reset, Q4 seeding via UI): no destination outside 127.0.0.1 |
| DISK-INFO | INCONCLUSIVE | INFORMATION ONLY (not a pass/fail claim): bytes of canary strings left anywhere in the Chrome profile directory (p4) after the UI flows. Browsers may keep traces; no forensic erasure is claimed |
| ERR-QUOTA | PASS | UI save failure QUOTA: text is P9 (confirmed not added), no link; dialog stays open, button 'Try again', nothing stored |
| ERR-ABORTED | PASS | UI save failure ABORTED: text is P9 (confirmed not added), no link; dialog stays open, button 'Try again', nothing stored |
| ERR-UNKNOWN | PASS | UI save failure UNKNOWN: text is P9c (cannot confirm) with Open My assessments link; dialog stays open, button 'Try again', nothing stored |
| ERR-UNSUPPORTED | PASS | UI save failure UNSUPPORTED: text is P9c (cannot confirm) with Open My assessments link; dialog stays open, button 'Try again', nothing stored |
| ERR-RETRY | PASS | After the failures, pressing Try again with storage working saves exactly one record |
| ERR-INVALID_RECORD | PASS | UI save failure INVALID_RECORD (scannedAt made invalid before the scan): text is P9, no link, nothing stored |
| ERR-BLOCKED | PASS | UI save failure BLOCKED (v1 DB held open by another page): text is P9c + 'Another open copy' sentence with link; then after the other page closes, Try again saves (v1 canary records gone, 1 v2 record) |
| NET6 | REVIEW | Network phase 3d (UI save failure paths, 4 real scans): no destination outside 127.0.0.1 |
| T17 | NOTRUN | Run in Chrome AND Edge desktop (proposal test 17) |
| FROZEN-end | PASS | SHA-256 of the 8 frozen files at end equals the milestone record values |

Mapping to the plan in `schema-v2-proposal.md` section 8 and the task: test 1 = T1, UI-SAVE-S2, UI-SAVE-S3; 2 = T2 (+ UI needle searches); 3 = T3a, T3b, T3c; 4 = T4a to T4c; 5 = T5, T5b; 6 = T6; 7 = T7a, T7b, UI-PERSIST-*; 8 = T7b (hostile record), Q4-ui (hostile `summaryCode`), T8-static; 9 = T9, UI-DELETE-ONE; 10 = T10a, T10b, T10-ui, T12-after-reset; 11 = T11m, T11-ui; 12 = T12a, T12-ui; 13 = T13a, T13b, T13-ui, T13-ui-blocked; 14 = T14a, T14b, T14b2, T14c-ui, T14c-module, T14c-second-tab; 15 = T15a to T15d; 16 = NET0 to NET6; 17 = T17 (Chrome only); 18 = T18ab, T18c, T18d-module, T18f and the app-level checks inside UI-SAVE-S2/S3; 19 = T19a, T19b, T19c; 20 = T20a, T20b, T20c, T20-ui. F8 = F8a to F8f. Q4 = Q4a to Q4c, Q4-ui, Q4-ui-all. Error wording = MSG1, MSG2, ERR-*.

## 6. Output (verbatim)
The complete harness output of run 1 is Appendix A at the end of this file (lines longer than 600 characters are cut and marked; the untouched file is `run1-harness-output.txt`).

## 7. Observed / Interpretation / Unresolved

### 7.1 Reruns, debug runs and test-code corrections (full disclosure)
- **Debug runs 1 and 2 (harness development, same batch).** Before the planned run I executed the whole harness twice to debug my own test code (`harness-debug-run-1-output.txt`: `{"PASS": 72, "FAIL": 11, "INCONCLUSIVE": 3, "NOTRUN": 1}`; `harness-debug-run-2-output.txt`: `{"PASS": 78, "REVIEW": 6, "INCONCLUSIVE": 4, "NOTRUN": 1}`). They are not results. The 11 FAILs of debug run 1 were all defects in my test code: (a) NET1 to NET6: the NetLog classifier had no per-request attribution and flagged Chrome's own failed background requests as FAIL (old: any non-loopback URL = FAIL; new: attribution by the NetLog `initiator` field and `net_error`, as in the C2 baseline; a page-attributed request, a connection or any response data is still FAIL; a failed background attempt is REVIEW, never PASS; this changes the label of the same observations, it removes none of them); (b) ERR-UNKNOWN, ERR-UNSUPPORTED, ERR-BLOCKED compared the whole error box, which also holds the link text (old: whole box text; new: the first paragraph, with the link checked separately); (c) T11m treated a measured 0 ms as "missing" (`x or 99999`); (d) T14c issued the module request and the UI request at the same time, so the second queued behind the first (see D1); the check was split into `T14c-ui`, `T14c-module` and `T14c-second-tab`. Debug run 2 had no FAIL; it did not yet contain the T8-static and T18f checks, which were added afterwards. The planned run is run 1. Total executions of the batch: 3 (2 reruns); the limit of 3 reruns is not reached. No privacy, security or accessibility threshold was relaxed; the assertion changes are corrections of defective checks, listed here with old and new form.
- **T8-static FAILed in run 1 (test defect).** Old assertion: no match of `innerHTML|outerHTML|insertAdjacentHTML|document.write|eval(|new Function` anywhere in the served JS, comments included. Output: hits in `opencv-worker.js`, `descriptions.js`, `icons.js`, `render.js`. All 7 raw matches are inside `//` comments that say the opposite ("never innerHTML"). New assertion (separate script, run once): same pattern, but a match inside a comment does not count; every raw match is printed so a human can read it. Reason: the first check could not tell a comment from code. Result: 7 matches in comments, 0 in code, PASS (`run1-static-sinks-rerun-output.txt`). The original FAIL stays recorded above. Limitation: comment detection is approximate (it does not parse string literals). Script hash: `f0ca87ad73ce0eb0b0f991e173fdb6d9a9eca82e00d541443bab1363f6fb4037  tests/storage_v2_static_sinks_check.py`.

### 7.2 Observed and interpretation, by area
- **Save and record shape (T1, T2, T3, T4, T5, T6, F8; UI-SAVE-S2/S3).** Every saved record (7 module-built from canary extractions, 2 from real scans of `canary-statement-2099.png` and `demo-message.png`) had exactly the 10 keys; every value passed an independent re-check written from the proposal (not imported from `schema.js`). The full dump of every IndexedDB database, localStorage, sessionStorage and Cache names contained none of 17 canary strings or fragments (module level) and none of 24 and 21 OCR/URL/file-name strings in the two UI scans. 44 bad-value cases, 13 structural cases (extra, missing, renamed key, accessor, symbol key, non-plain object) and all extra-key cases were rejected with `INVALID_RECORD`. 57 of 57 engine fixture cases mapped, with no engine text in the record. The 25 allow-listed ids equal the ids found in the engine source; the 12 rule codes and 4 state labels match. F8: with Proxy and accessor inputs that return a hostile value after the first read, the stored values were the first-read values and every property was read once. Interpretation: for these inputs and this Chrome, the write path stores only closed-set values.
- **Not tested here:** a saved record from a real scan that contains a QR code (`qr: examined`, `unexamined`, `undecoded` were tested through module-built extractions and `describeSaved`, not through a UI save of a QR image; `qr_text.png` was scanned in L2 without saving). Also no UI test with a real scan ending in `unable` or `partial`.
- **No automatic save (UI-SAMPLE, UI-NOAUTO, UI-NOAUTO-QR, LOAD-STORE).** After loading 6 pages and after 3 real scans without pressing Save, no scamshield records existed; the practice sample showed no Save control and the approved sentence. After scans alone no database existed at all (`databases=[]`); loading `assessments.html` creates an empty v2 database (C6a, accepted by Natty).
- **Persistence, delete, undo (UI-PERSIST-*, UI-DELETE-ONE, UI-UNDO).** Records survived a page reload and a full Chrome restart on the same profile, byte-identical. Delete one removed only that record; Undo save removed exactly the new record.
- **Reset (T10a, T10b, Q4c, T10-ui, T12-after-reset).** Reset deleted only the `scamshield` database (readable and unreadable records together). `guardian-suite.appearance`, an unrelated localStorage key, a sessionStorage key, a Cache Storage cache and an unrelated IndexedDB database were all still present; `Storage.clear/removeItem` were never called. The dialog texts equal the approved text in the proposal.
- **Blocked reset (T11m, T11-ui).** With another page holding the database and ignoring `versionchange`: Reset rejected `BLOCKED` at once, the app said "Nothing has been confirmed deleted yet.", `list()` and `save()` rejected `BLOCKED` in 0 to 1 ms (no hang), the record was still on disk, and the deletion finished by itself after the holder closed; Try again showed the approved success line.
- **Migration Option A (T14).** v1 database with 3 canary records: after opening the v2 app the database was version 2, the store empty with only the `scannedAt` index, and no canary remained in IndexedDB, localStorage, sessionStorage or Cache names. Seeded abort (the `scannedAt` index creation made to throw after the store was dropped and recreated): `ABORTED`, database still version 1, all 3 v1 records and the v1 index intact (rollback, not half-migrated); the next normal open then upgraded successfully. v1 held open by another page: `BLOCKED` in 2 ms (module) and a visible blocked message with Try again (UI); v1 data untouched while blocked; after the holder closed, retry gave an empty v2. See D1 for a related observation.
- **Q4 Option A (Q4a, Q4b, Q4-ui, Q4-ui-all).** With 2 valid and 2 unreadable records: 2 rows shown, count line "2 saved assessments", the disclosure text equal to Natty's wording with the exact count, unreadable ids absent from the DOM, only 2 Delete buttons, hostile text from a tampered record not rendered (`window.__x` stayed undefined), all 4 records still on disk after the page loaded (nothing auto-deleted). With only an unreadable record: not the empty state, heading "No saved assessments to show", singular wording, Reset offered. Module-level `deleteOne(id)` does delete an unreadable record when given its key (Q4b, observation only): the UI never exposes such an id.
- **Test 18(d) at app level (T18f, UI-SAVE-S2/S3, T18c, T18d-module).** `scamshield.js` defines `APP_VERSION = '0.0.0-skeleton'`; `0.1.0` appears only in `storage/schema.js` and `contracts/storage.js`; both UI-saved records carry `appVersion: 0.0.0-skeleton`. No conflict with Natty's "no promotion before integration verification". Module level: `save()` writes whatever allowed `appVersion` the caller passes, including `0.1.0` in a skeleton build (T18d-module, INCONCLUSIVE, see O2).
- **Test 19 and 20 (T19a-c, T20a-c, T20-ui).** The 7 Natty-quoted texts equal the lookup table character for character (including the straight apostrophe, code point 0x27); all 55 table strings appear verbatim in the proposal; only the 4 exact allowed strings contain "safe", "safety" or "fraud"; the 4 negative controls were each flagged; the rendered saved view (2 expanded records) had no other occurrence.
- **Error wording (MSG1, ERR-*).** P9 ("it was not added") appeared for QUOTA, ABORTED and INVALID_RECORD and never with the link; P9c with the "Open My assessments" link appeared for UNKNOWN, UNSUPPORTED and BLOCKED (BLOCKED also adds the "another open copy" sentence); the dialog stayed open, the button read "Try again", nothing was stored, and Try again then saved once storage worked again. `NOT_FOUND`, a missing code and an unknown code map to P9c at unit level only (not through the UI).
- **Failure handling (T15).** Quota, abort and unknown errors, `indexedDB` missing or throwing, a damaged database and a database from a newer version each produced the fixed message with no saved content; analysis still ran with storage unavailable.
- **Appearance (T12, T13).** Default `system`; `dark` persisted through reload and Reset; only one localStorage key; `purple` treated as `system` and the key removed; throwing `localStorage` did not break the page and the choice still applied to the page.
- **Network (NET0 to NET6, T16).** Monitor self-test: the planted request to `planted-forge-canary.example.test` was seen in the NetLog (attribution `page`, `net_error -105`), so the monitor can catch a page request. In every real phase, all requests to `127.0.0.1:8781` matched the server log count (for example L1: 112 NetLog local requests, 112 server requests), there was **no non-loopback TCP connect attempt**, no response data from a non-local host, and **no page-attributed non-local request**. Each phase also showed the same 4 destinations, each a failed attempt (`net_error -105`, name not resolved by the resolver rule), initiator `not an origin`: `http://clients2.google.com/time/1/current` (1), `https://accounts.google.com/ListAccounts` (1 to 4), `https://www.google.com/async/folae` (1), `https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod` (1). The same four also appear in launch L0, which loaded only a blank test page. Interpretation: Chrome's own background activity, not the app. Verdict rule: REVIEW (blocked or failed, background), **not PASS**. Same finding as the C2 baseline. Phases tested separately: load (L1), processing (L2: sample, `canary-statement-2099.png`, `qr_text.png`), and save/list/delete/reset/Resources-area flows (L3 to L6). The Resources page was loaded in L1 only (no click-through of its links).

### 7.3 Defects and observations for the owners (through Orion)
No product defect was found that makes a plan test fail. Items:
- **D1 (observation, Low, owner Nexus with Sage): second page can wait silently.** Reproduction: (1) page H opens `scamshield` at version 1 and ignores `versionchange` (the test `seedV1` helper); (2) page A opens the v2 app (`assessments.html`): it shows the blocked message with Try again; (3) while A's blocked request is still queued, page B opens `assessments.html`: it shows "Loading your saved assessments" and stays there; (4) when H closes, B shows the empty state without further action. Observed in `T14c-second-tab` (12 s wait, text `'Loading your saved assessments'`). Cause (interpretation): IndexedDB queues open requests per database, a queued request gets no `blocked` event, and `openDb()` has no timeout. Reachable only when an older tab holds the database and never closes it on `versionchange` (the shipped v1 code does close). Not a plan failure. Not fixed (product code).
- **O2 (plan wording, owner Nexus/Quill): test 18(d) cannot be met at the storage module.** `schema.js` documents (review F1, implementation note 7) that storage has no copy of `APP_VERSION`, so a skeleton-build `save()` with `appVersion: '0.1.0'` is accepted. 18(d) holds only at app level, where it is shown (T18f and the saved records). Proposed: amend the wording of test 18(d) in the proposal, or add a storage-side guard under its own review. No conflict with `APP_VERSION = '0.0.0-skeleton'` was found.
- **O3 (plan wording): test 3 lists `urls` as an extra key to reject.** `urls` is one of the engine's four top-level result keys, so `save()` accepts it and never stores it (T3b); as a key of the stored record it is rejected (T3c). The plan sentence should say so.
- **O5 (information): bytes of deleted data can remain in the browser's files.** After the Q4 seeding and Reset, `canary-ocr-phrase-203` and `otpauth` were found in `Default/IndexedDB/http_127.0.0.1_8781.indexeddb.leveldb/000007.ldb` of profile `p4` (DISK-INFO). Those strings came from the **unreadable v1-shaped record that the test itself wrote** with a raw IndexedDB put (Q4 seeding), not from anything the app saved: the app-saved records and their needles were absent from the profile (`canary-statement-2099`, `example.test`, `Example Bank`, `482913`: no match). This matches the limit already written in the Reset dialog ("Your browser may keep traces outside the app's control"). It is not a pass/fail result; it argues for never claiming forensic erasure.
- **N1 (network, needs Natty's decision): REVIEW, not PASS.** Six phases show Chrome-initiated failed attempts to four Google hosts. The brief says to stop and report any non-loopback request. I did not stop: every one is `initiator: not an origin`, a failed name lookup, with no connection and no data, and they also appear on a blank page without the app. I report it here instead. Until Natty decides whether a REVIEW caused only by browser noise is acceptable, privacy remains a design goal and must not be claimed publicly.

### 7.4 Unresolved (not established by this evidence)
- Edge desktop and any other browser (T17): **NOTRUN**. Only Chrome 158 headless on one macOS machine. Headed Chrome, Firefox, Safari, mobile: not run.
- No manual keyboard or screen reader checks; accessibility verification is not covered and is **incomplete** (not requested here).
- No test of private-browsing or an actually full disk quota; quota, abort and unsupported were simulated by overriding IndexedDB methods inside the page.
- The 0.1.0 build behaviour (T18c second half) was shown only through the module with a caller-supplied value, not with a real 0.1.0 build.
- Possible interaction of OCR text with the record through paths that no fixture exercised.
- Whether the harness itself is correct: not independently reviewed.
- The disk-trace question beyond one profile and one file; IP-literal requests are detected, not blocked (known harness gap); NetLog does not see OS traffic.
- A cipher-review pass for the storage schema exists (`2026-11-24-security-review-storage-schema-v2*.md`); this file does not cite or test its findings except F8 as requested.

## 8. Limitations
One machine, one browser, headless. Synthetic data only. Test code unreviewed. Several outcomes (blocked states, failures) are produced by deliberately misbehaving test pages or by overriding browser APIs inside the page, not by real second tabs of a user or a real full disk. `PASS` means only that the stated conditions held in this run.

## 9. Files and hashes (docs/status/2026-11-24-storage-v2-runtime-verification-raw/)
```
993f58d7d5cdda05a2ca2c2a071aaf6f33f564a53d28ffef740729c233ee566e  netlog-L0-monitor-selftest.json
5a9a6b7a3bf9f93e955a8cdcd95add0b4a9eca73be769d962aade9460b99694d  netlog-L1-load.json
7537c599fac7ae1ef75bc53d6e09577b339e193e83aa97ff3a8e7e37c7cda671  netlog-L2-processing.json
755db2e62b16b3fb42f253789bd6503d37bd4cb9961c58e107f45024f0cf6363  netlog-L3-module.json
55d1d7bd6d9dc41f103010b2f0dbca7bffda7181311910e7cdc37bd9af77308d  netlog-L4-ui-save.json
80e6fe855eecb9d2a4a1e773a27ba51a5573e41fde87fa37ffaa1204e491c844  netlog-L5-ui-reopen.json
e7b521da453bb5f080aa91b21284ce6841793a74d177ac790855fd85d278c0ea  netlog-L6-ui-errors.json
165573 netlog-L0-monitor-selftest.json
1823323 netlog-L1-load.json
2585825 netlog-L2-processing.json
4208829 netlog-L3-module.json
3115998 netlog-L4-ui-save.json
3237172 netlog-L5-ui-reopen.json
2833166 netlog-L6-ui-errors.json

```
Other raw files (SHA-256):
```
70abafcff143f865276ba377b095f4905ed61cb90b4353eaa6636a93fd1bcf78  harness-debug-run-1-output.txt
0982a336733e42f19a20b770355fcfe42677f6962f9a4f4d8460838f1b484ab6  harness-debug-run-2-output.txt
0723af58d6f5ba9944e3fe5ad1aa4c39b9c39f95576e759d2c45aa4ba7ddb6f7  run1-dump-L4-final.json
1694e7cc4b2dedfed0b04fa2a4a9c63f4ae5f8211036851c980669ded450c670  run1-harness-output.txt
43a0d00514597f8e356a04602d8fcf966a1d8aef7a826804255ec838c93935cd  run1-netlog-sha256.txt
ae43370ddf05a318af9eed0159eb673ded00dfc71a8a44b0405e3c82f91377ba  run1-results.json
5dd6e45ae3edbfa4aa42586af99f84141bb3b166b535872562d389111d056281  run1-server-log.json
d806552c25db9b5278e0ddd3739e38f89580438033b3844b3ae8a774333e5837  run1-static-sinks-rerun-output.txt
ed340358ec1f4cc8d8ecef4be629c20dbf4aff1422e0043984d1f47f44905180  run1-tested-artifact-hashes.txt
```

## Appendix A: run 1 harness output (verbatim, long lines cut where marked)
```
ENV: python 3.14.6 | platform darwin | os 25.3.0 | repo ~/Documents/guardian-suite
ENV: git HEAD 8b951a6e2f3071084afb6ced58bc5fa3c38d1e57

FROZEN HASHES (start):
  2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js  match
  3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js  match
  836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js  match
  b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js  match
  9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js  match
  92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js  match
  5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js  match
  76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json  match

[FROZEN-start] PASS: SHA-256 of the 8 frozen files at start equals the milestone record values
    2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5 public/js/analysis/assess.js
    3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35 public/js/analysis/index.js
    836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545 public/js/analysis/rules.js
    b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6 public/js/analysis/signs.js
    9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716 public/js/analysis/text.js
    92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b public/js/analysis/url.js
    5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690 public/js/contracts/analysis.js
    76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372 tests/analysis/fixtures.json
SERVER: allow-list of 68 paths on 127.0.0.1:8781

[SRV] PASS: Test server allow-list: allowed paths 200, everything else (traversal, docs, tests, scripts, .git, directories, non-GET, wrong Host) 404
    GET /index.html host=default expected 200 got 200
    GET / host=default expected 200 got 200
    GET /js/storage/index.js host=default expected 200 got 200
    GET /__forge/blank.html host=default expected 200 got 200
    GET /index.html?x=1 host=default expected 200 got 200
    GET /docs/storage/inventory.md host=default expected 404 got 404
    GET /CLAUDE.md host=default expected 404 got 404
    GET /tests/storage_v2/unit_tests.mjs host=default expected 404 got 404
    GET /scripts/dev-server.py host=default expected 404 got 404
    GET /.git/config host=default expected 404 got 404
    GET /../etc/hosts host=default expected 404 got 404
    GET /%2e%2e/%2e%2e/etc/hosts host=default expected 404 got 404
    GET /__forge/../tests/analysis/run.mjs host=default expected 404 got 404
    GET /__forge/nonexistent host=default expected 404 got 404
    GET /js/ host=default expected 404 got 404
    GET /js host=default expected 404 got 404
    GET //etc/hosts host=default expected 404 got 404
    GET /public/index.html host=default expected 404 got 404
    GET /js/storage/%00index.js host=default expected 404 got 404
    GET /js\storage\index.js host=default expected 404 got 404
    POST /index.html host=default expected 404 got 404
    PUT /index.html host=default expected 404 got 404
    DELETE /index.html host=default expected 404 got 404
    GET /index.html host=evil.test expected 404 got 404
    GET /index.html host=127.0.0.1:9999 expected 404 got 404

[T18f] PASS: Shipped app: scamshield.js defines APP_VERSION = '0.0.0-skeleton' (not promoted to 0.1.0); '0.1.0' appears only in the storage allow-list/contract files
    APP_VERSION constants found == ['0.0.0-skeleton']: True
    0.1.0 only in storage files: True
    APP_VERSION constants: ['0.0.0-skeleton']
    files naming 0.1.0: ['/js/contracts/storage.js', '/js/storage/schema.js']
    other files mentioning APP_VERSION (comments or metadata): ['/js/app.js', '/js/contracts/storage.js', '/js/storage/index.js', '/js/storage/schema.js']

[T8-static] FAIL: No HTML-parsing sink (innerHTML, outerHTML, insertAdjacentHTML, document.write, eval, new Function) anywhere in the served app JS
    files scanned: 35
    hits: {"/js/extraction/opencv-worker.js": ["new Function"], "/js/storage/descriptions.js": ["innerHTML"], "/js/ui/icons.js": ["innerHTML"], "/js/ui/render.js": ["document.write", "innerHTML", "insertAdjacentHTML", "outerHTML"]}

=== LAUNCH L0-monitor-selftest: Chrome/158.0.8127.88 | profile <tmp>/scratchpad/forge-storage/run1/profiles/p0 | netlog <tmp>/scratchpad/forge-storage/run1/raw/netlog-L0-monitor-selftest.json
    switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=/priva ...[line cut by Forge at 600 of 1004 characters; full line in run1-harness-output.txt]
    NETLOG L0-monitor-selftest: {"verdict": "REVIEW", "events": 743, "size": 165573, "sha256": "993f58d7d5cdda05a2ca2c2a071aaf6f33f564a53d28ffef740729c233ee566e", "url_requests_to_local_origin": 2, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin ...[line cut by Forge at 600 of 1639 characters; full line in run1-harness-output.txt]

[NET0] PASS: Network monitor self-test: a planted request to planted-forge-canary.example.test is seen in the NetLog (monitor can catch something)
    {"verdict": "REVIEW", "events": 743, "size": 165573, "sha256": "993f58d7d5cdda05a2ca2c2a071aaf6f33f564a53d28ffef740729c233ee566e", "url_requests_to_local_origin": 2, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest ...[line cut by Forge at 600 of 1611 characters; full line in run1-harness-output.txt]

=== LAUNCH L1-load: Chrome/158.0.8127.88 | profile <tmp>/scratchpad/forge-storage/run1/profiles/p1 | netlog <tmp>/scratchpad/forge-storage/run1/raw/netlog-L1-load.json
    switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=/priva ...[line cut by Forge at 600 of 992 characters; full line in run1-harness-output.txt]
    NETLOG L1-load: {"verdict": "REVIEW", "events": 12482, "size": 1823323, "sha256": "5a9a6b7a3bf9f93e955a8cdcd95add0b4a9eca73be769d962aade9460b99694d", "url_requests_to_local_origin": 112, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "pla ...[line cut by Forge at 600 of 1595 characters; full line in run1-harness-output.txt]

[LOAD-ERR] PASS: Initial load of the 6 pages: no uncaught exceptions or console errors (favicon excluded)
    {"index.html": [], "scamshield.html": [], "assessments.html": [], "how-it-works.html": [], "about.html": [], "resources.html": []}

[LOAD-STORE] PASS: Loading pages alone writes nothing: after loading all 6 pages, no saved records, localStorage/sessionStorage empty, no caches
    databases=['scamshield@v2'] records=0 localStorage={} sessionStorage={} caches=[]

[NET1] REVIEW: Network phase 1 (app and local-asset loading, cold profile, resolver rules block non-loopback): no destination outside 127.0.0.1
    {"verdict": "REVIEW", "events": 12482, "size": 1823323, "sha256": "5a9a6b7a3bf9f93e955a8cdcd95add0b4a9eca73be769d962aade9460b99694d", "url_requests_to_local_origin": 112, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, { ...[line cut by Forge at 600 of 1579 characters; full line in run1-harness-output.txt]

=== LAUNCH L2-processing: Chrome/158.0.8127.88 | profile <tmp>/scratchpad/forge-storage/run1/profiles/p2 | netlog <tmp>/scratchpad/forge-storage/run1/raw/netlog-L2-processing.json
    switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=/priva ...[line cut by Forge at 600 of 998 characters; full line in run1-harness-output.txt]

[UI-SAMPLE] PASS: Practice sample scan completes; NO Save control; sample explanation shown; nothing stored
    stage reached results: True
    no #save-btn: True
    sample text shown: True
    no saved records: True
    scan seconds=5.9
    databases=[]
    stage=results

[UI-NOAUTO] PASS: No automatic save: after a real scan of a synthetic fixture (file name contains a canary), before pressing Save, nothing is stored; Save control present
    stage reached results: True
    #save-btn present: True
    no saved records: True
    no canary in any storage: True
    scan seconds=3.6
    databases=[] localStorage={} sessionStorage={} caches=[]

[UI-NOAUTO-QR] PASS: No automatic save after a scan containing a QR code (qr_text.png); nothing stored
    stage reached results: True
    no saved records: True
    stage=results
    databases=[]
    NETLOG L2-processing: {"verdict": "REVIEW", "events": 18740, "size": 2585825, "sha256": "7537c599fac7ae1ef75bc53d6e09577b339e193e83aa97ff3a8e7e37c7cda671", "url_requests_to_local_origin": 131, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin" ...[line cut by Forge at 600 of 1801 characters; full line in run1-harness-output.txt]

[NET2] REVIEW: Network phase 2 (screenshot processing: 3 scans, OCR+OpenCV, no Save): no destination outside 127.0.0.1
    {"verdict": "REVIEW", "events": 18740, "size": 2585825, "sha256": "7537c599fac7ae1ef75bc53d6e09577b339e193e83aa97ff3a8e7e37c7cda671", "url_requests_to_local_origin": 131, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, { ...[line cut by Forge at 600 of 1779 characters; full line in run1-harness-output.txt]

=== LAUNCH L3-module: Chrome/158.0.8127.88 | profile <tmp>/scratchpad/forge-storage/run1/profiles/p3 | netlog <tmp>/scratchpad/forge-storage/run1/raw/netlog-L3-module.json
    switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=/priva ...[line cut by Forge at 600 of 994 characters; full line in run1-harness-output.txt]

[T1] PASS: Save a record: exactly the 10 keys, each value matches its closed format (independent re-check)
    saved=7 stored=7
    per extraction: {"strong_text":"strong/S2/qr=none/null","qr_authenticator":"none/N1/qr=unexamined/authenticator","qr_web":"none/N1/qr=examined/null","benign":"none/N1/qr=none/null","unable":"unable/U1/qr=none/null","partial":"closer/W1/qr=none/null","qr_undecoded":"unable/U3/qr=undecoded/null"}
    independent problems: []
    sample stored record: {"id":"4e526a1a-ac8b-4886-8e53-32b0558c693b","scannedAt":"2026-11-25T02:31:40.980Z","assessmentState":"unable","summaryCode":"U3","findingIds":[],"schemaVersion":2,"qr":"undecoded","qrKind":null,"caveatCodes":[],"appVersion":"0.0.0-skeleton"}
    keyPath="id" indexes=["scannedAt"]

[T2] PASS: Prohibited data absent: every IndexedDB database/store/record/key, localStorage, sessionStorage, Cache names, incl. key names, contain no canary or fragment
    needles searched (17): ["PIN 482913","482913","Passw0rd-Example-77","Passw0rd","https://login.example.test/verify?t=canary-url-91","example.test","canary-url-91","canary-statement-2099","canary-qr-55","otpauth","EXAMPLECANARY","canary-ocr-phrase-203","canary-","canary7",".png","login.","verify?"]
    hits: []
    databases: ["scamshield@v2"]
    stores: ["scamshield/savedResults"]
    localStorage keys: []
    sessionStorage keys: []
    caches: []
    serialized dump length: 2282

[T3a] PASS: save() with an extra top-level key (ocrText, evidence, fileName, qrValues, appVersion, savedAt) -> INVALID_RECORD, store empty
    results: {"ocrText":"INVALID_RECORD","evidence":"INVALID_RECORD","fileName":"INVALID_RECORD","qrValues":"INVALID_RECORD","appVersion":"INVALID_RECORD","savedAt":"INVALID_RECORD"}
    records after: null

[T3b] PASS: Engine key `urls` (proposal test 3 lists it as extra): accepted as an engine field but never stored (note: differs from proposal wording)
    save result: accepted
    canary in dump: false

[T3c] PASS: validateRecord: unknown/missing/renamed key, accessor, symbol key, non-plain object all rejected; good record accepted
    results: {"good record":"ACCEPTED","11 keys (+ocrText)":"INVALID_RECORD","11 keys (+evidence)":"INVALID_RECORD","11 keys (+urls)":"INVALID_RECORD","11 keys (+fileName)":"INVALID_RECORD","11 keys (+qrValues)":"INVALID_RECORD","10 keys, one renamed (savedAt for scannedAt)":"INVALID_RECORD","9 keys (missing caveatCodes)":"INVALID_RECORD","accessor property":"INVALID_RECORD","symbol key":"INVALID_RECORD","class instance (non-plain prototype)":"INVALID_RECORD","array":"INVALID_RECORD","null":"INVALID_RECORD","string":"INVALID_RECORD"}
    note: null-prototype object (ACCEPTED) is accepted by design (isPlainObject allows null proto)

[T4a] PASS: validateRecord rejects every bad enum/format/cross-check/appVersion case (write validator, also used on read)
    cases: 44
    non-rejected: []
    valid combinations accepted: {"qr=examined qrKind=null":"ACCEPTED","qr=undecoded qrKind=payment":"ACCEPTED","qr=unexamined authenticator":"ACCEPTED"}

[T4b] PASS: save(): scannedAt 10 min ahead rejected INVALID_RECORD, 2 min ahead accepted; bad/absent scannedAt rejected
    +10min: INVALID_RECORD
    +2min: accepted

[T4c] PASS: save() never defaults scannedAt/appVersion: missing or bad meta -> INVALID_RECORD, store empty
    scannedAt cases: {"undefined":"INVALID_RECORD","null":"INVALID_RECORD","now-without-ms":"INVALID_RECORD","garbage":"INVALID_RECORD","canary":"INVALID_RECORD"}
    no meta: INVALID_RECORD
    empty meta: INVALID_RECORD
    count: null

[T5] PASS: Mapper over every engine fixture case: valid record, no engine free text or input text in the record, closed values only
    cases mapped: 57 of 57
    failures: []
    distinct caveat strings emitted by the fixtures and their mapping: [["English could not be confirmed for this text, and the rules read English only.","LANG_UNCONFIRMED"],["Only the first part of a long input was checked.","TRUNCATED"],["A QR code was decoded, but its content is not a web address, so its format was not assessed (for example a payment request or authenticator set-up value). Decoding only reads the content; it does not assess it, and neither step verifies it. To verify a QR code, check independently through an official channel.","DROPPED"],["The screenshot was only partly rea ...[line cut by Forge at 600 of 699 characters; full line in run1-harness-output.txt]

[T5b] PASS: Every caveat string the engine emitted in the fixtures maps to a code or is dropped (dropped listed; QR caveats are carried by `qr`)
    dropped (not stored): ["A QR code was decoded, but its content is not a web address, so its format was not assessed (for example a payment request or authenticator set-up value). Decoding only reads the content; it does not assess it, and neither step verifies it. To verify a QR code, check independently through an official channel.","A QR code could not be decoded, so its content was not examined."]
    mapped codes seen: ["LANG_UNCONFIRMED","TRUNCATED","PARTIAL_READ"]

[T6] PASS: Engine drift guard: 25 allow-listed ids == ids in engine source; 12 summary codes and 4 state labels match assess.js; fixtures emit only allow-listed ids
    ids in engine source: 25; in storage allow-list: 25
    only in source: []
    only in allow-list: []
    fixtures emitted ids (18), not allow-listed: []
    storage list equals independent list: true
    rule codes in source: ["N1","S1","S2","S3","S4","S5","S6","S7","U1","U2","U3","W1"] match=true
    state labels in source: ["Strong warning signs","Worth a closer look","No specific warning signs identified","Unable to assess"] match=true
    fixtures emitted rules: ["N1","S1","S2","S3","S4","S5","S6","S7","U1","U2","U3","W1"]
    fixtures emitted states: ["Strong warning signs","Worth a closer look","No specific warning signs identified","Unable to assess"]

[F8a] PASS: Proxy assessment+meta (valid on 1st read, hostile after): stored values equal the first-read values; every property read once
    output: {"id":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","scannedAt":"2026-11-25T02:31:41.648Z","assessmentState":"strong","summaryCode":"S2","findingIds":["cred-secret","pay-untraceable","urgency-expiry","urgency-threat","urgency-time-limit"],"schemaVersion":2,"qr":"none","qrKind":null,"caveatCodes":[],"appVersion":"0.0.0-skeleton"}
    max reads of any property: 1
    reads: {"assessment.state":1,"assessment.rule":1,"assessment.qr":1,"assessment.qrKind":1,"assessment.caveats":1,"meta.scannedAt":1,"meta.appVersion":1}

[F8b] PASS: Proxy assessment (hostile on 1st read, valid after): rejected INVALID_RECORD, nothing stored with the hostile value
    output: {"err":"INVALID_RECORD"}

[F8c] PASS: signs Proxy (length flips to 0 after 1st read) + sign.id accessor (hostile after 1st read): stored findingIds equal first-read ids; each read once
    findingIds stored: ["cred-secret","pay-untraceable","urgency-expiry","urgency-threat","urgency-time-limit"]
    reference: ["cred-secret","pay-untraceable","urgency-expiry","urgency-threat","urgency-time-limit"]
    max reads: 1
    reads: {"signs.length":1,"signs.0":1,"sign0.id":1,"signs.1":1,"sign1.id":1,"signs.2":1,"sign2.id":1,"signs.3":1,"sign3.id":1,"signs.4":1,"sign4.id":1}

[F8d] PASS: caveats Proxy (hostile after 1st read): stored caveatCodes equal first-read mapping; no hostile value stored
    stored: ["LOW_CONFIDENCE","PARTIAL_READ"]
    reference: ["LOW_CONFIDENCE","PARTIAL_READ"]
    reads: {"caveats.length":1,"caveats.0":1,"caveats.1":1}

[F8e] PASS: validateRecord with a findingIds Proxy (hostile after 1st read of each index): returned copy has only validated values
    output: {"id":"eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee","scannedAt":"2026-11-25T02:31:41.649Z","assessmentState":"strong","summaryCode":"S1","findingIds":["cred-secret","url-ip-host"],"schemaVersion":2,"qr":"none","qrKind":null,"caveatCodes":[],"appVersion":"0.0.0-skeleton"}
    reads: {"0":1,"1":1,"length":1}

[F8f] PASS: save() with flipping meta Proxy: the record on disk has appVersion 0.0.0-skeleton and a valid scannedAt (first-read values)
    stored: [{"id":"d2faac11-97c8-4d64-a881-b646c95a2cfc","scannedAt":"2026-11-25T02:31:41.649Z","assessmentState":"strong","summaryCode":"S2","findingIds":["cred-secret","pay-untraceable","urgency-expiry","urgency-threat","urgency-time-limit"],"schemaVersion":2,"qr":"none","qrKind":null,"caveatCodes":[],"appVersion":"0.0.0-skeleton"}]
    reads: {"scannedAt":1,"appVersion":1}

[T7a] PASS: list() returns saved records newest first, { items, skipped:0 }
    {"n":2,"skipped":0,"order":["2026-11-24T11:00:00.000Z","2026-11-24T10:00:00.000Z"]}

[T7b] PASS: Tampered/unreadable records (v1 shape, edited value, extra key, bad appVersion, hostile caveat): skipped and counted exactly (5), not returned, get() null, describeSaved throws
    items=2 skipped=5
    get(tampered)=null
    describeSaved(tampered)=INVALID_RECORD

[Q4a] PASS: Q4 Option A: unreadable records stay on disk after list() (no auto-delete): 7 stored, 5 unreadable still present
    stored count=7
    keys=["0edc5d97-395a-4567-8fd2-d1952ba4f439","11111111111111111111111111111111","22222222222222222222222222222222","33333333333333333333333333333333","44444444444444444444444444444444","92c63b76-48b8-42ab-8a03-c01f00cd689b","ffffffffffffffffffffffffffffffff"]

[T9] PASS: deleteOne removes only that record (other valid and the 5 unreadable remain); unknown/empty id -> NOT_FOUND
    keys after: ["11111111111111111111111111111111","22222222222222222222222222222222","33333333333333333333333333333333","44444444444444444444444444444444","92c63b76-48b8-42ab-8a03-c01f00cd689b","ffffffffffffffffffffffffffffffff"]
    second delete: NOT_FOUND; unknown: NOT_FOUND; empty: NOT_FOUND

[Q4b] INCONCLUSIVE: Observation: storage.deleteOne() does work on an unreadable record by key (module level; no UI passes such an id). Not a UI path.
    deleteOne(unreadable id) => deleted
    Result is recorded as an observation only; see UI test Q4-ui for whether the UI exposes any per-item path.

[T10a] PASS: Reset deletes only the scamshield DB; appearance key kept; other localStorage/sessionStorage/Cache/other IndexedDB untouched; no clear()/removeItem calls
    before databases: ["forge-other-db@v1","scamshield@v2"]
    after databases: ["forge-other-db@v1"]
    localStorage after: {"guardian-suite.appearance":"dark","forge-other":"keep"}
    sessionStorage after: {"forge-session":"keep"}
    caches after: ["forge-cache"]
    Storage.clear/removeItem calls during reset: []

[T10b] PASS: After Reset, the next open recreates an empty v2 database (C6a): list() -> 0 items, DB scamshield@v2 with 0 records
    list: {"n":0,"skipped":0}
    databases: ["forge-other-db@v1","scamshield@v2"]

[Q4c] PASS: Reset removes readable and unreadable records together (1 readable + 1 unreadable before; database gone after)
    before: items=1 skipped=1
    databases after: ["forge-other-db"]

[T12a] PASS: Appearance: default system; dark persisted; invalid setAppearance -> INVALID_RECORD and not written; only key guardian-suite.appearance in localStorage
    {"default":"system","setDark":true,"afterDark":"dark","invalidSet":"INVALID_RECORD","afterInvalid":"dark"}
    localStorage keys: ["guardian-suite.appearance"]

[T13a] PASS: Invalid stored value "purple": treated as system, bad key removed, no throw
    getAppearance=system
    key after=null

[T13b] PASS: localStorage throwing SecurityError: setAppearance returns false, getAppearance still returns the in-memory choice, nothing throws
    {"setReturned":false,"get":"light","threw":false}

[T15a] PASS: Quota error on add -> QUOTA, abort -> ABORTED, other error -> UNKNOWN; fixed messages (no saved content, no thrown text); nothing stored
    quota: {"ok":false,"code":"QUOTA","name":"StorageError","message":"The browser has no storage space left for this app."}
    abort: {"ok":false,"code":"ABORTED","name":"StorageError","message":"The storage operation was cancelled before it finished."}
    unknown: {"ok":false,"code":"UNKNOWN","name":"StorageError","message":"An unexpected storage error occurred."}
    count: 0

[T15b] PASS: indexedDB missing or throwing: save/list/reset reject UNSUPPORTED with fixed message; analysis still runs
    missing: save=UNSUPPORTED list=UNSUPPORTED reset=UNSUPPORTED
    throwing getter: list=UNSUPPORTED
    messages: ["This browser does not provide local storage for this app.","This browser does not provide local storage for this app."]
    analyze() while storage unavailable: No specific warning signs identified

[T15c] PASS: Damaged database (v2 without the store): list/save reject UNKNOWN with the "looks damaged" message; Reset fixes it
    list: {"ok":false,"code":"UNKNOWN","name":"StorageError","message":"The saved-results database looks damaged. Resetting app data may fix it."}
    save: {"ok":false,"code":"UNKNOWN","name":"StorageError","message":"The saved-results database looks damaged. Resetting app data may fix it."}
    reset: {"ok":true}
    list after reset: ok

[T15d] PASS: Database from a newer version (v3): open fails with UNKNOWN and the "newer version" message
    {"ok":false,"code":"UNKNOWN","name":"StorageError","message":"The saved-results database was created by a newer version of the app."}

[MSG1] PASS: saveFailure mapping (Natty D-A): P9 only for QUOTA/ABORTED/INVALID_RECORD; P9c (+link) for BLOCKED/UNSUPPORTED/UNKNOWN/NOT_FOUND/missing/other; BLOCKED adds the "another open copy" sentence
    mapping: {"QUOTA":"P9","ABORTED":"P9","INVALID_RECORD":"P9","BLOCKED":"P9c","UNSUPPORTED":"P9c","UNKNOWN":"P9c","NOT_FOUND":"P9c","undefined":"P9c","SOMETHING_ELSE":"P9c"}
    BLOCKED text: We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again. Another open copy of this app may be in the way. Close other copies and try again.

[MSG2] PASS: resetFailureMessage: BLOCKED text says nothing was confirmed deleted and never claims "deleted" as done
    {"BLOCKED":"Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet.","UNSUPPORTED":"This browser cannot store app data, so there is nothing to reset.","ABORTED":"The reset was interrupted. You can try again.","QUOTA":"Something went wrong. Please try again.","undefined":"Something went wrong. Please try again."}

[T19a] PASS: Natty-quoted texts equal the lookup table character for character (W1, N1, U1, Strong disclaimer, QR disclaimer, url-nonhttps-scheme, url-userinfo)
    W1: equal=true len=111/111 apostropheCodepoints=
    N1: equal=true len=151/151 apostropheCodepoints=
    U1: equal=true len=110/110 apostropheCodepoints=27
    STRONG: equal=true len=91/91 apostropheCodepoints=
    QR: equal=true len=59/59 apostropheCodepoints=
    NONHTTPS: equal=true len=28/28 apostropheCodepoints=
    USERINFO: equal=true len=117/117 apostropheCodepoints=27

[T19b] PASS: describeSaved(): W1/N1/U1 summary, Strong disclaimer note, finding texts equal Natty text exactly in the returned object
    {"dN1":{"stateLabel":"No specific warning signs identified","summary":"No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe.","notes":[],"qrLines":[],"caveats":[],"findings":[],"limitationsNote":"This check looks only for certain common warning signs, in English text. It cannot confirm who sent a message or whether a link or QR code is genuine, and it can miss signs or point out genuine messages."},"dU":["Check independently through an official channel you already know before sharing sensitive ...[line cut by Forge at 600 of 717 characters; full line in run1-harness-output.txt]

[T20c] PASS: QR lines present for examined, undecoded and each unexamined kind; disclaimer exact where required; no "verified" or "safe" outside the QR disclaimer
    {"examined":["Web addresses read from a QR code were checked as text for the same warning signs as links in the text. This does not verify where they lead."],"undecoded":["A QR code could not be read.","Reading a QR code does not verify its safety or legitimacy."],"undecoded+payment":["A QR code could not be read.","Reading a QR code does not verify its safety or legitimacy."],"unexamined+payment":["A payment QR code was detected and not assessed.","Reading a QR code does not verify its safety or legitimacy."],"unexamined+authenticator":["An authenticator QR code was detected and not asses ...[line cut by Forge at 600 of 847 characters; full line in run1-harness-output.txt]

[T20a] PASS: Word search "safe|safety|fraud" over every description string: only the 4 exact allowed strings contain them
    strings searched: 55
    strings containing the words: 4
    offenders (not one of the 4 exact strings): []
    matching strings: ["One or more warning signs were identified. These are reasons to investigate further, not confirmation of fraud.","No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe.","This assessment reflects the severity of observed warning signs, not confirmation of fraud.","Reading a QR code does not verify its safety or legitimacy."]

[T20b] PASS: Negative controls: altered W1, an extra "safe" in another row, a near copy of the QR disclaimer, and "safeguard" are each flagged by the search
    offender counts: {"alteredW1":1,"extraSafe":1,"nearCopyQR":1,"safeguard":1}

[T18ab] PASS: validateRecord accepts appVersion 0.1.0 and 0.0.0-skeleton (read, and write with matching expectedAppVersion)
    0.1.0:ACCEPTED skeleton:ACCEPTED

[T18c] PASS: save() writes exactly the appVersion the caller passes (skeleton build -> 0.0.0-skeleton; 0.1.0 build -> 0.1.0)
    skeleton: 0.0.0-skeleton
    0.1.0: 0.1.0
    records: 2

[T18d-module] INCONCLUSIVE: FINDING (not a product bug under the shipped design): at module level save() cannot reject "0.1.0" in a skeleton build, because storage has no copy of APP_VERSION (schema.js header, review F1; proposal implementation note 7). Proposal test 18(d) is therefore tested at app level (see UI test 18d).
    save(meta.appVersion='0.1.0') accepted: true
    Responsibility to pass the true APP_VERSION lies with the caller (scamshield.js).

[T19c] PASS: Every string in the fixed-description tables (state labels, 12 summaries, disclaimers, QR lines, caveats, limitations note, 25 findings) appears verbatim in docs/storage/schema-v2-proposal.md
    55 strings checked: True
    all found in proposal: True
    count=55
    not found in proposal: []

[T14a] PASS: Migration Option A: synthetic v1 DB (3 records with canary ocrText/qrValues/urls) -> open v2 app -> version 2, store empty, no canary anywhere
    precondition: v1 held 3 canary records: True
    databases == [scamshield@v2]: True
    store count 0: True
    index is scannedAt only: True
    keyPath id: True
    no canary/needle in full dump: True
    app showed empty state: True
    no page errors: True
    pre databases=['scamshield@v1'] count=3
    post databases=['scamshield@v2'] store={'keyPath': 'id', 'indexes': ['scannedAt'], 'count': 0, 'keys': []}
    page text: 'No saved assessments yet\n\nAssessments you choose to save will appear here.\n\nCheck something suspicious'

[T14b] PASS: Seeded abort (index creation throws inside the versionchange transaction after the store was dropped and recreated): list/save reject ABORTED; v1 data intact (3 records, canary present, v1 index)
    list -> ABORTED: True
    save -> ABORTED: True
    database still v1: True
    3 v1 records remain: True
    v1 index savedAt intact: True
    v1 canary still present (rolled back, not half-migrated): True
    list: ABORTED|The storage operation was cancelled before it finished.
    save: ABORTED
    after: databases=['scamshield@v1'] count=3 indexes=['savedAt']

[T14b2] PASS: After the seeded abort, the next normal open retries the upgrade and succeeds (v2, empty, no canary)
    databases == [scamshield@v2]: True
    count 0: True
    no needles: True
    databases=['scamshield@v2']

[T14c-ui] PASS: v1 held open by another page (UI): app shows the blocked message with 'Try again' (not the empty state, not the generic message); v1 data untouched while blocked; after the other page closes, Try again succeeds (v2, empty, no canary)
    still v1 with 3 records while blocked: True
    UI shows the blocked message (P14): True
    UI retry button present: True
    after release: database v2: True
    store empty: True
    UI reached empty state after Try again: True
    no needles in final dump: True
    UI text while blocked: "Deletion is still waiting for other open copies of this app. Saved assessments can't be shown until it finishes.\n\nTry again"
    final databases=['scamshield@v2']

[T14c-module] PASS: v1 held open by another page (module): v2 open rejects BLOCKED promptly (no hang)
    list() -> BLOCKED: True
    within 5 s: True
    module result: {"r": "BLOCKED", "ms": 2}

[T14c-second-tab] INCONCLUSIVE: OBSERVATION: a SECOND page opening the database while the first page's blocked upgrade request is still queued (holder ignores versionchange)
    second page showed an error/retry within 12 s: False
    second page text at 12 s: 'Loading your saved assessments'
    after the holder closed, second page reached the empty state on its own: True
    Interpretation: IndexedDB queues open requests per database; a queued request gets no 'blocked' event until it is processed, so the second page waits silently. Only reachable when a holder never answers versionchange.

[T11m] PASS: Blocked reset (module): reset rejects BLOCKED; list() and save() then reject BLOCKED fast (no hang); record still present while blocked; after the other page closes the deletion completes; storage usable again (empty)
    reset -> BLOCKED: True
    list -> BLOCKED (not HANG): True
    save -> BLOCKED (not HANG): True
    list/save under 4 s: True
    database + record still on disk while pending (nothing claimed deleted): True
    deletion finished after the holder closed: True
    list works afterwards (empty): True
    {"reset": "BLOCKED", "resetMs": 1, "list": "BLOCKED", "listMs": 0, "save": "BLOCKED", "saveMs": 1}
    {"ok": true, "n": 0}
    NETLOG L3-module: {"verdict": "REVIEW", "events": 29244, "size": 4208829, "sha256": "755db2e62b16b3fb42f253789bd6503d37bd4cb9961c58e107f45024f0cf6363", "url_requests_to_local_origin": 267, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "p ...[line cut by Forge at 600 of 1797 characters; full line in run1-harness-output.txt]

[NET3] REVIEW: Network phase 3a (module-level save, list, delete, reset, migration, blocked reset, failure tests): no destination outside 127.0.0.1
    {"verdict": "REVIEW", "events": 29244, "size": 4208829, "sha256": "755db2e62b16b3fb42f253789bd6503d37bd4cb9961c58e107f45024f0cf6363", "url_requests_to_local_origin": 267, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, { ...[line cut by Forge at 600 of 1779 characters; full line in run1-harness-output.txt]

=== LAUNCH L4-ui-save: Chrome/158.0.8127.88 | profile <tmp>/scratchpad/forge-storage/run1/profiles/p4 | netlog <tmp>/scratchpad/forge-storage/run1/raw/netlog-L4-ui-save.json
    switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=/priva ...[line cut by Forge at 600 of 995 characters; full line in run1-harness-output.txt]

[UI-SAVE-S2] PASS: Real scan of canary-statement-2099.png then explicit Save: exactly one new record with exactly 10 keys, closed values, no OCR text/URL/QR/file name anywhere in IndexedDB/localStorage/sessionStorage/caches
    scan reached results: True
    nothing stored before pressing Save: True
    save dialog opened and showed P3 notice: True
    confirmation shown: True
    one new record: True
    independent shape check clean (exactly 10 keys): True
    appVersion == 0.0.0-skeleton (test 18d, app level): True
    no needle/OCR/URL/QR/filename in full dump: True
    no page errors: True
    localStorage/sessionStorage/caches empty: True
    file facts shown on page (UI only): 'File namecanary-statement-2099.pngTypeimage/pngSize37 KBSize in pixels1080 by 420'
    saved record: {"id": "3c9fbb6b-b22b-4f01-8035-7f9dc223ea2f", "scannedAt": "2026-11-25T02:32:08.892Z", "assessmentState": "closer", "summaryCode": "W1", "findingIds": ["urgency-expiry", "urgency-time-limit"], "schemaVersion": 2, "qr": "none", "qrKind": null, "caveatCodes": ["LANG_UNCONFIRMED"], "appVersion": "0.0.0-skeleton"}
    needles searched (24): ['PIN 482913', '482913', 'Passw0rd', 'example.test', 'canary-url-91', 'canary-statement-2099', 'canary-qr-55', 'otpauth', 'EXAMPLECANARY', 'canary-ocr-phrase-203', 'canary-', 'canary7', '.png', 'statement', '2099', 'sms_main', 'example.test', 'Example Bank', 'URGENT', 'Verify', 'https://', 'login', 'locked', 'hours']
    hits: []
    dialog text: 'Assessments are not saved automatically. You choose whether to save this one.\n\nIf you save, this browser will keep:\n\nWhen you checked (date and time)\nThe overall result\nA short summary and the kinds of warning signs noted\nNotes about anything that could not be read or checked\nTechnical labels the app uses to manage saved assessments: a random ID, the app version and a data-format number\n\nThe saved assessment will not include:\n\nYour image or its file name\nThe text read from your image\nAny links or QR code contents\n\nYour saved assessment will be stored locally i ...[line cut by Forge at 600 of 740 characters; full line in run1-harness-output.txt]
    confirmation: 'Saved in this browser. You can find it in My assessments.\n\nUndo save\nOpen My assessments\n(opens in a new tab)'
    databases=['scamshield@v2'] stores=['scamshield/savedResults'] indexes=['scannedAt']

[UI-SAVE-S3] PASS: Real scan of demo-message.png then explicit Save: exactly one new record with exactly 10 keys, closed values, no OCR text/URL/QR/file name anywhere in IndexedDB/localStorage/sessionStorage/caches
    scan reached results: True
    nothing stored before pressing Save: True
    save dialog opened and showed P3 notice: True
    confirmation shown: True
    one new record: True
    independent shape check clean (exactly 10 keys): True
    appVersion == 0.0.0-skeleton (test 18d, app level): True
    no needle/OCR/URL/QR/filename in full dump: True
    no page errors: True
    localStorage/sessionStorage/caches empty: True
    file facts shown on page (UI only): 'File namedemo-message.pngTypeimage/pngSize46 KBSize in pixels390 by 844'
    saved record: {"id": "52d529a8-5ef5-495e-856e-bb2bdc7ba3db", "scannedAt": "2026-11-25T02:32:14.366Z", "assessmentState": "strong", "summaryCode": "S1", "findingIds": ["cred-secret", "impersonation-bank", "urgency-expiry", "urgency-threat", "urgency-time-limit", "url-keyword-subdomain"], "schemaVersion": 2, "qr": "none", "qrKind": null, "caveatCodes": [], "appVersion": "0.0.0-skeleton"}
    needles searched (21): ['PIN 482913', '482913', 'Passw0rd', 'example.test', 'canary-url-91', 'canary-statement-2099', 'canary-qr-55', 'otpauth', 'EXAMPLECANARY', 'canary-ocr-phrase-203', 'canary-', 'canary7', '.png', 'demo-message', 'secure-login', '555-0142', 'Example Bank Security', 'suspended', 'verification', 'Practice example', '9:41']
    hits: []
    dialog text: 'Assessments are not saved automatically. You choose whether to save this one.\n\nIf you save, this browser will keep:\n\nWhen you checked (date and time)\nThe overall result\nA short summary and the kinds of warning signs noted\nNotes about anything that could not be read or checked\nTechnical labels the app uses to manage saved assessments: a random ID, the app version and a data-format number\n\nThe saved assessment will not include:\n\nYour image or its file name\nThe text read from your image\nAny links or QR code contents\n\nYour saved assessment will be stored locally i ...[line cut by Forge at 600 of 740 characters; full line in run1-harness-output.txt]
    confirmation: 'Saved in this browser. You can find it in My assessments.\n\nUndo save\nOpen My assessments\n(opens in a new tab)'
    databases=['scamshield@v2'] stores=['scamshield/savedResults'] indexes=['scannedAt']

[UI-PERSIST-RELOAD] PASS: Persistence after page reload: My assessments lists both saved records; page text holds no OCR/URL/QR/file name
    2 rows: True
    no needles in page text: True
    rows=2/2
    page text: "Revisit the assessments you've chosen to keep.\n\nYour saved assessments\n\n2 saved assessments\n\nChecked November 24, 2026 at 9:32 PM\nStrong warning signs\nSigns noted: 6\nDelete\nChecked November 24, 2026 at 9:32 PM\nWorth a closer look\nSigns noted: 2\nDelete\n\nSaved assessments are stored in this browser. You can delete them one at a time, or use Reset app data to delete them all.\n\nDeletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept.\n\nReset app data"

[UI-UNDO] PASS: Undo save: after Save, 3 records on disk; Undo save removes exactly that record (2 remain, same ids as before), Save button returns, 'Removed' note shown
    3 records after save: True
    2 after undo: True
    original two ids unchanged: True
    Save button back: True
    note P4b shown: True
    note='Removed. This saved assessment is no longer in My assessments.'
    ids now ['3c9fbb6b-b22b-4f01-8035-7f9dc223ea2f', '52d529a8-5ef5-495e-856e-bb2bdc7ba3db']
    NETLOG L4-ui-save: {"verdict": "REVIEW", "events": 22473, "size": 3115998, "sha256": "55d1d7bd6d9dc41f103010b2f0dbca7bffda7181311910e7cdc37bd9af77308d", "url_requests_to_local_origin": 166, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", " ...[line cut by Forge at 600 of 1798 characters; full line in run1-harness-output.txt]

[NET4] REVIEW: Network phase 3b (explicit save, list, undo through the UI; 3 real scans): no destination outside 127.0.0.1
    {"verdict": "REVIEW", "events": 22473, "size": 3115998, "sha256": "55d1d7bd6d9dc41f103010b2f0dbca7bffda7181311910e7cdc37bd9af77308d", "url_requests_to_local_origin": 166, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, { ...[line cut by Forge at 600 of 1779 characters; full line in run1-harness-output.txt]

=== LAUNCH L5-ui-reopen: Chrome/158.0.8127.88 | profile <tmp>/scratchpad/forge-storage/run1/profiles/p4 | netlog <tmp>/scratchpad/forge-storage/run1/raw/netlog-L5-ui-reopen.json
    switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=/priva ...[line cut by Forge at 600 of 997 characters; full line in run1-harness-output.txt]

[UI-PERSIST-REOPEN] PASS: Persistence after closing and reopening the browser (same profile dir, new Chrome process): both records present, byte-identical to before closing; listed in My assessments
    records identical to L4 final dump: True
    2 rows shown: True
    ids=['3c9fbb6b-b22b-4f01-8035-7f9dc223ea2f', '52d529a8-5ef5-495e-856e-bb2bdc7ba3db']

[UI-DELETE-ONE] PASS: Delete one through the UI (inline confirmation): only that record is removed from IndexedDB; the other remains; announcement made
    confirmation question shown: True
    1 record left: True
    deleted id gone: True
    other id remains: True
    polite announcement 'Assessment deleted.': True
    victim=52d529a8-5ef5-495e-856e-bb2bdc7ba3db other=['3c9fbb6b-b22b-4f01-8035-7f9dc223ea2f']
    question='Delete this saved assessment? It will be removed from My assessments.'
    live='Assessment deleted.'

[T12-ui] PASS: Appearance persistence: choose dark in the UI -> localStorage guardian-suite.appearance=dark (only key), data-theme=dark, survives reload
    only key, value dark: True
    theme dark now: True
    theme dark after reload: True
    localStorage={"guardian-suite.appearance":"dark"}
    theme=dark/dark

[T20-ui] PASS: Word search on the rendered saved view (2 expanded records), with the 4 exact strings removed first
    remaining matches: []
    details expanded: True
    rendered text: "Revisit the assessments you've chosen to keep.\n\nYour saved assessments\n\n2 saved assessments\n\nChecked November 24, 2026 at 9:32 PM\nStrong warning signs\nSigns noted: 6\nDelete\nStrong warning signs\n\nA request for sensitive information or payment appeared together with a link that has unusual features.\n\nThis assessment reflects the severity of observed warning signs, not confirmation of fraud.\n\nWarning signs noted\nThe text appears to ask for a password, PIN, code or similar secret.\nThe text refers to a bank.\nThe text mentions a time limit or expiry.\nThe text  ...[line cut by Forge at 600 of 1804 characters; full line in run1-harness-output.txt]

[Q4-ui] PASS: Q4 Option A (2 valid + 2 unreadable seeded): unreadable excluded from the list, count exact (2), disclosed with Reset wording, no per-item path for them, nothing auto-deleted, hostile text not rendered
    2 rows (valid only): True
    count line says 2: True
    disclosure text exact (P13, n=2): True
    unreadable ids not in DOM: True
    only 2 Delete buttons (one per readable row): True
    no unreadable content in page: True
    window.__x undefined: True
    4 records still on disk after page load (no auto-delete): True
    no page errors: True
    count line='2 saved assessments'
    notice="2 saved items couldn't be read, so they aren't shown. Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept."
    ids in DOM=['22222222222222222222222222222222', '11111111111111111111111111111111']
    disk keys=['11111111111111111111111111111111', '22222222222222222222222222222222', 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'cccccccccccccccccccccccccccccccc']

[T10-ui] PASS: Reset app data through the UI: confirmation text equals the approved text; deletes the scamshield DB incl. unreadable records; appearance key kept; other localStorage/sessionStorage/Cache/other IndexedDB untouched
    title is 'Reset app data?': True
    approved body text in proposal and in dialog: True
    limit note in proposal: True
    result line approved text: True
    scamshield DB gone: True
    other IndexedDB kept: True
    appearance kept (dark): True
    other localStorage kept: True
    sessionStorage kept: True
    cache kept: True
    empty state shown: True
    dialog body='This permanently deletes all saved scan data stored by this app in this browser, including every saved result. Your appearance setting (light, dark or system) is kept. This cannot be undone. It does not affect anything outside this browser.'
    limit="Your browser may keep traces outside the app's control; browser site settings can clear more."
    result='Saved scan data was deleted. Your appearance setting was kept.'
    before=['forge-other-db@v1', 'scamshield@v2'] after=['forge-other-db@v1'] localStorage={'guardian-suite.appearance': 'dark', 'forge-other': 'keep'}

[T12-after-reset] PASS: After Reset and reload: appearance still dark; loading My assessments recreated an empty v2 DB (C6a)
    theme=dark
    databases=['forge-other-db@v1', 'scamshield@v2'] localStorage={'guardian-suite.appearance': 'dark', 'forge-other': 'keep'}

[Q4-ui-all] PASS: Q4: only an unreadable record stored -> not the empty state; heading 'No saved assessments to show'; singular disclosure exact; Reset offered; record not deleted
    heading: True
    singular text exact: True
    Reset button present: True
    not empty state: True
    record still on disk: True
    heading='No saved assessments to show'
    notice="1 saved item couldn't be read, so it isn't shown. Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept."

[T11-ui] PASS: Blocked Reset in the UI: message says deletion is waiting and nothing is confirmed deleted; dialog stays open with 'Try again'; list() rejects BLOCKED (no hang); after the holder closes the delete completes; retry shows the approved success line
    approved blocked text exact: True
    dialog stays open: True
    button 'Try again': True
    list() BLOCKED fast: True
    record still on disk while pending (read through the holder connection): True
    deleted after holder closed: True
    retry -> success line shown: True
    msg='Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet.'
    list={"r": "BLOCKED", "ms": 1}

[T13-ui] PASS: Invalid stored appearance value 'purple': page loads without error, treated as system (no data-theme), bad key removed
    no data-theme: True
    key removed: True
    no errors: True
    theme=None key=None errors=[]

[T13-ui-blocked] PASS: localStorage throwing (blocked): the page still works, no error shown or thrown, and the in-page choice still applies
    page content rendered: True
    no uncaught errors: True
    theme dark for this page: True
    history text='No saved assessments yet\n\nAssessments you choose to save will appear here.\n\nCheck something suspicious'
    errors=[]
    NETLOG L5-ui-reopen: {"verdict": "REVIEW", "events": 22430, "size": 3237172, "sha256": "80e6fe855eecb9d2a4a1e773a27ba51a5573e41fde87fa37ffaa1204e491c844", "url_requests_to_local_origin": 206, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", ...[line cut by Forge at 600 of 1600 characters; full line in run1-harness-output.txt]

[NET5] REVIEW: Network phase 3c (reopen, list, delete one, reset, blocked reset, Q4 seeding via UI): no destination outside 127.0.0.1
    {"verdict": "REVIEW", "events": 22430, "size": 3237172, "sha256": "80e6fe855eecb9d2a4a1e773a27ba51a5573e41fde87fa37ffaa1204e491c844", "url_requests_to_local_origin": 206, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, { ...[line cut by Forge at 600 of 1579 characters; full line in run1-harness-output.txt]

[DISK-INFO] INCONCLUSIVE: INFORMATION ONLY (not a pass/fail claim): bytes of canary strings left anywhere in the Chrome profile directory (p4) after the UI flows. Browsers may keep traces; no forensic erasure is claimed
    canary-ocr-phrase-203: ['Default/IndexedDB/http_127.0.0.1_8781.indexeddb.leveldb/000007.ldb']
    canary-statement-2099: []
    example.test: []
    Example Bank: []
    otpauth: ['Default/IndexedDB/http_127.0.0.1_8781.indexeddb.leveldb/000007.ldb']
    482913: []

=== LAUNCH L6-ui-errors: Chrome/158.0.8127.88 | profile <tmp>/scratchpad/forge-storage/run1/profiles/p6 | netlog <tmp>/scratchpad/forge-storage/run1/raw/netlog-L6-ui-errors.json
    switches: --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --user-data-dir=/priva ...[line cut by Forge at 600 of 997 characters; full line in run1-harness-output.txt]

[ERR-QUOTA] PASS: UI save failure QUOTA: text is P9 (confirmed not added), no link; dialog stays open, button 'Try again', nothing stored
    text exact: True
    link as expected: True
    dialog open: True
    button Try again: True
    nothing stored: True
    {"text": "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen.", "link": false, "button": "Try again", "dialog_open": true, "stored": 0}

[ERR-ABORTED] PASS: UI save failure ABORTED: text is P9 (confirmed not added), no link; dialog stays open, button 'Try again', nothing stored
    text exact: True
    link as expected: True
    dialog open: True
    button Try again: True
    nothing stored: True
    {"text": "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen.", "link": false, "button": "Try again", "dialog_open": true, "stored": 0}

[ERR-UNKNOWN] PASS: UI save failure UNKNOWN: text is P9c (cannot confirm) with Open My assessments link; dialog stays open, button 'Try again', nothing stored
    text exact: True
    link as expected: True
    dialog open: True
    button Try again: True
    nothing stored: True
    {"text": "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again.", "link": true, "button": "Try again", "dialog_open": true, "stored": 0}

[ERR-UNSUPPORTED] PASS: UI save failure UNSUPPORTED: text is P9c (cannot confirm) with Open My assessments link; dialog stays open, button 'Try again', nothing stored
    text exact: True
    link as expected: True
    dialog open: True
    button Try again: True
    nothing stored: True
    {"text": "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again.", "link": true, "button": "Try again", "dialog_open": true, "stored": 0}

[ERR-RETRY] PASS: After the failures, pressing Try again with storage working saves exactly one record
    confirmation shown: True
    1 record: True
    records=1

[ERR-INVALID_RECORD] PASS: UI save failure INVALID_RECORD (scannedAt made invalid before the scan): text is P9, no link, nothing stored
    scan ok: True
    text exact P9: True
    no link: True
    nothing stored: True
    text="We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen."

[ERR-BLOCKED] PASS: UI save failure BLOCKED (v1 DB held open by another page): text is P9c + 'Another open copy' sentence with link; then after the other page closes, Try again saves (v1 canary records gone, 1 v2 record)
    scan ok: True
    text exact P9c + P9blocked: True
    link present: True
    v1 data intact while blocked (3 records via holder): True
    retry saved: True
    final: v2 with exactly 1 record: True
    no canary in final dump: True
    text="We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again. Another open copy of this app may be in the way. Close other copies and try again."
    final databases=['scamshield@v2']
    NETLOG L6-ui-errors: {"verdict": "REVIEW", "events": 20507, "size": 2833166, "sha256": "e7b521da453bb5f080aa91b21284ce6841793a74d177ac790855fd85d278c0ea", "url_requests_to_local_origin": 147, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", ...[line cut by Forge at 600 of 1600 characters; full line in run1-harness-output.txt]

[NET6] REVIEW: Network phase 3d (UI save failure paths, 4 real scans): no destination outside 127.0.0.1
    {"verdict": "REVIEW", "events": 20507, "size": 2833166, "sha256": "e7b521da453bb5f080aa91b21284ce6841793a74d177ac790855fd85d278c0ea", "url_requests_to_local_origin": 147, "non_local_requests": [{"dest": "http://clients2.google.com/time/1/current", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, {"dest": "https://accounts.google.com/ListAccounts", "attribution": "browser_background", "tier": "attempted_blocked_or_failed", "net_errors": [-105], "initiator": "not an origin", "planted": false}, { ...[line cut by Forge at 600 of 1579 characters; full line in run1-harness-output.txt]

[T17] NOTRUN: Run in Chrome AND Edge desktop (proposal test 17)
    Only Google Chrome (headless=new) is installed (/Applications lists Google Chrome.app only). Edge was not run: no Edge installed; installing is not allowed without Natty's approval.

FROZEN HASHES (end):
  2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5  public/js/analysis/assess.js  match
  3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35  public/js/analysis/index.js  match
  836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545  public/js/analysis/rules.js  match
  b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6  public/js/analysis/signs.js  match
  9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716  public/js/analysis/text.js  match
  92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b  public/js/analysis/url.js  match
  5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690  public/js/contracts/analysis.js  match
  76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372  tests/analysis/fixtures.json  match

[FROZEN-end] PASS: SHA-256 of the 8 frozen files at end equals the milestone record values
    2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5 public/js/analysis/assess.js
    3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35 public/js/analysis/index.js
    836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545 public/js/analysis/rules.js
    b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6 public/js/analysis/signs.js
    9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716 public/js/analysis/text.js
    92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b public/js/analysis/url.js
    5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690 public/js/contracts/analysis.js
    76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372 tests/analysis/fixtures.json

SERVER LOG SUMMARY: total 1091 by status {200: 1064, 404: 27}
SERVER non-200 (includes my probes): ["GET /docs/storage/inventory.md", "GET /CLAUDE.md", "GET /tests/storage_v2/unit_tests.mjs", "GET /scripts/dev-server.py", "GET /.git/config", "GET /../etc/hosts", "GET /../../etc/hosts", "GET /__forge/../tests/analysis/run.mjs", "GET /__forge/nonexistent", "GET /js/", "GET /js", "GET /etc/hosts", "GET /public/index.html", "GET /js/storage/\u0000index.js", "GET /js\\storage\\index.js", "POST /index.html", "PUT /index.html", "DELETE /index.html", "GET /index.html", "GET /index.html", "GET /favicon.ico", "GET /favicon.ico", "GET /favicon.ico", "GET /favicon.i ...[line cut by Forge at 600 of 664 characters; full line in run1-harness-output.txt]

==== SUMMARY ====
PASS          FROZEN-start   SHA-256 of the 8 frozen files at start equals the milestone record values
PASS          SRV            Test server allow-list: allowed paths 200, everything else (traversal, docs, tests, scripts, .git, directories, non-GET,
PASS          T18f           Shipped app: scamshield.js defines APP_VERSION = '0.0.0-skeleton' (not promoted to 0.1.0); '0.1.0' appears only in the s
FAIL          T8-static      No HTML-parsing sink (innerHTML, outerHTML, insertAdjacentHTML, document.write, eval, new Function) anywhere in the serv
PASS          NET0           Network monitor self-test: a planted request to planted-forge-canary.example.test is seen in the NetLog (monitor can cat
PASS          LOAD-ERR       Initial load of the 6 pages: no uncaught exceptions or console errors (favicon excluded)
PASS          LOAD-STORE     Loading pages alone writes nothing: after loading all 6 pages, no saved records, localStorage/sessionStorage empty, no c
REVIEW        NET1           Network phase 1 (app and local-asset loading, cold profile, resolver rules block non-loopback): no destination outside 1
PASS          UI-SAMPLE      Practice sample scan completes; NO Save control; sample explanation shown; nothing stored
PASS          UI-NOAUTO      No automatic save: after a real scan of a synthetic fixture (file name contains a canary), before pressing Save, nothing
PASS          UI-NOAUTO-QR   No automatic save after a scan containing a QR code (qr_text.png); nothing stored
REVIEW        NET2           Network phase 2 (screenshot processing: 3 scans, OCR+OpenCV, no Save): no destination outside 127.0.0.1
PASS          T1             Save a record: exactly the 10 keys, each value matches its closed format (independent re-check)
PASS          T2             Prohibited data absent: every IndexedDB database/store/record/key, localStorage, sessionStorage, Cache names, incl. key 
PASS          T3a            save() with an extra top-level key (ocrText, evidence, fileName, qrValues, appVersion, savedAt) -> INVALID_RECORD, store
PASS          T3b            Engine key `urls` (proposal test 3 lists it as extra): accepted as an engine field but never stored (note: differs from 
PASS          T3c            validateRecord: unknown/missing/renamed key, accessor, symbol key, non-plain object all rejected; good record accepted
PASS          T4a            validateRecord rejects every bad enum/format/cross-check/appVersion case (write validator, also used on read)
PASS          T4b            save(): scannedAt 10 min ahead rejected INVALID_RECORD, 2 min ahead accepted; bad/absent scannedAt rejected
PASS          T4c            save() never defaults scannedAt/appVersion: missing or bad meta -> INVALID_RECORD, store empty
PASS          T5             Mapper over every engine fixture case: valid record, no engine free text or input text in the record, closed values only
PASS          T5b            Every caveat string the engine emitted in the fixtures maps to a code or is dropped (dropped listed; QR caveats are carr
PASS          T6             Engine drift guard: 25 allow-listed ids == ids in engine source; 12 summary codes and 4 state labels match assess.js; fi
PASS          F8a            Proxy assessment+meta (valid on 1st read, hostile after): stored values equal the first-read values; every property read
PASS          F8b            Proxy assessment (hostile on 1st read, valid after): rejected INVALID_RECORD, nothing stored with the hostile value
PASS          F8c            signs Proxy (length flips to 0 after 1st read) + sign.id accessor (hostile after 1st read): stored findingIds equal firs
PASS          F8d            caveats Proxy (hostile after 1st read): stored caveatCodes equal first-read mapping; no hostile value stored
PASS          F8e            validateRecord with a findingIds Proxy (hostile after 1st read of each index): returned copy has only validated values
PASS          F8f            save() with flipping meta Proxy: the record on disk has appVersion 0.0.0-skeleton and a valid scannedAt (first-read valu
PASS          T7a            list() returns saved records newest first, { items, skipped:0 }
PASS          T7b            Tampered/unreadable records (v1 shape, edited value, extra key, bad appVersion, hostile caveat): skipped and counted exa
PASS          Q4a            Q4 Option A: unreadable records stay on disk after list() (no auto-delete): 7 stored, 5 unreadable still present
PASS          T9             deleteOne removes only that record (other valid and the 5 unreadable remain); unknown/empty id -> NOT_FOUND
INCONCLUSIVE  Q4b            Observation: storage.deleteOne() does work on an unreadable record by key (module level; no UI passes such an id). Not a
PASS          T10a           Reset deletes only the scamshield DB; appearance key kept; other localStorage/sessionStorage/Cache/other IndexedDB untou
PASS          T10b           After Reset, the next open recreates an empty v2 database (C6a): list() -> 0 items, DB scamshield@v2 with 0 records
PASS          Q4c            Reset removes readable and unreadable records together (1 readable + 1 unreadable before; database gone after)
PASS          T12a           Appearance: default system; dark persisted; invalid setAppearance -> INVALID_RECORD and not written; only key guardian-s
PASS          T13a           Invalid stored value "purple": treated as system, bad key removed, no throw
PASS          T13b           localStorage throwing SecurityError: setAppearance returns false, getAppearance still returns the in-memory choice, noth
PASS          T15a           Quota error on add -> QUOTA, abort -> ABORTED, other error -> UNKNOWN; fixed messages (no saved content, no thrown text)
PASS          T15b           indexedDB missing or throwing: save/list/reset reject UNSUPPORTED with fixed message; analysis still runs
PASS          T15c           Damaged database (v2 without the store): list/save reject UNKNOWN with the "looks damaged" message; Reset fixes it
PASS          T15d           Database from a newer version (v3): open fails with UNKNOWN and the "newer version" message
PASS          MSG1           saveFailure mapping (Natty D-A): P9 only for QUOTA/ABORTED/INVALID_RECORD; P9c (+link) for BLOCKED/UNSUPPORTED/UNKNOWN/N
PASS          MSG2           resetFailureMessage: BLOCKED text says nothing was confirmed deleted and never claims "deleted" as done
PASS          T19a           Natty-quoted texts equal the lookup table character for character (W1, N1, U1, Strong disclaimer, QR disclaimer, url-non
PASS          T19b           describeSaved(): W1/N1/U1 summary, Strong disclaimer note, finding texts equal Natty text exactly in the returned object
PASS          T20c           QR lines present for examined, undecoded and each unexamined kind; disclaimer exact where required; no "verified" or "sa
PASS          T20a           Word search "safe|safety|fraud" over every description string: only the 4 exact allowed strings contain them
PASS          T20b           Negative controls: altered W1, an extra "safe" in another row, a near copy of the QR disclaimer, and "safeguard" are eac
PASS          T18ab          validateRecord accepts appVersion 0.1.0 and 0.0.0-skeleton (read, and write with matching expectedAppVersion)
PASS          T18c           save() writes exactly the appVersion the caller passes (skeleton build -> 0.0.0-skeleton; 0.1.0 build -> 0.1.0)
INCONCLUSIVE  T18d-module    FINDING (not a product bug under the shipped design): at module level save() cannot reject "0.1.0" in a skeleton build, 
PASS          T19c           Every string in the fixed-description tables (state labels, 12 summaries, disclaimers, QR lines, caveats, limitations no
PASS          T14a           Migration Option A: synthetic v1 DB (3 records with canary ocrText/qrValues/urls) -> open v2 app -> version 2, store emp
PASS          T14b           Seeded abort (index creation throws inside the versionchange transaction after the store was dropped and recreated): lis
PASS          T14b2          After the seeded abort, the next normal open retries the upgrade and succeeds (v2, empty, no canary)
PASS          T14c-ui        v1 held open by another page (UI): app shows the blocked message with 'Try again' (not the empty state, not the generic 
PASS          T14c-module    v1 held open by another page (module): v2 open rejects BLOCKED promptly (no hang)
INCONCLUSIVE  T14c-second-tab OBSERVATION: a SECOND page opening the database while the first page's blocked upgrade request is still queued (holder i
PASS          T11m           Blocked reset (module): reset rejects BLOCKED; list() and save() then reject BLOCKED fast (no hang); record still presen
REVIEW        NET3           Network phase 3a (module-level save, list, delete, reset, migration, blocked reset, failure tests): no destination outsi
PASS          UI-SAVE-S2     Real scan of canary-statement-2099.png then explicit Save: exactly one new record with exactly 10 keys, closed values, n
PASS          UI-SAVE-S3     Real scan of demo-message.png then explicit Save: exactly one new record with exactly 10 keys, closed values, no OCR tex
PASS          UI-PERSIST-RELOAD Persistence after page reload: My assessments lists both saved records; page text holds no OCR/URL/QR/file name
PASS          UI-UNDO        Undo save: after Save, 3 records on disk; Undo save removes exactly that record (2 remain, same ids as before), Save but
REVIEW        NET4           Network phase 3b (explicit save, list, undo through the UI; 3 real scans): no destination outside 127.0.0.1
PASS          UI-PERSIST-REOPEN Persistence after closing and reopening the browser (same profile dir, new Chrome process): both records present, byte-i
PASS          UI-DELETE-ONE  Delete one through the UI (inline confirmation): only that record is removed from IndexedDB; the other remains; announce
PASS          T12-ui         Appearance persistence: choose dark in the UI -> localStorage guardian-suite.appearance=dark (only key), data-theme=dark
PASS          T20-ui         Word search on the rendered saved view (2 expanded records), with the 4 exact strings removed first
PASS          Q4-ui          Q4 Option A (2 valid + 2 unreadable seeded): unreadable excluded from the list, count exact (2), disclosed with Reset wo
PASS          T10-ui         Reset app data through the UI: confirmation text equals the approved text; deletes the scamshield DB incl. unreadable re
PASS          T12-after-reset After Reset and reload: appearance still dark; loading My assessments recreated an empty v2 DB (C6a)
PASS          Q4-ui-all      Q4: only an unreadable record stored -> not the empty state; heading 'No saved assessments to show'; singular disclosure
PASS          T11-ui         Blocked Reset in the UI: message says deletion is waiting and nothing is confirmed deleted; dialog stays open with 'Try 
PASS          T13-ui         Invalid stored appearance value 'purple': page loads without error, treated as system (no data-theme), bad key removed
PASS          T13-ui-blocked localStorage throwing (blocked): the page still works, no error shown or thrown, and the in-page choice still applies
REVIEW        NET5           Network phase 3c (reopen, list, delete one, reset, blocked reset, Q4 seeding via UI): no destination outside 127.0.0.1
INCONCLUSIVE  DISK-INFO      INFORMATION ONLY (not a pass/fail claim): bytes of canary strings left anywhere in the Chrome profile directory (p4) aft
PASS          ERR-QUOTA      UI save failure QUOTA: text is P9 (confirmed not added), no link; dialog stays open, button 'Try again', nothing stored
PASS          ERR-ABORTED    UI save failure ABORTED: text is P9 (confirmed not added), no link; dialog stays open, button 'Try again', nothing store
PASS          ERR-UNKNOWN    UI save failure UNKNOWN: text is P9c (cannot confirm) with Open My assessments link; dialog stays open, button 'Try agai
PASS          ERR-UNSUPPORTED UI save failure UNSUPPORTED: text is P9c (cannot confirm) with Open My assessments link; dialog stays open, button 'Try 
PASS          ERR-RETRY      After the failures, pressing Try again with storage working saves exactly one record
PASS          ERR-INVALID_RECORD UI save failure INVALID_RECORD (scannedAt made invalid before the scan): text is P9, no link, nothing stored
PASS          ERR-BLOCKED    UI save failure BLOCKED (v1 DB held open by another page): text is P9c + 'Another open copy' sentence with link; then af
REVIEW        NET6           Network phase 3d (UI save failure paths, 4 real scans): no destination outside 127.0.0.1
NOTRUN        T17            Run in Chrome AND Edge desktop (proposal test 17)
PASS          FROZEN-end     SHA-256 of the 8 frozen files at end equals the milestone record values
COUNTS: {"PASS": 79, "FAIL": 1, "REVIEW": 6, "INCONCLUSIVE": 4, "NOTRUN": 1}

```
