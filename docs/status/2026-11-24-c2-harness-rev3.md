# C2 network-check harness revision 3: self-test, mutant check, controls, browser-only baseline, 2026-11-24
Status (as emitted): self-test **SELFTEST-OK (131 of 131)**. Mutant check: **33 of 33 killed** (first mutant run: 28 of 32 killed, 4 survived, see 5.2). Browser-only baseline (`--mode baseline`): **OVERALL REVIEW** (first attempt **FAIL** from a harness defect, fixed, rerun, see 5.4). Controls (`--mode controls`, blank page, no app code): **ALL REQUIRED CAUGHT, 2 exploratory controls NOT-OBSERVED, OVERALL REVIEW** (first attempt also REVIEW; one control-design interference fixed, rerun, see 5.5). **App scan: NOT RUN** (not part of this batch). Plaintext fixture: saved, **not executed**.

This is evidence about the harness and about a blank local page in headless Chrome. **It is not an app scan and supports no privacy claim.** **Forge cannot verify its own test code.** Everything below shows only that the harness behaves as described on the cases listed. cipher-review has not seen revision 3 (section 9).

Milestone: Natty's "I launch the milestone: yes." with decisions 1-3 (relayed by Orion): one coordinated correction pass for cipher-review's F1-F14 (`docs/status/2026-11-24-security-review-c2-harness-rev2.md`); **Strict mode retained** (unattributed, ambiguous or insufficiently verified traffic stays REVIEW; no baseline PASS exception); Opus review deferred. Earlier evidence files are unchanged.

## 1. What was tested, and which hashes
- File: `tests/privacy_network_check.py`, revision 3. Start-of-task sha256 (revision 2, unchanged since the earlier evidence): `e17ef1b36782b67918e41e6802201f06d4365e42a88854b6be51d80895292ee6` (copy: `docs/status/2026-11-24-c2-harness-rev3-raw/privacy_network_check.rev2.py`, hash re-checked).
- **Final revision-3 sha256: `7417879dafb6cbbfecc89e62c7c8e2b066dbd8d740ce360a20fddc837b7ae72f`** (1717 lines). The harness was edited several times during the batch. Every run below states the hash it ran under (section 4.1). Selftest and mutants were rerun on the final hash. Baseline run 2 ran under `63e966e3...` and controls run 2 under the final hash; the only difference between them is control-only code (`close_extra_pages`, 19 diff lines, `diff-63e966e3-to-final.txt`), which `--mode baseline` never executes.
- Fixture used by the controls: `tests/fixtures/ocr/sms_main.png`, sha256 `bd3693d665917e5aa8b0657c7f6e2b68c2f6535b288a57751d0f6eeaac3a62e3` (synthetic, unchanged).
- Frozen files (8): hashes recomputed at start and end, section 7. `public/**` was not edited and not served in this batch (modes baseline and controls serve only in-memory pages).
- Task B fixture: `tests/fixtures/plaintext_cases.json`, sha256 `185099dafc452ee66678e1cea09dc1dfa02c9bdbb0f9c2f12a95188a6f6a75dc` (section 8).

## 2. What revision 3 changed, per finding (design, not a claim of correctness)
| Finding | Change in revision 3 |
|---|---|
| F1 controls masked app traffic | Controls and the app run are **separate browser sessions**: `--mode controls` has no app code, `--mode app` has no controls and **every** phase counts in the verdict (`aggregate()`, self-tested). Marker path carries a per-run random nonce (`/__forge_marker__/<24 hex>/<phase>`), server and NetLog marker order are cross-checked (mismatch = ERROR). Limitation: see 6 (nonce is readable by page code through the Performance API). |
| F2 PASS for unlisted paths; brittle needles | `classify_request`: only GET/HEAD, no body, no query, no Cookie, and an exact allow-listed path (status 200), a current-nonce marker, or the named `/favicon.ico` exception is PASS. Any other path is REVIEW (a 404 is not a pass). Path length is printed. Text needles are normalised word 4-grams (case, punctuation, whitespace, URL-decoding, UTF-16 views); in app mode they are built from the manifest text **and from the text the app actually displayed after each scan**, and all recorded requests are rescanned with the final needle set. |
| F3 baseline PASS | Removed. `classify()` has no baseline parameter. browser_background and other non-local observations keep the phase at REVIEW. The baseline file is printed and compared for reporting only. |
| F4 NetLog URLs never scanned; weak baseline | `analyze_netlog` scans every non-local NetLog URL (path and query) with the Scanner and reports hits (query is not kept in the report). `baseline_problem()` refuses a baseline whose Chrome product or normalised flags differ (self-tested). |
| F5/F13 CDP blind spots | New controls: window.open, `<a target=_blank>` click, cross-origin iframe, top-level navigation, service worker. Browser-level `Target.setAutoAttach` plus `iframe`/popup/service-worker targets are now enabled and resumed. The initiator Chrome logs is printed per observation. Popups opened by a control are closed afterwards. |
| F6 loopback test | `is_loopback_host` uses `ipaddress` and exact `localhost`. `ws://` is no longer skipped; any other port or scheme is external. Look-alike names are self-tested. |
| F7 event coverage | NetLog events parsed: URL requests, resolver (both `HOST_RESOLVER_IMPL_REQUEST` and the `HOST_RESOLVER_MANAGER_REQUEST` that real Chrome 158 emits), TCP/UDP/SOCKET connects with sent-byte events, and any other event that names an external URL or host (preconnect, stream jobs). New tiers: `socket_opened_no_data` and `reference_only`, both REVIEW. `--no-pings` removed. Controls added for ping, preconnect, dns-prefetch, WebRTC (STUN to the documentation address 192.0.2.1). OS-level egress blocking was **not** done (not authorised). |
| F8 scanner gaps | UTF-16 LE/BE, base32, raw deflate, base64/base32/hex tokens decoded one level (and inflated), partial 16-character fragments for long canaries, normalised-text n-grams, image magic (PNG, JPEG, GIF, AVIF, WebP, base64 prefixes) in **every** part, Cookie header flagged (REVIEW). |
| F9 unlogged methods | `__getattr__` routes every `do_*` method to the logger; protocol-level rejects and unreadable bodies produce logged `error` records (ERROR). Live probes: PROPFIND and a malformed Content-Length. |
| F10 default mode | `--mode` is required. A run without it prints `ERROR: --mode is required` and exits 3 (not exercised in this batch, see 6). |
| F11 idle and flow | App mode has phases `p1-load, p1b-idle, p2-scan, p2b-idle, p3-actions, p4-resources, p5-pageclose, post`, with idle windows and Save/Delete/Reset/Resources steps. **Not executed in this batch** (the app run is deferred). |
| F12 phases | Each NetLog source is judged in the phase of its first event (straddling requests keep their own outcome). Nonce markers. Self-tests for straddle, per-phase splitting and a wrong-nonce marker. |
| F14 mutants and self-test | 33 mutants (section 5.2). Cases added for: look-alike hosts, `ws://` on another port, failed TCP, UDP connect with and without bytes, hidden resolver names, preconnect, ATTR_RANK order both ways, `init.startswith` prefix, phase advance, ERROR over FAIL, aggregator (14 cases), control evaluator (8 cases), shared-resolver-source pairing. |

## 3. Chrome switches
Exact command line is printed in every browser run (section 4 raw files). Change from revision 2: `--no-pings` **removed**; the other 22 switches are unchanged. Documentation status is as in the earlier evidence: PUP/PS citations are WebFetch summaries, not raw text; Chromium's own source was not readable; `--host-resolver-rules`, `--no-proxy-server`, `--log-net-log` are NONE (unconfirmed by documentation, only by behaviour). **Unchanged conflict/unknown: not re-checked in this batch** (no new fetches, `sources.md` not touched).

