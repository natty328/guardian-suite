# C2 network-check harness revision 4 (G1, G2 corrections), 2026-11-25
Status (as emitted): self-test **SELFTEST-OK (162 of 162)**. Mutant check **47 of 47 killed** (33 old + 14 new). Controls (`--mode controls`): **ALL REQUIRED CAUGHT, 1 pinned NOT-OBSERVED (ctl-preconnect), OVERALL REVIEW**. Browser-only baseline (`--mode baseline`): **OVERALL REVIEW**. **App scan: NOT RUN** (a targeted cipher-review of G1/G2 comes first). Plaintext fixture T6: corrected, **not executed**.

This is evidence about the harness and a blank local page in headless Chrome. **It is not an app scan and supports no privacy claim.** **Forge cannot verify its own test code**: the new self-test cases and mutants were written by the same author as the code they test. cipher-review has not seen revision 4.

Authority: Natty's "I launch the milestone: yes." and her approval of the G1/G2 corrections, Strict mode retained, G3/G4/G6/G7 documented, T6 restored, and cleanup of named temporary files (relayed by Orion, 2026-11-25). Reviewed finding source: `docs/status/2026-11-24-security-review-c2-harness-rev3.md` (not test evidence). No installs, downloads, git, or `public/**` edits. Earlier evidence files are unchanged.

## 1. Correction to rev3 evidence (`docs/status/2026-11-24-c2-harness-rev3.md`)
That file's Observed, Interpretation and Unresolved sections **omitted two things that its own raw output contained**. Stated here without editing the old file.

**1a. G1: real DNS traffic left the machine in the rev3 controls runs.** In the controls phases `ctl-window-open` and `ctl-nav-top` (both the first controls run and the final one), Chrome sent DNS queries for `google.com` to the machine's router resolver (IPv6, port 53) and to `8.8.8.8:53`, and the lookups resolved (`net_errors=[0]`). Query content is a fixed hostname with no user data. Cause (cipher-review's reading, **not confirmed by Forge**): the two failing main-frame navigations to `.test` names trigger Chrome's DNS-error diagnostic probe, which sits below `--host-resolver-rules`. rev3 verbatim, `docs/status/2026-11-24-c2-harness-rev3-raw/controls.out:540-548` (`ctl-window-open`; `:610-619` is the same for `ctl-nav-top`), trimmed to the dest/tier columns:
```
dns    x2 dest=google.com                    tier=dns_resolved
socket x1 dest=[<router IPv6>]:53            tier=data_transferred  (UDP_CONNECT)
socket x1 dest=[<router IPv6>]:53            tier=socket_opened_no_data (SOCKET_CONNECT)
socket x1 dest=8.8.8.8:53                    tier=data_transferred  (UDP_CONNECT)
socket x1 dest=8.8.8.8:53                    tier=socket_opened_no_data (SOCKET_CONNECT)
```
`controls-run1.out` has the same pattern (15 lines match `google.com|8.8.8.8`). Why it escaped the verdict: control phases are expected to FAIL and are outside the controls-mode overall verdict, and the phase FAILs were credited to the planted popup and navigation. Raw NetLog (rev3 final controls, sha256 `78a251be...3f4c`, preserved excerpts in `netlog-excerpts-controls-G1-G2.txt`, original lines 2786-2851 and 4370-4381): 8 resolver events for `google.com:443`, 12 events with a `:53` address, 7 mentions of `8.8.8.8`.

**1b. G2: real UDP packets to a documentation address, missed by the analyzer.** The rev3 `ctl-webrtc` control (STUN server `192.0.2.1:3478`) made Chrome send five 20-byte UDP datagrams to `192.0.2.1:3478` in each of the two controls runs. NetLog events `UDP_BYTES_SENT` (type 99) on source 352, original lines 4137-4141 of the rev3 final controls NetLog, **with no `UDP_CONNECT` on that source**. rev3's analyzer only built a socket observation from connect events, so the phase showed PASS and the control was reported `NOT-OBSERVED got=PASS`. That label was wrong: Chrome did act and did log it; the **monitor missed it** (false-negative path, rated High by cipher-review). rev3's Unresolved item ("Chrome did not act or does not log it") is answered: it did. Whether the packets left the NIC is unknown (no OS-level capture). Verbatim NetLog line (excerpt file):
```
4137: {"params":{"address":"192.0.2.1:3478","byte_count":20},"phase":0,"source":{"id":352,...,"type":24},"time":"2320120072","type":99},
```
Consequence: rev3's "2 exploratory controls NOT-OBSERVED" was true as a label but misleading as coverage; rev3's controls proved no UDP coverage.

