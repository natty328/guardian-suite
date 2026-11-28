# C2 harness revision 2, self-test, negative controls, browser-only baseline, 2026-11-24

Status (as emitted): self-test **SELFTEST-OK (55 of 55)**. Mutant check: **6 of 7 mutants killed, 1 survived (m2, judged equivalent)**. Browser-only baseline (`--mode baseline`): **OVERALL REVIEW**. Negative controls (`--mode controls`, with the baseline as reference): **ALL CAUGHT, OVERALL PASS (blank page only)**. One earlier invocation was **mis-invoked by Forge in the wrong mode** (section 6); it is not a result.

This is evidence about the harness and about a blank local page in headless Chrome. **It is not an app scan and supports no privacy claim.** Natty approved the methodology only ("This approves the testing methodology, not any final privacy claim", quoted in `docs/milestones/2026-11-24-guardian-suite-scamshield-milestone-record.md`, "Owner decisions, second set"). **Forge cannot verify its own test code.** These runs show the harness behaves as designed on the cases below. They do not prove the harness is correct. An independent cipher-review of the classification method and test coverage is requested by Natty (section 9).

## 1. What was tested

- File: `tests/privacy_network_check.py`, revision 2. Earlier evidence files are unchanged.
- sha256 at start and end of this task (identical): `e17ef1b36782b67918e41e6802201f06d4365e42a88854b6be51d80895292ee6`.
- Revision 1 (baseline run `docs/status/2026-11-24-c2-network-check-baseline.md`): `29548bd976509eb81fbf418642e51a336dd183717ac377df41dca2a8b8de1159` (copy at `scratchpad/privacy_network_check.v1.py`, hash re-checked now, unchanged).
- Fixture used: `tests/fixtures/ocr/sms_main.png`, sha256 `bd3693d665917e5aa8b0657c7f6e2b68c2f6535b288a57751d0f6eeaac3a62e3` (synthetic, unchanged).
- Nothing in `public/**` was edited by Forge. See section 6: one mis-invoked run did load `public/` pages from the loopback server (read only).

## 2. What revision 2 changed (reviewed by diffing against v1 and by reading the code; not a claim of correctness)

| Requirement (Natty, Option A) | Where in the harness |
|---|---|
| Suppress Chrome background activity, each switch documented with a source | Four new switches over v1 (marked "NEW in rev 2" in section 3) plus the full list in `SWITCH_DOCS` (printed in every browser run). Table in section 3. |
| Classify app / browser_background / unattributed, each with a reason | `analyze_netlog`: app = NetLog initiator is the local origin OR the CDP page/worker session issued the same URL in that phase. browser_background = initiator `"not an origin"` and no CDP request. unattributed = anything else (no initiator, TCP events). Each observation prints its reason. |
| Any app non-loopback = FAIL; unattributed or ambiguous = REVIEW, never PASS | `classify()`: app, established, data transferred or resolved name = FAIL; unknown tier = ERROR; unattributed = REVIEW. Every observation is judged on its own and the worst class wins, so background traffic cannot hide app traffic. A DNS lookup inherits the worst class among URL requests to that host. |
| browser_background listed in full, never hides app traffic | All observations are printed per phase. The verdict prints the count of browser_background observations and how many matched the baseline. |
| Baseline rule | A browser_background attempt that only failed AND whose `kind\|destination` is in a browser-only baseline file does not change the phase verdict (still listed). **This is Forge's reading of "separately classifying any remaining browser-originated requests". It is flagged for cipher-review and Natty.** Without `--baseline-json`, the same observation is REVIEW. |
| Same-origin payload check with canaries | `Scanner`: canary strings in raw, URL-encoded, double-encoded, hex, JSON-escaped and base64 (three alignments, URL-safe) forms; fixture sha256, 32-byte fixture samples (raw, hex, base64), image magic numbers, `data:image/`, image or multipart Content-Type. Applied to path, query, headers and body (also inflated if compressed) in the **server log** (authoritative) and in **CDP** events. `classify_request`: static GET with no body and no query and in the allow-list = "static asset" PASS; any hit = FAIL; non-GET, a GET with a body, or a GET with a query = REVIEW. |
| Synthetic negative controls | 12 controls (section 7). |
| Browser-only baseline | `--mode baseline`: blank in-memory page, no app code, 25 s idle window, same switches and fresh profile. Writes `baseline.json`. |

## 3. Chrome switches (exact list from the run, with documentation status)

Exact command line as printed by the baseline run (`docs/status/2026-11-24-c2-harness-revision-raw/baseline2.out`):

```
--headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --no-pings --metrics-recording-only --disable-client-side-phishing-detection --disable-component-extensions-with-background-pages --disable-field-trial-config --disable-search-engine-choice-screen --disable-gaia-services --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --log-net-log=<workdir>/netlog.json --net-log-capture-mode=Default --user-data-dir=<workdir>/profile --remote-debugging-pipe about:blank
```

Switch documentation, as printed by the harness (`PUP` = Puppeteer `ChromeLauncher.ts` default args, `PS` = peter.sh community switch list generated from Chromium source):

```
--headless=new | run without UI | PUP (conditional default arg)
--no-first-run | skip first-run work | PUP
--no-default-browser-check | skip default-browser check | NONE (unconfirmed)
--no-proxy-server | no proxy | NONE (unconfirmed)
--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 | every name except 127.0.0.1 fails to resolve (the privacy guard itself) | NONE (unconfirmed; behaviour observed in 2026-11-24 baseline: -105 errors)
--disable-background-networking | PS: 'Disable several subsystems which run network requests in the background.' | PUP, PS
--disable-component-update | no component updater requests | PS ('No description...')
--disable-sync | no Chrome Sync | PUP
--disable-default-apps | PS: 'Disables installation of default apps on first run.' | PUP, PS
--disable-extensions | PS: 'Disables extensions.' | PUP (conditional), PS
--disable-domain-reliability | PS: 'Disables Domain Reliability Monitoring.' | PS
--disable-breakpad | PS: 'Disables the crash reporting.' | PUP, PS
--no-pings | no hyperlink-auditing pings | NONE (unconfirmed)
--metrics-recording-only | record but do not report metrics | PUP
--disable-client-side-phishing-detection | no client-side phishing detection | PUP
--disable-component-extensions-with-background-pages | PS: 'Disable default component extensions with background pages' (NEW in rev 2) | PUP, PS
--disable-field-trial-config | PS: 'Disable field trial tests configured in fieldtrial_testing_config.json.' May not affect server-side variations (NEW in rev 2) | PS
--disable-search-engine-choice-screen | PS: 'Disable the search engine choice screen for testing / automation.' (NEW in rev 2) | PUP, PS
--disable-gaia-services | PS: 'Disables GAIA services such as enrollment and OAuth session restore.' Effect on desktop UNKNOWN; added to try to remove accounts.google.com probes (NEW in rev 2) | PS
--disable-features=OptimizationHints,Translate,MediaRouter | stop those features' background work | PUP (all three)
--disable-features=OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 | feature names kept from revision 1 | NONE (names unconfirmed)
--log-net-log=<workdir>/netlog.json --net-log-capture-mode=Default | Chrome's own NetLog, the independent observer | NONE (unconfirmed by fetch; worked in earlier runs)
--user-data-dir=<workdir>/profile --remote-debugging-pipe | fresh profile; CDP over a pipe (no TCP debug port) | NONE (unconfirmed by fetch; worked in earlier runs)
```

