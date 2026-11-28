# C2 Strict application network rerun, final (Option A: settle wait), 2026-11-26

Status (as emitted): **OVERALL: FAIL** (exit code 1). Phase `pre`: FAIL; `p1-load`, `p1b-idle`, `p2-scan`, `p2b-idle`, `p3-actions`, `p4-resources`, `p5-pageclose`, `post`: REVIEW.

Characterization (Natty): No external network traffic attributable to the application was observed during the tested scenarios. The overall Strict network verification result is FAIL.

Milestone approved by Natty ("I launch the milestone: yes."); Option A approved 2026-11-26 (quoted in the task). This was the one authorized correction attempt and the one authorized rerun. No further correction or rerun was made. Forge cannot verify its own test code: `tests/c2_app_blank_init.py` (v3) is Forge's own and has not been reviewed by anyone else. These results are evidence about the app and the browser, not proof that the test is right. Nothing here is "verified" beyond what is stated.

## What was tested
The application under `public/` (a moving tree: Sage's edits were pending, see git status; hashes of the served files are in the output) in headless Chrome on loopback, Strict mode of harness rev4 (`tests/privacy_network_check.py`, sha256 `6dacf7fbfb0bf11d67a21bed23b3b4df34664ee740b477aa1904c08984f92262`, unedited), via the launcher `tests/c2_app_blank_init.py` v3 (sha256 `3170faa65fc98cb8f8b4896d748ffddefb8d7b14574d557da0954e7889522600`). Pages: index, scamshield, assessments, resources, about, how-it-works. Fixtures: `sms_main.png`, `qr_text.png` (synthetic). Actions: save, confirm, undo, save, confirm, goto assessments, reset, confirm.

## The one correction (launcher v2 -> v3; `diff-launcher-v2-to-v3.txt`, v2 kept as `c2_app_blank_init.v2.py`)
After Chrome starts on about:blank with NetLog (command-line switch) and CDP active, and right after the harness's browser-level `Target.setAutoAttach`, the launcher waits for settle before the harness starts phase `p1-load`. Settled means: for 5 s no new target of any type, no new CDP `Network.requestWillBeSent`, and no new `chrome://` string in the live NetLog file; polled every 0.5 s; timeout 45 s. The wait runs **inside the harness's own `pre` phase**, so everything seen during it stays in `pre`, is reported and counts under Strict. It prints a timeline. Nothing is filtered, exempted, reclassified or hidden; harness unedited (hash-checked: `match=True`); the app page is loaded only after the wait. v2 behaviour (blank-page adoption, spare page at close) is otherwise unchanged. I did not create a separate marker phase "pre-settle": the harness's phase list is fixed and a new phase name would be unaccounted for without editing it, so the settle window is part of `pre` (the pre window was 5.6 s settle + the harness's own 3 s sleep, previously 3 s).

## Commands (exact; `c2-app-command.txt`)
```
# repository root; CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; S=<session scratchpad>/forge-c2-final
python3 -I tests/c2_app_blank_init.py "$CH" $S/c2app --mode app --port 8796 --b-port 8797 --pages /index.html,/scamshield.html,/assessments.html,/resources.html,/about.html,/how-it-works.html --fixtures sms_main.png,qr_text.png --baseline-json docs/status/2026-11-26-c2-prep-and-baseline-raw/baseline-chrome-158.0.8127.89.json --actions "clicktext:save,click:#save-confirm,wait:2,clicktext:undo save,wait:2,clicktext:save,click:#save-confirm,wait:2,goto:/assessments.html,wait:2,clicktext:reset,click:#reset-confirm,wait:2" > docs/status/2026-11-26-c2-final-rerun-raw/c2-app-final.out 2>&1
```
Started/ended: `run-started.txt`, `run-ended.txt` (no wall-clock fixed here beyond those files). Exit code `1` (`exit-code.txt`).