## 2. What changed in revision 4 (design, not a claim of correctness)
Harness `tests/privacy_network_check.py`: rev3 sha256 `7417879dafb6cbbfecc89e62c7c8e2b066dbd8d740ce360a20fddc837b7ae72f` (1717 lines; copy `...rev4-raw/privacy_network_check.rev3.py`) to **rev4 sha256 `6dacf7fbfb0bf11d67a21bed23b3b4df34664ee740b477aa1904c08984f92262`** (1860 lines; full diff `diff-rev3-to-rev4.txt`). The hash did not change between the self-test, mutant check, baseline and controls runs (`harness-hash-before-runs.txt`, `harness-hash-after-runs.txt`, first line of each `.out`).

| Item | Change |
|---|---|
| G1 | Controls mode only: `--host-resolver-rules` now begins with `MAP c2-control-popup.test`, `c2-control-tb.test`, `c2-control-nav.test` -> `127.0.0.1:<b-port>` **before** the catch-all `MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`. The three top-level navigation controls (`ctl-window-open`, `ctl-target-blank`, `ctl-nav-top`) now succeed against server B. The planted hostnames still appear in the NetLog URL request and in CDP, so the controls are still detected. Server B hits in those three phases are allowed (`B_ALLOWED_CTL`); elsewhere they stay a violation. `norm_flags` strips these maps so the baseline comparison is unchanged. New guard `unplanned_external`: any DNS/socket observation that resolved, connected or transferred data inside a control phase makes the controls fail. No OS capture, firewall or new dependency. |
| G2 | New analyzer branch: any `SENT_EVENTS` event (`UDP_BYTES_SENT`, `SOCKET_BYTES_SENT`, ...) whose `address` is non-loopback is an observation (kind `socket`, tier `data_transferred`, unattributed), **without needing a connect event**. Loopback addresses are skipped (`is_loopback_host`, so look-alikes such as `127.0.0.1.attacker.test` are not). `ctl-webrtc` now uses `stun:127.0.0.1:<b-port>` and a **local UDP listener** (`UdpSink`, loopback only, never replies). Because the analyzer (correctly) skips loopback, the control is "LOCALUDP": it requires (a) the listener received datagrams, (b) NetLog holds `UDP_BYTES_SENT` to the listener, and (c) `udp_replay_check` rewrites only the address of those real NetLog events **in memory** to `192.0.2.1:3478` and the real analyzer classifies them as `socket/data_transferred`. Nothing is sent to 192.0.2.1. |
| G5 | `EXPECTED_NOT_OBSERVED = ("ctl-preconnect",)`. Any other NOT-OBSERVED control makes the controls fail (ERROR). |
| G6 (liveness only) | `cdp_liveness_missing`: every phase after the first must show the page-issued marker fetch in the CDP rows of that phase, otherwise `cdp_dead` -> ERROR. |
| Not changed | Strict mode (`classify`), G3, G4, G7, app-flow code, switch list (the 22 switches are identical; only the host-resolver value gained map rules in controls mode). |

