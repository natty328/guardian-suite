"""Tier classifier for a SYNTHETIC NetLog-shaped file. Python stdlib only.

Run: python3 -I classify_netlog.py fixture-netlog.json
Unverified: never executed. The input shape is this example's own, not Chrome's.
"""
import json
import sys

LOOPBACK_HOSTS = {"127.0.0.1", "[::1]", "localhost"}


def tier(ev):
    result = ev.get("result", "")
    nbytes = ev.get("bytes", 0)
    if nbytes > 0:
        return "data_transferred"
    if result.startswith("ERR_"):
        return "attempted_blocked_or_failed"
    if result == "OK":
        return "connection_established"
    return "unknown"


def main(path):
    with open(path, encoding="utf-8") as f:
        events = json.load(f)["events"]
    ext = []
    for ev in events:
        host = ev["dest"].rsplit(":", 1)[0]
        scope = "loopback" if host in LOOPBACK_HOSTS else "external"
        t = tier(ev)
        attr = ev.get("initiator") or "unattributed"
        print(f"{ev['dest']} | {t} | {attr} | {scope}")
        if scope == "external":
            ext.append((t, attr))
    # Example's own rule (the real harness's rule for "unknown" is unconfirmed).
    if not ext:
        verdict = "PASS"
    elif any(t == "unknown" for t, _ in ext):
        verdict = "ERROR"
    elif any(t in ("connection_established", "data_transferred") or a == "page" for t, a in ext):
        verdict = "FAIL"
    else:
        verdict = "REVIEW"
    print(f"external observations: {len(ext)}")
    print(f"verdict: {verdict}")


if __name__ == "__main__":
    main(sys.argv[1])