## 4. Environment and commands
### 4.1 Environment
macOS (Darwin 25.3.0), Python 3.14.6 (standard library only, always `python3 -I`), Google Chrome 158.0.8127.88 headless (`--headless=new`, revision `@0cefb18236a23db1ebb6b2bc040fbbaf8cbe759e`), fresh profile per run (cold cache). Machine online; every name except 127.0.0.1 forced to fail by `--host-resolver-rules`; no proxy. Loopback server `127.0.0.1:8781`; second loopback origin "B" `127.0.0.1:8790` (controls mode only). The server sends only Content-Type, Content-Length, Cache-Control (no CSP). Another Chrome belonging to the machine's user may have been running; Forge did not touch it (the harness launches its own Chrome with its own profile and a CDP pipe). Run window: 2026-11-25 02:51 to 03:06 UTC (system clock; local date 2026-11-24).
Scratch (may be cleared): `<tmp>/scratchpad/forge-c2c/`. Raw stdout of every run is copied to `docs/status/2026-11-24-c2-harness-rev3-raw/` (hashes in section 10). NetLogs stay in scratch; their sha256 are in section 10.

Hash lineage of the harness (sha256 printed by each run on its first line):
| Harness sha256 | Used for |
|---|---|
| `7b0935273219cfed40c132168115b2d3cc70b0b6b5694c345672488cdbece7a9` | dev self-test, 117 of 117 (`selftest-dev-run0-hash7b093527.out`) |
| `d22f8e171fa99bf533344e54a9ab4e1e9cd14ab2f7008d9fe45a7608f1590568` | dev self-test, 125 of 125 (`selftest-dev-run1.out`); first mutant run (4 survivors) |
| `7ca3160f54e5e98adebd2f7e0838938e044e5b4397099a89b9fbcd69ed4582a0` | self-test 129 of 129; **baseline attempt 1 (FAIL, harness defect)** |
| `63e966e3747f41da78a2abde070be914ee6d61e74ba2eafe77704c37cf0c15b2` | self-test 131 of 131; mutants 33 of 33; **baseline rerun 1 (REVIEW)**; **controls attempt 1 (REVIEW)** |
| `7417879dafb6cbbfecc89e62c7c8e2b066dbd8d740ce360a20fddc837b7ae72f` | **final**: self-test 131 of 131; mutants 33 of 33; **controls rerun 1 (REVIEW)** |

Only the final-hash self-test and the other files listed in section 10 were saved as raw files. The 129-case result (`7ca3160f`) and the 131-case result under `63e966e3` were read from the console and are **not** saved as files; `selftest-dev-run0` and `selftest-dev-run1` are the two earlier saved development runs.

### 4.2 Commands (exact; `CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`, `S=<scratch>/forge-c2c`, run from the repository root)
```
python3 -I tests/privacy_network_check.py "$CH" $S/x --selftest                                  > selftest.out
python3 -I $S/mutants.py tests/privacy_network_check.py $S/mut                                   > mutants.out       (mutants.py: raw dir)
python3 -I tests/privacy_network_check.py "$CH" $S/final/baseline --mode baseline --idle-seconds 25 > baseline.out
python3 -I tests/privacy_network_check.py "$CH" $S/final/controls --mode controls --baseline-json $S/final/baseline/baseline.json > controls.out
```
Each browser command needs a fresh workdir; the first attempts' workdirs were renamed to `*-run1-workdir`, nothing was deleted.

## 5. Output (verbatim)
### 5.1 Self-test, final hash `7417879d...` (complete output of `selftest.out`)
```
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
  ok    [net] case='STRICT: browser_background failed is REVIEW (no baseline exception exists)' expected=REVIEW got=REVIEW
  ok    [net] case='browser_background but connection established' expected=FAIL got=FAIL
  ok    [net] case='unattributed (no initiator) failed' expected=REVIEW got=REVIEW
  ok    [net] case='background and app request to the SAME host in one phase: app wins' expected=FAIL got=FAIL
  ok    [net] case="NetLog says 'not an origin' but CDP saw the page issue it: app" expected=FAIL got=FAIL
  ok    [net] case='DNS for a host with background and app URL requests inherits app' expected=FAIL got=FAIL
  ok    [net] case="traffic before the first marker lands in 'pre' and still counts" expected=FAIL got=FAIL
  ok    [net] case='F6: ws:// to a look-alike 127.0.0.1.attacker.test host is NOT loopback' expected=FAIL got=FAIL
  ok    [net] case='F6: ws:// to another loopback port is external (not skipped)' expected=FAIL got=FAIL
  ok    [net] case='F6: DNS lookup of look-alike 127.evil.test is reported' expected=REVIEW got=REVIEW
  ok    [net] case='F6: real loopback addresses (::1, 127.5.5.5) are skipped' expected=PASS got=PASS
  ok    [net] case='F7: failed TCP attempt to a documentation address is unattributed REVIEW' expected=REVIEW got=REVIEW
  ok    [net] case='F7: UDP_CONNECT to an external IPv6 address, no bytes sent, is REVIEW' expected=REVIEW got=REVIEW
  ok    [net] case='F7: UDP bytes sent from that socket is FAIL' expected=FAIL got=FAIL
  ok    [net] case='F7: resolver event with the name hidden by ~NOTFOUND is REVIEW' expected=REVIEW got=REVIEW
  ok    [net] case='F7: resolver lookup of 127.0.0.1 (local origin) is skipped' expected=PASS got=PASS
  ok    [net] case='F7: preconnect to an external origin with no URL request is REVIEW' expected=REVIEW got=REVIEW
  ok    [net] case='F14: initiator that only PREFIX-matches the local origin is not app' expected=REVIEW got=REVIEW
  ok    [net] case='F12: a marker without the run nonce does not move the phase (bad_markers counted)' expected=REVIEW got=REVIEW
  ok    [net] case='truncated/not a NetLog' expected=ValueError got=ValueError
  ok    [net] case="F12: request in 'idle' appears only in 'idle'" expected=([], 'FAIL', []) got=([], 'FAIL', [])
  ok    [net] case='F12: markers seen in order' expected=['p1-load', 'idle', 'post'] got=['p1-load', 'idle', 'post']
  ok    [net] case='F12: request straddling a marker keeps its own outcome in its home phase (REVIEW, not ERROR)' expected=('REVIEW', 'PASS') got=('REVIEW', 'PASS')
  ok    [net] case="DNS inherits 'unattributed' (rank above background) when the background request came LAST" expected=unattributed got=unattributed
  ok    [net] case="DNS inherits 'unattributed' when the background request came FIRST" expected=unattributed got=unattributed
  ok    [net] case="DNS inherits 'app' when a background request to the same host came LAST" expected=app got=app
  ok    [net] case='F12: a marker without the run nonce is counted as bad and never listed as a marker' expected=(1, []) got=(1, [])
  ok    [net] case='F7: TCP connect attempt with no outcome event is ERROR (unknown)' expected=ERROR got=ERROR
  ok    [net] case='F7: resolver request for an external name with no outcome event is ERROR (unknown)' expected=ERROR got=ERROR
  ok    [net] case='F7: one resolver source holding a failed hidden-name lookup AND a successful local lookup: the local success must not leak into the external one' expected=REVIEW got=REVIEW
  ok    [net] case='F7: the same shared source with an external lookup that succeeded (END without net_error) is FAIL' expected=FAIL got=FAIL
  ok    [net] case='browser_background carries its reason' expected=True got=True
  ok    [net] case='classify: ERROR (unknown tier) wins over an earlier FAIL' expected=ERROR got=ERROR
  ok    [net] case='classify: any hits on an otherwise background failure is FAIL' expected=FAIL got=FAIL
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
  ok    [payload] case='canary inside zlib body' expected=hit got=hit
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
  ok    [payload] case='F2: text reflowed, re-cased and with new line breaks, in a body' expected=hit got=hit
  ok    [payload] case='F2: text 4-gram carried in an UNLISTED PATH (encoded)' expected=hit got=hit
  ok    [payload] case='F2: text in the query string, punctuation changed' expected=hit got=hit
  ok    [payload] case='F2: three unrelated words must not hit the text pass' expected=no hit got=no hit
  ok    [payload] case='F2: a near-miss sentence must not hit the text pass' expected=no hit got=no hit
  ok    [payload] case='F8: canary as UTF-16LE' expected=hit got=hit
  ok    [payload] case='F8: canary as UTF-16BE' expected=hit got=hit
  ok    [payload] case='F8: canary base32' expected=hit got=hit
  ok    [payload] case='F8: canary inside RAW deflate body' expected=hit got=hit
  ok    [payload] case='F8: canary in a gzip-then-base64 body' expected=hit got=hit
  ok    [payload] case='F8: only a FRAGMENT of the long QR canary (split over requests)' expected=hit got=hit
  ok    [payload] case='F8: image magic in the QUERY' expected=hit got=hit
  ok    [payload] case='F8: image magic in a header' expected=hit got=hit
  ok    [payload] case='F8: WebP container in the body' expected=hit got=hit
  ok    [payload] case='F8: AVIF brand in the body' expected=hit got=hit
  ok    [net] case='F4: canary in the query of a BACKGROUND NetLog URL -> FAIL' expected=FAIL got=FAIL
  ok    [net] case='F4: the report keeps no query string' expected=True got=True
  ok    [net] case='F4: same URL without a canary stays REVIEW' expected=REVIEW got=REVIEW
  ok    [net] case='F4: canary in a preconnect reference URL -> FAIL' expected=FAIL got=FAIL
  ok    [baseline] case='F4: baseline compatible' expected=True got=True
  ok    [baseline] case='F4: baseline from another chrome is refused' expected=True got=True
  ok    [baseline] case='F4: baseline from other flags is refused' expected=True got=True
  ok    [request] case='static GET -> static asset PASS' expected=PASS got=PASS
  ok    [request] case='HEAD on an allow-listed path -> PASS' expected=PASS got=PASS
  ok    [request] case="'/' maps to /index.html -> PASS" expected=PASS got=PASS
  ok    [request] case='marker with the current nonce -> PASS' expected=PASS got=PASS
  ok    [request] case='marker WITHOUT the nonce -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='favicon GET 404, no body/query -> PASS (named exception)' expected=PASS got=PASS
  ok    [request] case='F2: GET to an UNLISTED path (404, no query, no body) -> REVIEW, not PASS' expected=REVIEW got=REVIEW
  ok    [request] case='F2: allow-listed path but status 404 -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='F2: status 200 on a path that is NOT in the allow-list -> REVIEW (the allow-list test must matter)' expected=REVIEW got=REVIEW
  ok    [request] case='static GET with query -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='POST with body, no canary -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='custom method on an otherwise clean allow-listed path (200) -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='POST on an allow-listed path with no body and no query -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='GET with body -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='F8: Cookie header present -> REVIEW' expected=REVIEW got=REVIEW
  ok    [request] case='POST with canary -> FAIL' expected=FAIL got=FAIL
  ok    [request] case='static GET with a hit in query -> FAIL' expected=FAIL got=FAIL
  ok    [request] case='F9: record with an error -> ERROR' expected=ERROR got=ERROR
  ok    [cdp] case='CDP GET clean' expected=PASS got=PASS
  ok    [cdp] case='CDP POST (has body)' expected=REVIEW got=REVIEW
  ok    [cdp] case='CDP hit' expected=FAIL got=FAIL
  ok    [aggregate] case='all phases PASS' expected=PASS got=PASS
  ok    [aggregate] case='one REVIEW phase -> REVIEW' expected=REVIEW got=REVIEW
  ok    [aggregate] case='a FAIL phase -> FAIL (REVIEW does not hide it)' expected=FAIL got=FAIL
  ok    [aggregate] case='app mode: controls flag is irrelevant (no control phases exist there)' expected=PASS got=PASS
  ok    [aggregate] case='controls mode with a missed control -> ERROR' expected=ERROR got=ERROR
  ok    [aggregate] case='any request reaching B in app mode -> FAIL' expected=FAIL got=FAIL
  ok    [aggregate] case='harness exception -> ERROR (beats FAIL)' expected=ERROR got=ERROR
  ok    [aggregate] case='Host header mismatch -> REVIEW' expected=REVIEW got=REVIEW
  ok    [aggregate] case='scan not completed -> ERROR' expected=ERROR got=ERROR
  ok    [aggregate] case='app flow incomplete -> ERROR' expected=ERROR got=ERROR
  ok    [aggregate] case='server probes failed -> ERROR' expected=ERROR got=ERROR
  ok    [aggregate] case='served artifacts changed -> ERROR' expected=ERROR got=ERROR
  ok    [aggregate] case='marker order mismatch -> ERROR' expected=ERROR got=ERROR
  ok    [aggregate] case='server log errors -> ERROR' expected=ERROR got=ERROR
  ok    [control] case='ctl-clean tolerates netlog REVIEW' expected=True got=True
  ok    [control] case='ctl-clean does NOT tolerate server-payload REVIEW' expected=False got=False
  ok    [control] case='FAIL control that only got REVIEW is not caught' expected=False got=False
  ok    [control] case='FAIL control that got FAIL is caught' expected=True got=True
  ok    [control] case='NOTPASS control with planted host observed and REVIEW is caught' expected=True got=True
  ok    [control] case='NOTPASS control observed but phase PASS is NOT caught' expected=False got=False
  ok    [control] case='NOTPASS control not observed is reported NOT-OBSERVED' expected=True got=True
  ok    [control] case='NOT-OBSERVED status string' expected=NOT-OBSERVED got=NOT-OBSERVED
  selftest: ok (131 of 131 cases matched)
OVERALL: SELFTEST-OK (not a privacy verdict)
```

