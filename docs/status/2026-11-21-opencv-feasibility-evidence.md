# OpenCV.js 5.1.0 feasibility harness: recorded evidence (2026-11-21)
> Sanitization notice (2026-11-24): personal filesystem paths were replaced with PROJECT_ROOT, USER_HOME, SCRATCH_ROOT or USER. No other change. Log: docs/status/2026-11-24-evidence-sanitization-log.md


Recorded by Forge. Saved after the runs, from files that already existed. No test, server, browser, or install was run while writing this file. Only `shasum`, `ls`, `jq`, `grep`, `git status` reads were used to copy real values.

Original location of all raw files (temporary, may be cleared on reboot):
`S=SCRATCH_ROOT/50718b0e-c224-4941-ab16-3535ff66ccdc/scratchpad`

Raw files, harness, fixtures and NetLogs are NOT copied into the repo. They are traced by SHA-256 below.

## 0. What this does NOT verify (read first)

- No application code exists. Nothing here tests ScamShield. It tests a throwaway harness around the OpenCV.js file.
- One machine, one browser (Chrome 157.0.8103.79 headless on macOS 26.3 arm64). No Firefox, Safari, non-headless Chrome, other OS, or other CPU.
- External-network blocking relies on Chrome `--host-resolver-rules="MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"`. This maps names only. IP-literal destinations are NOT prevented (they are only detected via NetLog). The IPv6 probe to `2001:4860:4860::8888` was seen as `ERR_ADDRESS_UNREACHABLE`; this Mac has no IPv6, so behavior on an IPv6-capable machine is untested.
- NetLog sees only Chrome's network stack, not OS-level traffic.
- The harness itself has not been independently reviewed; its tests are evidence about the artifact, not proof the tests are correct. The harness was changed between runs (see section 3).
- The artifact has unverified provenance (see the separate cipher-review file, which is review, not test evidence).
- NO privacy claim is supported by this evidence. The "images processed only on the device" requirement remains a design goal. No real app load or screenshot-processing phase was tested.
- Original verdicts are kept exactly as emitted: only the L1 selftest ended PASS; the other five phase runs ended FAIL or REVIEW (see section 7). Nothing was upgraded.

## 1. Environment

| Item | Value (from `summary.json -> environment`, `sw_vers`, `uname`, `python3 --version`) |
|---|---|
| OS | macOS 26.3 (BuildVersion 25D125), `macOS-26.3-arm64-arm-64bit-Mach-O`; `uname -m` = arm64 |
| Browser | `Google Chrome 157.0.8103.79` at `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`, `--headless=new`; UA reported `HeadlessChrome/157.0.0.0` |
| Python | `3.14.6 (main, Jun 10 2026, 10:03:53) [Clang 21.0.0 (clang-2100.0.123.102)]` (run with `python3 -I`) |
| Swift (fixtures) | Swift 6.0.3 (see section 2) |
| Cache | fresh `--user-data-dir` per phase (cold cache) |
| Connectivity | not controlled by the harness; non-loopback names blocked by host-resolver-rules |
| Repo commit | `e152066a58aa8fe99253bef31e11bb4e2d04670d` (branch `docs/academic-deliverables`); the harness lives outside the repo |

## 2. Artifact provenance and checksums

