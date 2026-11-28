# Note 02: network monitoring for a static, privacy-first app

Owner: Forge. Date: 2026-11-21. Status: **Unverified**. Based on the throwaway harness in T1 and T2 ([method](../../../docs/research/network-monitoring-method.md)); no Chrome documentation was fetched (see [sources.md](../sources.md), "Not covered"). Skill draft: `network-guard-check` (pending governance). This note supports **no privacy claim**.

## 1. Setup

- **Loopback-only server** on `127.0.0.1` serves the page and fixtures, logs every request, and checks the artifact hash before binding. A second loopback server ("B") stands in for another origin: any request reaching it is a violation (T2 2.1).
- **Headless Chrome, fresh profile per run (cold cache).** Key switches (full list in T1 section 6): `--host-resolver-rules="MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"` (names other than loopback fail), `--no-proxy-server`, several `--disable-*` switches to reduce background traffic, `--log-net-log=<file>`, `--remote-debugging-pipe`. Shut Chrome down gracefully (close over the pipe, then SIGTERM, then SIGKILL) so the NetLog is complete; an early run's NetLog was truncated (T2 2.2).

## 2. NetLog tiers and attribution

Each non-loopback destination gets a **tier**: `attempted_blocked_or_failed`, `connection_established`, `data_transferred`, or `unknown` (could not classify). And an **attribution**: `page`, `browser_background`, or `unattributed` (T2 2.3). Query strings are not recorded.

## 3. Verdict rule

As recorded (T2 2.4): zero external observations is PASS. Only blocked or failed attempts that are background or unattributed is **REVIEW**. Page-attributed attempts, established connections or transferred data is FAIL. An incomplete NetLog is never PASS (can be ERROR).

**Unconfirmed:** the exact verdict for the `unknown` tier. The analyzer's self-check names `unknown` and `unknown_error` (T1 6.3a), which suggests ERROR, but the evidence does not state it. Example 01 chooses ERROR as its own conservative rule, not as the harness's.

## 4. Prove the monitor is not silent

A monitor that reports nothing might be broken. Self-tests plant known probes and require the monitor to see them (T1 6.2): a non-allowlisted path, an allowed-origin worker fetch and an `innerHTML` image load to origin B were seen; a CSP-blocked fetch was correctly not seen. The analyzer self-check feeds synthetic events (documentation-range addresses, `.test` names). Limit: all probes were loopback. No real external request was made, so this does not show the monitor would catch one.

## 5. Observed in our runs (one Mac, Chrome 157)

Observed: baseline run 2 and main runs ended REVIEW with three or four failed external attempts (an IPv6 address `ERR_ADDRESS_UNREACHABLE`, unattributed; Google service names `ERR_NAME_NOT_RESOLVED`, browser background). No connection established, no data transferred, no request reached B. Interpretation: Chrome probes in the background even on a blank page; this is not a pass. Unresolved: which switch removed the fourth attempt; initiator of the IPv6 probe.

## 6. Known gaps

- **IP literals are not prevented**, only detected (the rule maps names).
- **IPv6 untested** here (no IPv6 on this Mac).
- **CSP violation events not captured** (T2 section 4).
- **N2 allowlist issue:** `/qr/manifest.json` missing from the allowlist made N2 FAIL in the CSP run. Per Orion a harness issue; verdict stays FAIL as emitted.
- NetLog sees only Chrome's network stack, not OS traffic. One machine, one browser. Harness not independently reviewed.
- Test the phases separately: app and asset loading, then screenshot processing (Forge agent file). The old harness has not run against a real app: none exists.