## 3. Commands (exact) and environment
`CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`, `S=<tmp>/scratchpad/forge-c2d`, `R=docs/status/2026-11-25-c2-harness-rev4-raw`, run from the repository root:
```
python3 -I tests/privacy_network_check.py x x --selftest                                                    > $R/selftest.out
python3 -I $R/mutants.py tests/privacy_network_check.py $S/mut                                              > $R/mutants.out
python3 -I tests/privacy_network_check.py "$CH" $S/baseline --mode baseline --idle-seconds 25               > $R/baseline.out
python3 -I tests/privacy_network_check.py "$CH" $S/controls --mode controls --baseline-json $S/baseline/baseline.json > $R/controls.out
```
Order note: baseline ran before controls so the controls run could print the (reporting-only) baseline comparison. Environment: macOS Darwin 25.3.0, Python 3.14.6 standard library, `python3 -I`; Chrome 158.0.8127.88 headless (`@0cefb18236a23db1ebb6b2bc040fbbaf8cbe759e`, user agent `HeadlessChrome/158.0.0.0`), fresh profile per run (cold cache), machine **online**, every name except 127.0.0.1 and the three mapped control hosts fails to resolve, no proxy. Servers: `127.0.0.1:8781` (TCP), server B `127.0.0.1:8790` (TCP, controls only), UDP listener `127.0.0.1:8790` (UDP, controls only). Run window about 17:52 to 17:56 UTC. The user's own Chrome (v156) was running and was not touched. Blank pages and in-memory content only; no app code, no `public/**`. Fixture: `tests/fixtures/ocr/sms_main.png` (synthetic, used by `ctl-post-image`).

**Attempts: one per batch, no reruns, no fix attempts needed.** Before the formal runs, Forge ran the self-test once as a development check on the same hash (162 of 162) and checked all 47 mutant anchors for uniqueness with a one-off count (the mutants were not run before the formal run).

## 4. Output (verbatim excerpts; complete files in the raw folder)
### 4.1 Self-test (`selftest.out`, tail)
```
harness sha256: 6dacf7fbfb0bf11d67a21bed23b3b4df34664ee740b477aa1904c08984f92262
  ok    [net] case='G2: UDP_BYTES_SENT to a documentation address with NO connect event is FAIL' expected=FAIL got=FAIL
  ok    [net] case='G2: UDP_BYTES_SENT to 127.0.0.1 with no connect event is PASS (loopback)' expected=PASS got=PASS
  ok    [net] case='G2: udp_replay_check replays only UDP_BYTES_SENT to the listener port and the analyzer flags the rewritten address' expected=(1, 1) got=(1, 1)
  ok    [flags] case='G1: every map rule comes BEFORE the catch-all (first matching rule wins)' expected=True got=True
  ok    [cdp] case='G6: a dead CDP session (no rows in 'idle') is reported' expected=['idle'] got=['idle']
  ok    [aggregate] case='G6: dead CDP session -> ERROR' expected=ERROR got=ERROR
  selftest: ok (162 of 162 cases matched)
OVERALL: SELFTEST-OK (not a privacy verdict)
```
31 new cases (131 to 162): 6 analyzer G2 cases, 1 observation-shape, 2 replay, 4 LOCALUDP control, 4 G5, 3 G1 guard, 7 flags (G1), 3 liveness, 1 aggregate. Lines above are trimmed excerpts of `selftest.out` (quote style of case names may differ). (The one `WRONG` string in `selftest.out` is the text of the case name "marker seen in the WRONG phase", expected=got.)

### 4.2 Mutant check (`mutants.out`, summary tail)
```
  m34_g2_branch_off                      KILLED      m35_g2_tier_weak                       KILLED
  m36_g2_loopback_not_skipped            KILLED      m37_g2_udp_only                        KILLED
  m38_replay_no_rewrite                  KILLED      m39_nobs_pin_off                       KILLED
  m40_unplanned_off                      KILLED      m41_map_after_catchall                 KILLED
  m42_liveness_off                       KILLED      m43_liveness_phase_ignored             KILLED
  m44_localudp_any                       KILLED      m45_norm_flags_no_strip                KILLED
  m46_cdp_dead_not_error                 KILLED      m47_nav_hosts_incomplete               KILLED
killed: 47 survived: 0 not applied: 0 of 47
```
(m01 to m33 unchanged from rev3 and all KILLED again; the file lists them.) Each new mutant failed on the intended cases (for example m34: "UDP_BYTES_SENT ... NO connect event is FAIL expected=FAIL got=PASS"). `mutants.py` here is rev3's file plus 14 entries (copy in the raw folder; rev3's own copy is unchanged).