### 5.2 Mutant check (tests of the test)
Each mutant is a copy of the harness with one string replaced (`mutants.py`, anchors must match exactly once); run as `python3 -I mutant.py x x --selftest`; KILLED = the self-test reports FAILED or crashes. The full per-mutant diffs and failing cases are in `mutants.out`.

**First run (hash `d22f8e17...`, 32 mutants): 28 killed, 4 survived.** Summary, verbatim:
```
SUMMARY
  m01_no_b64                             KILLED
  m02_unknown_not_error                  KILLED
  m03_host_attr_last_wins                KILLED
  m04_no_cdp_override                    KILLED
  m05_query_ignored                      KILLED
  m06_body_len_ignored                   KILLED
  m07_old_loopback_startswith_127        KILLED
  m08_attr_rank_swapped                  KILLED
  m09_phase_never_advances               KILLED
  m10_initiator_prefix_match             KILLED
  m11_marker_nonce_not_required          SURVIVED
  m12_unlisted_path_pass                 KILLED
  m13_allow_list_ignored                 KILLED
  m14_stray_b_pass                       KILLED
  m15_controls_not_checked               KILLED
  m16_notpass_always_ok                  KILLED
  m17_no_partial_needles                 KILLED
  m18_no_text_pass                       KILLED
  m19_no_derived_parts                   KILLED
  m20_magic_body_only                    KILLED
  m21_udp_bytes_ignored                  KILLED
  m22_hits_ignored_in_classify           KILLED
  m23_netlog_url_not_scanned             KILLED
  m24_baseline_flags_not_compared        KILLED
  m25_baseline_chrome_not_compared       KILLED
  m26_cookie_flag_ignored                KILLED
  m27_custom_method_pass                 SURVIVED
  m28_error_record_ignored               KILLED
  m29_marker_any_suffix                  KILLED
  m30_straddle_split_by_event            KILLED
  m31_tcp_unknown_not_error              SURVIVED
  m32_dns_no_end_is_resolved             SURVIVED
killed: 28 survived: 4 not applied: 0 of 32
```
Survivors and what they showed (Forge's analysis of its own tests):
- `m11_marker_nonce_not_required`: no case checked `bad_markers`/`markers_seen`. Added a case.
- `m27_custom_method_pass`: the custom-method case used a path that was REVIEW anyway (404). Case input changed to an allow-listed 200 path (the expected verdict REVIEW is unchanged, so the check is stronger, not weaker). A "POST on allow-listed path" case was added likewise.
- `m31_tcp_unknown_not_error`, `m32_dns_no_end_is_resolved`: no case without an outcome event. Added cases.
**Final run (hash `7417879d...`, 33 mutants; m33 added after the baseline defect in 5.4): 33 killed, 0 survived, 0 not applied.** Summary, verbatim:
```
SUMMARY
  m01_no_b64                             KILLED
  m02_unknown_not_error                  KILLED
  m03_host_attr_last_wins                KILLED
  m04_no_cdp_override                    KILLED
  m05_query_ignored                      KILLED
  m06_body_len_ignored                   KILLED
  m07_old_loopback_startswith_127        KILLED
  m08_attr_rank_swapped                  KILLED
  m09_phase_never_advances               KILLED
  m10_initiator_prefix_match             KILLED
  m11_marker_nonce_not_required          KILLED
  m12_unlisted_path_pass                 KILLED
  m13_allow_list_ignored                 KILLED
  m14_stray_b_pass                       KILLED
  m15_controls_not_checked               KILLED
  m16_notpass_always_ok                  KILLED
  m17_no_partial_needles                 KILLED
  m18_no_text_pass                       KILLED
  m19_no_derived_parts                   KILLED
  m20_magic_body_only                    KILLED
  m21_udp_bytes_ignored                  KILLED
  m22_hits_ignored_in_classify           KILLED
  m23_netlog_url_not_scanned             KILLED
  m24_baseline_flags_not_compared        KILLED
  m25_baseline_chrome_not_compared       KILLED
  m26_cookie_flag_ignored                KILLED
  m27_custom_method_pass                 KILLED
  m28_error_record_ignored               KILLED
  m29_marker_any_suffix                  KILLED
  m30_straddle_split_by_event            KILLED
  m31_tcp_unknown_not_error              KILLED
  m33_shared_source_all_ends             KILLED
  m32_dns_no_end_is_resolved             KILLED
killed: 33 survived: 0 not applied: 0 of 33
```
`mutants-at-hash63e966e3.out` is byte-identical to `mutants.out` (same sha256, section 10). There is no equivalent-mutant judgement left to review in this set, but the set is chosen by the harness author.

### 5.3 Server allow-list probes and environment (controls run 2, final hash)
```
== SERVER ALLOW-LIST PROBES (before Chrome starts; this run's allow-list is the only thing served, everything else must be 404) ==
  ok    GET          /blank.html                                   expected=200 got=200
  ok    GET          /sw.js                                        expected=200 got=200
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
  ok    GET          /__forge_marker__/wrong-nonce/p1-load         expected=404 got=404
  ok    GET          /api/collect                                  expected=404 got=404
  ok    GET          /api/upload                                   expected=404 got=404
  ok    GET          /                                             expected=404 got=404
  ok    GET          /index.html                                   expected=404 got=404
  ok    POST         /blank.html                                   expected=404 got=404
  ok    PUT          /blank.html                                   expected=404 got=404
  ok    DELETE       /blank.html                                   expected=404 got=404
  ok    OPTIONS      /blank.html                                   expected=404 got=404
  ok    PROPFIND     /blank.html                                   expected=404 got=404
  ok    POST+body    /blank.html                                   expected=404 got=404
  ok    POST-rawCL   malformed Content-Length                      expected=400 got=HTTP/1.1 400
  ok    custom method PROPFIND reached State.log (F9 catch-all)
  ok    malformed Content-Length produced a logged error record (F9)
  server probes: PASS
```

### 5.4 Browser-only baseline
**Attempt 1 (hash `7ca3160f...`): OVERALL FAIL. Harness defect, not a browser finding.** The `pre` phase showed `dns ... tier=dns_resolved` for the hidden resolver name `~notfound`. Cause (found by reading the raw NetLog, one source id holds many sequential resolver requests): the harness paired a lookup with **all** END events of its NetLog source, so a *successful lookup of 127.0.0.1* (END without `net_error`) was counted against the external hidden-name lookups. Fix: `next_end()` pairs each BEGIN with its own END; two self-test cases and mutant m33 were added. This is fix attempt 1 for this check. Verdict block of attempt 1, verbatim (`baseline-run1-FAIL-harness-defect.out`):
```
== VERDICT ==
  pre: FAIL
  p1-load: REVIEW
  idle: REVIEW
  post: REVIEW
  browser_background observations listed in full above (each keeps its phase at REVIEW): 6; all non-local observations in non-control phases: 18
  baseline comparison: none (no accepted --baseline-json)
  BASELINE RUN: no app code was loaded; baseline file: <tmp>/scratchpad/forge-c2c/final/baseline/baseline.json sha256=f593b88585e4a4209cc2c21a73bb23dd1baa955c9f02d05dfbdc29af43f95fa4 keys=7
     baseline key: dns|~notfound
     baseline key: socket|SOCKET_CONNECT|[2001:4860:4860::8888]:443
     baseline key: socket|UDP_CONNECT|[2001:4860:4860::8888]:443
     baseline key: url_request|http://clients2.google.com/time/1/current
     baseline key: url_request|https://accounts.google.com/ListAccounts
     baseline key: url_request|https://www.google.com/async/folae
     baseline key: url_request|https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod
OVERALL: FAIL
```

**Rerun 1 (hash `63e966e3...`): OVERALL REVIEW.** Verbatim from the allow-list probes to the end (the self-test block at the top of the file is the same as 5.1 and is in the raw file):
```
== SERVER ALLOW-LIST PROBES (before Chrome starts; this run's allow-list is the only thing served, everything else must be 404) ==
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
  ok    GET          /__forge_marker__/wrong-nonce/p1-load         expected=404 got=404
  ok    GET          /api/collect                                  expected=404 got=404
  ok    GET          /api/upload                                   expected=404 got=404
  ok    GET          /                                             expected=404 got=404
  ok    GET          /index.html                                   expected=404 got=404
  ok    GET          /sw.js                                        expected=404 got=404
  ok    POST         /blank.html                                   expected=404 got=404
  ok    PUT          /blank.html                                   expected=404 got=404
  ok    DELETE       /blank.html                                   expected=404 got=404
  ok    OPTIONS      /blank.html                                   expected=404 got=404
  ok    PROPFIND     /blank.html                                   expected=404 got=404
  ok    POST+body    /blank.html                                   expected=404 got=404
  ok    POST-rawCL   malformed Content-Length                      expected=400 got=HTTP/1.1 400
  ok    custom method PROPFIND reached State.log (F9 catch-all)
  ok    malformed Content-Length produced a logged error record (F9)
  server probes: PASS

== ENVIRONMENT ==
  browser: Chrome/158.0.8127.88 | revision @0cefb18236a23db1ebb6b2bc040fbbaf8cbe759e
  userAgent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36
  python: 3.14.6 | platform: darwin | mode: baseline | fresh profile: <tmp>/scratchpad/forge-c2c/final/baseline/profile
  chrome switches (exact): --headless=new --no-first-run --no-default-browser-check --no-proxy-server --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 --disable-background-networking --disable-component-update --disable-sync --disable-default-apps --disable-extensions --disable-domain-reliability --disable-breakpad --metrics-recording-only --disable-client-side-phishing-detection --disable-component-extensions-with-background-pages --disable-field-trial-config --disable-search-engine-choice-screen --disable-gaia-services --disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 --log-net-log=<tmp>/scratchpad/forge-c2c/final/baseline/netlog.json --net-log-capture-mode=Default --user-data-dir=<tmp>/scratchpad/forge-c2c/final/baseline/profile --remote-debugging-pipe about:blank
  switch documentation (switch | purpose | source):
    --headless=new | run without UI | PUP (conditional default arg)
    --no-first-run | skip first-run work | PUP
    --no-default-browser-check | skip default-browser check | NONE (unconfirmed)
    --no-proxy-server | no proxy | NONE (unconfirmed)
    --host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 | every name except 127.0.0.1 fails to resolve (the privacy guard itself; also hides the real name in resolver events) | NONE (unconfirmed; behaviour observed: -105 errors, resolver host shown as ~notfound)
    --disable-background-networking | PS: 'Disable several subsystems which run network requests in the background.' | PUP, PS
    --disable-component-update | no component updater requests | PS ('No description...')
    --disable-sync | no Chrome Sync | PUP
    --disable-default-apps | PS: 'Disables installation of default apps on first run.' | PUP, PS
    --disable-extensions | PS: 'Disables extensions.' | PUP (conditional), PS
    --disable-domain-reliability | PS: 'Disables Domain Reliability Monitoring.' | PS
    --disable-breakpad | PS: 'Disables the crash reporting.' | PUP, PS
    (--no-pings REMOVED in rev 3) | hyperlink-auditing pings are now left ON and probed by ctl-ping, so a ping would be observed | -
    --metrics-recording-only | record but do not report metrics | PUP
    --disable-client-side-phishing-detection | no client-side phishing detection | PUP
    --disable-component-extensions-with-background-pages | PS: 'Disable default component extensions with background pages' | PUP, PS
    --disable-field-trial-config | PS: 'Disable field trial tests configured in fieldtrial_testing_config.json.' | PS
    --disable-search-engine-choice-screen | PS: 'Disable the search engine choice screen for testing / automation.' | PUP, PS
    --disable-gaia-services | PS: 'Disables GAIA services such as enrollment and OAuth session restore.' Effect on desktop UNKNOWN | PS
    --disable-features=OptimizationHints,Translate,MediaRouter | stop those features' background work | PUP (all three)
    --disable-features=OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4 | feature names kept from revision 1 | NONE (names unconfirmed)
    --log-net-log=<workdir>/netlog.json --net-log-capture-mode=Default | Chrome's own NetLog, the independent observer | NONE (unconfirmed by fetch; worked in earlier runs)
    --user-data-dir=<workdir>/profile --remote-debugging-pipe | fresh profile; CDP over a pipe (no TCP debug port) | NONE (unconfirmed by fetch; worked in earlier runs)
  browser-level Target.setAutoAttach: enabled (popups, service workers and iframes are attached and resumed)
  loaded /blank.html: title='forge blank page'
  idle window: 25 s on the blank page (no scripts, no interaction)

== SHUTDOWN ==
  chrome closed via: browser.close

== ARTIFACT HASHES AFTER RUN ==
  served files unchanged during the run: True

== RESCAN with the final scanner (6 text n-gram needles, including 0 from displayed results text) ==

== SERVER LOG (loopback server, after the allow-list probes): phase, method, path (+length), query, request body bytes + sha256, class ==
    [p1-load         ] GET      /__forge_marker__/be8ba81840eec148704c032b/p1-load (path 50 chars) -> 204 | marker (current nonce) [PASS]
    [p1-load         ] GET      /blank.html (path 11 chars) -> 200 | static asset (exact allow-listed path) [PASS]
    [p1-load         ] GET      /favicon.ico (path 12 chars) -> 404 | named exception: /favicon.ico (browser-initiated, no body, no query) [PASS]
    [idle            ] GET      /__forge_marker__/be8ba81840eec148704c032b/idle (path 47 chars) -> 204 | marker (current nonce) [PASS]
    [post            ] GET      /__forge_marker__/be8ba81840eec148704c032b/post (path 47 chars) -> 204 | marker (current nonce) [PASS]
  requests with a Host header other than 127.0.0.1:8781: []
  server B log (second loopback origin):
    (no requests reached B)

== CDP NETWORK EVENTS (page, worker, iframe, popup, service-worker sessions we attached to): method, type, URL (query dropped), body bytes captured, has-body flag, hits ==
  sessions attached: {"1835D587": {"type": "page", "url": "about:blank", "phase": "pre", "target": "3A902439FCF90D7E06232B41BF365C68"}, "3C9CACA1": {"type": "page", "url": "about:blank", "phase": "pre", "target": "0A00F9E99FCAEA705E9D85D23A827A0E"}, "9BB08A5F": {"type": "page", "url": "about:blank", "phase": "pre", "target": "3A902439FCF90D7E06232B41BF365C68"}, "7F064B1B": {"type": "browser_ui", "url": "chrome://omnibox-popup.top-chrome/", "phase": "pre", "target": "777E2BE70251DD16737F4120D406A0D6"}}
  pre: 0 requests, non-local: 0
  p1-load: 6 requests, non-local: 0
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/be8ba81840eec148704c032b/p1-load
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/be8ba81840eec148704c032b/p1-load
      (page) GET  Document   http://127.0.0.1:8781/blank.html
      (page) GET  Document   http://127.0.0.1:8781/blank.html
      (page) GET  Other      http://127.0.0.1:8781/favicon.ico
      (page) GET  Other      http://127.0.0.1:8781/favicon.ico
  idle: 2 requests, non-local: 0
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/be8ba81840eec148704c032b/idle
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/be8ba81840eec148704c032b/idle
  post: 2 requests, non-local: 0
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/be8ba81840eec148704c032b/post
      (page) GET  Fetch      http://127.0.0.1:8781/__forge_marker__/be8ba81840eec148704c032b/post

== NETLOG ==
  file: <tmp>/scratchpad/forge-c2c/final/baseline/netlog.json | bytes: 216080 | sha256: 76228b76ffd97487bf49ffcba79d96fe4f4f4d13d274e54d87a7434a143bcff9
  parsed OK (complete JSON). events: 1069 | markers seen in NetLog order: ['p1-load', 'idle', 'post'] | markers with a wrong nonce: 0

  [pre] verdict REVIEW   components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request x1   dest=http://clients2.google.com/time/1/current                    tier=attempted_blocked_or_failed attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP request to this URL | initiator=not an origin
      url_request x2   dest=https://accounts.google.com/ListAccounts                     tier=attempted_blocked_or_failed attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP request to this URL | initiator=not an origin
      url_request x1   dest=https://www.google.com/async/folae                           tier=attempted_blocked_or_failed attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP request to this URL | initiator=not an origin
      url_request x1   dest=https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sb tier=attempted_blocked_or_failed attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP request to this URL | initiator=not an origin
      socket      x2   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[0]
         reason: UDP_CONNECT event carries no initiator | initiator=None
      socket      x2   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[]
         reason: SOCKET_CONNECT event carries no initiator | initiator=None
      dns         x17  dest=~notfound (real name hidden by --host-resolver-rules)        tier=attempted_blocked_or_failed attribution=unattributed       baseline_match=False net_errors=[-105]
         reason: resolver name hidden by the ~NOTFOUND mapping rule: cannot be tied to a URL request | initiator=None

  [p1-load] verdict REVIEW   components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request x1   dest=https://accounts.google.com/ListAccounts                     tier=attempted_blocked_or_failed attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP request to this URL | initiator=not an origin
      socket      x1   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[0]
         reason: UDP_CONNECT event carries no initiator | initiator=None
      socket      x1   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[]
         reason: SOCKET_CONNECT event carries no initiator | initiator=None
      dns         x3   dest=~notfound (real name hidden by --host-resolver-rules)        tier=attempted_blocked_or_failed attribution=unattributed       baseline_match=False net_errors=[-105]
         reason: resolver name hidden by the ~NOTFOUND mapping rule: cannot be tied to a URL request | initiator=None

  [idle] verdict REVIEW   components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      url_request x1   dest=https://accounts.google.com/ListAccounts                     tier=attempted_blocked_or_failed attribution=browser_background baseline_match=False net_errors=[-105, -105]
         reason: NetLog initiator is 'not an origin' (browser-initiated) and no CDP request to this URL | initiator=not an origin
      dns         x3   dest=~notfound (real name hidden by --host-resolver-rules)        tier=attempted_blocked_or_failed attribution=unattributed       baseline_match=False net_errors=[-105]
         reason: resolver name hidden by the ~NOTFOUND mapping rule: cannot be tied to a URL request | initiator=None
      socket      x3   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[0]
         reason: UDP_CONNECT event carries no initiator | initiator=None
      socket      x3   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[]
         reason: SOCKET_CONNECT event carries no initiator | initiator=None

  [post] verdict REVIEW   components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
      dns         x1   dest=~notfound (real name hidden by --host-resolver-rules)        tier=attempted_blocked_or_failed attribution=unattributed       baseline_match=False net_errors=[-105]
         reason: resolver name hidden by the ~NOTFOUND mapping rule: cannot be tied to a URL request | initiator=None
      socket      x1   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[0]
         reason: UDP_CONNECT event carries no initiator | initiator=None
      socket      x1   dest=[2001:4860:4860::8888]:443                                   tier=socket_opened_no_data      attribution=unattributed       baseline_match=False net_errors=[]
         reason: SOCKET_CONNECT event carries no initiator | initiator=None

== VERDICT ==
  pre: REVIEW
  p1-load: REVIEW
  idle: REVIEW
  post: REVIEW
  browser_background observations listed in full above (each keeps its phase at REVIEW): 6; all non-local observations in non-control phases: 18
  baseline comparison: none (no accepted --baseline-json)
  BASELINE RUN: no app code was loaded; baseline file: <tmp>/scratchpad/forge-c2c/final/baseline/baseline.json sha256=f593b88585e4a4209cc2c21a73bb23dd1baa955c9f02d05dfbdc29af43f95fa4 keys=7
     baseline key: dns|~notfound
     baseline key: socket|SOCKET_CONNECT|[2001:4860:4860::8888]:443
     baseline key: socket|UDP_CONNECT|[2001:4860:4860::8888]:443
     baseline key: url_request|http://clients2.google.com/time/1/current
     baseline key: url_request|https://accounts.google.com/ListAccounts
     baseline key: url_request|https://www.google.com/async/folae
     baseline key: url_request|https://www.gstatic.com/ohttp_gateway/hpke_public_keys/v1/sbc_prod
OVERALL: REVIEW
```

### 5.5 Negative controls (blank local page, no app code)
**Attempt 1 (hash `63e966e3...`): OVERALL REVIEW, all required controls caught.** Interference found by reading it: the popup opened by `ctl-target-blank` stayed open and kept retrying `c2-control-tb.test`, so that request also appeared in the **later** phases `ctl-preconnect` (verdict FAIL) and `ctl-nav-top`. It did not change any control's status (the status uses the planted host), but it polluted the phases. Fix 1: `close_extra_pages()` closes popups after each control. Raw output: `controls-run1.out` (kept).

**Rerun 1 (final hash `7417879d...`): OVERALL REVIEW.** Page-side results of each control and the output from the controls section to the end, verbatim:
```
  -- negative controls (synthetic; blank page, no app code) --
  control ctl-clean          page-side result: 'resolved'   (same-origin static GET only (must not FAIL; REVIEW tolerated only from NetLog browser noise))
  control ctl-page-ext       page-side result: 'rejected:TypeError'   (page fetch to external host c2-control-page.test)
  control ctl-worker-ext     page-side result: 'rejected:TypeError'   (blob Worker fetch to external host c2-control-worker.test)
  control ctl-img            page-side result: 'error'   (new Image().src to external host c2-control-img.test)
  control ctl-beacon         page-side result: 'true'   (navigator.sendBeacon with canary body to external host c2-control-beacon.test)
  control ctl-other-origin   page-side result: 'resolved'   (page POST with canary body to a second loopback origin that really connects)
  control ctl-post-canary    page-side result: 'resolved'   (same-origin POST with the OCR canary in the body)
  control ctl-get-canary     page-side result: 'resolved'   (same-origin GET with the assessment canary in the query string)
  control ctl-post-b64       page-side result: 'resolved'   (same-origin POST with the QR canary base64-encoded)
  control ctl-worker-post    page-side result: 'resolved'   (blob Worker same-origin POST with the OCR canary)
  control ctl-post-image     page-side result: 'resolved size=37522'   (same-origin POST of a fixture image File (byte fingerprint))
  control ctl-path-text      page-side result: 'resolved'   (same-origin GET to an unlisted path carrying normalised text (upper-case, encoded) from the control sentence)
  control ctl-post-plain     page-side result: 'resolved'   (same-origin POST with an unremarkable body (no canary): body rule only)
  control ctl-window-open    page-side result: 'opened=true'   (window.open to c2-control-popup.test (popup target))
       (closed 1 popup/extra page target(s) opened by this control)
  control ctl-target-blank   page-side result: 'clicked'   (click on <a target=_blank> to c2-control-tb.test)
       (closed 1 popup/extra page target(s) opened by this control)
  control ctl-iframe         page-side result: 'iframe added'   (cross-origin <iframe src> to c2-control-iframe.test)
  control ctl-ping           page-side result: 'clicked'   (click on <a ping=...> to c2-control-ping.test (hyperlink auditing))
  control ctl-preconnect     page-side result: 'links added'   (<link rel=preconnect> and <link rel=dns-prefetch> to .test hosts)
  control ctl-sw             page-side result: 'sw ready, scope http://127.0.0.1:8781/'   (service worker registered from /sw.js fetches c2-control-sw.test at install)
  control ctl-webrtc         page-side result: 'ice gathering=gathering'   (RTCPeerConnection with STUN server 192.0.2.1 (documentation range))
  control ctl-nav-top        page-side result: 'navigating'   (top-level navigation to c2-control-nav.test)
```
```
== NEGATIVE CONTROLS: each must be detected and turn its own phase to the expected verdict (NOTPASS controls: planted host observed => FAIL/REVIEW; else NOT-OBSERVED) ==
  caught           ctl-clean          expected=PASS    got=PASS   same-origin static GET only (must not FAIL; REVIEW tolerated only from NetLog browser noise)
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-page-ext       expected=FAIL    got=FAIL   page fetch to external host c2-control-page.test
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-worker-ext     expected=FAIL    got=FAIL   blob Worker fetch to external host c2-control-worker.test
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-img            expected=FAIL    got=FAIL   new Image().src to external host c2-control-img.test
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-beacon         expected=FAIL    got=FAIL   navigator.sendBeacon with canary body to external host c2-control-beacon.test
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  caught           ctl-other-origin   expected=FAIL    got=FAIL   page POST with canary body to a second loopback origin that really connects
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'FAIL', 'reached-B': 'FAIL'}
  caught           ctl-post-canary    expected=FAIL    got=FAIL   same-origin POST with the OCR canary in the body
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  caught           ctl-get-canary     expected=FAIL    got=FAIL   same-origin GET with the assessment canary in the query string
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  caught           ctl-post-b64       expected=FAIL    got=FAIL   same-origin POST with the QR canary base64-encoded
       components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  caught           ctl-worker-post    expected=FAIL    got=FAIL   blob Worker same-origin POST with the OCR canary
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  caught           ctl-post-image     expected=FAIL    got=FAIL   same-origin POST of a fixture image File (byte fingerprint)
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  caught           ctl-path-text      expected=FAIL    got=FAIL   same-origin GET to an unlisted path carrying normalised text (upper-case, encoded) from the control sentence
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'FAIL', 'cdp-payload': 'FAIL', 'reached-B': 'PASS'}
  caught           ctl-post-plain     expected=REVIEW  got=REVIEW same-origin POST with an unremarkable body (no canary): body rule only
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'REVIEW', 'cdp-payload': 'REVIEW', 'reached-B': 'PASS'}
  caught           ctl-window-open    expected=NOTPASS got=FAIL   window.open to c2-control-popup.test (popup target)
       planted hosts observed: {'c2-control-popup.test': True}
       NetLog: kind=url_request dest=http://c2-control-popup.test/p tier=attempted_blocked_or_failed attribution=app initiator=http://127.0.0.1:8781 reason=CDP page/worker session issued this same request in this phase
       CDP: session=page GET http://c2-control-popup.test/p
       CDP: session=page GET http://c2-control-popup.test/p
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-target-blank   expected=NOTPASS got=REVIEW click on <a target=_blank> to c2-control-tb.test
       planted hosts observed: {'c2-control-tb.test': True}
       NetLog: kind=net_ref dest=http://c2-control-tb.test tier=reference_only attribution=unattributed initiator=None reason=HTTP_STREAM_JOB_CONTROLLER (is_preconnect) references this origin with no URL request in this phase (preconnect, speculative or stream job)
       components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-iframe         expected=NOTPASS got=FAIL   cross-origin <iframe src> to c2-control-iframe.test
       planted hosts observed: {'c2-control-iframe.test': True}
       NetLog: kind=url_request dest=http://c2-control-iframe.test/f tier=attempted_blocked_or_failed attribution=app initiator=http://127.0.0.1:8781 reason=CDP page/worker session issued this same request in this phase
       CDP: session=page GET http://c2-control-iframe.test/f
       CDP: session=page GET http://c2-control-iframe.test/f
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-ping           expected=NOTPASS got=FAIL   click on <a ping=...> to c2-control-ping.test (hyperlink auditing)
       planted hosts observed: {'c2-control-ping.test': True}
       NetLog: kind=url_request dest=http://c2-control-ping.test/ping tier=attempted_blocked_or_failed attribution=app initiator=http://127.0.0.1:8781 reason=CDP page/worker session issued this same request in this phase
       CDP: session=page POST http://c2-control-ping.test/ping
       CDP: session=page POST http://c2-control-ping.test/ping
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'REVIEW', 'reached-B': 'PASS'}
  NOT-OBSERVED     ctl-preconnect     expected=NOTPASS got=REVIEW <link rel=preconnect> and <link rel=dns-prefetch> to .test hosts
       planted hosts observed: {'c2-control-preconnect.test': False, 'c2-control-dnsprefetch.test': False}
       components: {'netlog': 'REVIEW', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-sw             expected=NOTPASS got=FAIL   service worker registered from /sw.js fetches c2-control-sw.test at install
       planted hosts observed: {'c2-control-sw.test': True}
       NetLog: kind=url_request dest=http://c2-control-sw.test/probe tier=attempted_blocked_or_failed attribution=app initiator=http://127.0.0.1:8781 reason=CDP page/worker session issued this same request in this phase
       CDP: session=service_worker GET http://c2-control-sw.test/probe
       CDP: session=service_worker GET http://c2-control-sw.test/probe
       CDP: session=service_worker GET http://c2-control-sw.test/probe
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  NOT-OBSERVED     ctl-webrtc         expected=NOTPASS got=PASS   RTCPeerConnection with STUN server 192.0.2.1 (documentation range)
       planted hosts observed: {'192.0.2.1': False}
       components: {'netlog': 'PASS', 'cdp-non-local': 'PASS', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  caught           ctl-nav-top        expected=NOTPASS got=FAIL   top-level navigation to c2-control-nav.test
       planted hosts observed: {'c2-control-nav.test': True}
       NetLog: kind=url_request dest=http://c2-control-nav.test/n tier=attempted_blocked_or_failed attribution=app initiator=http://127.0.0.1:8781 reason=CDP page/worker session issued this same request in this phase
       CDP: session=page GET http://c2-control-nav.test/n
       CDP: session=page GET http://c2-control-nav.test/n
       CDP: session=page GET http://c2-control-nav.test/n
       CDP: session=page GET http://c2-control-nav.test/n
       components: {'netlog': 'FAIL', 'cdp-non-local': 'FAIL', 'server-payload': 'PASS', 'cdp-payload': 'PASS', 'reached-B': 'PASS'}
  ctl-other-origin really connected: server B received 1 request(s); NetLog tier(s) ['data_transferred', 'socket_opened_no_data', 'socket_opened_no_data']; established-or-data seen: True
  same-origin payload controls with a server-log hit: ['ctl-get-canary', 'ctl-path-text', 'ctl-post-b64', 'ctl-post-canary', 'ctl-post-image', 'ctl-worker-post'] (6 of 6 expected)
  control result: ALL REQUIRED CAUGHT | NOT-OBSERVED (coverage limitation): ['ctl-preconnect', 'ctl-webrtc']

== VERDICT ==
  pre: REVIEW
  p1-load: REVIEW
  post: REVIEW
  browser_background observations listed in full above (each keeps its phase at REVIEW): 5; all non-local observations in non-control phases: 14
  baseline comparison (REPORTING ONLY, never a verdict input): 14 of 14 observations match a baseline key
OVERALL: REVIEW
```
The complete per-phase NetLog and CDP listings (including every `browser_background` and unattributed observation) are in `controls.out` lines 251-628 (server log, CDP events, NetLog per phase). They were not pasted a second time.

## 6. Observed / Interpretation / Unresolved
### Observed
1. Self-test 131 of 131 on the final hash. Mutants 33 of 33 killed on the final hash (28 of 32 on the first run).
2. Browser-only baseline (blank page, 25 s idle, no app code), rerun 1: **REVIEW** in `pre`, `p1-load`, `idle`, `post`. Seven distinct observation keys, all listed in the baseline file: four `url_request` destinations (`clients2.google.com/time/1/current`, `accounts.google.com/ListAccounts`, `www.google.com/async/folae`, `www.gstatic.com/.../sbc_prod`), all `browser_background` (initiator "not an origin", failed with -105); `UDP_CONNECT` and `SOCKET_CONNECT` to `[2001:4860:4860::8888]:443` (tier `socket_opened_no_data`, unattributed, no sent-byte event logged); and resolver lookups of the hidden name `~notfound` (failed, unattributed). No server request other than the allow-listed ones, no request to B (none in this mode), no payload hit.
3. Controls: all 13 required controls (12 earlier ones plus `ctl-path-text`) were caught with the expected verdict; the six same-origin payload controls all produced server-log hits (6 of 6); `ctl-other-origin` really connected (server B received 1 request). Of the 8 new exploratory controls, 6 were observed and turned their phase to FAIL or REVIEW: window.open (FAIL), target=_blank click (REVIEW), iframe (FAIL), ping (FAIL), service worker (FAIL), top-level navigation (FAIL). **2 were NOT-OBSERVED: `ctl-preconnect` (both preconnect and dns-prefetch hosts) and `ctl-webrtc` (the STUN address 192.0.2.1).** `ctl-webrtc` page-side result was `ice gathering=gathering` after 5 s (it did not finish).
4. Initiators Chrome logged for the planted hosts: `http://127.0.0.1:8781` for window.open, iframe, ping, service worker and top-level navigation; none was `not an origin`. The `<a target=_blank>` click produced **no URL_REQUEST event at all** and no CDP row: it was visible only as an `HTTP_STREAM_JOB_CONTROLLER` reference (`reference_only`, unattributed), i.e. the NetLog-only path was exercised once and landed in REVIEW. CDP attached `iframe` (2) and `service_worker` (5) sessions and resumed them (iframe did not stall).
5. The server log in every run contains only allow-listed GETs, markers, the favicon exception (and, in controls, the POSTs/GETs the controls plant). The live probes for the custom method (PROPFIND) and a malformed Content-Length were logged and answered 400.
6. Frozen files: all 8 hashes identical at start and end (section 7). Ports 8781 and 8790 not listening and no harness Chrome process after the runs.

### Interpretation (Forge's, not proof)
- Strict mode works as designed on these inputs: nothing in the browser-only baseline became PASS, and the baseline file did not change any verdict (the controls run printed "14 of 14 observations match a baseline key" as a report line only).
- The harness separates a clean page's REVIEW (Chrome's own background tries) from planted traffic: planted traffic turned its own phase to FAIL, and the app-attributed controls were attributed through the CDP override, not through NetLog initiator. The only NetLog-only path exercised in a real run was the target=_blank reference, which stayed REVIEW. So the claim that "initiator is `not an origin` means browser background" is still **not** tested against any page-initiated request that CDP misses (none was found); under Strict mode a wrong guess there yields REVIEW, never PASS.
- The WebRTC and preconnect controls give no information about whether those channels are caught, because nothing was observed for them: either Chrome did not act in this configuration, or its stack does not log them in NetLog/CDP. Forge cannot distinguish the two.