## Environment
macOS Darwin 25.3.0, Python 3.14.6 (`python3 -I`, stdlib), Google Chrome 158.0.8127.89 headless (`@1de57fa19722fa6d6841d4f596c394d015580656`), fresh profile (cold cache), machine online, `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`, `--no-proxy-server`, switch list as printed in `c2-app-final.out` ("chrome switches (exact)"). Server on 127.0.0.1:8796, server B on 127.0.0.1:8797 (no requests reached B). Self-test 162 of 162 cases matched; server allow-list probes PASS (all non-allow-listed probes 404). Baseline reference (reporting only): `baseline-chrome-158.0.8127.89.json`, sha256 `96c94e95...1158`. NetLog: `c2-app-netlog.json.gz` (original sha256 `4df29eed9058c836cd51bfd91e69385a3ff9de54728188f11ad18ff69891b5b4`, 2975413 bytes).

## Frozen files
`frozen-start.txt` (2026-11-26T06:02:32Z) and `frozen-end.txt`: the 8 frozen files plus the harness. `diff` of the two: "frozen: identical start/end". The start list equals the prep batch's `frozen-start.txt`. Harness hash printed by the launcher: `match=True`.

## Output (verbatim excerpts; full file `c2-app-final.out`, sha256 `eab7231d60a8825d3261a1becfd132b7e17d86af60cfef4d5bb414c50010d762`)
Launcher lines (the settle timeline):
```
[launcher] harness sha256 6dacf7fb...2262  expected 6dacf7fb...2262  match=True
[launcher] about:blank page targets at Tab() call 1: 1
[launcher] Tab() call 1 adopted an existing about:blank page 5023377A (no Target.createTarget inside Tab())
[launcher] settle: monitoring active before app load: netlog=present cdp_phase='pre' quiet=5.0s timeout=45.0s poll=0.5s
[launcher] settle t=  0.0s targets=2 ['browser_ui', 'page'] cdp_requests=0 netlog_chrome_url_strings=0 netlog_bytes=95255 CHANGED
[launcher]    target browser_ui chrome://omnibox-popup.top-chrome/
[launcher]    target page       about:blank
[launcher] settle t=  0.5s targets=2 ['browser_ui', 'page'] cdp_requests=1 netlog_chrome_url_strings=0 netlog_bytes=95255 CHANGED
[launcher]    target browser_ui chrome://omnibox-popup.top-chrome/
[launcher]    target page       about:blank
[launcher] settle: quiet for 5.0s after t=0.5s; total wait 5.6s; continuing to phase p1-load (all of this stayed in 'pre')
[launcher] page-close step: spare about:blank page 761B2C5D created while the app page is still open (window stays alive)
[launcher] about:blank page targets at Tab() call 2: 1
[launcher] Tab() call 2 adopted an existing about:blank page 761B2C5D (no Target.createTarget inside Tab())
```
CDP rows per phase (the only non-local CDP row of the run):
```
  pre: 1 requests, non-local: 1
      NON-LOCAL (browser_ui) GET  Stylesheet chrome://theme/colors.css?sets=ui%2Cchro?<38 chars>
  p1-load: 212 requests, non-local: 0
  ...
  p5-pageclose: (non-local: 0)    post: (non-local: 0)
```
Verdict block, as emitted:
```
  [pre] verdict FAIL   components: {'netlog': 'REVIEW', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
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
  browser_background observations listed in full above (each keeps its phase at REVIEW): 7; all non-local observations in non-control phases: 34
  baseline comparison (REPORTING ONLY, never a verdict input): 34 of 34 observations match a baseline key
OVERALL: FAIL
```
Scans: `sms_main.png` done in 1.6 s, `qr_text.png` done in 1.0 s (`"done": true` both). Every phase except `pre` has components `netlog: REVIEW, cdp-non-local: PASS, server-payload: PASS, cdp-payload: PASS, reached-B: PASS`. G6 CDP liveness: "missing: none".