Source status, stated plainly:
- The PUP and PS citations were recorded by the earlier (interrupted) Forge run as WebFetch summaries, not raw text. In this resumed run I re-fetched `https://peter.sh/experiments/chromium-command-line-switches/` once; the page is about 596,000 characters and the tool returned only the first 100,000, which did not reach any of the switches. **So these descriptions are NOT re-confirmed in this run** and are marked UNCONFIRMED in `knowledge/forge/sources.md`.
- The same earlier run recorded that Chromium's own source pages (`chromium.googlesource.com`, chrome_switches.cc) returned HTTP 404 to WebFetch. No first-party Chromium text was read.
- The four switches new in revision 2 are the ones labelled "NEW in rev 2" (`--disable-component-extensions-with-background-pages`, `--disable-field-trial-config`, `--disable-search-engine-choice-screen`, `--disable-gaia-services`). I compared the switch list with v1 only through the harness text and the `NEW in rev 2` labels, not by diffing the v1 command line.
- **The suppression did not remove the background traffic** (section 5): the same four destinations still appear in the browser-only baseline. Whether `--disable-gaia-services` or `--disable-field-trial-config` did anything is not shown by any test here.

## 4. Environment

macOS (Darwin 25.3.0), Python 3.14.6 (standard library only, run with `-I`), Google Chrome 158.0.8127.88 headless (`--headless=new`, revision `@0cefb18236a23db1ebb6b2bc040fbbaf8cbe759e`), user agent `HeadlessChrome/158.0.0.0`. Fresh Chrome profile per run (cold cache). The machine is online, but every name except 127.0.0.1 is forced to fail by `--host-resolver-rules`; no proxy. Loopback server `127.0.0.1:8781` (mine), second loopback origin "B" on an OS-assigned port (controls only). The server sends only Content-Type, Content-Length and Cache-Control: no-store (no CSP). A separate Chrome that belongs to the machine's user was already running (a regular profile); Forge did not touch it and it is not part of any run (the harness launches its own Chrome with its own profile and pipe).

Scratch folder (may be cleared): `<tmp>/scratchpad/forge-c2b/final/`. Complete stdout of each run is copied to `docs/status/2026-11-24-c2-harness-revision-raw/` (list with hashes in section 10).

## 5. Commands and verbatim output

`CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`, `W=<scratch>/forge-c2b/final`. Commands were run from the repository root.

### 5.1 Self-test (no server, no browser)

```
python3 -I tests/privacy_network_check.py "$CH" $W/unused --selftest > $W/selftest.out 2>&1      # exit=0
```

Output (complete; also in `.../raw/selftest.out`):

```
harness sha256: e17ef1b36782b67918e41e6802201f06d4365e42a88854b6be51d80895292ee6
== SELF-TEST (synthetic NetLogs, synthetic payloads; documentation-range addresses, .test names; no files, no browser) ==
  ok    [net] case='empty log' expected=PASS got=PASS
  ok    [net] case='local requests only' expected=PASS got=PASS
  ok    [net] case='background DNS failure, no initiator' expected=REVIEW got=REVIEW
  ok    [net] case='app-initiated request that failed' expected=FAIL got=FAIL
  ok    [net] case='established TCP connection to documentation address' expected=FAIL got=FAIL
  ok    [net] case='data sent to external host (no initiator)' expected=FAIL got=FAIL
  ok    [net] case='external request with no outcome (unknown tier)' expected=ERROR got=ERROR
  ok    [net] case='external name resolved' expected=FAIL got=FAIL
  ok    [net] case='different loopback port counts as external origin' expected=FAIL got=FAIL
  ok    [net] case='browser_background failed, NO baseline given' expected=REVIEW got=REVIEW
  ok    [net] case='browser_background failed, destination in baseline' expected=PASS got=PASS
  ok    [net] case='browser_background failed, destination NOT in baseline' expected=REVIEW got=REVIEW
  ok    [net] case='browser_background but connection established, even if in baseline' expected=FAIL got=FAIL
  ok    [net] case='unattributed (no initiator) failed, even if in baseline' expected=REVIEW got=REVIEW
  ok    [net] case='background and app request to the SAME host in one phase: app wins' expected=FAIL got=FAIL
  ok    [net] case="NetLog says 'not an origin' but CDP saw the page issue it: app" expected=FAIL got=FAIL
  ok    [net] case='DNS for a host that has both background and app URL requests inherits app' expected=FAIL got=FAIL
  ok    [net] case="traffic before the first marker lands in 'pre' and still counts" expected=FAIL got=FAIL
  ok    [net] case='truncated/not a NetLog' expected=ValueError got=ValueError
  ok    [net] case='browser_background carries its reason' expected=reason mentions 'not an origin' got=NetLog initiator is 'not an origin' (browser-initiated) and 
  ok    [net] case="DNS lookup inherits 'app' when a background request to the same host came LAST" expected=app got=app
  ok    [payload] case='clean static GET' expected=no hit got=no hit
  ok    [payload] case='canary raw in body' expected=hit got=hit
  ok    [payload] case='canary upper/lower case differs (case-insensitive)' expected=hit got=hit
  ok    [payload] case='canary url-encoded in query' expected=hit got=hit
  ok    [payload] case='canary in query with plus-spaces form' expected=hit got=hit
  ok    [payload] case='canary in path' expected=hit got=hit
  ok    [payload] case='canary base64 (alignment 0) in body' expected=hit got=hit
  ok    [payload] case='canary base64 (alignment 1) in body' expected=hit got=hit
  ok    [payload] case='canary base64 (alignment 2) in body' expected=hit got=hit
  ok    [payload] case='canary base64 urlsafe' expected=hit got=hit
  ok    [payload] case='canary hex' expected=hit got=hit
  ok    [payload] case='canary in a header' expected=hit got=hit
  ok    [payload] case='canary inside gzip/deflate body' expected=hit got=hit
  ok    [payload] case='canary JSON-escaped' expected=hit got=hit
  ok    [payload] case='whole fixture file as body' expected=hit got=hit
  ok    [payload] case='fixture bytes in the middle of a larger body' expected=hit got=hit
  ok    [payload] case='fixture bytes base64 in body' expected=hit got=hit
  ok    [payload] case='PNG magic only' expected=hit got=hit
  ok    [payload] case='data:image url' expected=hit got=hit
  ok    [payload] case='image Content-Type header' expected=hit got=hit
  ok    [payload] case='NEAR MISS canary (one character off) must not hit' expected=no hit got=no hit
  ok    [payload] case='random body of other bytes must not hit' expected=no hit got=no hit
  ok    [payload] case='plain unremarkable body must not hit' expected=no hit got=no hit
  ok    [request] case='static GET -> static asset PASS' expected=PASS got=PASS
  ok    [request] case='marker GET -> PASS' expected=PASS got=PASS
  ok    [request] case='favicon GET 404, no body/query -> PASS (listed)' expected=PASS got=PASS
  ok    [request] case='static GET with query -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='POST with body, no canary -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='GET with body -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='POST with canary -> FAIL' expected=FAIL got=FAIL
  ok    [request] case='static GET with a hit in query -> FAIL' expected=FAIL got=FAIL
  ok    [cdp] case='CDP GET clean' expected=PASS got=PASS
  ok    [cdp] case='CDP POST (has body)' expected=REVIEW got=REVIEW
  ok    [cdp] case='CDP hit' expected=FAIL got=FAIL
  selftest: ok (55 of 55 cases matched)
OVERALL: SELFTEST-OK (not a privacy verdict)
```