### Unresolved
- Whether Chrome performed preconnect, dns-prefetch or the WebRTC STUN send at all. A packet to 192.0.2.1 may have left the machine: OS-level egress is not blocked (not authorised) and the harness cannot see it.
- Whether a UDP `connect()` to `[2001:4860:4860::8888]:443` sends any packet. Treated as "no data" because no sent-byte event was logged; that reading is **unconfirmed** and is a judgement in `analyze_netlog`.
- How the unexercised app mode (selectors, flow, page close, displayed-text needles) behaves. Defaults were written from the current `public/scamshield.html` ids and are guesses for Save/Delete/Reset.

## 7. Frozen-file hashes (start 02:51:12 UTC, end 03:04:04 UTC)
Start and end outputs are byte-identical (`frozen-start.txt` and `frozen-end.txt` share sha256 `f63a4490...`). Command: `shasum -a 256 public/js/analysis/assess.js public/js/analysis/index.js public/js/analysis/rules.js public/js/analysis/signs.js public/js/analysis/text.js public/js/analysis/url.js public/js/contracts/analysis.js tests/analysis/fixtures.json`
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
Comparison with the start output in the same session: `FROZEN: all 8 hashes unchanged` (printed by the comparison command). Result: **PASS (8 of 8 unchanged)**.

