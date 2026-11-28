# Example 01: NetLog tier classifier

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. The expected output below was derived by hand from the code, not by running it.

## What it shows

[classify_netlog.py](classify_netlog.py) reads a small **synthetic** file in a simplified NetLog-like shape ([fixture-netlog.json](fixture-netlog.json)) and prints, per destination, the tier, the attribution and whether it is loopback or external. It then prints an overall verdict using the rule from [note 02](../../docs/02-network-monitoring-method.md): no external observations is PASS; only failed or blocked attempts, not page-attributed, is REVIEW; page-attributed, established or transferred is FAIL. The `unknown` tier maps to ERROR here as this example's own conservative choice; the real harness's mapping is unconfirmed.

Loopback traffic (even with bytes) is not counted as external. It is the app talking to its own local server, which is allowed.

## Inputs

[fixture-netlog.json](fixture-netlog.json): three synthetic events.
1. A DNS lookup for `blocked.example.test` failed (`ERR_NAME_NOT_RESOLVED`), started by browser background.
2. A UDP connect to documentation-range `[2001:db8::1]` failed (`ERR_ADDRESS_UNREACHABLE`), no initiator.
3. A loopback HTTP request to `127.0.0.1:8000`, 2048 bytes, from the page.

Nothing is contacted: the program only reads the file. Standard library only; no install.

## Exact expected stdout

```
blocked.example.test:443 | attempted_blocked_or_failed | browser_background | external
[2001:db8::1]:443 | attempted_blocked_or_failed | unattributed | external
127.0.0.1:8000 | data_transferred | page | loopback
external observations: 2
verdict: REVIEW
```

REVIEW, not PASS: two external attempts failed, but they still happened and need a human look.

## Command (requires Natty's approval to run)

From this folder:

```
python3 -I classify_netlog.py fixture-netlog.json
```

Python 3.14.6 is present on this machine; the code uses only `json` and `sys` and f-strings. It was not run.

## Known gaps

- The fixture shape is invented; real Chrome NetLog events are different and far larger. Parsing real NetLogs is not shown here.
- Attribution comes from an `initiator` field that real NetLogs do not give so directly (T2: attribution evidence is limited).
- Needs an independent review before the logic is reused in a real gate.
