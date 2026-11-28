# C2 preparation, probe redirection, new browser-only baseline, axe-core provenance (2026-11-26)

Status (as emitted): launcher v2 **page-close step clean in the dev run, but that dev run ended OVERALL FAIL (one `browser_ui` row in phase `pre`)**; LAW probe batch **PASS 10 / REVIEW 2 (third attempt)**; new browser-only baseline for Chrome 158.0.8127.89 **OVERALL REVIEW**; axe-core 4.14.1 obtained, **integrity matches the registry**. **The targeted C2 application verification batch was NOT run (preparation only). Nothing here is a verdict about the app.**

Correct characterization (Natty, 2026-11-26): No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result remains FAIL.

Milestone approved by Natty ("I launch the milestone: yes."); decisions of 2026-11-26 as quoted in the task. Forge cannot verify its own test code: everything below is evidence about the app and the browser, not proof that the tests are correct. All test files in this batch are Forge's own and have not been independently reviewed.

## Environment
macOS Darwin 25.3.0, Python 3.14.6 (`python3 -I`, stdlib only), Google Chrome 158.0.8127.89 headless (`@1de57fa19722fa6d6841d4f596c394d015580656`), machine online, every name except 127.0.0.1 (and, in launch LAW only, `probe-ext.test`) fails to resolve, no proxy, fresh profile per launch under `scratchpad/forge-prep4/`. Ports 8781 (C2 harness), 8791 + 8792 (combined harness server and server B), 8795 (one scratch experiment). Servers loopback-only, stopped at the end (`ps` and `lsof` checks below). No git. No edits under `public/**` by Forge (git status shows others' pending edits there; Sage's fixes are in progress, so every dev run below used a moving app tree and says nothing about the final app). Raw files: `docs/status/2026-11-26-c2-prep-and-baseline-raw/`.