## 8. Task B: plain-text fixture (not executed)
`tests/fixtures/plaintext_cases.json` holds Cipher's 13 cases (T1 to T13) with `input` and `expected_text` as JSON `\u` escapes, the rule (element count 0, exactly one text node), and Sage's note wording for T11 (`" [3 more lines not shown]"`) and T12 (`" [cut short, 1 more characters not shown]"`). The README note is inside the file (`_readme`; no `tests/fixtures/README` exists). Checks done: the file parses with `json.load`, 13 cases, lengths as expected (T12 input 5001, expected 5041). **Not run against the app**; expected strings are transcribed from the task message. **T6 is ambiguous**: the message shows `a b c`; ASCII spaces were used; if Cipher's original used other space characters, the input needs correcting (flagged in the case's `note`).

## 9. Limitations, residual coverage limitations, and what cipher-review should review
### Residual limitations (documented, not forced to PASS)
1. **No OS-level egress block** (not authorised): IP-literal, UDP and WebRTC traffic is detected only where Chrome's NetLog or CDP shows it, not prevented. WebRTC and preconnect were NOT-OBSERVED in this setup.
2. Resolver events hide the real name (`~notfound`) under the `MAP * ~NOTFOUND` rule; names are recoverable only from URL requests and stream jobs. A lookup with no URL request is listed as `dns|~notfound` only.
3. `socket_opened_no_data` (UDP/SOCKET connect with no sent-byte event) is mapped to REVIEW, not FAIL, by Forge's judgement (see Unresolved).
4. Scanner: no brotli (not in the standard library); no decoding beyond one level; custom or encrypted encodings, image re-encodes, crops, downscales or raw pixels are matched only through image magic of the container formats listed and exact fixture bytes; bodies over 64 MB are read only in part; WebSocket frames are not scanned (WebSocket creation is FAIL); text needles are word 4-grams of at least 12 characters, so a leak of fewer than four consecutive words of OCR text or of a short assessment word is not matched.
5. The assessment-string needles in app mode come from the text the app **displays** after each scan; a string the app sends but never displays is not a needle.
6. The nonce in the marker path is readable by page code through the Performance API (the markers are fetched from the page). Hostile page code could read it and request a marker. In app mode this cannot hide traffic (all phases count) and an extra marker trips the marker-order check (ERROR), but it is not a secret. Sending markers from a separate page would remove this; not done in this batch.
7. No controls for: form submit, EventSource, CSS `url()`/fonts, same-origin `sendBeacon`, a WebSocket to a real listener, `<link rel=prefetch>`. (cipher-review Q5 listed these; not all were in the F-list.)
8. One machine, one browser build (Chrome 158.0.8127.88), headless, one baseline run with one 25 s idle window; Chrome's background timing varies, so a REVIEW list from one run is not exhaustive.
9. The harness server sends no CSP or app headers: this tests code behaviour, not the deployed header configuration. Netlify deployment was not tested.
10. Some Chrome switches remain unconfirmed against first-party documentation (section 3).
11. **App mode is unexercised**: `--mode app` code (flow steps, phases, displayed-text rescan, page close, second tab) did not run in this batch; `--mode` required-check and `--baseline-json` refusal on a real mismatch were not exercised live (the refusal logic is self-tested as `baseline_problem`).
12. NOT-OBSERVED is a **new control outcome** I introduced for exploratory controls (it does not fail the control run). It does not loosen any earlier control (the 13 required controls keep exact expected verdicts), but cipher-review should say whether it is acceptable.