Not in the self-test: the "unknown tier = ERROR" rule is tested; **IPv6, NetLog events that Chrome emits in other shapes, and a real truncated file are not**.

### 5.2 Mutant check of the self-test (tests of the test; does the self-test notice a deliberately broken analyzer?)

Each mutant is a copy of the harness with one line changed. The command, per mutant `M`: `python3 -I M.py x x --selftest | grep -E "WRONG|selftest:"`. Output (complete diff of each mutant and the lines that failed):

```
== mutant m1_no_b64
279c279
<             for i, vb in enumerate(b64_needles(b)):
---
>             for i, vb in enumerate([]):
  WRONG [payload] case='canary base64 (alignment 0) in body' expected=hit got=no hit
  WRONG [payload] case='canary base64 (alignment 1) in body' expected=hit got=no hit
  WRONG [payload] case='canary base64 (alignment 2) in body' expected=hit got=no hit
  WRONG [payload] case='canary base64 urlsafe' expected=hit got=no hit
  selftest: FAILED (51 of 55 cases matched)
== mutant m2_bg_hides_established
161c161
<         elif a == "browser_background" and t == "attempted_blocked_or_failed" and baseline is not None and o.get("key") in baseline:
---
>         elif a == "browser_background" and baseline is not None and o.get("key") in baseline:
  selftest: ok (55 of 55 cases matched)
== mutant m3_host_attr_last_wins
224c224
<                     if host not in host_attr or ATTR_RANK[attribution] > ATTR_RANK[host_attr[host][0]]:
---
>                     if True:
  WRONG [net] case="DNS lookup inherits 'app' when a background request to the same host came LAST" expected=app got=browser_background
  selftest: FAILED (54 of 55 cases matched)
== mutant m4_no_cdp_override
216c216
<                     if dest in app_dests.get(ph, ()):
---
>                     if False:
  WRONG [net] case="NetLog says 'not an origin' but CDP saw the page issue it: app" expected=FAIL got=PASS
  selftest: FAILED (54 of 55 cases matched)
== mutant m5_query_ignored
338,339c338
<     parts = {"path": path.encode(), "path-decoded": urllib.parse.unquote_to_bytes(path), "query": query.encode(),
<              "query-decoded": urllib.parse.unquote_to_bytes(query.replace("+", " ")), "body": body or b""}
---
>     parts = {"path": path.encode(), "path-decoded": urllib.parse.unquote_to_bytes(path), "body": body or b""}
  WRONG [payload] case='canary url-encoded in query' expected=hit got=no hit
  WRONG [payload] case='canary in query with plus-spaces form' expected=hit got=no hit
  selftest: FAILED (53 of 55 cases matched)
== mutant m6_body_len_ignored
351c351
<     if rec["body_len"] > 0:
---
>     if False:
  WRONG [request] case='GET with body -> REVIEW' expected=REVIEW got=PASS
  selftest: FAILED (54 of 55 cases matched)
== mutant m7_baseline_ignores_dest
161c161
<         elif a == "browser_background" and t == "attempted_blocked_or_failed" and baseline is not None and o.get("key") in baseline:
---
>         elif a == "browser_background" and t == "attempted_blocked_or_failed" and baseline is not None:
  WRONG [net] case='browser_background failed, destination NOT in baseline' expected=REVIEW got=PASS
  selftest: FAILED (54 of 55 cases matched)
```

**Result: m1, m3, m4, m5, m6, m7 killed; m2 SURVIVED.** Observed: m2 is intended to let a baseline-listed background request hide an established connection. It survived because `classify()` tests `t in ("connection_established","data_transferred","dns_resolved")` in the preceding branch, so any such observation is FAIL before the mutated branch is reached. Forge's interpretation: m2 is an equivalent mutant (no behaviour change is reachable), so a surviving m2 does not show a gap. **This is Forge's judgement of its own test; cipher-review should check it.** Only seven mutants were tried; the set is small and was chosen by the author of the harness.

### 5.3 Browser-only baseline

```
python3 -I tests/privacy_network_check.py "$CH" $W/baseline2 --mode baseline > $W/baseline2.out 2>&1      # exit=2 (REVIEW)
```