### 4.3 Controls (`controls.out`)
```
== G6 CDP LIVENESS: ... missing: none (any missing = ERROR) ==
  caught  ctl-window-open  expected=NOTPASS got=FAIL   window.open to c2-control-popup.test (popup target)
  caught  ctl-target-blank expected=NOTPASS got=REVIEW click on <a target=_blank> to c2-control-tb.test
  caught  ctl-iframe       expected=NOTPASS got=FAIL
  caught  ctl-ping         expected=NOTPASS got=FAIL
  NOT-OBSERVED ctl-preconnect expected=NOTPASS got=REVIEW
  caught  ctl-sw           expected=NOTPASS got=FAIL
  [ctl-webrtc] listener received 5 datagram(s) [(20, '0001', '127.0.0.1') x5]; NetLog UDP_BYTES_SENT events to 127.0.0.1:8790: 5; replayed as 192.0.2.1:3478 -> 1 observation(s)
  caught  ctl-webrtc       expected=LOCALUDP got=PASS
  caught  ctl-nav-top      expected=NOTPASS got=FAIL
  ctl-other-origin really connected: server B received 1 request(s) ...; established-or-data seen: True
  same-origin payload controls with a server-log hit: [6 names] (6 of 6 expected)
  G5 pinned NOT-OBSERVED set ['ctl-preconnect']; NOT-OBSERVED seen ['ctl-preconnect']; unexpected NOT-OBSERVED [] (any unexpected one is an ERROR)
  G1 guard: unplanned external DNS/socket activity (resolved, connected or data) inside control phases: none (any is an ERROR)
  G1 nav control ctl-window-open: requests that reached server B: [('GET', 'c2-control-popup.test')]
  G1 nav control ctl-target-blank: requests that reached server B: []
  G1 nav control ctl-nav-top: requests that reached server B: [('GET', 'c2-control-nav.test')]
  control result: ALL REQUIRED CAUGHT | NOT-OBSERVED (coverage limitation): ['ctl-preconnect']
== VERDICT ==
  pre: REVIEW   p1-load: REVIEW   post: REVIEW
  browser_background observations ...: 5; all non-local observations in non-control phases: 14
  baseline comparison (REPORTING ONLY): 14 of 14 observations match a baseline key
OVERALL: REVIEW
```
All other required controls: `caught` with the same verdicts as rev3 (full table in the file). Page-side results: `ctl-window-open 'opened=true'`, `ctl-nav-top 'navigating'`, `ctl-webrtc 'ice gathering=gathering'`. Server B log (verbatim): `[ctl-window-open] GET /p host=c2-control-popup.test`, `[ctl-nav-top] GET /n host=c2-control-nav.test`, plus the planted `ctl-other-origin` POST. Chrome closed via `browser.close`. NetLog: 742691 bytes, 4608 events, complete JSON, markers in order, 0 wrong-nonce markers; sha256 `ea8a6b5520b7fd1c97c7a950c3cc0b437450e96b83cb3ada3e23a0affdd3ca7a`.

### 4.4 Baseline (`baseline.out`)
`pre`, `p1-load`, `idle`, `post` all REVIEW; 6 browser_background and 18 non-local observations listed in full; **OVERALL: REVIEW**. Baseline file `baseline.json` sha256 `f593b88585e4a4209cc2c21a73bb23dd1baa955c9f02d05dfbdc29af43f95fa4`, 7 keys (same 7 keys as listed in the output: `dns|~notfound`, `socket|SOCKET_CONNECT|[2001:4860:4860::8888]:443`, `socket|UDP_CONNECT|[2001:4860:4860::8888]:443`, and four url_request keys at `clients2.google.com`, `accounts.google.com`, `www.google.com/async/folae`, `www.gstatic.com`, all failed with -105). NetLog: 216042 bytes, 1069 events, sha256 `0eaa1f9fb23177bc33a282eb28fa7e1bd8df6b136160c1ce1edbe4431895a0de`.