## 0. Frozen files (SHA-256, start and end of this batch)
`frozen-start.txt` (2026-11-26T05:50:43Z) and `frozen-end.txt`: the 8 files of milestone record section 3 plus `tests/privacy_network_check.py` (`6dacf7fb...2262`). `diff` of the two: identical ("frozen: identical start/end"). The first column equals the record section 3 table (checked by eye and by the combined harness's own `FROZEN-start`/`FROZEN-end` PASS in each LAW run).

## 1. Launcher `tests/c2_app_blank_init.py` v1 -> v2 (page-close step)
**Approved correction:** the page-close step also reuses a blank page, so no `chrome://` UI page is created. `tests/privacy_network_check.py` is unchanged (hash-checked by the launcher: `match=True`); no event, URL scheme, phase or classification rule was touched, nothing is filtered.

**Cause found (scratch experiment, `scratchpad/forge-prep4/exp/exp3.py`):** the app page is the last page, so the harness's `Target.closeTarget` closes the window and `Tab()` -> `Target.createTarget` opens a new window with a new `chrome://omnibox-popup.top-chrome/` UI target. Output: with a page still open, `createTarget` adds a page and **no** new browser_ui target (`CF6337` stays the only one):
```
start [('page','about:blank','BFD6DC'), ('browser_ui','chrome://omnibox-popup.top-chrome/','CF6337')]
after createTarget (first page still open) [... same + ('page','about:blank','D1D505')]
after closing first page (second remains) [('browser_ui',...,'CF6337'), ('page','about:blank','D1D505')]
after createTarget with only the second open [('page','about:blank','E7C25D'), ('browser_ui',...,'CF6337'), ('page','about:blank','D1D505')]
```
**Old v1 (kept: `c2_app_blank_init.v1.py`):** only the first `Tab()` adopts the startup about:blank page. **New v2 (`diff-launcher-v1-to-v2.txt`, 77 lines):** both `Tab()` calls adopt an existing about:blank page; before the harness's own `Target.closeTarget` of the adopted app page the launcher creates one spare about:blank page (window stays alive), then the harness closes the app page unchanged and the second `Tab()` adopts the spare. If no blank page is found it falls back to the harness's `createTarget` and prints so. The `pre` phase is unchanged from v1.

**Fix attempts (all recorded; they were development runs against the moving app tree with `--pages /index.html,/scamshield.html --fixtures sms_main.png --idle-seconds 3 --scan-timeout 25 --actions ""`, not the targeted batch):**
| # | Design | Result | File |
|---|---|---|---|
| 1 | navigate the app page to about:blank instead of closing it | **Rejected (test defect):** the blanked page has an opaque origin, the `post` marker fetch failed (`origin null`, `Failed to fetch`; scratch `exp1.py`): `marker mismatch ... server=[..., 'p5-pageclose']` (no `post`), OVERALL ERROR | `launcher-devrun-attempt1-navigate-blank.out` |
| 2 | add a second `about:blank` startup URL to the Chrome command line | **Environment failure:** Chrome exited (`BrokenPipe`/`TimeoutError('Browser.getVersion')`, also with `about:blank#2`; the unpatched control started fine, `exp2ctl.py`). OVERALL ERROR | `launcher-devrun-attempt2-second-startup-url-chrome-exited.out` |
| 3 | spare page created while the app page is open (v2 above) | page-close step clean (below); **OVERALL FAIL from phase `pre`** | `launcher-devrun-attempt3-spare-page.out` |

Attempt 3, real output:
```
[launcher] harness sha256 6dacf7fb...2262  expected 6dacf7fb...2262  match=True
[launcher] about:blank page targets at Tab() call 1: 1
[launcher] Tab() call 1 adopted an existing about:blank page 5597F24E (no Target.createTarget inside Tab())
[launcher] page-close step: spare about:blank page B20E18FD created while the app page is still open (window stays alive)
[launcher] about:blank page targets at Tab() call 2: 1
[launcher] Tab() call 2 adopted an existing about:blank page B20E18FD (no Target.createTarget inside Tab())
  pre: 1 requests, non-local: 1
      NON-LOCAL (browser_ui) GET  Stylesheet chrome://theme/colors.css?sets=ui%2Cchro?<38 chars>
  p5-pageclose: 2 requests, non-local: 0
  post: 2 requests, non-local: 0
  pre: FAIL / p1-load: REVIEW / p1b-idle: REVIEW / p2-scan: REVIEW / p2b-idle: PASS / p3-actions: PASS / p4-resources: REVIEW / p5-pageclose: REVIEW / post: REVIEW
OVERALL: FAIL
```
**Observed.** In `p5-pageclose` there are no `chrome://` rows (v1 rerun had 21). A single `browser_ui` stylesheet row (`chrome://theme/colors.css`) now lands in phase `pre`. In the 2025-11-25 v1 rerun `pre` had 0 requests (`c2-app-rerun.out` line 555) and the omnibox UI rows were in `p5-pageclose`. **Interpretation.** The omnibox-popup UI target belongs to the browser window that exists from start-up; whether its first stylesheet load is seen in `pre` or later looks like a timing race, but I did not test that (one run). **Unresolved / needs Natty:** I stopped at three design attempts on the launcher (limit: 2 fix attempts). The row is **not filtered or reclassified**. A repeat of attempt 3 would show whether the `pre` row is stable; options for Natty: approve one more targeted look at the `pre` phase, or decide how a start-up `browser_ui` row in `pre` is to be treated (a change of classification needs his "yes"). The first-version scan of the dev run also says nothing about the app (moving tree).

## 2. Probe redirection in launch LA (D-3): old -> new
**Old (`docs/status/2026-11-25-combined-verification-2.md` D-3 and section 3.2):** the three no-header baseline workers (probes in `tests/h_probes/`) tried real names `https://example.test/`, `.../x`, `.../x.js`, `wss://example.test/`, sendBeacon `https://example.test/b` inside launch LA. They failed to resolve (-105); the simple classifier reported launch LA **FAIL** (page-attributed rows, `attempted_blocked_or_failed`, nothing connected). Old files kept in `old-probes/`.

**New (`diff-combined_verification_2.txt` 388 lines, `diff-h_probes.txt` 44 lines):**
- Probe URLs are now tokens `__EXT__` / `__EXTWS__`, substituted by the test server when it serves `tests/h_probes/*.js` with `http://probe-ext.test:8792` / `ws://probe-ext.test:8792`. The same files are used for the proposed (CSP) and the baseline runs.
- New server B (`HB`, `127.0.0.1:8792` only, Host must be exactly `probe-ext.test:8792`, otherwise 404; fixed synthetic bodies; every request logged). Probe results (`LAW-B-PROBE` PASS): 200, 200 for the exact Host; 404 for `127.0.0.1:8792`, `example.test`, `probe-ext.test:8793`; POST with the exact Host 200 (B is a stand-in destination, no file allow-list).
- The worker-probe block (H5, H8, H6b+H5b-ocr, H8b+H5b-inert, H8b-real) moved out of launch LA into its own launch **LAW** (`run_LAW`), whose Chrome has one added map `MAP probe-ext.test 127.0.0.1:8792` placed before the unchanged catch-all `MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`. Launch LA (real header, all other checks) now contains no probe to any non-loopback name from the baselines. (`INJECT_JS` in H1b still plants `https://example.test` requests; CSP blocks them before any request, unchanged and not part of this change.)
- LAW's NetLog uses `analyze_netlog_controlled`: it calls the old `CV.analyze_netlog`, then separates **only** rows whose scheme is http or ws and whose host:port is exactly `probe-ext.test:8792`. They are listed and counted, never dropped; both `verdict_unmodified` (the old rule, FAIL by design) and `verdict_excluding_controlled` are printed. Any connection or send to a non-loopback address, any other page-attributed row, any data transfer elsewhere is still FAIL. No exception exists in launch LA or any other launch.
- New assertions in H5, H8, H6b, H8b: the baseline window must have reached B (>= 1 request), the proposed (CSP) window must have reached B zero times. Assertion keys renamed from `...https://example.test/` to `...{EXT}/` (label only).
- Detection kept: `LAW-SELF` (9 synthetic NetLogs, documentation addresses and `.test` names, incl. external name failed/answered, other port, https on the controlled host, TCP to 192.0.2.1, UDP send to 192.0.2.1, external next to controlled) and `LAW-REPLAY` (G2-style: the real LAW NetLog's controlled URLs rewritten IN MEMORY to `https://example.test`/`wss://example.test`, same page-initiated events; must be FAIL).

**Attempts (batch `--only LAW`, one planned plus fixes to my test code; each run its own file):**
| Run | Command | Result | Why a rerun |
|---|---|---|---|
| 1 | `python3 -I tests/combined_verification_2.py "$CH" $S/law1 $R/law-run1 --only LAW --port 8791 --b-port 8792` | PASS 8, REVIEW 2, **FAIL 1** (`LAW-REPLAY`) | **Test defect:** the replay rewrote only `http://` (not `ws://`), so one controlled row stayed. Old assertion code `p["url"].replace("http://probe-ext.test:8792","https://example.test")`; new: also `ws://probe-ext.test:8792` -> `wss://example.test`. Assertions not loosened (same three conditions). |
| 2 | same, `law2` | PASS 9, REVIEW 2 | Added the explicit probe of server B's allow-list (rule: 404 for everything else must be shown). |
| 3 | same, `law3` | **PASS 10, REVIEW 2** | final |
`$CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`, `$S=<scratchpad>/forge-prep4`, `$R=docs/status/2026-11-26-c2-prep-and-baseline-raw`. Outputs: `law-run1/`, `law-run2/`, `law-run3/` (`.out`, results json, server and server-B logs). Run 3 counts (verbatim): `COUNTS: {"PASS": 10, "REVIEW": 2}`; REVIEW = `H8b-real` and `LAW-B` (both information-only by design). Key lines of run 3:
```
[LAW-B-PROBE] PASS  ... ok GET / Host: probe-ext.test:8792 expected=200 got=200 ... 404 for 127.0.0.1:8792, example.test, probe-ext.test:8793
H5   proposed: the controlled destination (server B) received nothing: True
H8   baseline: the controlled destination (server B) received requests (...): True   proposed: ... received nothing: True
H6b  baseline: ... received requests: True   proposed: ... received nothing: True
H8b  baseline: ... received the external fetch: True   proposed: ... received nothing: True
[LAW-SELF] PASS  (S1..S9 all as wanted)
[LAW-REPLAY] PASS  rewritten URL_REQUEST_START_JOB events: 7; verdict: FAIL; controlled rows: 0; non-controlled rows: 13
[LAW-NET] PASS   verdict_unmodified=FAIL verdict_excluding_controlled=REVIEW ; controlled rows 7 (6 http answered data_transferred, 1 ws -320/-2 failed); non-controlled rows: browser_background Google hosts, all -105
```
**Observed.** Baseline probes now reach server B (7 requests in run 3), proposed-header probes reach it zero times; the only other non-loopback rows are Chrome background lookups to Google hosts that fail (-105), as in every earlier run. No connection to a non-loopback address, no data sent to one (`nonloopback_tcp_or_send` empty). **Interpretation.** The CSP blocking check is now stronger than before (a leak would show as a B hit). The unmodified classifier still FAILs launch LAW by design; this is reported, not hidden. **Unresolved.** The probes are test files, but the pages and worker headers come from the moving app tree and `netlify.toml`; the full LA and combined batch was not rerun.

## 3. New browser-only baseline, Chrome 158.0.8127.89 (Strict, no exceptions)
Command (one run, harness unchanged `6dacf7fb...2262`):
```
python3 -I tests/privacy_network_check.py "$CH" $S/baseline --mode baseline --idle-seconds 25 > $R/baseline.out
```
Started/ended: `baseline-started.txt`, `baseline-ended.txt` (2026-11-26T05:50:44Z to 05:51:19Z). Exit code 2. Real output (end): the harness self-test passed, server probes PASS, `pre`, `p1-load`, `idle`, `post` REVIEW, "browser_background observations listed in full above: 6; all non-local observations in non-control phases: 18", seven baseline keys, and
```
OVERALL: REVIEW
```
Files: `baseline.out`; baseline file `baseline-chrome-158.0.8127.89.json` sha256 `96c94e950ae00f27c9af19dea49794175af0a399ca586bda79d9cfd5c5831158`; NetLog `baseline-netlog.json.gz` (original sha256 `228fe82a0fa4fbf9c731131a28026f9255ac680dc3d0b78b7239b1e8c5951fa3`, 216046 bytes). Old baseline unchanged: `docs/status/2026-11-25-c2-harness-rev4-raw/baseline.json` sha256 `f593b88585e4a4209cc2c21a73bb23dd1baa955c9f02d05dfbdc29af43f95fa4` (rechecked in `baseline-sha256.txt`). Comparison: old file Chrome 158.0.8127.88, new 158.0.8127.89, 7 keys each, keys equal, flags equal.
**Observed.** Same seven Chrome background keys as .88 (Google hosts failing with -105; connects without data to `[2001:4860:4860::8888]:443`; hidden-name lookups). **Interpretation.** The baseline is a reporting aid only: the harness stays Strict (no exception is applied from it; the self-test case "STRICT: browser_background failed is REVIEW (no baseline exception exists)" passed). **Unresolved.** The purpose of the `[2001:4860:4860::8888]:443` connects is still unknown (as in rev3/rev4). One run, one machine.

## 4. axe-core (D3, test-only)
Commands (curl only, no npm, untrusted files in their own new directories, no code run from them):
```
curl -fsS -o meta.json https://registry.npmjs.org/axe-core
curl -fsS -o axe-core-4.14.1.tgz https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz
```
Output:
```
dist-tags {'patch': '4.0.3', 'latest': '4.14.1', 'next': '4.14.1-canary.32d9bd5'}
4.14.1 MPL-2.0 {'shasum': '14d8a6f3f085afd126b8b5ca1e42e50e17fb1d99', 'tarball': 'https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz', ... 'unpackedSize': 3437349}
time 2026-11-16T11:56:28.504Z ; repository https://github.com/dequelabs/axe-core.git
sha1   14d8a6f3f085afd126b8b5ca1e42e50e17fb1d99  published 14d8a6f3f085afd126b8b5ca1e42e50e17fb1d99
sha256 e6b0ce02b84d892e2e33e403485e7f3d6c29e2be6df65daf44d89ba564139745
sha512(b64) sha512-FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ==
published   sha512-FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ==
axe-core 4.14.1 MPL-2.0 https://www.deque.com/axe/
29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c  axe.min.js
```
All tar members are `package/...` (listed before extraction). Stored under `tests/vendor/axe-core/4.14.1/` (axe.min.js, LICENSE (MPL-2.0 text), LICENSE-3RD-PARTY.txt, package.json, tarball, SHA256SUMS.txt). Provenance recorded in the milestone record table and `knowledge/forge/sources.md`. **Observed:** sha1 and sha512 recomputed equal the registry's published values. **Not done:** the registry signature and SLSA attestation were not verified (no tooling); the library was not reviewed; the version is 10 days old. `axe.min.js` contains one `XMLHttpRequest` string (cross-origin stylesheet loading): run it only on loopback pages with the network guard on. **axe-core was not run on anything in this batch.** Automated results, when produced, are not comprehensive accessibility clearance; manual screen-reader verification remains **outstanding** (accessibility verification INCOMPLETE).

## 5. Cleanup and state at the end
`ps aux | grep remote-debugging-pipe` count 0; `lsof` on 8781, 8791, 8792, 8795: no listeners. Temporary files in `scratchpad/forge-prep4/` (profiles, `exp/`, `edit_cv2.py`, `axe-*`, `law1..3`, `devrun*`) are left for Natty (not removed).

## 6. Limitations and not covered
- The targeted C2 application batch (with the launcher v2) and the full combined batch were not run. No application verdict is made.
- Launcher v2: one dev run on a moving app tree; the `pre` row is unexplained; the page-close step does close the app page and a spare page was created in `p5-pageclose` (a page creation, not a UI-page creation).
- Server B proof is by log counts and per-window assertions; OS-level egress capture was not used. One machine, one Chrome build.
- The milestone-record edit replaced the axe table's heading text ("(to be filled when obtained)" removed) and its intro paragraph in addition to the table rows, because both stated "not obtained yet". Only that section was touched.
- Forge's own test code (`tests/c2_app_blank_init.py`, `tests/combined_verification_2.py`, `tests/h_probes/*.js`) is unverified by anyone else. Current hashes: `test-file-hashes.txt`.

## Files
`docs/status/2026-11-26-c2-prep-and-baseline-raw/` (see names above), `tests/c2_app_blank_init.py`, `tests/combined_verification_2.py`, `tests/h_probes/{opencv,ocr,inert}-probe.js`, `tests/vendor/axe-core/4.14.1/`, `knowledge/forge/sources.md`, the axe table in the milestone record.