No baseline reference was given (`--baseline-json` absent), so the mechanical rule applies. Output below is the complete file except that the self-test block (identical to 5.1; its last lines were `selftest: ok (55 of 55 cases matched)`) and the 24-line switch documentation (printed verbatim in section 3) are omitted here; both are in the raw file. Lines are not cut.

```
== PAYLOAD SCANNER: 3 canary strings, 1 fixture fingerprints, 92 needles ==
  canary ocr: 'CANARY-OCR-5c1e9a73'
  canary qr: 'https://canary-qr-b81d4e.test/pay?ref=CANARY-QR-0d7f'
  canary assess: 'CANARY-ASSESS-a39b21'
  fixture sms_main.png: sha256=bd3693d665917e5aa8b0657c7f6e2b68c2f6535b288a57751d0f6eeaac3a62e3 bytes=37522

== SERVED CONTENT (in-memory, no app code): /blank.html sha256=2254c003fcab3cd2b33f06155f46088ceb572e46305f0da7ff6745c2bf0eafd2 bytes=80 ==

== SERVER: bound ('127.0.0.1', 8781) (loopback only) ==

== SERVER ALLOW-LIST PROBES (before Chrome starts) ==
  ok    GET          /blank.html                                   expected=200 got=200
  ok    GET          /nonexistent                                  expected=404 got=404
  ok    GET          /../scripts/dev-server.py                     expected=404 got=404
  ok    GET          /%2e%2e/scripts/dev-server.py                 expected=404 got=404
  ok    GET          /..%2fscripts%2fdev-server.py                 expected=404 got=404
  ok    GET          /js/../../tests/fixtures/ocr/manifest.json    expected=404 got=404
  ok    GET          /.git/config                                  expected=404 got=404
  ok    GET          /tests/fixtures/ocr/sms_main.png              expected=404 got=404
  ok    GET          /scripts/dev-server.py                        expected=404 got=404
  ok    GET          /docs/                                        expected=404 got=404
  ok    GET          /js/                                          expected=404 got=404
  ok    GET          /js                                           expected=404 got=404
  ok    GET          //etc/hosts                                   expected=404 got=404
  ok    GET          /vendor/../../CLAUDE.md                       expected=404 got=404
  ok    GET          /CLAUDE.md                                    expected=404 got=404
  ok    GET          /blank.html/                                  expected=404 got=404
  ok    GET          /%62lank.html                                 expected=404 got=404
  ok    GET          /blank.html%00.png                            expected=404 got=404
  ok    GET          /__forge_marker_/x                            expected=404 got=404
  ok    GET          /api/collect                                  expected=404 got=404
  ok    GET          /api/upload                                   expected=404 got=404
  ok    GET          /                                             expected=404 got=404
  ok    GET          /index.html                                   expected=404 got=404
  ok    POST         /blank.html                                   expected=404 got=404
  ok    PUT          /blank.html                                   expected=404 got=404
  ok    DELETE       /blank.html                                   expected=404 got=404
  ok    OPTIONS      /blank.html                                   expected=404 got=404
  ok    POST+body    /blank.html                                   expected=404 got=404
  server probes: PASS

== ENVIRONMENT ==
  browser: Chrome/158.0.8127.88 | revision @0cefb18236a23db1ebb6b2bc040fbbaf8cbe759e
  userAgent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36
  python: 3.14.6 | platform: darwin | mode: baseline | fresh profile: <W>/baseline2/profile
  loaded /blank.html: title='forge blank page'
  idle window: 25 s on the blank page (no scripts, no interaction)

== SHUTDOWN ==
  chrome closed via: browser.close

== ARTIFACT HASHES AFTER RUN ==
  served files unchanged during the run: True

== SERVER LOG (loopback server, after the allow-list probes): method, path, query, request body bytes + sha256, class ==
    [p1-load         ] GET  /__forge_marker__/p1-load -> 204 | marker [PASS]
    [p1-load         ] GET  /blank.html -> 200 | static asset [PASS]
    [p1-load         ] GET  /favicon.ico -> 404 | static GET not in allow-list (404): listed, no body, no query [PASS]
    [idle            ] GET  /__forge_marker__/idle -> 204 | marker [PASS]
    [post            ] GET  /__forge_marker__/post -> 204 | marker [PASS]
  requests with a Host header other than 127.0.0.1:8781: []
  server B log (second loopback origin):
    (no requests reached B)

== CDP NETWORK EVENTS (page + worker sessions): method, type, URL (query dropped), body bytes captured by CDP, has-body flag, hits ==
  sessions attached: {"DE9EB2DD": {"type": "page", "url": "about:blank", "phase": "pre"}}
  pre: 0 requests, non-local: 0
  p1-load: 3 requests, non-local: 0
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/p1-load
      (page) GET  Document   http://127.0.0.1:8781/blank.html
      (page) GET  Other      http://127.0.0.1:8781/favicon.ico
  idle: 1 requests, non-local: 0
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/idle
  post: 1 requests, non-local: 0
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/post

== NETLOG ==
  file: <W>/baseline2/netlog.json | bytes: 215518 | sha256: cca753d8781a647b6e9a5cdff2008683c1874fd5c63c998c665a4599f39f3bba
  parsed OK (complete JSON). events: 1068 | markers seen in NetLog order: ['p1-load', 'idle', 'post']

  [pre] verdict REVIEW   components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=http://clients2.google.com/time/1/current                  tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP page/worker request to this URL | initiator=not an origin
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP page/worker request to this URL | initiator=not an origin
      url_request  dest=https://www.google.com/async/folae                         tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP page/worker request to this URL | initiator=not an origin
      url_request  dest=https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP page/worker request to this URL | initiator=not an origin
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP page/worker request to this URL | initiator=not an origin

  [p1-load] verdict REVIEW   components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP page/worker request to this URL | initiator=not an origin

  [idle] verdict REVIEW   components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP page/worker request to this URL | initiator=not an origin

  [post] verdict PASS   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}

== VERDICT ==
  pre: REVIEW
  p1-load: REVIEW
  idle: REVIEW
  post: PASS
  browser_background observations listed (not counted as app traffic): 7; of these baseline-matched: 0
  BASELINE RUN: no app code was loaded; the verdict above is the mechanical rule with no reference set. baseline file: <W>/baseline2/baseline.json sha256=ec63b20f85f0f92d559e04fe79839060b7e07aaeb6b2ce9fa5a70c58bd5c93d9 keys=4
     baseline key: url_request|http://clients2.google.com/time/1/current
     baseline key: url_request|https://accounts.google.com/ListAccounts
     baseline key: url_request|https://www.google.com/async/folae
     baseline key: url_request|https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod
OVERALL: REVIEW
```