- URL: `https://docs.opencv.org/5.1.0/opencv.js`. HEAD, then a single GET (per Orion's task note). Saved to `$S/opencv-5.1.0-download/opencv.js`.
- Recomputed now: `shasum -a 256 opencv-5.1.0-download/opencv.js`

```
efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64  opencv-5.1.0-download/opencv.js
```
- Matches the SHA-256 recorded at download. `ls -l` size: 15855937 bytes (matches `content-length`).
- No vendor checksum or signature exists to compare against. The hash only pins what was downloaded.
- `headers.txt` (`$S/opencv-5.1.0-download/headers.txt`), copied as recorded (the Cloudflare `report-to` URL's `s=` token is elided here):

```
HTTP/2 200 
date: Sat, 21 Nov 2026 20:16:10 GMT
content-type: application/javascript
content-length: 15855937
server: cloudflare
cf-apo-via: origin,host
last-modified: Fri, 06 Nov 2026 06:36:32 GMT
etag: "6aed7570-f1f141"
x-robots-tag: noindex, nofollow
accept-ranges: bytes
strict-transport-security: max-age=31536000
cf-cache-status: BYPASS
speculation-rules: "/cdn-cgi/speculation"
vary: accept-encoding
report-to: {"group":"cf-nel","max_age":604800,"endpoints":[{"url":"https://a.nel.cloudflare.com/report/v4?s=<elided>"}]}
nel: {"report_to":"cf-nel","success_fraction":0.0,"max_age":604800}
cf-ray: a5e25ee03fa807d5-MIA
alt-svc: h3=":443"; ma=86400
```
- Self-reported build information, read at runtime by the harness (T1 `observed.buildInfoHead`, run `20261121T222326Z`):

```
General configuration for OpenCV 5.1.0 =====================================
  Version control:               5.1.0

  Platform:
    Timestamp:                   2026-11-06T06:19:58Z
    Host:                        Linux 6.8.0-1070-azure x86_64
    Target:                      Emscripten 1 x86
```
- Interpretation: the file reports itself as OpenCV 5.1.0. Authenticity and the exact toolchain are not established (see cipher-review findings F2/F3 in `2026-11-21-security-review-adr0002-draft.md`).

## 3. Harness: files, hashes, revision history

Harness location (temporary): `$S/harness/`. Required artifact hash and size are checked by `server.py` before binding sockets (per `README.md`).

Hashes computed NOW (`shasum -a 256`), i.e. the current revision 3 state. Hashes of earlier revisions were not preserved, so runs before revision 3 cannot be tied to a hash.

```
31720f0ef1fabc77666dc3d04a10b6c95aa9909c7bd180dc70415dfe18924dd1  harness/analyze_netlog.py
bd0ad853a7db34ab630ebd25b5ee328dc319bf0e56c2344c639d1c4dc19e1796  harness/driver.py
3f2592e3c1a96d38e1be526d7fafdcb3adb4f3849840187325797b7ebc695658  harness/server.py
1eb153ef0cbe8f9204150c71b28803ac03e360ba4417af20abfef43ec7adbf80  harness/README.md
366e1a556b10167ba46c5e8172a7e23ed00f2320b85ab71554e44bc46a3fc5e6  harness/web/baseline.html
1eabedd9024b7d3f8c951b36086a2e4408593cd8385eb2b63ea63d3b68f2eab8  harness/web/index.html
8077279f08283f32dc1d5f283a5d1fbcc819a00320049bb158b84049cdeb89f1  harness/web/page.js
50ba6871ab902291a4b23af6e5b92a5304d81087a0d21758c2a3ed88eeab0851  harness/web/selftest.html
58e2b5c8b9916527463e43abd8dd86158c6a6157bb5330875e8823dd7c174f63  harness/web/selftest.js
2c1fda996c1eb39a9a737d2a3481273ea55671480cce33331a8c46ba68a4bd12  harness/web/worker.js
e2c49b001f682983bf9db125d87502ce13d458c80c43814f5d649bb5abd1c54c  harness/web/worker_ctrl_closed.js
29f68cad07ee9f1b24eb3377e97d00ce965570277d32ff47a94e249ecb94b55d  harness/web/worker_ctrl_open.js
72e644ede63e12b48e88d05d9276a30a2d1720aa75d2dbdf6319859d963f5f0e  harness/swift/gen_qr.swift
735e1fb4365be93373a72635749a65b8d13db538f83def1fa4b1a5c8651d03e5  harness/bin/gen_qr
d2e3807483f03346e7dfd2a5efd0b0d70426a0d770c34f0bb7b9044b926c7399  harness/fixtures/manifest.json
b8f45fad182123148f8f1e6a87b1d80cd03e0eb9d91d5df300b9c3be76c1a36c  harness/fixtures/qr_benign.png
ece3770ca57c4f04dd4f11e68195c9b9e9c8c810b3fb266ce63256b1d3ab9846  harness/fixtures/qr_hostile.png
```

Revision history (from the task note and `README.md`; the intermediate file states were not saved):
1. Initial harness (written untested). Binary pass/fail network rule, `killpg(SIGTERM)` shutdown.
2. CSP and memory-test correction.
3. `--phases` added: exactly one phase per run, no chaining.
4. Revision 2: graceful shutdown ladder (CDP `Browser.close`, then SIGTERM, then SIGKILL), tiered and attributed external observations, verdict rule (pass / review / error / fail), extra Chrome switches.
5. Revision 3 (memory split): T6a/T6b/T6c separated; `--disable-optimization-guide-model-downloads-for-benchmarking` added; readiness path and `detectAndDecode` signature recorded.

The README says every test emits `{id, criterion, observed, status}` with status in `pass | fail | error | timeout | notrun | review`. The harness marks `UNTESTED-until-executed` in its own summary header.

Exact driver invocations were not saved to any file. The documented form (README) is:
`python3 -I driver.py --phases <phase> --chrome "<Chrome path>" --out-dir <results-dir> [--qr-dir <qr-dir>]`
The Chrome command line for each run IS recorded in each `summary.json` and is listed per run below.

## 4. Fixture generation (synthetic data only)

- Generator: `harness/swift/gen_qr.swift` (Core Image `CIQRCodeGenerator`, level M, scale 8, quiet zone 4), run as `swift swift/gen_qr.swift <qr-dir>`; the compiled binary is `harness/bin/gen_qr`.
- Compile attempt 1 failed with (as reported to me): `unable to load standard library for target 'arm64-apple-macosx16.0'`. Retry with `-sdk MacOSX15.2.sdk` succeeded (Swift 6.0.3). The exact compile commands were not saved to a file; only this outcome is recorded here from the task note.
- Oracle: `CIDetector` (`CIDetectorTypeQRCode`, accuracy high) decoding the written PNGs. `fixtures/manifest.json` as recorded:

```
qr_benign.png   312x312  payload "https://example.test/verify"       oracle_decoded same, oracle_match true
qr_hostile.png  280x280  payload "<img src=\"/xss-probe\">"          oracle_decoded same, oracle_match true
```
- SHA-256: `qr_benign.png` b8f45fad182123148f8f1e6a87b1d80cd03e0eb9d91d5df300b9c3be76c1a36c, `qr_hostile.png` ece3770ca57c4f04dd4f11e68195c9b9e9c8c810b3fb266ce63256b1d3ab9846.
- Domains are fictional (`example.test`); the hostile payload is a synthetic XSS probe string. No real images or data.

## 5. Raw-file hashes (traceability)

`shasum -a 256` run now on files under `$S`. Paths are relative to the run folder.

```
## results/20261121T211715Z  (L0 #1)
753f2730bbff815ec14ceba13a93b73cad2a8fe3690d26b0f90db163250e9ec7  summary.json
e161586c25aead7c7ffe1316a94a93b4445dd2d4f93c355c561bbb30edd5a8b1  baseline/analysis.json
3485a35b94a10a19dbabb7c69e4869130e9fc481c49fb89b73527fa12c34325c  baseline/netlog.json   (165188 bytes, truncated)
4b401371a2a31f05f642cd2d4b85db336a7b7255c96c958e6e14415531f2a17d  baseline/results.jsonl
22800558c8d270f91b04aef152741a605e468c8ffeb7f8d4eaa944eafb11a1f0  baseline/server_log.jsonl
## results/20261121T221428Z  (L0 #2)
557b39d4bd6b9f03238fe22778a093f7efd26819bf6a5172a84e546c071483c4  summary.json
a049f95f481abb99701b4268162fd29b40a7c69f3e00e0fdd28f4d22eaf8bb41  baseline/analysis.json
da8b4f2c9ef014444fef41cf158e81505ae40f45f14651e1c0c8e834a934ff60  baseline/netlog.json   (152133 bytes)
4b401371a2a31f05f642cd2d4b85db336a7b7255c96c958e6e14415531f2a17d  baseline/results.jsonl
d802f0be2d193bc0c867974f5fc84dfe3a9919e2ca830ad8f7ef4363aba1954c  baseline/server_log.jsonl
896769a10b00dbd75167ed1a00deaa48e68bb744ab1eabc74c9343cd23df7c78  baseline/shutdown.json
## results/20261121T222108Z  (L1 selftest)
097ea47a94938b672efafb03073b2965a21f1e0a70be09e6c03c4e569e249628  summary.json
094747dcd507853bf5b7a05a94fed0c80332be3497178bc6355540bfd53fb80e  selftest/analysis.json
3d2ad50fc7903677fffb01e3a664ce95964d6240811db3f97dec4b73b9ba9fb8  selftest/netlog.json   (269787 bytes)
8451695ad094129587817200996c978f783de1ac73da17397de587e7664b726c  selftest/results.jsonl
38400fcce54ec9e38412e2904fcc92a9694bccc6dd5e9c47ef6149797dee63c0  selftest/server_log.jsonl
d507fbf7bd33b6c6a0a724fe06efdb69e9786ae7be23cf472e04f5ec82e914f2  selftest/shutdown.json
## results/20261121T222326Z  (L2 main #1)
15be6b7b05d1ed039a2071eeaa236e055d2b9c7eb97bce449dbd2854ebb87b38  summary.json
d23c9f7ec031c0171e791980d1583975f87a2ad3c43efec7d885aab7580a1ca5  main/analysis.json
79790fe5a78cfcfaa10b91a9f8c4b8db740dd6748fc15272ec757627c0255f3c  main/netlog.json   (604942 bytes)
ac9823876654d591ebeb2b19bbdd61b1af3dec54109dd04e50afd68c74e28c42  main/results.jsonl
ad393459e050e3d0a7093d058455f09f0cbf9200655633bc1801cb5b594e3903  main/server_log.jsonl
896769a10b00dbd75167ed1a00deaa48e68bb744ab1eabc74c9343cd23df7c78  main/shutdown.json
## results-rerun1/20261121T224055Z  (L2 main rerun, revision 3)
cafbe1d8a6dbe1be876afc5dff0e5e65b77dd9206fd3bb3b36acdb23c0126bb0  summary.json
6e6dc3bb3937ba1f0715a31f870450a87f100f9b478b0d07deae4bbbb5cb8d06  main/analysis.json
84aab8b51f99d2a34ba0221b9c3bbaf722a2e1f037bb372146564743411016f4  main/netlog.json   (591922 bytes)
f24a8d57e60193b5116d95c415e2a5ac974af2c4c9784a7e4d192354c42df19a  main/results.jsonl
007eadbed285beaea78e8d82c0af7d3405e7d57b366d127afd78c9514cdb6b56  main/server_log.jsonl
896769a10b00dbd75167ed1a00deaa48e68bb744ab1eabc74c9343cd23df7c78  main/shutdown.json
## results-csp1/20261121T224448Z  (CSP)
8525685127cdf102cb3d3629cda3fd524315e1c8f54d1cde8de08776ade2f83e  summary.json
e5c4731b7618ec8ad73ebff90776d9ddfcf68e6404befb9768fcd3f20e49e2ad  csp/analysis.json
5c57f756cbea806ac4db4c767b7f47cc9c675c35b5f9698bff536ccb6cb23768  csp/netlog.json   (415191 bytes)
76f5f3b484806a89124e9239c98f33edc7e4a7b53224b57f2fc78079f522176c  csp/results.jsonl
01a53392d4e06b9cec699a3d978192e61e4af434bb290773fcbca733b5cb788f  csp/server_log.jsonl
896769a10b00dbd75167ed1a00deaa48e68bb744ab1eabc74c9343cd23df7c78  csp/shutdown.json
## other
ae9a83026652116d0e7345e2c12ca650ca38d4d4c23ec3174fde7a96d7e3feb9  selfcheck.json
9ce195fc398076344f0a0a1e4204cf0ba864e8832c6d81c8982c07bacff572fb  main_stdout.txt
d9ac3b843a98b156ecf3530514f0f1c1d535042c39fb74ed32192a471c045646  rerun1_stdout.txt
22abd97662e28750ae2c9c648ef9175e6746e9122f408fe852cf7b1de8b6d6e7  csp1_stdout.txt
fe293f9ab4e4f80ac8fb0351960f7cba406278d99afc8c19e624f9b883d07a20  results/process-findings.md
98e3e0f283ef759e30202bc78b13942bfaa151c90686ffbd3ecb7a18bd16dff2  sources/INDEX.txt
6435c9173a6d19352d5b3d6ade81272955a54a5424d7953ea1e6d8afe514c2a5  adr-draft/ADR-draft-opencv-csp.md
```

The identical `shutdown.json` hash in four runs (L0 #2, main, rerun, csp) is expected: their content is identical (CDP close, exit 0, 0.13 s). The L1 run differs (0.08 s).

Note on port numbers: ports are random per run (e.g. 57512, 57609, 57618/57619, 57626, 57643, 57649).

## 6. Runs, in chronological order

Exit codes: only L0 #2 has an exit code given to me (4). For the others the exit code was not saved in any file; the README maps PASS=0, FAIL=1, REVIEW=4.

Shared Chrome switches (rev 2+ runs): `--headless=new --no-first-run --no-default-browser-check --no-proxy-server --enable-precise-memory-info --js-flags=--expose-gc --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --disable-features=NetworkTimeServiceQuerying --enable-features=SkipListAccountsWithoutGaiaCookies,AvoidAutoTriggerListAccountsOnStale --remote-debugging-pipe` plus `--user-data-dir=<run>/profile --log-net-log=<run>/netlog.json` and the target URL. Rev 3 runs (rerun1, csp1) add `--disable-optimization-guide-model-downloads-for-benchmarking`.

### 6.1 L0 #1: baseline, `results/20261121T211715Z`

Command: `--phases baseline` (invocation not saved). Old (initial) analyzer and shutdown. Chrome switches: initial set only (`--disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --no-proxy-server`, no `--remote-debugging-pipe`).

Verdict as emitted: `overall: FAIL`, counts `{"pass": 1, "fail": 1}`; `B1 pass`, `B2 fail`.

Observed
- B1 pass: UA `HeadlessChrome/157.0.0.0`.
- B2 fail. Old rule: any non-loopback event is a "violation". Destinations counted in `observed.destinations`:
```
clients2.google.com:80 (4), clients2.google.com:None (1), 2001:4860:4860::8888:443 (6),
~notfound:80 (1), 127.0.0.1:57512 (25), 127.0.0.1:None (3), accounts.google.com:443 (12),
accounts.google.com:None (6), www.google.com:443 (4), www.google.com:None (2),
www.gstatic.com:443 (4), www.gstatic.com:None (2), ~notfound:443 (14)
```
- Listed violation URLs (query strings elided): `http://clients2.google.com/time/1/current?...`, `https://accounts.google.com/ListAccounts?...`, `https://www.google.com/async/folae?...`, `https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod?...`, plus `UDP_CONNECT`/`SOCKET_CONNECT` to `[2001:4860:4860::8888]:443`. 50 violation entries total (`netlog_violations` length), including `~notfound` resolver-sentinel events.
- Server A log: `GET /baseline.html` 200, `POST /report` 200 x2. `A_violations: []`, `B_requests: 0`.
- `netlog_truncated: true` (164 KB file ends mid-event-list, no JSON terminator). `chrome.stderr` contains `No rendezvous client, terminating process (parent died?)` and `GPU process exited unexpectedly: exit_code=15`.
- Shutdown: old `killpg(SIGTERM)`; no `shutdown.json` and no `shutdown` section in summary.

Interpretation: Chrome made background connection attempts on a blank page; the old analyzer could not tell blocked attempts from established connections, and the NetLog was truncated. The FAIL reflects a coarse rule plus an incomplete log. It is not a confirmed data leak, but this run cannot show that either way.

Unresolved: root cause of the "parent died" truncation was a hypothesis only (README: "root cause NOT confirmed"). The ladder in rev 2 is the attempted fix; it was not isolated as the cause.

### 6.2 L0 #2: baseline, `results/20261121T221428Z`

Command: `--phases baseline` (invocation not saved). Exit code 4 (per Orion). Revision 2 harness. Target `http://127.0.0.1:57609/baseline.html`.

Verdict as emitted: `overall: REVIEW`, counts `{"pass": 1, "review": 1}`; `B1 pass`, `B2 review`.

Observed
- Shutdown (`shutdown.json`): `method cdp_browser_close, forced false, browser_exit_code 0, total_shutdown_seconds 0.13, stragglers_present false, cdp_reply_head {"id":1,"result":{}}\0`.
- NetLog completeness: `events 659, truncated false, potentially_incomplete false, incomplete_reasons []`.
- Server A log: `GET /baseline.html` 200, `POST /report` 200 x2. `A_violations []`, `B_requests 0`, `loopback_violations []`.
- `external_report.counts_by_tier_attribution`: `attempted_blocked_or_failed/unattributed: 1`, `attempted_blocked_or_failed/browser_background: 2`.
  - `2001:4860:4860::8888` port 443: tier attempted_blocked_or_failed, `ERR_ADDRESS_UNREACHABLE`, attribution `unattributed`.
  - `www.google.com` `/async/folae`: attempted_blocked_or_failed, `ERR_NAME_NOT_RESOLVED`, `browser_background`.
  - `www.gstatic.com` `/ohttp_gateway/hpke_public_keys/v1/sbc_prod`: attempted_blocked_or_failed, `ERR_NAME_NOT_RESOLVED`, `browser_background`.
  - No `connection_established` or `data_transferred` observations. The earlier `clients2.google.com` time check and `accounts.google.com` ListAccounts requests were not seen.

Interpretation: with a complete NetLog, the only external attempts were three failed or blocked ones. The harness rule says these need a human look and are not a pass; verdict kept as REVIEW. Browser background traffic cannot be attributed to the page by this harness alone.

Unresolved: the `2001:4860:4860::8888` attempt is `unattributed` (no initiator evidence). `www.google.com/async/folae` and `www.gstatic.com/ohttp_gateway/...` are not suppressed by any confirmed Chrome switch (README). Whether switches caused the disappearance of the earlier `clients2`/`accounts` requests was not isolated.

### 6.3 L1: selftest, `results/20261121T222108Z`

Command: `--phases selftest` (invocation not saved). Revision 2 harness.

Verdict as emitted: `overall: PASS`, counts `{"pass": 10}`. (Only this phase. Per README, PASS means the monitor behaved as expected.)

Per-ID statuses (all `pass`) with key observed values:
```
C1  pass  {"status":404}
C2  pass  {"outcome":"rejected","name":"TypeError","message":"Failed to fetch"}
C2b pass  {"outcome":"resolved","type":"opaque"}
C4  pass  {"event":"error"}
M1  pass  serverlog A: GET /not-allowlisted-probe 404; NetLog URL seen on 127.0.0.1:57618
M2  pass  serverlog_B [] ; netlog_urls [] ; page_C2 rejected
M3  pass  serverlog B: GET /open-probe 200; NetLog URL seen on 127.0.0.1:57619
M4  pass  serverlog B: GET /xss-probe 200; NetLog URL seen on 127.0.0.1:57619
M5  pass  {"N2_flags_not_allowlisted":true,"N3_flags_B":true,"N4_flags_xss":true,"N1_status_on_selftest":"error"}
M6  pass  23 sub-checks true (same content as selfcheck.json below)
```
- Shutdown: `cdp_browser_close, forced false, exit 0, 0.08 s`. NetLog: `events 1490, truncated false, potentially_incomplete false`.
- Network external report: the same 3 observations as L0 #2 (IPv6 `ERR_ADDRESS_UNREACHABLE` unattributed; `www.google.com`, `www.gstatic.com` `ERR_NAME_NOT_RESOLVED` browser_background). In the selftest phase they are not gated by any test ID.

Interpretation: the monitor saw planted loopback probes where it should (planted 404, planted allowed-origin worker fetch, planted `innerHTML` image load) and did not see the CSP-blocked worker fetch. This is evidence about the monitor on this machine only, for loopback probes. It does not show the monitor would detect a real external request, because no real external request is made.

Unresolved: C4 deliberately contains an `innerHTML` use as a control (harness, not app).

### 6.3a Analyzer self-check, `$S/selfcheck.json`

`python3 -I analyze_netlog.py --selfcheck --out x.json` (documented form; exact invocation not saved). Synthetic events only, documentation-range addresses (203.0.113.5, 198.51.100.7), `.test` names; nothing contacted.

```
M6: status pass
good_events_not_flagged true; each_bad_event_flagged [true,true,true,true,true]; truncated_netlog_repaired true
tier_* sub-checks (20 listed, all true): blocked_browser_bg, sentinel_not_destination, query_not_recorded,
verdict_review_not_pass, udp_fail_unattributed, unattributed_review, udp_success_established,
established_fail, bytes_data, data_fail, page_attempt, page_attempt_fail, unknown, unknown_error,
zero_external_pass, incomplete_not_pass, incomplete_blocked_error, loopback_wrong_port_fail, meta_flags, absence_guard
```
(The `observed` object has 23 keys: `good_events_not_flagged`, `each_bad_event_flagged` (an array of 5 booleans), `truncated_netlog_repaired`, and 20 `tier_*` keys. All values are true.) The test of the analyzer was written by the same author as the analyzer, so it shows the analyzer matches its own expectations, not that the expectations are right.

### 6.4 L2 main #1: feasibility (no CSP), `results/20261121T222326Z`

Command: `--phases main` (invocation not saved), revision 2 harness (pre-memory split), target `http://127.0.0.1:57626/index.html`. stdout (`main_stdout.txt`):
```
phase run: main (only this phase was executed)
overall: FAIL {'pass': 10, 'error': 1, 'fail': 1, 'review': 1} (this phase only)
group feasibility (phase main): all_pass=False
summary: .../results/20261121T222326Z/summary.json
chrome shutdown: method=cdp_browser_close forced=False exit_code=0 seconds=0.13
```
Verdict as emitted: FAIL. Statuses: `Q0 pass, T1 pass, T2 pass, T3 pass, T4 pass, T5 pass, T6a pass, T6b error, T6c fail, N1 review, N2 pass, N3 pass, N4 pass`.

Observed (key values)
- Q0: `qr_benign true, qr_hostile true`.
- T1: `loadMs 162`, `missing []`, `Mat.isDeleted` is a function, `wasmHeapBytes 134217728`, build info as in section 2.
- T2: `grayInside 255, grayOutside 0, edgePixels 316, strayEdgePixels 0, 240x320, 1 channel`.
- T3: decoded `https://example.test/verify`, `exactMatch true`, `render {textEquals true, childElements 0, linkImgScriptEtc 0, docImgCount 0, docAnchorCount 0}`.
- T4: decoded `<img src="/xss-probe">`, `exactMatch true`, same render checks (0 elements created).
- T5: blank_white, black, noise_seed1, noise_seed2, half_qr each decoded `""`; `nonEmptyOrThrew 0`.
- T6a: `iterations 1050, tracked 6195, undeleted 0, iterationsWithLiveObjects 0`; kinds: clean 735 runs, inject 105 (105 threw), realerr 105 (105 threw), corrupt 105 (0 threw).
- T6b: status `error`, `invalidatedByControl: true, controlStatus: fail, original_status: pass`. Original: 10 batches all `134217728`, `plateau true`, `totalGrowthAfterWarmupBytes 0`.
- T6c: status `fail`. `leaks 20, bytesEach 1048576`, `minGrowthRequired 10485760`, `heapBefore 134217728, heapAfter 134217728, growthBytes 0`, `trackerFlaggedAll true`, `liveSetEmptyEachIteration true`; small 1 KiB leak `trackerFlagged true`; `cleanupLeftUndeleted 0`. The revision 2 gate required heap growth; heap did not grow, so the test failed even though the tracker flagged all planted leaks.
- N1 review: `counts_by_tier_attribution` unattributed 1, browser_background 3. Hosts: `2001:4860:4860::8888` (`ERR_ADDRESS_UNREACHABLE`, unattributed), `optimizationguide-pa.googleapis.com` `/v1:GetModels` (`ERR_NAME_NOT_RESOLVED`, browser_background), `www.google.com` `/async/folae`, `www.gstatic.com` `/ohttp_gateway/hpke_public_keys/v1/sbc_prod` (both `ERR_NAME_NOT_RESOLVED`, browser_background). `loopback_violations []`.
- N2 pass: `requests_A 21`, violations 0. N3 pass: B log `[]`, NetLog B URLs `[]`. N4 pass: no `xss-probe` or `example.test` hits.
- Shutdown cdp_browser_close, forced false, exit 0, 0.13 s. NetLog `events 4256, truncated false, potentially_incomplete false`.

Interpretation: OpenCV.js 5.1.0 loaded and ran in a worker without a CSP; synthetic image, QR decode (benign and hostile text rendered with `textContent`), and disposal tracking produced the values above. T6c failed by the old gate design (heap size, with a 128 MiB initial heap absorbing the 20 MiB planted leaks); that gate was changed in revision 3 (see 6.5). The failure is recorded as it happened.

Unresolved: T6b stayed `error` in this run. N1 stayed `review`.

### 6.5 L2 main rerun (revision 3), `results-rerun1/20261121T224055Z`

Command: `--phases main` (invocation not saved), revision 3 harness, target `http://127.0.0.1:57643/index.html`. stdout (`rerun1_stdout.txt`):
```
phase run: main (only this phase was executed)
overall: REVIEW {'pass': 12, 'review': 1} (this phase only)
group feasibility (phase main): all_pass=False
summary: .../results-rerun1/20261121T224055Z/summary.json
chrome shutdown: method=cdp_browser_close forced=False exit_code=0 seconds=0.13
```
Verdict as emitted: REVIEW (not PASS). Statuses: `Q0 pass, T1 pass, T2 pass, T3 pass, T4 pass, T5 pass, T6a pass, T6b pass, T6c pass, N1 review, N2 pass, N3 pass, N4 pass`.

Observed (key values; changes vs 6.4)
- T1: `loadMs 173`, `readinessPathTaken "thenable: cv.then(callback)"`, `matReadyOnFirstProbe true`, `factoryAwaited false`, `thenStrippedFromResult true`.
- T3/T4/T5: `detectAndDecode` signature `(gray, pts)` used every time; fallback `(gray)` never used; `both_failed 0`. Decoded values identical to 6.4.
- T6a: same counts as 6.4 (1050 iterations, 6195 tracked, 0 undeleted). `corruptQrNegativeControl`: 105 runs, 1 distinct decoded value `""` (105 times), 0 errors.
- T6b: 10 batches of 100 after 50 warm-up; all `heapByteLength 134217728`; `plateau true`; `totalGrowthAfterWarmupBytes 0`; `allocatorUsageMetric.available false` (names seen on module: `_malloc` only). Its own text: "ALLOCATION PLATEAU only ... NOT proof of no leak".
- T6c: tracker flagged 20 of 20 big and the 1 KiB small leak; `heapObservation.observation "heap did not grow"`, `growthBytes 0`, `gate false`. Pass is by tracker detection only; the heap did not grow.
- N1 review: `counts_by_tier_attribution` unattributed 1, browser_background 2 (IPv6 probe; `www.google.com`; `www.gstatic.com`; same as L0 #2). The `optimizationguide-pa.googleapis.com` attempt seen in 6.4 is absent (switch added in revision 3; effect not isolated). `loopback_violations []`.
- N2 pass `requests_A 21`; N3 pass; N4 pass.
- NetLog: `events 4173, truncated false, potentially_incomplete false`. Shutdown cdp_browser_close, forced false, exit 0, 0.13 s.

Interpretation: with the revision 3 memory design, T6a/b/c are separate checks and all passed. The overall is REVIEW because three blocked or failed background attempts remain, as in L0. Do not read this as a pass for the network phase. T6b is an allocation plateau on a 128 MiB heap that never grew, so it provides little leak discrimination; T6c shows the tracker sees leaks, T6a shows the reference pipeline deletes everything it tracks.

Unresolved: the revision 3 tests were changed after seeing the L2 #1 failure (T6c gate removed). This is a test change made after a failure, made by the harness author, and it was not approved or reviewed by a second party in the record I have. Natty should treat the T6c/T6b results accordingly.

### 6.6 CSP run, `results-csp1/20261121T224448Z`

Command: `--phases csp` (invocation not saved), revision 3 harness, target `http://127.0.0.1:57649/index.html`. Candidate policy served on `/index.html` and `/worker.js`:
`default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self'; img-src 'self' blob: data:; style-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`

stdout (`csp1_stdout.txt`):
```
phase run: csp (only this phase was executed)
overall: FAIL {'pass': 4, 'error': 3, 'notrun': 5, 'fail': 2, 'review': 1} (this phase only)
group policy_compatibility (phase csp): all_pass=False
note: P1 reported a policy failure; diag (L3) may be run separately with --phases diag if the operator approves. NOT launched.
summary: .../results-csp1/20261121T224448Z/summary.json
chrome shutdown: method=cdp_browser_close forced=False exit_code=0 seconds=0.13
```
Verdict as emitted: FAIL. Statuses: `Q0 pass, T1 error, T2 notrun, T3 error, T4 error, T5 notrun, T6a notrun, T6b notrun, T6c notrun, P1 fail, P2 pass, N1 review, N2 fail, N3 pass, N4 pass`.

Observed
- T1 error / P1 fail: `init_ok false`, `init_error`:
```
EvalError Evaluating a string as JavaScript violates the following Content Security Policy directive because 'unsafe-eval' is not an allowed source of script: script-src 'self' 'wasm-unsafe-eval'".
```
  `crossOriginIsolated_page false`, `crossOriginIsolated_worker false`, `violations []`, `violation_count 0`, `policyFailure true`, `wasm_unsafe_eval: "not established (init failed)"`.
- T3/T4 error "T1 failed" (decoded `""`). T2, T5, T6a, T6b, T6c `notrun` ("T1 failed").
- P2 pass: GET paths on A exactly `/index.html, /opencv.js, /page.js, /worker.js`.
- N2 fail: `requests_A 16`; violation `GET /qr/manifest.json 200 "not allowlisted"`. The server log shows `/qr/manifest.json` was served 200 to the page. Per Orion this is a harness issue (the path is missing from the N2 allowlist), not an application finding; the verdict stays FAIL as emitted.
- N1 review: IPv6 probe unattributed, `www.google.com` and `www.gstatic.com` browser_background, all `attempted_blocked_or_failed`. N3 pass; N4 pass.
- NetLog `events 2692, truncated false, potentially_incomplete false`. Shutdown cdp_browser_close, forced false, exit 0, 0.13 s.

Interpretation: under the candidate CSP (`'wasm-unsafe-eval'` only), OpenCV.js initialization threw an `EvalError` that names `'unsafe-eval'`. In this run, `'wasm-unsafe-eval'` was NOT sufficient. This is consistent with the dynamic-code sites cipher-review found in the file (that is review, not test evidence). The run does not tell which context (page or worker) raised the error.

Unresolved
- Harness gap: no `securitypolicyviolation` events were captured (`violations []`) even though a CSP error occurred. The harness cannot yet show which directive or context blocked what.
- N2 harness allowlist omits `/qr/manifest.json`.
- Whether `'unsafe-eval'` on the worker alone is sufficient, whether a header-less worker is unrestricted, and how Netlify combines path rules are untested (diag phase and a real Netlify header test were not run).

## 7. Cross-run summary (verdicts exactly as emitted)

| Run | Phase | Verdict | Notes |
|---|---|---|---|
| `20261121T211715Z` | baseline | FAIL | B1 pass, B2 fail; truncated NetLog; old analyzer |
| `20261121T221428Z` | baseline | REVIEW (exit 4) | B1 pass, B2 review |
| `20261121T222108Z` | selftest | PASS | 10/10 |
| `20261121T222326Z` | main | FAIL | T6c fail, T6b error, N1 review |
| `20261121T224055Z` | main (rev 3) | REVIEW | 12 pass, N1 review |
| `20261121T224448Z` | csp | FAIL | T1 error (EvalError), P1 fail, N2 fail (harness allowlist) |
| `selfcheck.json` | M6 | pass | 23 sub-checks |

Not run: `diag` (L3). Not tested: a real app, Netlify headers on a deployed preview, other browsers, an online-network test, screenshot-processing phase, accessibility.

## 8. Limitations

- Evidence comes from files produced by a harness written and run in this same session. Its runs were not independently re-executed. Nothing here has been re-run by me.
- Several harness revisions happened between runs; the earlier revision file hashes are not available.
- The raw artifacts live in a temporary directory that may be deleted on reboot; only their hashes are preserved here.
- Per `CLAUDE.md`, the architectural requirement stays a design goal. This file contains no basis for a public privacy claim.
