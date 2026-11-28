# Research note: how the feasibility harness watched the network

Author: Quill (documentation). Date: 2026-11-21.

> **Status labels.** The method below was used in a throwaway harness and is **Tested** only in the narrow sense that Forge recorded runs. The loopback self-tests ended **PASS**, but the main-phase network check (N1) ended **REVIEW**, which is not a pass. Nothing is **Verified**. This note supports **no privacy claim**. In particular, it does not show that ScamShield keeps images on the device: no app exists, and no real external request was ever made to test the monitor.

## 1. Question

ADR-0001 sets a design goal that nothing leaves the user's device. The eventual proof is a Forge end-to-end test that fails on any third-party request. Before that exists, can the feasibility harness at least notice network activity while OpenCV.js loads and runs, and tell apart "blocked attempt" from "data actually sent"?

## 2. Method

### 2.1 Local server (loopback only)

- A small Python server (run as `python3 -I`) binds to `127.0.0.1` only. It serves the test page, the OpenCV.js file and the fixtures.
- Before binding, it checks the artifact's SHA-256 and size.
- It logs every request it receives. A second loopback server ("B") plays the part of a different origin: any request reaching it is a violation, because the page is only allowed to talk to server "A".
- A path allowlist on server A flags any request outside the expected files.

### 2.2 Headless Chrome with strict flags

Chrome 157 runs headless with a fresh profile per run (cold cache). Key switches (full list per run is in each `summary.json`, summarized in the [evidence file](../status/2026-11-21-opencv-feasibility-evidence.md), section 6):

- `--host-resolver-rules="MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"`: every host name except loopback fails to resolve.
- `--no-proxy-server`, plus switches to reduce background traffic (`--disable-background-networking`, `--disable-component-update`, `--disable-sync`, `--disable-domain-reliability`, and others). Revision 3 added `--disable-optimization-guide-model-downloads-for-benchmarking`.
- `--log-net-log=<file>`: Chrome writes its own record of network events (NetLog).
- `--remote-debugging-pipe`: lets the driver close Chrome cleanly.

Shutdown uses a ladder: ask Chrome to close over the debugging pipe, then SIGTERM, then SIGKILL. An early run's NetLog was cut off when Chrome was killed abruptly. After the ladder, NetLogs were complete. The root cause of the early truncation was a hypothesis and was not isolated.

### 2.3 NetLog analysis

A separate analyzer reads the NetLog and extracts every non-loopback destination. Query strings are not recorded. Each observation gets a tier and an attribution.

**Tiers (outcome)**
- `attempted_blocked_or_failed`: the attempt failed, for example `ERR_NAME_NOT_RESOLVED` or `ERR_ADDRESS_UNREACHABLE`.
- `connection_established`: a connection was made.
- `data_transferred`: bytes were exchanged.
- unknown: the analyzer could not classify the event.

**Attribution (who started it)**
- `page`: tied to the test page or worker.
- `browser_background`: Chrome's own background services (for example, Google update or model-download checks).
- `unattributed`: no evidence of who initiated it.

### 2.4 Verdict rule

Each phase ends with PASS, REVIEW, FAIL or ERROR. As recorded in the evidence and the analyzer's self-check names:

- Zero external observations: PASS.
- Only blocked or failed attempts that are browser-background or unattributed: **REVIEW** (needs a human look, deliberately not a pass).
- Page-attributed attempts, established connections, or transferred data: FAIL.
- An incomplete or truncated NetLog is never a PASS, and can produce ERROR.

The README with the full rule lives with the harness outside the repo. The evidence file does not state the exact verdict for the "unknown" tier. This note does not guess it (see section 5).

The verdict statuses used per test are `pass`, `fail`, `error`, `timeout`, `notrun` and `review`.

### 2.5 Self-tests (does the monitor work?)

- **L1 selftest** (run `20261121T222108Z`): a page that deliberately makes loopback probes: a request to a non-allowlisted path (seen), an allowed-origin worker fetch (seen), an `innerHTML` image load to a second origin (seen), and a fetch that CSP blocks (correctly not seen). Verdict as emitted: **PASS**, 10 of 10.
- **Analyzer self-check** (M6): synthetic NetLog events using documentation-range addresses (203.0.113.5, 198.51.100.7) and `.test` names. Nothing was contacted. 23 sub-checks, all true. The test was written by the analyzer's author, so it shows the analyzer matches its own expectations, not that those expectations are right.

## 3. Findings

**Observed**
- Baseline run 1 (`20261121T211715Z`, old analyzer): **FAIL**. The coarse rule counted every non-loopback event as a violation, and the NetLog was truncated.
- Baseline run 2 (`20261121T221428Z`, revision 2): **REVIEW**. Complete NetLog. Three external attempts, all blocked or failed: an IPv6 address (`ERR_ADDRESS_UNREACHABLE`, unattributed), and two Google service names (`ERR_NAME_NOT_RESOLVED`, browser background). No established connections and no data transferred.
- Main phase: N1 stayed **REVIEW** in both runs, with the same kinds of attempts. A fourth (an optimization-guide model service) appeared in the first main run and not in the rerun; the effect of the added switch was not isolated.
- In every run the loopback checks were clean: no request reached server B, and N3 and N4 passed.

**Interpretation**
- Chrome tries to reach external names in the background even on a blank page. The harness cannot say Chrome started them rather than the page, except by the attribution evidence it has. Because every observed attempt failed, none shows data leaving the machine, but this note does not call that a pass, and Forge's verdict is REVIEW.
- The self-tests show the monitor sees planted loopback probes on this machine. They do **not** show it would catch a real external request, because none was made.

**Unresolved**
- Which Chrome switch (if any) suppressed some background requests.
- The IPv6 probe has no initiator evidence.

## 4. Known gaps

- **IP-literal destinations are not prevented.** The host-resolver rule maps names only. A request straight to an IP address would not be blocked by it, only detected in the NetLog.
- **No IPv6 on this Mac.** The IPv6 probe failed as unreachable. Behaviour on an IPv6-capable machine is untested.
- **Violation events not captured.** The CSP run recorded no `securitypolicyviolation` events even though a CSP error occurred (see [csp-and-web-workers.md](csp-and-web-workers.md)).
- **N2 allowlist issue.** In the CSP run N2 failed because `/qr/manifest.json` was missing from the harness allowlist. Per Orion this is a harness issue. The verdict remains FAIL as emitted.
- NetLog only sees Chrome's network stack, not operating-system traffic.
- One machine, headless Chrome only. No other browsers.
- The harness and its tests were written and run by the same session and were not independently reviewed. It was revised between runs.
- A preview pane in the desktop app once rendered a harness page during file writing; see [process findings](../status/2026-11-21-process-findings.md). No results came from it.

## 5. Open points for owners

- The exact verdict mapping for the "unknown" tier is not stated in the evidence file. Forge should confirm before this note is relied on.

## 6. Sources

No external documentation was fetched for this note. It describes the project's own harness. Chrome's behaviour is as observed in the runs above. No Chrome documentation source is recorded for the switches. If one is wanted, it should be added to the sources list through Orion (this task allowed no new research).

## 7. Evidence and related files

- Forge evidence: [2026-11-21-opencv-feasibility-evidence.md](../status/2026-11-21-opencv-feasibility-evidence.md) (sections 5 and 6 list run folders and hashes)
- Process observations: [2026-11-21-process-findings.md](../status/2026-11-21-process-findings.md)
- Related notes: [opencv-js-feasibility.md](opencv-js-feasibility.md), [csp-and-web-workers.md](csp-and-web-workers.md)