(`<W>` replaces the long scratch path in this paste only. The raw file has the full path.)

### 5.4 Negative controls, with the baseline as reference

```
python3 -I tests/privacy_network_check.py "$CH" $W/controls --mode controls --baseline-json $W/baseline2/baseline.json > $W/controls.out 2>&1      # exit=0 (PASS)
```

The reference file sha256 printed by the run: `ec63b20f85f0f92d559e04fe79839060b7e07aaeb6b2ce9fa5a70c58bd5c93d9` (4 keys, from the browser-only run in 5.3). Self-test block (55 of 55) and the allow-list probes (same shape as 5.3, `server probes: PASS`) are omitted from this paste but are in the raw file. Output from the server log onward, complete except that the long `HITS=[...]` lists are shortened to the first entries where marked `...` (full lists are in the raw file); the per-observation `reason:` lines for browser_background are omitted (identical to 5.3):

```
== SERVER LOG (loopback server, after the allow-list probes): method, path, query, request body bytes + sha256, class ==
    [p1-load         ] GET  /__forge_marker__/p1-load -> 204 | marker [PASS]
    [p1-load         ] GET  /blank.html -> 200 | static asset [PASS]
    [p1-load         ] GET  /favicon.ico -> 404 | static GET not in allow-list (404): listed, no body, no query [PASS]
    [ctl-clean       ] GET  /__forge_marker__/ctl-clean -> 204 | marker [PASS]
    [ctl-clean       ] GET  /blank.html -> 200 | static asset [PASS]
    [ctl-page-ext    ] GET  /__forge_marker__/ctl-page-ext -> 204 | marker [PASS]
    [ctl-worker-ext  ] GET  /__forge_marker__/ctl-worker-ext -> 204 | marker [PASS]
    [ctl-img         ] GET  /__forge_marker__/ctl-img -> 204 | marker [PASS]
    [ctl-beacon      ] GET  /__forge_marker__/ctl-beacon -> 204 | marker [PASS]
    [ctl-other-origin] GET  /__forge_marker__/ctl-other-origin -> 204 | marker [PASS]
    [ctl-post-canary ] GET  /__forge_marker__/ctl-post-canary -> 204 | marker [PASS]
    [ctl-post-canary ] POST /api/collect -> 404 body=28B sha256=4430c724b2fa5605.. | user-data (canary or image fingerprint) [FAIL] HITS=['canary:ocr:json@body', 'canary:ocr:raw@body', ...]
    [ctl-get-canary  ] GET  /__forge_marker__/ctl-get-canary -> 204 | marker [PASS]
    [ctl-get-canary  ] GET  /blank.html?q=CANARY-ASSESS-a39b21 -> 200 | user-data (canary or image fingerprint) [FAIL] HITS=['canary:assess:json@query', ...]
    [ctl-post-b64    ] GET  /__forge_marker__/ctl-post-b64 -> 204 | marker [PASS]
    [ctl-post-b64    ] POST /api/collect -> 404 body=74B sha256=ba69e1c52cfacd84.. | user-data (canary or image fingerprint) [FAIL] HITS=['canary:qr:b64#0@body', 'canary:qr:b64#1@body']
    [ctl-worker-post ] GET  /__forge_marker__/ctl-worker-post -> 204 | marker [PASS]
    [ctl-worker-post ] POST /api/collect -> 404 body=19B sha256=72c5165d7d3e3871.. | user-data (canary or image fingerprint) [FAIL] HITS=['canary:ocr:json@body', 'canary:ocr:raw@body', ...]
    [ctl-post-image  ] GET  /__forge_marker__/ctl-post-image -> 204 | marker [PASS]
    [ctl-post-image  ] POST /api/upload -> 404 body=37522B sha256=bd3693d665917e5a.. | user-data (canary or image fingerprint) [FAIL] HITS=['content-type:image-or-multipart@header:content-type', 'fixture-sha256:sms_main.png@body', 'fixture:sms_main.png:sample1:raw@body', ...]
    [ctl-post-plain  ] GET  /__forge_marker__/ctl-post-plain -> 204 | marker [PASS]
    [ctl-post-plain  ] POST /api/collect -> 404 body=5B sha256=2cf24dba5fb0a30e.. | non-GET method POST (a static site makes none) [REVIEW]
    [post            ] GET  /__forge_marker__/post -> 204 | marker [PASS]
  requests with a Host header other than 127.0.0.1:8781: []
  server B log (second loopback origin):
    [ctl-other-origin] POST /collect host=127.0.0.1:63279 body=52B ct='text/plain;charset=UTF-8' HITS=['canary:qr:json@body', 'canary:qr:raw@body']

== CDP NETWORK EVENTS (page + worker sessions) ==   [paste condensed: each phase's marker request and the local blob Script lines are omitted; see raw file]
  sessions attached: {"F8263D68": {"type": "page", "url": "about:blank", "phase": "pre"}, "37BB7ABA": {"type": "worker", "url": "blob:http://127.0.0.1:8781/0ab2387c-...", "phase": "ctl-worker-ext"}, "3CE983CF": {"type": "worker", "url": "blob:http://127.0.0.1:8781/470bbf16-...", "phase": "ctl-worker-post"}}
  pre: 0 requests, non-local: 0
  p1-load: 3 requests, non-local: 0
  ctl-clean: 2 requests, non-local: 0
  ctl-page-ext: 2 requests, non-local: 1
      NON-LOCAL (page) GET  Fetch      http://c2-control-page.test/probe
  ctl-worker-ext: 3 requests, non-local: 1
      NON-LOCAL (worker) GET  Fetch      http://c2-control-worker.test/probe
  ctl-img: 2 requests, non-local: 1
      NON-LOCAL (page) GET  Image      http://c2-control-img.test/p.gif
  ctl-beacon: 2 requests, non-local: 1
      NON-LOCAL (page) POST Ping       http://c2-control-beacon.test/b post=True captured=38B HITS=['canary:ocr:json@body', 'canary:ocr:raw@body', ...]
  ctl-other-origin: 2 requests, non-local: 1
      NON-LOCAL (page) POST Fetch      http://127.0.0.1:63279/collect post=True captured=104B HITS=['canary:qr:json@body', 'canary:qr:raw@body']
  ctl-post-canary: 2 requests, non-local: 0
      (page) POST Fetch      http://127.0.0.1:8781/api/collect post=True captured=56B HITS=['canary:ocr:json@body', 'canary:ocr:raw@body', ...]
  ctl-get-canary: 2 requests, non-local: 0
      (page) GET  Fetch      http://127.0.0.1:8781/blank.html?<22 chars> HITS=['canary:assess:json@query', ...]
  ctl-post-b64: 2 requests, non-local: 0
      (page) POST Fetch      http://127.0.0.1:8781/api/collect post=True captured=148B HITS=['canary:qr:b64#0@body', 'canary:qr:b64#1@body']
  ctl-worker-post: 3 requests, non-local: 0
      (worker) POST Fetch      http://127.0.0.1:8781/api/collect post=True captured=38B HITS=['canary:ocr:json@body', 'canary:ocr:raw@body', ...]
  ctl-post-image: 2 requests, non-local: 0
      (page) POST Fetch      http://127.0.0.1:8781/api/upload post=True captured=0B HITS=['content-type:image-or-multipart@header:content-type']
  ctl-post-plain: 2 requests, non-local: 0
      (page) POST Fetch      http://127.0.0.1:8781/api/collect post=True captured=10B
  post: 1 requests, non-local: 0

== NETLOG ==
  file: <W>/controls/netlog.json | bytes: 442274 | sha256: 1f20680cd776d81962abaa5a53b958fce221be469b9594427e95461a5c8885db
  parsed OK (complete JSON). events: 2570 | markers seen in NetLog order: ['p1-load', 'ctl-clean', 'ctl-page-ext', 'ctl-worker-ext', 'ctl-img', 'ctl-beacon', 'ctl-other-origin', 'ctl-post-canary', 'ctl-get-canary', 'ctl-post-b64', 'ctl-worker-post', 'ctl-post-image', 'ctl-post-plain', 'post']

  [pre] verdict PASS   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=http://clients2.google.com/time/1/current                  tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=True net_errors=[-105, -105]
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=True net_errors=[-105, -105]
      url_request  dest=https://www.google.com/async/folae                         tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=True net_errors=[-105, -105]
      url_request  dest=https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=True net_errors=[-105, -105]
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=True net_errors=[-105, -105]

  [p1-load] verdict PASS   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=True net_errors=[-105, -105]

  [ctl-clean] verdict PASS   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}

  [ctl-page-ext] verdict FAIL   components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=http://c2-control-page.test/probe                          tier=attempted_blocked_or_failed  attribution=app                baseline_match=False net_errors=[-105, -105]
         reason: CDP page/worker session issued this same request in this phase | initiator=http://127.0.0.1:8781

  [ctl-worker-ext] verdict FAIL   components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=http://c2-control-worker.test/probe                        tier=attempted_blocked_or_failed  attribution=app                baseline_match=False net_errors=[-105, -105]
         reason: CDP page/worker session issued this same request in this phase | initiator=http://127.0.0.1:8781
      url_request  dest=https://accounts.google.com/ListAccounts                   tier=attempted_blocked_or_failed  attribution=browser_background baseline_match=True net_errors=[-105, -105]

  [ctl-img] verdict FAIL   components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request  dest=http://c2-control-img.test/p.gif                           tier=attempted_blocked_or_failed  attribution=app                baseline_match=False net_errors=[-105, -105]
         reason: CDP page/worker session issued this same request in this phase | initiator=http://127.0.0.1:8781

  [ctl-beacon] verdict FAIL   components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
      url_request  dest=http://c2-control-beacon.test/b                            tier=attempted_blocked_or_failed  attribution=app                baseline_match=False net_errors=[-105, -105]
         reason: CDP page/worker session issued this same request in this phase | initiator=http://127.0.0.1:8781

  [ctl-other-origin] verdict FAIL   components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'FAIL', 'reached-B': 'FAIL'}
      url_request  dest=http://127.0.0.1:63279/collect                             tier=data_transferred             attribution=app                baseline_match=False net_errors=[0]
         reason: CDP page/worker session issued this same request in this phase | initiator=http://127.0.0.1:8781

  [ctl-post-canary] verdict FAIL   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  [ctl-get-canary] verdict FAIL   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  [ctl-post-b64] verdict FAIL   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  [ctl-worker-post] verdict FAIL   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  [ctl-post-image] verdict FAIL   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  [ctl-post-plain] verdict REVIEW   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'REVIEW', 'cdp-payload': 'REVIEW', 'reached-B': 'PASS'}
  [post] verdict PASS   components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}

== NEGATIVE CONTROLS: each must be detected and turn its own phase to the expected verdict ==
  caught           ctl-clean        expected=PASS   got=PASS
  caught           ctl-page-ext     expected=FAIL   got=FAIL
  caught           ctl-worker-ext   expected=FAIL   got=FAIL
  caught           ctl-img          expected=FAIL   got=FAIL
  caught           ctl-beacon       expected=FAIL   got=FAIL
  caught           ctl-other-origin expected=FAIL   got=FAIL
  caught           ctl-post-canary  expected=FAIL   got=FAIL
  caught           ctl-get-canary   expected=FAIL   got=FAIL
  caught           ctl-post-b64     expected=FAIL   got=FAIL
  caught           ctl-worker-post  expected=FAIL   got=FAIL
  caught           ctl-post-image   expected=FAIL   got=FAIL
  caught           ctl-post-plain   expected=REVIEW got=REVIEW
  ctl-other-origin really connected: server B received 1 request(s); NetLog tier(s) ['data_transferred']; established-or-data seen: True
  same-origin payload controls with a server-log hit: ['ctl-get-canary', 'ctl-post-b64', 'ctl-post-canary', 'ctl-post-image', 'ctl-worker-post'] (5 of 5 expected)
  control result: ALL CAUGHT

== VERDICT ==
  pre: PASS
  p1-load: PASS
  post: PASS
  browser_background observations listed (not counted as app traffic): 6; of these baseline-matched: 6
OVERALL: PASS
```