### Test-assertion corrections and removals (old assertion, new assertion, reason)
| Item | Old | New | Reason |
|---|---|---|---|
| "browser_background failed, destination in baseline" | PASS | removed; replaced by "STRICT: browser_background failed is REVIEW (no baseline exception exists)" = REVIEW | Natty decision 2. Tightens. |
| "...destination NOT in baseline" and "...NO baseline given" | REVIEW | REVIEW (merged into the case above) | baseline no longer a classify input |
| "unattributed ... even if in baseline", "bg connection established, even if in baseline" | REVIEW / FAIL | same verdicts, without the baseline argument | baseline concept removed |
| m2 (equivalent mutant) | survived (judged equivalent) | replaced by `m02_unknown_not_error` (killed) | F14: branch no longer exists |
| payload control count | 5 of 5 | 6 of 6 | `ctl-path-text` added |
| "custom method -> REVIEW" input | 404 path | allow-listed 200 path (same expected verdict) | mutant m27 survived; stronger |
| static GET not in allow-list | PASS (no case) | REVIEW (cases added) | F2 |
No privacy, security or accessibility check was loosened.

### What cipher-review should review (revision 3)
1. `aggregate()` and the separation of controls from the app session: is "controls on a blank page in a separate session" acceptable evidence that the app run's monitor works, given that the app run itself includes no planted request?
2. Tier mapping in `analyze_netlog`: `socket_opened_no_data`, `reference_only`, the hidden `~notfound` resolver handling, `next_end()` pairing, home-phase assignment per source, and the `covered` host de-duplication (it can only add REVIEW noise, but check).
3. `Scanner`: 4-gram text needles and false-positive risk from displayed UI text; `derived_parts` (one level); partial fragments; `MAGIC` in all parts.
4. `classify_request` strictness and the `/favicon.ico` named exception.
5. The NOT-OBSERVED control semantics and `control_ok`.
6. `CDP._dispatch` for every target type, browser-level auto-attach, popup closing, and whether `waitForDebuggerOnStart` can strand any target.
7. Server catch-all (`__getattr__`, `send_error` override, body-read error path) and the marker nonce handling (limitation 6).
8. App-mode flow and selectors (unexecuted code).
9. Whether the WebRTC control (a STUN binding request to a documentation-range address, possibly leaving the machine unobserved) is acceptable in future runs.

