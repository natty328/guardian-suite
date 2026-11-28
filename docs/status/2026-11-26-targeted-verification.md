# Targeted verification, 2026-11-26
Status (as emitted; nothing rounded up):
- **Combined harness, corrected cases (run A): 34 PASS, 0 other** (storage messages P14/P14b/P9, P5 inside the save flow, P9b, P4c, unit MSG1/MSG2, frozen rows).
- **Targeted harness (run B): 91 PASS, 1 FAIL, 1 REVIEW, 2 INCONCLUSIVE.** The FAIL (`SWEEP-STATIC`) was a defect in my own assertion; corrected and rerun alone (run C): PASS. REVIEW = `P14X-USER-PATHS` (behaviour recorded for a decision). The 2 INCONCLUSIVE are the pre-existing documented module-level observations (`Q4b`, `T18d-module`).
- **axe-core 4.14.1, automated only: 0 violations and 0 "incomplete" in 40 page/state/theme runs (7 pages, 8 key states, light and dark).** This is **not accessibility clearance**. **Screen-reader and manual keyboard verification remain NOTRUN: accessibility verification is INCOMPLETE.**
- **Legacy tier-1 and OpenCV smoke cases after the worker-path change:** the path itself works (`PRECOND`, `A01`, `A09`, `A13`, `C08`, `C11`, `C17`, `D01`, smoke `P1`, `C1`, `C6c-validation`, `C6c-concurrent` PASS; preflight handshake with the real and the substitute worker PASS). **But 3 FAIL + 9 INCONCLUSIVE + 1 FAIL in the rerun/smoke come from these old harnesses no longer matching the current app (OCR now in the same call, old element ids, step-label location). Not path errors; not fixed (section 6, D-3).**
- **`storage_v2_runtime_check.py` affected cases** (`T14c-ui`, `T11-ui`, `ERR-BLOCKED`) PASS with the corrected strings; the same run reports `T8-static` **FAIL** (substring search also matches comments; section 6, D-4) and 3 `NET*` REVIEW (browser-background lookups only).
- **Header route coverage (`header_coverage_check.py`, docstring corrected, rerun once): REVIEW** (the 3 documented known gaps only), exit 1.
- **NOT RUN, by instruction:** C2 application network rerun (`privacy_network_check.py --mode app`). No privacy or "stays on device" claim follows from this file. **No product code (`public/**`, `netlify.toml`), git state or dependency was changed.** Frozen files: 8 of 8 identical at start and end.

**Forge cannot verify its own test code.** `tests/targeted_verification.py` (new) and my edits to the other test files are evidence about the app, not proof that the tests are right; they have had no independent review.

## 1. Environment, fixed points, hashes
- macOS 26.3 (Darwin 25.3.0), Python 3.14.6 standard library only (`python3 -I`), **Google Chrome 158.0.8127.89** headless (`--headless=new`), each launch a new profile (cold cache), loopback only (`--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`, no proxy), NetLog on. Machine online. Natty's own Chrome was not touched. Git HEAD `8b951a6` plus Natty's uncommitted work tree (nothing committed by Forge).
- Ports used: 8791 (+ server B 8792, loopback, "controlled destination", got **0** requests), 8793 (tier1), 8794 (smoke), 8781 (storage runtime). **8782 not used.** Profiles/work dirs: `scratchpad/forge-targeted/{runA,runB,runC,t1pre,t1,t1b,smoke,sv2}/`.
- Synthetic fixtures only (`tests/fixtures/*`, `public/samples/demo-message.png`, `example.test`).
- Product files under test (sha256, recorded after the runs, `…-raw/product-hashes.txt`): `public/js/ui/copy.js` `6c7c2a4c…651fbd`, `messages.js` `aa48259a…3304cb1`, `assessments.js` `b09210ef…7b75`, `ui/render.js` `ba0a130a…73da`, `scamshield.js` `7c81c0c6…6feb`, `storage/index.js` `8b5a34ec…f27c`, `storage/db.js` `a632e721…2fe776`, `workers/opencv/opencv-worker.js` `12cf9f88…e87f`, **`netlify.toml` `2821c17ed8e886056ee5705fcd0ed5e659dbc9eb8722361749a88f41a6dc1d4a`**. The 2026-11-25 evidence quoted `netlify.toml` `cebe9a2e…a564` (see D-6).
- axe-core: `tests/vendor/axe-core/4.14.1/axe.min.js` sha256 `29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c` equals the entry in the folder's `SHA256SUMS.txt` **and** equals the sha256 of `package/axe.min.js` extracted from the vendored tarball (`tar -xzOf … | shasum`: `29348999…d95c`); tarball sha256 `e6b0ce02…139745` equals the value in `knowledge/forge/sources.md`. Harness `AXE-SOURCE` PASS.
- **Frozen files** (start `frozen-start.txt` 2026-11-26T05:57:39Z; end `frozen-end.txt` 2026-11-26T06:22:39Z; also rows `FROZEN-start/-end` in each harness run, PASS): `diff` of start and end: `IDENTICAL`.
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
- Test files (final sha256, `…-raw/harness-hashes-final.txt`): `combined_verification_2.py` `6343972c…270a` (run A; the same file was imported by runs B and C), `targeted_verification.py` `1c471aaf…ea11` (run C; run B used the earlier version, hash in `runB-harness-hashes.txt`), `storage_v2_runtime_check.py` `dd648b3d…903ef4e0`, `opencv_local_smoke.py` `9d7033cf…0185edcc`, `header_coverage_check.py` `5dad29c7…5b`, `tier1_verification.py` `4d585a05…1d4a`, `storage_v2/unit_tests.mjs` `8e92a296…07d`, `privacy_network_check.py` `6dacf7fb…2262` (unchanged, not run).
- Reuse: everything in [combined-verification-2](2026-11-25-combined-verification-2.md) that is not named below is **not repeated here and not re-confirmed**. The product files listed above were modified after that run (file times 00:37 to 00:41 local on 2026-11-26), so the reused rows describe an earlier state of those files.