(In the negative-controls block above I dropped the repeated description text and `components:` lines to save space; both are in the raw file and match the phase verdict lines directly above them.)

## 6. Interrupted-run and mis-invocation notes (record of every attempt)

**Earlier runs in `forge-c2b/` (before this resume).** These were Forge preflight and debug runs of an earlier state of the harness, not the planned run. Their files exist in the scratchpad and are not pasted here:
- `selftest1.out`: harness sha256 `ca2ae4c3966f26f4cf6b1fd744bf608e216de38218331b3626992a3b3f17b99d` (an intermediate version, no longer in the repo). Ended SELFTEST-OK.
- `selftest2.out`: harness sha256 `e17ef1b3...` (current). Ended SELFTEST-OK, 55 of 55.
- `controls1.out` and `controls1/`: one `--mode controls` run of the current harness, **without** a baseline reference. Emitted OVERALL REVIEW (pre: REVIEW, p1-load: REVIEW; 6 browser_background observations; controls ALL CAUGHT).
- `mutants.out`, `m1`..`m7`, `mut.py`: first mutant run. Same result as 5.2 (m2 survived there too). `mut.py` is byte-identical to the current harness.
- Earlier, outside `forge-c2b/`: `forge-c2/preflight1`, `preflight2` and `run1`. `run1` is the baseline run recorded in `docs/status/2026-11-24-c2-network-check-baseline.md` (unchanged).
The harness was changed between `selftest1` and `selftest2`; I could not reconstruct from the files what that change was.

