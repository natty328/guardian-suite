---
name: network-guard-check
description: Use when designing, running, or reviewing a test that watches for unintended network requests (page load, worker start-up, image processing, save/delete/reset). Describes the loopback-only harness, NetLog tiers, and PASS/REVIEW/FAIL/ERROR verdicts.
---

<!-- DRAFT — not installed; to be applied to .claude/skills/ only in a Natty-approved governance session. -->

# Network guard check

Goal: show whether anything leaves the site's own origin. Until Forge records passing evidence for the real app, privacy is only a design goal. Never state it publicly.

## Method (from the feasibility harness; see docs/research/network-monitoring-method.md)
1. Serve everything from a loopback-only server (`127.0.0.1`). Log every request. Check the artifact hash before serving.
2. Run a second loopback server ("B") that stands in for another origin. Any request reaching B is a violation.
3. Start Chrome with a fresh profile (cold cache), no proxy, and name resolution failing for everything except loopback (`--host-resolver-rules`). Reduce background traffic with switches. Record the exact switch list per run.
4. Record Chrome's own NetLog (`--log-net-log`). Close Chrome cleanly (ask first, then SIGTERM, then SIGKILL) so the log is not truncated.
5. Analyze the NetLog: list every non-loopback destination. Do not keep query strings.

## Tiers (outcome)
`attempted_blocked_or_failed`, `connection_established`, `data_transferred`, unknown.
Attribution: `page`, `browser_background`, `unattributed`.

## Verdicts
- PASS: zero external observations.
- REVIEW: only blocked or failed attempts that are background or unattributed. Needs a human look. Not a pass.
- FAIL: page-attributed attempts, established connections, or data transferred.
- ERROR: incomplete or truncated log, or harness failure. Never a PASS.
Confirm the mapping for the "unknown" tier with Forge. It was not stated in the evidence.

## Phases to test separately
(1) app and asset loading, (2) screenshot processing, (3) save, delete, reset, and the Resources page.

## Rules
- Test the monitor itself: plant a request it should catch, and show it is caught. A monitor that was never shown to catch anything proves little.
- Known gaps: IP-literal requests are detected, not blocked; NetLog does not see OS traffic; one machine and browser only.
- Synthetic data only. Tests must not contact real external services.
- Report verdicts as emitted. Do not round REVIEW up.

## Links
- ADR-0001 checkpoint 1; docs/status/2026-11-21-opencv-feasibility-evidence.md
- knowledge/forge/, knowledge/cipher/, knowledge/cipher-review/