## 2. Results table
Legend: PASS, FAIL, REVIEW (needs a human decision), INCONCLUSIVE, NOTRUN. Raw output: `2026-11-26-targeted-verification-raw/`.

| # | Item | Result | Section |
|---|---|---|---|
| 1 | P14-A-DIALOG (confirmed pending Reset, this tab: exact P14 in the Reset dialog) | PASS | 3.1 |
| 1 | P14-A-MYASSESSMENTS (exact P14 on My assessments while pending; **synthetic `pageshow` event** triggers the reload) | PASS (with limitation) | 3.1 |
| 1 | P14X-USER-PATHS (what a person can reach while pending) | **REVIEW** | 3.1 |
| 1 | P14-A-RECOVER, P14-A-RECOVER-DIALOG | PASS, PASS | 3.1 |
| 1 | P14b-OPEN-BLOCKED (blocked access without a pending Reset: exact P14b, first and queued second tab) | PASS | 3.1 |
| 1 | P14b-RECOVER | PASS | 3.1 |
| 1 | P14-B2-NEWTAB-QUEUED-RESET (new tab while a closed tab's Reset is queued) | PASS (P14b shown) | 3.1 |
| 1 | P9-MAP, P9-E2E-QUOTA/ABORTED/UNKNOWN/UNSUPPORTED/BLOCKED (revised mapping) | PASS (all) | 3.2 |
| 1 | P9-BLOCKED-FOLLOW (rewritten: new tab shows P14b, not P14; no link in the failed-save box) | PASS | 3.2 |
| 1 | P9-RECOVER-BLOCKED/-QUOTA/-ABORTED/-UNKNOWN/-UNSUPPORTED, P9-DUP (artificial) | PASS (all) | 3.2 |
| 1 | P9b-MESSAGE, P9b-ANALYSIS, P4c, P4c-RECOVER | PASS (all) | 3.3 |
| 1 | UNIT-T15a-d, UNIT-MSG1, UNIT-MSG2 (corrected assertions) | PASS (all) | 3.2, 5 |
| 1 | SWEEP-STATIC: first attempt (run B) | **FAIL** (my assertion defect) | 3.4 |
| 1 | SWEEP-STATIC: corrected, run C | PASS | 3.4 |
| 1 | SWEEP-RUNTIME ("deletion waiting" text without a pending deletion) | PASS | 3.4 |
| 1 | STORE-groupA 11 PASS; groupB 10 PASS + 1 INCONCLUSIVE (`Q4b`); groupC 6 PASS; groupD 7 PASS + 1 INCONCLUSIVE (`T18d-module`); groupF8 6 PASS | as emitted | 3.5 |
| 1 | STORE-FLOW (scan, Save x2, reload, delete-one, Reset to baseline) | PASS | 3.5 |
| 2 | P5-CONFIRMED-SAVE, P5-FAILED-UNDO, P5-CONFIRMED-UNDO, P5-PRACTICE | PASS (all) | 3.6 |
| 2 | P5-after-save in the combined harness (rewritten) and W-SAVE-FLOW | PASS, PASS | 3.6 |
| 3 | AXE-SOURCE, AXE-CONTROL (planted faults caught) | PASS, PASS | 4 |
| 3 | AXE on 7 pages x light/dark (initial state) and 8 key states x light/dark = 40 runs | 40 x PASS = **0 violations** (automated only) | 4 |
| 3 | Screen reader, manual keyboard, other assistive tech | **NOTRUN** (accessibility verification INCOMPLETE) | 4 |
| 4 | Tier-1 preflight (JS syntax + real/substitute worker handshake at the new path) | PASS (exit 0) | 6 |
| 4 | Tier-1 `T1-A01`, `A09`, `A13`, `C08`, `D01`, `PRECOND`, `C11`, `C17` | PASS | 6 |
| 4 | Tier-1 `T1-A02`, `T1-C12`, `T1-C18` | **FAIL** (stale harness, not path) | 6 |
| 4 | Tier-1 `T1-NEW5`, `C07`, `C09`, `C13`, `C15`, `C16` | INCONCLUSIVE (stale harness) | 6 |
| 4 | OpenCV smoke `P1`, `C1`, `C6c-validation`, `C6c-concurrent` | PASS | 6 |
| 4 | OpenCV smoke `C2`, `C6c-exception` | INCONCLUSIVE | 6 |
| 4 | OpenCV smoke `C7a` | **FAIL** (stale harness) | 6 |
| 4 | `storage_v2_runtime_check.py`: `T14c-ui`, `T11-ui`, `ERR-BLOCKED` (corrected strings) | PASS, PASS, PASS | 5 |
| 4 | `storage_v2_runtime_check.py`: `T8-static` (not an affected case; run because the harness runs it) | **FAIL** (comments only; D-4) | 6 |
| 5 | `header_coverage_check.py` rerun once | **REVIEW** (known gaps only) | 7 |
| - | C2 application network rerun | **NOTRUN (by instruction)** | - |
| - | NetLog of each launch (simple classifier, not the C2 harness) | TARGETED REVIEW; LB REVIEW; NET4/5/6 REVIEW; browser_background lookups only, all failed (`-105`), no TCP/send | 8 |

## 3. Items 1 to 3
### 3.1 P14 and P14b (Natty's points 1 to 4)
Method: `tests/combined_verification_2.py` group `LB-p14` (rewritten, see section 5), `LB-p9`. A "blocking copy" is a second tab that opens the database (`holdOpen 2`, or a v1 database via `seedV1`) and ignores `versionchange`.
```
python3 -I tests/combined_verification_2.py "$CH" $S/runA docs/status/2026-11-26-targeted-verification-raw/runA --port 8791 --only LB,UNIT --lb-only LB-save-flow,LB-p9,LB-p4c,LB-p9b,LB-p14      (run A, 2026-11-26T06:03:10Z to 06:04:18Z)
python3 -I tests/targeted_verification.py "$CH" $S/runB docs/status/2026-11-26-targeted-verification-raw/runB --port 8791                                             (run B, 06:06:10Z to 06:07:36Z; run P14X is in this file)
```
Verbatim from run A (`runA.out`):
```
[P14-A-DIALOG] PASS: Confirmed pending Reset (this tab; another copy holds the database): the Reset dialog shows exactly P14 (conditional marker), buttons Try again / Close, dialog stays open, isResetPending() true. ...
    dialog message (verbatim): "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes."
    marker=conditional-d4 buttons='Try again'/'Close' open=True; isResetPending()=True
    contrast P14 in dialog (light, dark): [16.4, 14.7]
[P14-A-MYASSESSMENTS] PASS: ... (SYNTHETIC pageshow(persisted) event used to trigger the app's own reload path ...)
    after closing the dialog (before any re-read): {'rows': 1, 'p14': True, 'errorBox': False}
    after synthetic pageshow: text="Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes." marker=conditional-d4 buttons=['Try again'] empty-state=False ...
    contrast P14 on the page (light, dark): [6.93, 8.97]
[P14-A-RECOVER] PASS: ... heading='No saved assessments yet'  databases=['scamshield@v2']  isResetPending()=False
[P14-A-RECOVER-DIALOG] PASS: ... heading='No saved assessments yet'  status lines=['Saved scan data was deleted. Your appearance setting was kept.']
[P14b-OPEN-BLOCKED] PASS: ...
    tab 1 after 0.51 s: 'Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again.'
    tab 2 after 5.1 s: 'Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again.'
    markers=conditional-d4/conditional-d4 buttons=['Try again']/['Try again'] ...  P14 text absent in both tabs: [True, True]; no deletion/removal wording: [True, True]
    contrast P14b (light, dark): [6.93, 8.97]
[P14b-RECOVER] PASS: ... headings=['No saved assessments yet', 'No saved assessments yet']  databases=['scamshield@v2']
[P14-B2-NEWTAB-QUEUED-RESET] PASS: ... shown after 5.09 s: 'Another open Guardian Suite tab or window may be preventing your saved assessments from opening. ...'  equals P14b: True; equals P14: False  after release and Try again: 'No saved assessments yet'
```
Run B, `P14X-USER-PATHS` (REVIEW):
```
(1) {'visible P14 elements after closing the dialog': [], 'rows': 1}
(2) {'failure text': "We couldn't delete that. Try again.", 'rows': 1, 'visible P14 elements': []}
(3) {'text after a real reload of the same tab': 'Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again.', 'seconds': 5.13, 'equals P14b': True, 'equals P14': False}
```
- **Observed.** (a) A confirmed pending Reset (this tab) shows P14 in the Reset dialog, exact text, conditional marker, Try again / Close. (b) Blocked access with no pending Reset (a v1 copy holding the database, first tab and queued second tab) shows P14b, exact, never P14; second tab after about 5.1 s (open timeout), first tab after 0.5 s. (c) Closing the blocking tab: Try again recovers in every case tried (page Try again after a pending Reset; the dialog's Try again; both P14b tabs; the new tab after a closed tab's queued Reset). (d) P14 is visible on My assessments only after the list is read again: in my run that was triggered by a **synthetic** `pageshow(persisted=true)` dispatch, which calls the app's own handler; after closing the blocked dialog the old list stays on screen with no P14 (`P14X (1)`); an inline Delete during the pending Reset fails with the delete-failed text (`(2)`); a **real reload of the same tab** shows **P14b**, not P14 (`(3)`), because the in-memory "pending" flag is lost while the browser still has the delete queued. (e) `body.textContent` still contains the P14 text after the dialog is closed (`'p14': True` in `after_close`) because the closed dialog's hidden message element keeps it; no visible P14 element exists then (`P14X (1)`).
- **Interpretation.** The narrowed condition works as the owner described it for "this tab". The remaining question is the user-reachable trigger for P14 on the My assessments page itself (only a back/forward-cache restore reaches it in my tests); that is a decision for Natty / Wren / Sage, not a test failure. A real bfcache restore was not produced.
- **Unresolved.** Real bfcache restore; Firefox/Safari; whether another tab's Reset (not this tab) should ever show P14 (the app cannot know).

### 3.2 Save failure mapping and unit assertions
Run A: `P9-MAP` PASS (every code vs the approved strings: QUOTA, ABORTED, INVALID_RECORD -> P9 no link; **BLOCKED -> P9 + P9blocked in one paragraph, no link (`offers Open My assessments link=False`)**; UNSUPPORTED, UNKNOWN, NOT_FOUND, missing, other -> P9c with link). `P9-E2E-BLOCKED` verbatim:
```
shown: "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen. Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again."
parts (text, marker): [[P9, 'approved-d4'], [P9blocked, 'conditional-d4']]   link: None   buttons: confirm='Try again' cancel='Cancel'; dialog open=True; result on screen=True
rendered contrast (light, dark): {'base': [6.93, 8.97], 'blocked': [6.93, 8.97]}
storage after the failure: {'v1 holder count': {'version': 1, 'count': 3, 'indexes': ['savedAt']}, ...}
```
`P9-BLOCKED-FOLLOW` (rewritten, PASS): new tab while the other copy is open shows P14b after 5.1 s, equals P14b True, equals P14 False, no list, failed-save box had no link. `UNIT-MSG1` and `UNIT-MSG2` (corrected) PASS: `UNIT-T15a-d` PASS. Persistence after recovery: `P9-RECOVER-*` all PASS (Try again saves exactly once, records 1).
- **Unresolved.** The injected faults approximate real browser errors (quota errors thrown synchronously). `P9-DUP` uses an artificial fault, as before.

### 3.3 Other storage messages keep their conditions (point 5)
`P9b-MESSAGE` PASS (`indexedDB` access throws `SecurityError`: exactly P9b, conditional marker, Try again, not the empty state, no deletion wording), `P9b-ANALYSIS` PASS (scan still completes; Save shows P9c, result stays), `P4c` and `P4c-RECOVER` PASS, `ERR-UNKNOWN`/`ERR-UNSUPPORTED` (P9c + link) and `ERR-QUOTA`/`ERR-ABORTED`/`ERR-INVALID_RECORD` (P9) PASS in `sv2.out`. **Not tested in the UI:** a load error with an UNKNOWN code (damaged or newer database) reaching `renderLoadError`; only the module-level messages (`UNIT-T15c`, `T15d`) were run.

### 3.4 "Deletion waiting" text without a pending deletion (point 6)
- `SWEEP-STATIC` (run B) **FAIL**, as emitted: `matches: {"Deletion is waiting": ["js/ui/copy.js"], "waiting for other open copies": ["js/ui/copy.js"], "until deletion finishes": ["js/ui/copy.js"], "resetBlocked": ["js/ui/copy.js", "js/ui/messages.js"]}`. **Cause: my assertion.** The two `resetBlocked` hits are comments (`copy.js:120 // resetBlocked removed 2026-11-26 ...`, `messages.js:55 // ... replaces the older A.resetBlocked text`); no code defines or uses the key. **Old assertion:** the substring `resetBlocked` must not occur in any `public/` text file. **New assertion:** no code (text before `//`) matches `resetBlocked\s*:`, `.resetBlocked` or `['resetBlocked']`; the `Another open copy` and P14-fragment checks are unchanged. Not a loosening of a privacy check (the P14 location check is unchanged). The new regex was exercised on four synthetic lines (matches `resetBlocked: 'x'`, `A.resetBlocked`, `X['resetBlocked']`; ignores `// resetBlocked removed`). Run C (this one check group only, 2026-11-26 `runC-started.txt`):
```
[SWEEP-STATIC] PASS: ... matches: {"Deletion is waiting": ["js/ui/copy.js"], "waiting for other open copies": ["js/ui/copy.js"], "until deletion finishes": ["js/ui/copy.js"]}
[SWEEP-RUNTIME] PASS: ... no page at load shows it: True / blocked Save does not show it: True / blocked open does not show it (and shows P14b): True / control finds P14 with a pending Reset: True
```
- **Observed.** The wording is present only in `copy.js`; none of the 7 pages shows it at load; it is absent from the blocked-Save state and the blocked-open My assessments state; the same search finds it when a Reset is pending in this tab (control).
- **Limit.** Visible-text search by fragments; not exhaustive over every possible state.

### 3.5 Persistence, delete-one and Reset unchanged (point 5)
Run B: unit groups A, B, C, D, F8 against the real app modules: `{"PASS": 11}`, `{"PASS": 10, "INCONCLUSIVE": 1}`, `{"PASS": 6}`, `{"PASS": 7, "INCONCLUSIVE": 1}`, `{"PASS": 6}`. The two INCONCLUSIVE are `Q4b` ("Observation: storage.deleteOne() does work on an unreadable record by key (module level; no UI passes such an id)") and `T18d-module` ("FINDING (not a product bug under the shipped design) ..."), both documented before. `STORE-FLOW` PASS: 2 scans saved with distinct ids, list shows the same 2 ids, delete-one leaves exactly the other id (UI and database) and it survives a reload, Reset shows the empty state and the line `Saved scan data was deleted. Your appearance setting was kept.`, `databases` equal to the baseline. `storage_v2_runtime_check.py` (section 5): `UI-SAVE-S2/S3`, `UI-PERSIST-RELOAD`, `UI-PERSIST-REOPEN`, `UI-UNDO`, `UI-DELETE-ONE`, `T10-ui`, `T12-*`, `T13-*`, `Q4-ui*`, `T20-ui` PASS. The unit groups ran in 0.0 to 0.1 s each; I did not independently confirm that is plausible beyond the row counts.

### 3.6 P5
Run B, run with `FAULT_JS` (an injected rejected delete):
```
[P5-CONFIRMED-SAVE] PASS: P5 visible before Save; hidden after a confirmed successful Save (P4 shown, record stored)
[P5-FAILED-UNDO] PASS: ... P4c visible True; P5 still not visible True; confirmation still shown True; record still stored True
    P5 elements: [{'tag': 'p', ..., 'marker': 'approved-d4', 'vis': False, ...}]    records: 1
[P5-CONFIRMED-UNDO] PASS: ... P4b visible True; P5 visible again True; P5 above the actions True; record removed True; contrast ok True (both appearances); round 2: saved/hidden after Save/restored after Undo all True; no violations True
[P5-PRACTICE] PASS: ... no P5 element: True; no Save button: True      (P5 elements: [])
```
Run A: `W-SAVE-FLOW` PASS; `P5-after-save` (rewritten, was REVIEW) PASS.
- **Observed.** The P5 element exists but is not visible after a confirmed save and after a failed Undo (P4c); it is visible again, above the actions, after a confirmed Undo; the practice result has no P5 element at all. **Interpretation.** Matches Natty's rule for the cases tried. **Not tested:** an "uncertain" Undo other than the injected delete rejection (no natural path was found, as in `P9`).

## 4. axe-core 4.14.1 (item 3), AUTOMATED ONLY
Method: the harness reads `tests/vendor/axe-core/4.14.1/axe.min.js` from disk (hash checked first), evaluates it in the already loaded page with CDP `Runtime.evaluate`, then runs `axe.run(document, {resultTypes:['violations','incomplete']})` with the **default rule set** (axe 4.14.1, 105 rules) after setting `data-theme` light, then dark (the attribute the app's own appearance code sets). Not added to `public/`, not served (server probes below), no network. Page CSP is the real header set from `netlify.toml` under my local model. The 404 page is the body of `public/404.html` returned with **no headers** (my model's reading of F2), so its CSP state is not the hosted one.
```
python3 -I tests/targeted_verification.py "$CH" $S/runB docs/status/2026-11-26-targeted-verification-raw/runB --port 8791      (same run B; groups P5,SWEEP,P14X,STORAGE,AXE)
```
Output (`runB.out`, `runB/axe-results.json` holds every run):
```
[AXE-SOURCE] PASS: sha256 of the file read: 29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c  SHA256SUMS.txt entry: 29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c
[AXE-CONTROL] PASS: ... axe 4.14.1 violation ids: ['button-name', 'image-alt', 'label', 'landmark-one-main', 'link-name', 'page-has-heading-one', 'region']
==== AXE SUMMARY: 40 page-state-theme runs; 0 violation entries; version 4.14.1; 105 rules ====
RUN /index.html              initial                                                      light violations=0 incomplete=0 passes=41 inapplicable=49   (dark identical)
RUN /scamshield.html         initial / preview (image chosen, before Check) / results / Save dialog open / Save dialog with P9 error / saved confirmation (P4)   each light and dark: violations=0 incomplete=0
RUN /assessments.html        initial / list with 2 records and the unreadable-items notice (P13) / row detail expanded / inline delete confirmation open / Reset dialog open / Reset dialog with P14 (blocked, pending Reset) / My assessments with P14 (synthetic pageshow) / with P14b / with P9b   each light and dark: violations=0 incomplete=0
RUN /resources.html, /about.html, /how-it-works.html, /definitely-missing-page (the 404 body)   initial, light and dark: violations=0 incomplete=0
SRV-PROBES: GET /tests/vendor/axe-core/4.14.1/axe.min.js -> 404; GET /vendor/axe.min.js -> 404; GET /tests/targeted_verification.py -> 404; GET /.DS_Store -> 404; foreign Host -> 404
```
- **Violations by rule and impact: none (0).** "Incomplete" (needs-review) results: none (0). The control proves the same injection can report violations: planted faults were reported as `image-alt`, `button-name`, `link-name`, `label` (+ 3 page-structure rules for the bare test page).
- **What this does and does not show.** It shows that axe-core's default rules found nothing on those 40 renderings. It is **not** an accessibility clearance: automated tools cover only a part of WCAG; the **screen-reader checks (who, which reader/browser/OS) and the manual keyboard pass are NOTRUN**, so **accessibility verification is INCOMPLETE**. Not tested: other viewport widths and zoom in this batch, reduced motion, forced-colors, practice-example and QR result states, error states other than the ones listed, print.
- Note: my "requests whose path mentions axe" line in `runB.out` also lists `relaxedsimd` OpenCV/OCR files by substring; the only real axe paths requested from the server are the two deliberate 404 probes above.

## 5. Test-reference and assertion corrections (old and new)
Diff of everything below: `…-raw/test-edits.diff`. All edits are in test files; no product file changed. Where I changed an assertion, the acceptance criterion is not weakened (these encode Natty's 2026-11-26 wording decisions).

| File / check | Old | New | Reason |
|---|---|---|---|
| `storage_v2/unit_tests.mjs` **MSG1** | BLOCKED text == P9c + P9blocked | `map.BLOCKED === 'P9'`, BLOCKED text == P9 + " " + P9blocked, `saveFailure('BLOCKED').notConfirmed === false`, `saveFailure('UNKNOWN').notConfirmed === true` | revised mapping (BLOCKED never starts a transaction) |
| `unit_tests.mjs` **MSG2** | `/Nothing has been confirmed deleted yet/.test(rf.BLOCKED)` | `rf.BLOCKED === P14` (exact) `&& !/was deleted/i` `&& UNSUPPORTED/ABORTED texts unchanged` | P14 replaced the older blocked-Reset text; stricter (exact match) |
| `combined_verification_2.py` P9-MAP / P9-E2E BLOCKED / `fault_case` contrast | BLOCKED = P9c + P9blocked with link | BLOCKED = P9 + P9blocked, no link; `P14b` added to the expected-wording table | same |
| `combined_verification_2.py` **P9-BLOCKED-FOLLOW** | REVIEW row (new tab showed P14 for a blocked open) | PASS/FAIL: new tab must equal P14b, not P14; no link in the failed-save box | owner decision (P14 only for an established pending Reset) |
| `combined_verification_2.py` **P14-A** (was FAIL) | expected the superseded `A.resetBlocked` text; row FAIL against P14 | `P14-A-DIALOG`, `-MYASSESSMENTS`, `-RECOVER`, `-RECOVER-DIALOG` expect P14 (exact) | same |
| `combined_verification_2.py` **P14-B** | load-blocked open after a closed tab's Reset expected P14 | `P14b-OPEN-BLOCKED`, `P14b-RECOVER`, `P14-B2-NEWTAB-QUEUED-RESET` expect P14b | same |
| `combined_verification_2.py` **P5-after-save** | REVIEW (records that P5 stays visible after Save) | PASS/FAIL: not visible after Save, visible after Undo, none on practice | owner decision |
| `storage_v2_runtime_check.py` **T14c-ui** | `"Deletion is still waiting for other open copies of this app" in text` | exact P14b in text and `"Deletion is" not in text` | v1 holder = blocked access, no pending Reset |
| `storage_v2_runtime_check.py` **T11-ui** | exact `"Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet."` | exact P14 | P14 in the Reset dialog |
| `storage_v2_runtime_check.py` **ERR-BLOCKED** | `P9c + " " + "Another open copy of this app may be in the way..."`, link present | `P9 + " " + P9blocked` (current wording), no link | revised mapping and wording |
| `combined_verification.py` **B-D1-OPEN-TIMEOUT** | `"Deletion is still waiting ... Saved assessments can't be shown until it finishes."` | P14b exact | same as T14c-ui. **Edited but not run** (the file is the earlier combined harness; `LB-p14` runs the same condition). |
| `tier1_verification.py`, `opencv_local_smoke.py` worker path | edited 2026-11-25: `/js/extraction/opencv-worker.js` -> `/workers/opencv/opencv-worker.js` | unchanged this batch | path only |
| `targeted_verification.py` `SWEEP-STATIC` | substring `resetBlocked` | code-only regex (section 3.4) | my defect, run B FAIL |
| `header_coverage_check.py` docstring | "the spec's step 6 still names the old /vendor/tesseract/worker.min.js path; the reconciled layout is used here" | "the OCR worker is at /workers/tesseract/worker.min.js; the spec was reconciled to this path on 2026-11-25, step 6 included" | stale; confirmed in `headers-spec.md` line 374 |
| `opencv_local_smoke.py`, `storage_v2_runtime_check.py` | no filter | added `--only=` (smoke) and `--sections=` (storage runtime) so only the affected cases run; absent = unchanged full batch | scope control |

`storage_v2_runtime_check.py` run (`sv2.out`, command `python3 -I tests/storage_v2_runtime_check.py "$CH" $S/sv2 8781 --sections=MIGRATION,MAIN,ERRORS`, 2026-11-26): `COUNTS: {"PASS": 32, "FAIL": 1, "REVIEW": 3, "INCONCLUSIVE": 1}`. Rows for the corrected checks:
```
PASS  T14c-ui    v1 held open by another page (UI): app shows the blocked message with 'Try again' ...
PASS  T11-ui     Blocked Reset in the UI: message says deletion is waiting and nothing is confirmed deleted; dialog stays open with 'Try again' ...
PASS  ERR-BLOCKED UI save failure BLOCKED (v1 DB held open by another page): text is P9 + P9blocked sentence, no link (revised 2026-11-26)
```
(the descriptive names of `T11-ui` still contain the old phrase "nothing is confirmed deleted"; the assertion text in the same row is the new exact P14.) The `NET4`, `NET5`, `NET6` REVIEW rows: each has only `browser_background` / `attempted_blocked_or_failed` non-local rows (7, 6, 6), no TCP or send. `DISK-INFO` INCONCLUSIVE is information only, as before.

## 6. Legacy test results after the worker-path change (item 4)
Commands (`…-raw/tier1-command.txt`, `tier1-rerun1-command.txt`, `smoke-command.txt`; outputs `tier1.out`, `tier1-rerun1.out`, `smoke.out`):
```
python3 -I tests/tier1_verification.py "$CH" $S/t1pre 8793 --preflight
python3 -I tests/tier1_verification.py "$CH" $S/t1 8793 --only=T1-NEW5,T1-A01,T1-A02,T1-A09,T1-A13,T1-C08,T1-C07,T1-C09,T1-C11,T1-C12,T1-C13,T1-C15,T1-C16,T1-C17,T1-C18,T1-D01
python3 -I tests/tier1_verification.py "$CH" $S/t1b 8793 --only=PRECOND,T1-C07,T1-C09,T1-C11,T1-C13,T1-C15,T1-C16,T1-C17,T1-C18     (rerun 1)
python3 -I tests/opencv_local_smoke.py "$CH" $S/smoke 8794 --only=C1,C2,C6c,C7a
```
Why a rerun: my first `--only` list omitted `PRECOND`, which sets the flag every substituted-worker test needs, so they reported "Precondition failed". That was my run configuration, not the app. Rerun 1 includes `PRECOND` (earlier file kept unchanged).
```
PREFLIGHT handshake with REAL worker: worker->page message types ['progress', 'ready']; substitutes served so far: 0
PREFLIGHT fetch log: ["Fetch.requestPaused page url=http://127.0.0.1:8793/workers/opencv/opencv-worker.js action=continue (real worker)"]
PREFLIGHT handshake with SUBSTITUTE worker: ... types ['progress', 'ready']; substitutes served so far: 1
PREFLIGHT done; syntax errors: 0
[PRECONDITION substituted worker] ok=True status=partial ready seen=True substitutes served=1 qr={"status": "found", "items": [{"value": "sub-benign"}]}
tier1 run 1:  COUNTS: {'INCONCLUSIVE': 9, 'PASS': 5, 'FAIL': 2}      tier1 rerun 1: COUNTS: {'INCONCLUSIVE': 5, 'PASS': 2, 'FAIL': 1}      (final per test below)
smoke:        P1 PASS, C1 PASS, C2 INCONCLUSIVE, C6c-validation PASS, C6c-concurrent PASS, C6c-exception INCONCLUSIVE, C7a FAIL
```
Final tier-1 result per test (latest run of each): `A01` PASS, `A09` PASS, `A13` PASS, `C08` PASS, `D01` PASS, `PRECOND` ok, `C11` PASS, `C17` PASS; `A02` **FAIL**, `C12` **FAIL**, `C18` **FAIL**; `NEW5` INCONCLUSIVE, `C07`, `C09`, `C13`, `C15`, `C16` INCONCLUSIVE.
- **Observed causes (from the output, not from the app code):** `A02`: "exactly one terminate after the first result: False": the log shows the OpenCV worker terminated at t=830 ms and a **second worker (`/workers/tesseract/worker.min.js`, OCR) created and terminated** in the same call; the test counts every terminate. `C12`: "second scan creates: 1 (expected 0)": the 1 create is the OCR worker. `C18`: `errors=[{"code": "PROCESSING_FAILED", "message": "No image was available for text reading, so no text was read."}]`: the substitute worker's result carries no OCR input image, so the now-integrated OCR step fails. `C07`/`C13` (rerun): `HARNESS ERROR ... TypeError: Cannot set properties of null (setting 'textContent')` at `document.getElementById('status')`: the old page's element id does not exist in the new UI. `NEW5`: `render.js STEP_LABEL (first): None` (the label table is no longer at that place); `index.js` and `opencv-worker.js` lists agree (`['contrast', 'grayscale', 'threshold', 'upscale']`). Smoke `C2`: `KeyError('objectId')` (old element id); `C7a`: `worker targets before dispose: []` (workers are terminated after the result, so the test's "live worker to dispose" is never present); `C6c-exception` INCONCLUSIVE as in the 2026-11-22 run.
- **Interpretation (not confirmed by an independent review).** The new worker path itself works: real and substitute workers start at `/workers/opencv/opencv-worker.js` (preflight, `PRECOND`), the direct-worker tests pass (`A13`, `C08`, smoke `C6c-*`), `D01` passes. The failures and inconclusive results appear to be the old Tier-1 / smoke harnesses no longer matching the current app (OCR in the same call, new page ids). **I did not fix them**: the task limited item 4 to reference strings, and rewriting 10 legacy cases is a scope decision for Natty. They are reported as emitted and are **not** counted as evidence for or against the app.
- **Unrun:** the other tier-1 and smoke cases (not "affected").

## 7. Header route coverage (item 5)
```
python3 -I tests/header_coverage_check.py        (header-coverage-check.out, exit=1)
netlify.toml sha256 2821c17ed8e886056ee5705fcd0ed5e659dbc9eb8722361749a88f41a6dc1d4a
[[headers]] blocks: 25  (spec: 25)
spec paste block == netlify.toml (every rule, every header value, exact strings): True
URLs checked: 76 ... known gaps: ['/.DS_Store', '/404', '/index']
== VERDICT ==
  only documented known gap(s) remain: ['/.DS_Store', '/404', '/index']. REVIEW is not PASS.
OVERALL: REVIEW  (local, documented-glob assumption; says nothing about Netlify's real behaviour)
exit=1
```
Docstring corrected (section 5). The planted-fault self-test (`header_coverage_selftest.py`) was **not rerun** (not requested). Wildcard depth, real 404 headers and every hosted-preview check remain unconfirmed.

## 8. Network observations (not the C2 privacy check)
Each Chrome launch records a NetLog and a simple classifier result, as before: `TARGETED`, `LB`, `UNIT` (this batch) and `NET4/5/6` are **REVIEW**: only `browser_background` lookups (`clients2.google.com`, `accounts.google.com`, `www.google.com`, `www.gstatic.com`) that failed with `-105`; `nonloopback_tcp_or_send: {}`; server B received 0 requests; the only request with a foreign Host is my deliberate `Host: evil.test` probe (404). **This is not the C2 application network check, which was not run.** No privacy claim follows.

## 9. Attempts and reruns
- Combined harness (corrected cases): **1 run** (A). Targeted harness: **run B**, then **run C** (one check group, `SWEEP`, after fixing my own assertion; 1 fix attempt). Tier-1: **run 1 and rerun 1** (run-configuration omission, `PRECOND`). Smoke 1, storage runtime 1, header coverage 1 (the one requested). No batch reached 3 reruns; no check needed a second fix attempt.
- Earlier evidence files were not edited.

## 10. Defects, discrepancies and open decisions (Forge does not fix product code)
| # | Item | Severity | Reproduction | Owner |
|---|---|---|---|---|
| D-1 | **P14 on My assessments is reachable only through a path a person rarely takes** (back/forward-cache restore, which the app handles with `pageshow`). After a blocked Reset and closing the dialog the old list stays with no waiting message; a real reload of the same tab shows **P14b** (the pending flag is in memory). Natty's point 1 asks for P14 "on My assessments while pending". Needs a decision. | Needs decision | `P14X-USER-PATHS` in `runB.out` | Natty / Wren / Sage |
| D-2 | The closed Reset dialog's hidden message element still contains the P14 text (`body.textContent` includes it; no visible element). Cosmetic for visual users; could be read by tools that read hidden text. | Info | `P14-A-MYASSESSMENTS` `after_close` | Sage |
| D-3 | Legacy Tier-1 and smoke harnesses (`T1-A02`, `C12`, `C18`, `NEW5`, `C07`, `C09`, `C13`, `C15`, `C16`; smoke `C2`, `C7a`) no longer match the current app (section 6). Not path errors. Decision: update, replace by newer harness cases, or retire. | Medium (test debt) | `tier1.out`, `tier1-rerun1.out`, `smoke.out` | Natty / Forge |
| D-4 | `storage_v2_runtime_check.py` `T8-static` FAIL: it searches substrings, and the 6 hits are all comments (`descriptions.js:8`, `icons.js:3`, `render.js:7-8`: "never innerHTML ..."). Not changed (security check; not an affected case). A comment-aware version, or `storage_v2_static_sinks_check.py`, is the likely fix; I did not run the latter. Needs Natty's "yes" to change a security check. | Medium (test defect) | `sv2.out` `[T8-static]` | Natty / Forge |
| D-5 | Accessibility verification remains **INCOMPLETE**: no screen-reader or manual keyboard evidence (this batch: axe only). | Open | section 4 | Natty / tester |
| D-6 | `netlify.toml` changed since the 2026-11-25 header evidence (`cebe9a2e…` -> `2821c17e…`). The header runtime rows (H1, H5 to H10) of that file were against the older hash and were **not rerun** here; the strict-CSP page behaviour in this batch (no violations in the P5/save/P14 flows, axe pages) is consistent but is not a header re-verification. Route coverage Part A passes as REVIEW on the new hash. | Info, needs decision | section 1, 7 | Orion / Natty |

## 11. Not run and limitations
NOTRUN: C2 application network rerun (by instruction); screen reader and manual keyboard checks; Firefox and Safari; other Chrome builds or OS; a real bfcache restore; hosted-preview checks (F1/F2, H2 to H4, Part B); `header_coverage_selftest.py`; `storage_v2_static_sinks_check.py`; the remaining Tier-1 and smoke cases; the UI path for a load error with an UNKNOWN code; real (non-injected) browser quota/abort errors; the `combined_verification.py` `B-D1-OPEN-TIMEOUT` edit. One machine, one Chrome build (158.0.8127.89). `P9-DUP` and the P5 failed-Undo use injected faults. axe results are automated only. The new test code has had no independent review. Raw run directories also hold `targeted-results.json`, `targeted-server-log.json`, `axe-results.json`, `combined2-*.json` (runs A to C). **No result here says images or data never leave the device; P1b and P12 remain held.** Scratch profiles remain under `scratchpad/forge-targeted/` for Natty to delete; no processes were left running.

## 12. Files
Evidence raw: `docs/status/2026-11-26-targeted-verification-raw/` (`runA.out`, `runB.out`, `runC.out`, `tier1*.out`, `smoke.out`, `sv2.out`, `header-coverage-check.out`, `test-edits.diff`, `frozen-start.txt`, `frozen-end.txt`, `harness-hashes-*.txt`, `product-hashes.txt`, `*-command.txt`, `*-started.txt`/`*-ended.txt`, `runB/axe-results.json`). Sha256 of the main outputs: `runA.out` `f597acb5…af5a8016`, `runB.out` `9893321a…3f36`, `runC.out` `6c963e07…47ad`, `tier1.out` `2e0fb4c6…0773`, `tier1-rerun1.out` `c192d684…c010b936`, `smoke.out` `b870b149…c4481bb9`, `sv2.out` `f0203c85…23203fff`, `header-coverage-check.out` `e3bc302f…f92f2e5d`.
New test file: `tests/targeted_verification.py`. Edited test files: `tests/combined_verification_2.py`, `tests/combined_verification.py`, `tests/storage_v2/unit_tests.mjs`, `tests/storage_v2_runtime_check.py`, `tests/opencv_local_smoke.py`, `tests/header_coverage_check.py`.