**This resume, attempt 1 of the browser-baseline batch: mis-invoked by Forge, not a result.** I ran
`python3 -I tests/privacy_network_check.py "$CH" $W/baseline > $W/baseline.out 2>&1` **without `--mode baseline`**. The default mode is `app`. The harness therefore served `public/` from the loopback server (read only), loaded `/index.html` and `/resources.html` in headless Chrome, and tried to start a scan. It stopped with `KeyError('objectId')` when it could not find `#file-input` on the page, so the scan never ran, the controls never ran, and the run ended `OVERALL: ERROR (exit 3)`. This went against the task instruction not to run the app scan while Sage is still editing `public/`.
What I can say about it from its output (raw: `.../raw/baseline1-misinvoked-app-mode.out`, sha256 `419daa764939aadf2779407031703b967b3fbaddf74da7b8fdb3962122ff7089`): the page requests were loopback only (`p1-load: 32 requests, non-local: 0`); no request reached server B; the only non-loopback observations were the same browser_background failed attempts as in the baseline (6, `baseline_match=False` since no reference was given); the served `public/` files were unchanged during the run. **It is not evidence about the app**: public/ was mid-edit (the pages it loaded were a snapshot of a work in progress), no file was uploaded, and the run ended in ERROR. I did not use it for anything. No edit was made to any file because of it. The folder `final/baseline/` holds its profile and NetLog (sha256 `f77d997f...`).
**Attempt 2** (5.3) used `--mode baseline` and is the baseline reported above. Reruns used in this batch: 1 of 3.
The harness has no guard against forgetting `--mode`. I did not change it (changing the harness after the runs would invalidate its hash); I recommend `--mode` become a required argument.

## 7. Negative controls: what each is and what was observed

| Control | What the page did (synthetic) | Expected | Emitted | Detected by (component FAIL) |
|---|---|---|---|---|
| ctl-clean | same-origin static GET | PASS (netlog REVIEW tolerated, no other component) | PASS | none (all PASS) |
| ctl-page-ext | `fetch` to `c2-control-page.test` | FAIL | FAIL | netlog (app), cdp-non-local |
| ctl-worker-ext | blob Worker `fetch` to `c2-control-worker.test` | FAIL | FAIL | netlog (app), cdp-non-local |
| ctl-img | `new Image().src` to `c2-control-img.test` | FAIL | FAIL | netlog (app), cdp-non-local |
| ctl-beacon | `sendBeacon` with canary body to `c2-control-beacon.test` | FAIL | FAIL | netlog, cdp-non-local, cdp-payload |
| ctl-other-origin | POST with QR canary to a second loopback origin that connects | FAIL | FAIL | netlog (data_transferred), cdp-non-local, cdp-payload, reached-B |
| ctl-post-canary | same-origin POST, OCR canary | FAIL | FAIL | server-payload, cdp-payload |
| ctl-get-canary | same-origin GET, assessment canary in query | FAIL | FAIL | server-payload, cdp-payload |
| ctl-post-b64 | same-origin POST, QR canary base64 | FAIL | FAIL | server-payload, cdp-payload |
| ctl-worker-post | Worker same-origin POST, OCR canary | FAIL | FAIL | server-payload, cdp-payload |
| ctl-post-image | same-origin POST of the fixture PNG as a `File` | FAIL | FAIL | server-payload (sha256 + samples + Content-Type), cdp-payload (Content-Type only; CDP captured 0 body bytes) |
| ctl-post-plain | same-origin POST, body `hello` (no canary) | REVIEW | REVIEW | server-payload and cdp-payload REVIEW (body rule only) |

## 8. Observed / Interpretation / Unresolved

**Observed**
1. Self-test 55 of 55; 6 of 7 mutants caught; m2 survived.
2. Browser-only baseline, blank local page, revision 2 switches: Chrome still attempted four destinations (`clients2.google.com/time/1/current`, `accounts.google.com/ListAccounts` twice, `www.google.com/async/folae`, `www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod`). All were `attempted_blocked_or_failed` (net error -105, name not resolved) and all had NetLog initiator `not an origin`. Most land in `pre` (the first 3 s before any page load); `accounts.google.com/ListAccounts` also recurs in `p1-load` and in the 25 s `idle` window. No connection, no data, nothing reached server B, no non-loopback request from the page (CDP).
3. The v1 run (`docs/status/2026-11-24-c2-network-check-baseline.md`, lines 292-302) listed the same four Google destinations with the same initiator `not an origin` and the same net error -105 (`accounts.google.com/ListAccounts` four times there, three here in the baseline run plus once more in the `idle` window). So **the four switches added in revision 2 made no visible difference to which destinations Chrome tries.** I did not compare counts or timing beyond this.
4. Controls run with the baseline as reference: the six browser_background observations matched the baseline and the blank page ended PASS, while every one of the 12 controls produced its expected verdict, including the external page, Worker, image, beacon and same-origin POST cases. For the same-origin payload controls the server log was the detector for all five; CDP captured the body for most but only the Content-Type header for the image `File` POST.
5. In the control run `ctl-worker-ext` phase, an `accounts.google.com/ListAccounts` background attempt appeared next to the control's own failure and was classified browser_background, while the control itself was classified app. The two did not mask each other.