## Attribution of every non-loopback row
- **`pre` / FAIL: one `browser_ui` CDP row**, `GET Stylesheet chrome://theme/colors.css`. It was issued on the session of the target `chrome://omnibox-popup.top-chrome/` (type `browser_ui`, attached in phase `pre`, listed in the `sessions attached` line). Its timing: the settle timeline shows the `cdp_requests` count going 0 -> 1 between t=0.0 s and t=0.5 s of the settle window, i.e. before the app page was loaded (the app loads in `p1-load`, after settle). The `chrome://` scheme is not a network destination to a remote host; the harness classifies it as `browser_ui` and Strict FAILs it. The settle wait did not remove it: it still occurs, in `pre`, in this run. No app code was running (page = about:blank). Not filtered, not reclassified.
- **Chrome background, `attribution=browser_background`, tier `attempted_blocked_or_failed` (all -105, name not resolved), 7 observations in total across phases:** `http://clients2.google.com/time/1/current`, `https://accounts.google.com/ListAccounts` (x3), `https://www.google.com/async/folae`, `https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sb` (in `pre`; this last one also in `p2b-idle`). Initiator in the NetLog: "not an origin" (browser-initiated), and no CDP request to the URL. All 34 non-local observations match a key of the 2026-11-26 baseline (reporting only).
- **`attribution=unattributed`:** `[2001:4860:4860::8888]:443` UDP_CONNECT and SOCKET_CONNECT (tier `socket_opened_no_data`, no data sent, no initiator), and DNS lookups of a name hidden by the `~NOTFOUND` mapping (-105). In `pre`: 4 + 4 socket rows, 17 DNS rows. Present in every phase, also in the browser-only baseline.
- **Attributed to the app (`attribution=app` or `page`): 0** (`grep -c "attribution=app"` = 0; no `attribution=page` row). No request reached server B. No payload scanner hit (all `server-payload` and `cdp-payload` components PASS). Server log shows only loopback Host values (`requests with a Host header other than 127.0.0.1:8796: []`).

## Observed / Interpretation / Unresolved
**Observed.** Strict result FAIL, caused solely by the phase `pre` row `chrome://theme/colors.css` (`browser_ui`) before any app page was loaded. The wait lasted 5.6 s; the row appeared in the first 0.5 s of it and nothing new appeared afterwards (quiet 5 s). After `pre` the run is REVIEW only (browser background and unattributed failed/no-data attempts also present in the browser-only baseline).
**Interpretation.** The row comes from the browser's own omnibox popup UI that exists in the window from start-up; it is not traffic to a remote host and was issued with no app page loaded, so it is not attributable to the app. The settle wait showed the row is stable (it appears even when the app is not loaded), which answers the earlier open question (not a late race): in this single run it appeared within 0.5 s of attaching. I did not test whether it also appears on every Chrome start (one run). The Strict harness will keep returning FAIL for this row as long as a `browser_ui` row in `pre` is classified FAIL; changing that classification needs Natty's "yes" and I did not do it.
**Unresolved.** Whether the `pre` row is present on every start; the purpose of the `[2001:4860:4860::8888]:443` connects (unknown, as in earlier runs); whether the harness classification of start-up `browser_ui` rows should change (Natty's decision).

## Limitations and not covered
- Local only (loopback server). **Netlify/deploy behaviour and headers on the real host are not covered.**
- One Chrome build (158.0.8127.89), one machine (macOS), headless; no OS-level egress block or packet capture (NetLog does not see OS traffic; IP-literal requests are detected, not blocked).
- The app tree under `public/` was still being edited by others; this run says nothing about a later state. Served-file hashes are in `c2-app-final.out`.
- Scenarios only as in the command: those pages, two synthetic fixtures, the listed actions. Not covered: other browsers, other fixtures, service-worker or install paths not triggered by the app, long-running idle beyond the harness windows.
- The launcher's settle detection (targets, CDP requests, `chrome://` strings in the NetLog file) is Forge's own and unreviewed; the NetLog contained 0 `chrome://` strings during the settle, so that signal never fired (the row is CDP-only).
- This is not a privacy claim and does not support publishing one.

## Cleanup
`ps aux | grep remote-debugging-pipe` count 0 after the run; `lsof` on 8796 and 8797 shows no listeners. Temporary files (profile, netlog) remain in the session scratchpad `forge-c2-final/` for Natty.

## Files
`docs/status/2026-11-26-c2-final-rerun-raw/`: `c2-app-command.txt`, `c2-app-final.out`, `c2-app-netlog.json.gz`, `c2-app-netlog-sha256.txt`, `frozen-start.txt`, `frozen-end.txt`, `frozen-diff.txt`, `launcher-v3-sha256.txt`, `c2_app_blank_init.v2.py`, `diff-launcher-v2-to-v3.txt`, `exit-code.txt`, `run-started.txt`, `run-ended.txt`. Launcher: `tests/c2_app_blank_init.py` (v3).