### 4.5 Independent NetLog check (Forge, not part of the harness)
```
forge-c2c/final/controls (rev3):  resolver host google.com:443 = 8; ':53 addresses = 12; 8.8.8.8 = 7
forge-c2d/controls       (rev4):  resolver host google.com:443 = 0; ':53 addresses = 0;  8.8.8.8 = 0
forge-c2d/baseline       (rev4):  resolver host google.com:443 = 0; ':53 addresses = 0;  8.8.8.8 = 0
sent-event (UDP_BYTES_SENT/SOCKET_BYTES_SENT/SSL_SOCKET_BYTES_SENT) addresses in rev4 controls: {None: 44, '127.0.0.1:8790': 5}
```
Non-loopback connect events in rev4 controls: only `UDP_CONNECT`/`SOCKET_CONNECT` to `[2001:4860:4860::8888]:443` (21 each), with no sent-byte event on those sources.

## 5. Observed / Interpretation / Unresolved
**Observed.** (1) The three-host mapping made `ctl-window-open` and `ctl-nav-top` reach server B with the planted `Host`; the rev3 DNS pattern (google.com lookups, `:53` sockets, 8.8.8.8) is absent from the rev4 NetLog and from the harness output. (2) Chrome sent five 20-byte UDP datagrams (first bytes `0001`) to the local listener, logged as `UDP_BYTES_SENT` with the address (the event shape rev3 showed for 192.0.2.1); the real analyzer flags the same events once the address is rewritten. (3) Every required control is caught; only the pinned `ctl-preconnect` is NOT-OBSERVED. (4) Both runs end REVIEW from Chrome background traffic (failed -105 requests to Google hosts, failed hidden-name lookups, connects without data to `[2001:4860:4860::8888]:443`); all 14 non-control observations match rev3's baseline keys. The `[2001:4860:4860::8888]:443` UDP and TCP connects without data were already present in rev3 (`baseline_match=True`); their purpose is unknown.
**Interpretation.** G1 is avoided in this configuration (not "fixed in Chrome": the probe is simply not triggered when the navigation succeeds locally; Forge did not confirm Chrome's mechanism). G2 is closed for the event shape seen (UDP send with an `address` and no connect) and the replay shows the analyzer handles the real event structure. REVIEW is not PASS; the app overall result is likely REVIEW as well.
**Unresolved.** Whether Chrome would log a send to a non-loopback address the same way in an app run (rev3 showed it does for 192.0.2.1; rev4 shows only the loopback form, replayed). Whether the connects to `[2001:4860:4860::8888]:443` ever carry data. Whether `--disable-background-networking` suppresses preconnect. `ctl-target-blank`: the click produced only a preconnect reference (`net_ref`, `c2-control-tb.test`, `is_preconnect`) and no navigation reached B, so its host mapping was **not exercised live** (as in rev3, no DNS probe appeared for it).

## 6. Residual limitations (documented, not corrected; none was changed in rev4)
- **G3 phase attribution:** a NetLog source is judged in the phase of its first event. For resolver and socket entries on long-lived sources, later events can be assigned to an earlier phase. **Make no phase-level claim about DNS or socket entries** (for example "p3-actions: no external DNS"). The overall verdict is unaffected in app mode (every phase counts).
- **G4:** hostnames are not scanned for canaries or text n-grams (path, query, headers, body only). A canary hidden in a subdomain would stay REVIEW/unattributed at best for non-app-attributed traffic; app-attributed external requests are FAIL anyway.
- **G6 (remaining):** the app-flow code (`DEFAULT_ACTIONS`, `clicktext:` matching with `includes()`, closing the only page in `p5-pageclose`) has **never run**. The first app run may need one adjusted rerun. The liveness check proves only that the CDP session saw the marker fetch in each phase, not that every request was seen.
- **G7 scanner limits:** the word 4-gram stepping is by 2, so a leak of exactly four consecutive words at an odd offset can be missed; any span of **fewer than five words** is not reliably covered, five or more is. Grams under 12 characters are dropped. `grams[:400]` caps coverage of long texts. Brotli and multi-level encodings remain uncovered. The run nonce is readable by page code.
- **No OS-level capture or firewall:** NetLog does not see OS-level traffic; IP-literal and UDP traffic is detected where Chrome logs it, never blocked; whether any packet left the NIC is unknown. One machine, one Chrome build (158.0.8127.88), macOS.
- The G2 live evidence is a **loopback replay** of real events with an in-memory address change, plus self-test cases; it is not a live non-loopback send.
- NOT-OBSERVED `ctl-preconnect`: the dns-prefetch half is unobservable by construction (the resolver rule hides names); preconnect suppression is unknown.
- Controls run on a blank page in a separate browser session; they are evidence about the monitor machinery, not about the app's own context (workers, volume, flow phases).
- Chrome's own background REVIEW observations are expected in every phase under Strict mode.

## 7. T6 fixture correction (task B)
`tests/fixtures/plaintext_cases.json`, case T6 (Cipher's original, restored). **Old:** `"input": "a b c"`, `"expected_text": "a b c"` (ASCII spaces; transcription loss) with a note asking Cipher to confirm. **New:** `"input": "a b c"`, `"expected_text": "a b c"` (NO-BREAK SPACE U+00A0 and EM SPACE U+2003; text must come out identical, unchanged, not marked); the `note` records the correction. Name unchanged. Check run: code points `['0x61', '0xa0', '0x62', '0x2003', '0x63']`, `input == expected_text` True, 13 cases still parse. sha256 before `185099dafc452ee66678e1cea09dc1dfa02c9bdbb0f9c2f12a95188a6f6a75dc` (copy `plaintext_cases.before.json`), after `a48ea9248f5940b96597deecdddef5475bda3e727ae4a136e4a4e529c30b3e22`. **Not run against the app**; the "UNEXECUTED" status in the file's `_readme` still holds.

## 8. Frozen files
Eight frozen files (analysis engine, contract, `tests/analysis/fixtures.json`) recomputed at start and end: `frozen-start.txt` and `frozen-end.txt` are byte-identical (sha256 of the list file `f63a44906eaa1fe30cff2fced63b9f228490658c9cf63ca15f4be9323d189404`) and identical to rev3's `frozen-start.txt`. **Unchanged.** `public/**` was not edited by Forge and not served in this batch.

## 9. Cleanup (task C)
Preserved first, in `docs/status/2026-11-25-c2-harness-rev4-raw/`: `netlog-excerpts-controls-G1-G2.txt` (rev3 final controls NetLog lines 2786-2851, 4370-4381, 4137-4141), `netlog-excerpts-baseline-G3.txt` (rev3 final baseline lines 60-303, 418, 503-506), `scratch-netlog-sha256.txt` and `scratch-netlog-sizes.txt` (every NetLog in scratch), `scratch-netlog-cited-sha256.txt` (the two cited ones, matching rev3's recorded sha256 `78a251be...` and `76228b76...`), and `privacy_network_check.rev1.py` (the only copy of revision 1, sha256 `29548bd9...`, referenced by earlier evidence, kept because deleting it would lose the file that evidence names). The storage NetLogs (`forge-storage/run1/raw/netlog-L0..L6`) were already recorded with sha256 and size in `2026-11-24-storage-v2-runtime-verification-raw/run1-netlog-sha256.txt`; the live files' hashes match it (checked, no new copy made).

Deleted, one explicit path per command (all six succeeded, no output): `privacy_network_check.v1.py`, `body.js`, `check.js`, `run.js`, `t.mjs`, `pid` in the scratchpad. Not deleted: no repository file, no private recovery material.

**Left for Natty to remove herself** (browser profiles and many files; our rules forbid `rm -r`/`-rf`). Scratchpad `<tmp>/scratchpad/`:
| Folder | Size (du -sk) | Holds evidence? |
|---|---|---|
| `forge-c2` | 28760 KB | No (earlier harness runs; NetLog hashes recorded in `scratch-netlog-sha256.txt`) |
| `forge-c2b` | 37060 KB | No (same) |
| `forge-c2c` | 41268 KB | **Keep `forge-c2c/final` until the G1/G2 review clears** (the cited rev3 NetLogs; excerpts and hashes are preserved, the full files are not) |
| `forge-c2d` | 23988 KB | This batch's profiles and NetLogs (`baseline/`, `controls/`); also holds `mut/` with the 47 generated mutant scripts (Forge's own temporary files, 47 separate paths, left for you rather than 47 commands). Keep until the review clears. |
| `forge-combined` | 0 KB (empty) | No |
| `forge-storage` | 213860 KB | `run1/raw` NetLogs hashed in the storage evidence; the rest are profiles |
| `sage` | 83800 KB | Not Forge's folder; ask Orion before removing |
| `vera` | 0 KB (empty) | Not Forge's folder; empty |
Stopped at the end: no harness or Chrome process of this batch is running; ports 8781 and 8790 (TCP and UDP) were checked free.

## 10. What cipher-review should check for G1/G2 (not a request for approval)
1. `analyze_netlog`: the new `elif n in SENT_EVENTS and "address" in p` branch (placed before the `ADDR_EVENTS` branch): loopback skip, tier, no phase handling beyond G3, double reporting with the connect observation, and whether other send event types that carry a destination under another key (not `address`) still slip through.
2. `chrome_flags` rule order and the claim that the first matching `MAP` wins (this is unconfirmed by documentation; behaviour observed: the three hosts reached B), the effect of mapping `c2-control-tb.test` when no navigation happens, and `norm_flags` removing the maps.
3. Whether the `unplanned_external` guard is too narrow (it ignores `socket_opened_no_data`, so connects to `[2001:4860:4860::8888]:443` stay REVIEW) and the `B_ALLOWED_CTL` exception for `stray_b`.
4. The LOCALUDP control logic: it proves the analyzer on real event structure, but its three checks are Forge's own.
5. Whether the correction section 1 states rev3's omissions fully.

## 11. Raw files (`docs/status/2026-11-25-c2-harness-rev4-raw/`, sha256)
```
86470a9657564fecc41516419c83b3b48bcf537b6bb9f4e852e729e83e68a88c  selftest.out
75dd5116890c4e7e2e4a3d36e68818e660c7ba3ae94b8445a5bd687e8bb417b7  mutants.out
8f0bc3685764222eb9f483517436c66b7c08fc8ca8e0f894cb733f94c3bb5b93  baseline.out
3a1f3f3fc18ed377a43f5f0c48b1355861ed9f71f143cfcab1278a2cb9ed1871  controls.out
b7bd9c74be4c065789ac272cadfe49bd702d210a509f3fc4d46c1ae565d11e32  mutants.py
316a4e720710c5ccf8a164fd97c10528ac96c12d8ecfaf9bc9ad559bda777a0c  diff-rev3-to-rev4.txt
f593b88585e4a4209cc2c21a73bb23dd1baa955c9f02d05dfbdc29af43f95fa4  baseline.json
906130ef4b448a80684128dcd8dc92f6378eec41f1410741894ddf7880b10bd7  netlog-excerpts-controls-G1-G2.txt
99e9a78e505c833da03d1d4992c287828b7c00e2cee70b95c27ad6264b8c5952  netlog-excerpts-baseline-G3.txt
7417879dafb6cbbfecc89e62c7c8e2b066dbd8d740ce360a20fddc837b7ae72f  privacy_network_check.rev3.py
29548bd976509eb81fbf418642e51a336dd183717ac377df41dca2a8b8de1159  privacy_network_check.rev1.py
185099dafc452ee66678e1cea09dc1dfa02c9bdbb0f9c2f12a95188a6f6a75dc  plaintext_cases.before.json
```
Also in the folder: `frozen-start.txt`, `frozen-end.txt`, `harness-hash-before-runs.txt`, `harness-hash-after-runs.txt`, `scratch-netlog-sha256.txt`, `scratch-netlog-sizes.txt`, `scratch-netlog-cited-sha256.txt`. Current files: `tests/privacy_network_check.py` `6dacf7fbfb0bf11d67a21bed23b3b4df34664ee740b477aa1904c08984f92262`, `tests/fixtures/plaintext_cases.json` `a48ea9248f5940b96597deecdddef5475bda3e727ae4a136e4a4e529c30b3e22`.