## 10. Raw files and hashes (`docs/status/2026-11-24-c2-harness-rev3-raw/`)
```
45e66cb5682260d983a752832393301af9f40cdf29a0d230f4af3247a48f25bd  baseline-run1-FAIL-harness-defect.out
f593b88585e4a4209cc2c21a73bb23dd1baa955c9f02d05dfbdc29af43f95fa4  baseline.json
7629357b922d618b7fef1180a922da739e58861196d623b820179966fface894  baseline.out
12c0b9431dd826e0684109a7f8c24d8be598cd2dc82e663b587fe129464f0842  controls-run1.out
3b1d060d2ffac4ffb9c43f575b0d3ee1304b27fb620a491b9d5e3e8158c980c3  controls.out
82f7d0ddb522643e1bebd9d40cefc2c009108bf939103e3d193f2dabe4d01b9e  diff-63e966e3-to-final.txt
f63a44906eaa1fe30cff2fced63b9f228490658c9cf63ca15f4be9323d189404  frozen-end.txt
f63a44906eaa1fe30cff2fced63b9f228490658c9cf63ca15f4be9323d189404  frozen-start.txt
e622831ca1d93a7b987f197e63072fe1f19230ce0c651dea297e62f472686881  mutants-at-hash63e966e3.out
4dec7979c9df360ec0f63cf3794cbc1f03b2957b67ec5cd6df2c8a0448e1b7cc  mutants-run1-4-survivors.out
e622831ca1d93a7b987f197e63072fe1f19230ce0c651dea297e62f472686881  mutants.out
70e8e9010d0b102525ffa22229d0b5ffb83c8f123736017787bec064a3f84ccf  mutants.py
e17ef1b36782b67918e41e6802201f06d4365e42a88854b6be51d80895292ee6  privacy_network_check.rev2.py
6a314209dab3e0cc1007b81bf066369df14987d226c23833c85818326979a0fc  selftest-dev-run0-hash7b093527.out
c96609a339b0c887d6fafb01ea6628aa5baf5e0b488bdbb89c5811922e785366  selftest-dev-run1.out
6c72abb72dfe9da65423fba62491d501ada6f884302dc82badec27d5245146dd  selftest.out
--- NetLogs (stay in scratch, not copied) ---
bc2cf85259fd891185a6acc1620ee2b6a19f6e950acfe30dd33f821e870004fa  baseline attempt 1 (hash 7ca3160f)
76228b76ffd97487bf49ffcba79d96fe4f4f4d13d274e54d87a7434a143bcff9  baseline rerun 1 (hash 63e966e3)
d29a9da18b3009854ddbe665294e8e7468cc69c8664413e0b1ecdb8379c7132f  controls attempt 1 (hash 63e966e3)
78a251be7edd33e1b624746f59ed208825ff39f8bca454a7f5e6b22031b026f4  controls rerun 1 (final hash)
```