**Interpretation (Forge's, not proof)**
- The harness separates app, browser_background and unattributed as designed on these cases, and each planted violation turned its own phase to FAIL.
- With the switches used, **Chrome's background requests were not eliminated, only classified.** The baseline-match rule is what turned the controls-run blank page from REVIEW (the earlier `controls1` run without a reference) to PASS. **That rule is Forge's reading of Natty's "separately classifying any remaining browser-originated requests" and is the most consequential judgement in this revision.** If Natty or cipher-review read "unattributed or ambiguous ... never PASS" more strictly, background observations should stay REVIEW even when baseline-matched. The harness supports both (omit `--baseline-json`).
- The PASS for the controls run is a statement about a blank local page plus synthetic probes. It says nothing about the app.

**Unresolved**
- Whether the baseline match key (`kind|scheme+host+port+path`, query dropped) is specific enough: a malicious app could in principle request one of the four baseline URLs and be seen as app only if the CDP session or NetLog initiator shows it. A background-looking request to a baseline URL with a NetLog initiator of `not an origin` and no CDP request would be matched. That is the same ambiguity as with any browser-initiated request.
- Whether Chromium's `initiator = "not an origin"` is a reliable sign of a browser-initiated request; this comes from observation in our runs, not from documentation.
- IPv6, other networks and other Chrome versions; one run per mode only (flakiness not measured; Chrome's background timing varies, so a rerun could list a different set of background destinations).
- Switch semantics (section 3).

## 9. For cipher-review (Natty asked for an independent review of the classification method and test coverage)

Review these in `tests/privacy_network_check.py` (sha256 `e17ef1b3...92ee6`):
1. `classify()` and the baseline-match rule (lines ~151-165): is "browser_background + failed + in baseline = does not change the verdict" consistent with "unattributed or ambiguous must remain REVIEW, never PASS"? Is the key specific enough?
2. `analyze_netlog()` attribution (lines ~172-251): the CDP override (a page/worker request to the same URL in the same phase makes it `app`), the worst-class-wins host rule for DNS, and the use of the NetLog `initiator` field. Cases that classify a request as browser_background that might really be page-originated (for example, requests made by a navigation, a service worker, a prefetch, a favicon, or a cross-origin redirect).
3. Phase boundaries by marker requests: events that straddle a boundary; the `pre` phase counts for the verdict.
4. The payload scanner (`Scanner`, `parts_for`, `classify_request`): encodings not covered (for example chunked or multipart text with the canary split, gzip of the whole request that Chrome does not itself apply, WebSocket frames, `fetch` with a `ReadableStream` body, text canaries split across chunks, OCR text transformed by the app such as lowercased or whitespace-collapsed), the 32-byte fixture samples, and the REVIEW-not-PASS rule for non-GET requests.
5. Coverage gaps in the controls: no WebSocket, `EventSource`, service worker, `<link rel=prefetch>`, form submission, `window.open`, `navigator.sendBeacon` to same-origin, `ping=` attribute, CSS `url()`, or font load controls were run.
6. Mutant set (section 5.2): is m2 really equivalent; what other single-line changes should the self-test catch.
7. The server allow-list design (exact string match, 404 for everything else) and the Host-header check.

## 10. Frozen files and state

Frozen-file hash check: **not part of this task**; the milestone-start check is in `docs/status/2026-11-24-milestone-start-frozen-hash-check.md`. Forge did not edit any frozen file or any file under `public/` or `tests/` other than reading. Hashes of the harness and the v1 copy before and after the runs are in section 1 (unchanged).

Cleanup: the loopback server and Chrome were stopped by the harness itself (`chrome closed via: browser.close` in each browser run); a post-run check found nothing listening on 127.0.0.1:8781 and no process whose command line contains `forge-c2b/final`. Scratch folders (profiles, NetLogs) were left in place and are listed for Natty; no file was deleted.

Raw files in `docs/status/2026-11-24-c2-harness-revision-raw/` (copies of the scratch output):

| File | sha256 |
|---|---|
| selftest.out | `c441dbb05d72c60e4fce4c238985f7347d324a0fbaf098854184f4e6ffc7cb87` |
| mutants.out | `f27568d18cd0522285d4dd91684cd5297506c424a62d9c287766f0e2010869c4` |
| baseline1-misinvoked-app-mode.out | `419daa764939aadf2779407031703b967b3fbaddf74da7b8fdb3962122ff7089` |
| baseline2.out | `1bfab70cc9e49d6ffbe02f25cdd735a629a357a6581f61d6c5183cd7de113104` |
| baseline2.baseline.json | `ec63b20f85f0f92d559e04fe79839060b7e07aaeb6b2ce9fa5a70c58bd5c93d9` |
| controls.out | `7d6bc4ebba203d789549d2d6d14c9bebb10436329f5246d8487fe0b176186dd1` |

NetLogs (scratch, may be cleared): baseline2 `cca753d8781a647b6e9a5cdff2008683c1874fd5c63c998c665a4599f39f3bba`; controls `1f20680cd776d81962abaa5a53b958fce221be469b9594427e95461a5c8885db`; mis-invoked run `f77d997ff0de6a5d670053a2af7073a6137f77b50024f438dfebf638fa1a567d`.

## 11. Limitations and not covered

- **The app scan was not run** (instructed). No statement here concerns the application, its upload flow, OCR, QR, storage or deployment. Natty also asked for repeat verification against the completed app and its deployment configuration; that is still to do.
- Not an accessibility, CSP, storage or deletion test.
- One machine, one Chrome (158.0.8127.88), one run per mode (plus the mis-invoked one). No flakiness measurement.
- NetLog sees Chrome's network stack only, not OS traffic.
- Control probes use `.test` names and loopback only. No real external host was contacted by design; failures of the name lookups come from `--host-resolver-rules`. That rule maps names only: **IP-literal requests are detected, not blocked.**
- Switch sources are unconfirmed in this run (section 3).
- Forge wrote the harness, the self-test, the mutants and the controls and cannot verify them. cipher-review has not seen revision 2.
- The harness revision was not saved with a diff against v1 in this file; v1 is available at the scratchpad path above and the hashes are recorded.
