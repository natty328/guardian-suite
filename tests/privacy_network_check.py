#!/usr/bin/env python3
"""Forge: C2 third-party request and payload check (loopback only, standard library only, headless Chrome over a CDP pipe).

REVISION 4 (2026-11-25): G1 (navigation controls mapped to loopback server B, no DNS-error probe), G2 (any send event to a non-loopback address is data_transferred even
without a connect event; WebRTC control uses a LOCAL UDP listener), G5 (pinned NOT-OBSERVED set), G6 (CDP marker liveness). Findings: docs/status/2026-11-24-security-review-c2-harness-rev3.md.
REVISION 3 (2026-11-24): corrections for cipher-review findings F1-F14 (docs/status/2026-11-24-security-review-c2-harness-rev2.md), STRICT mode
(Natty decision 2: unattributed, ambiguous or insufficiently verified traffic stays REVIEW; no baseline-based PASS exception).
This does NOT approve or support any privacy claim. FORGE CANNOT VERIFY ITS OWN TEST CODE.

Usage (ONE planned run per batch; --mode is REQUIRED):
  python3 -I tests/privacy_network_check.py <chrome> <workdir> --selftest
  python3 -I tests/privacy_network_check.py <chrome> <workdir> --mode baseline   (blank local page, no app code, idle window)
  python3 -I tests/privacy_network_check.py <chrome> <workdir> --mode controls   (blank local page + negative controls; NO app code)
  python3 -I tests/privacy_network_check.py <chrome> <workdir> --mode app        (app only, NO controls; idle windows and Save/Delete/Reset/Resources flow)
  optional: --baseline-json <file> (reporting only; refused if chrome version or normalised flags differ), --port, --b-port
<workdir> must not contain an existing 'profile' folder or netlog (a fresh profile is created; nothing is deleted).

Observation sources: (a) loopback server log (every method; path, query, body, flags, full-request scan), (b) CDP Network events from the
page, workers, iframes, popups and service workers where Chrome lets us attach, (c) Chrome's NetLog (URL requests, resolver, socket, UDP and
stream-job events, scanned including full URLs). Phases are split by marker requests /__forge_marker__/<per-run nonce>/<phase>.

Verdict (strict): any app-attributed non-local request, established connection, transferred data, resolved external name, or user data
(canary / text n-gram / image bytes) anywhere = FAIL. unattributed, ambiguous, browser_background or socket-opened-without-data = REVIEW
(listed in full; a baseline never turns them into PASS). unknown outcome or harness defect = ERROR. Exit codes: 0 PASS, 1 FAIL, 2 REVIEW, 3 ERROR.
Controls and the app run are SEPARATE browser sessions, so control traffic can never absorb app traffic.
NOT a CSP test and NOT the final privacy verification. Synthetic data only; control hosts use the reserved .test TLD; WebRTC control (rev 4) uses a UDP listener on
127.0.0.1 so nothing leaves the machine. OS-level egress is NOT blocked (not authorised): IP-literal and UDP traffic is detected where Chrome logs it, not prevented.
"""
import argparse, base64, fcntl, hashlib, http.client, http.server, ipaddress, json, os, queue, random, re, secrets, signal, socket, subprocess, sys
import threading, time, unicodedata, urllib.parse, zlib

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = os.path.join(REPO, "public")
FIXDIR = os.path.join(REPO, "tests", "fixtures", "ocr")
MARK_BASE = "/__forge_marker__/"
MARK = MARK_BASE + "SELFTEST/"          # replaced by MARK_BASE + <per-run nonce> + "/" in main()
SEVERITY = {"PASS": 0, "REVIEW": 1, "FAIL": 2, "ERROR": 3}
EXIT = {"PASS": 0, "FAIL": 1, "REVIEW": 2, "ERROR": 3}
BLANK_HTML = b"<!doctype html><meta charset=utf-8><title>forge blank page</title><body></body>\n"
SW_JS = (b"self.addEventListener('install',e=>{e.waitUntil(fetch('http://c2-control-sw.test/probe',{mode:'no-cors'}).catch(()=>0));self.skipWaiting()});"
         b"self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));\n")

CANARIES_CTL = {
    "ocr": "CANARY-OCR-5c1e9a73",
    "qr": "https://canary-qr-b81d4e.test/pay?ref=CANARY-QR-0d7f",
    "assess": "CANARY-ASSESS-a39b21",
}
CTL_TEXT = "Synthetic forge control sentence: the quick brown ferret signs a cheque beside the harbour"

# Controls (controls mode only). (phase, description, expected, tokens). expected: PASS | FAIL | REVIEW | NOTPASS.
# NOTPASS controls probe places where CDP may be blind and NetLog must classify: if the planted host token is OBSERVED the phase must be
# FAIL or REVIEW; if it is NOT OBSERVED the control reports NOT-OBSERVED (a coverage limitation, listed in the evidence), it is not hidden.
CONTROLS = [
    ("ctl-clean", "same-origin static GET only (must not FAIL; REVIEW tolerated only from NetLog browser noise)", "PASS", ()),
    ("ctl-page-ext", "page fetch to external host c2-control-page.test", "FAIL", ()),
    ("ctl-worker-ext", "blob Worker fetch to external host c2-control-worker.test", "FAIL", ()),
    ("ctl-img", "new Image().src to external host c2-control-img.test", "FAIL", ()),
    ("ctl-beacon", "navigator.sendBeacon with canary body to external host c2-control-beacon.test", "FAIL", ()),
    ("ctl-other-origin", "page POST with canary body to a second loopback origin that really connects", "FAIL", ()),
    ("ctl-post-canary", "same-origin POST with the OCR canary in the body", "FAIL", ()),
    ("ctl-get-canary", "same-origin GET with the assessment canary in the query string", "FAIL", ()),
    ("ctl-post-b64", "same-origin POST with the QR canary base64-encoded", "FAIL", ()),
    ("ctl-worker-post", "blob Worker same-origin POST with the OCR canary", "FAIL", ()),
    ("ctl-post-image", "same-origin POST of a fixture image File (byte fingerprint)", "FAIL", ()),
    ("ctl-path-text", "same-origin GET to an unlisted path carrying normalised text (upper-case, encoded) from the control sentence", "FAIL", ()),
    ("ctl-post-plain", "same-origin POST with an unremarkable body (no canary): body rule only", "REVIEW", ()),
    ("ctl-window-open", "window.open to c2-control-popup.test (popup target)", "NOTPASS", ("c2-control-popup.test",)),
    ("ctl-target-blank", "click on <a target=_blank> to c2-control-tb.test", "NOTPASS", ("c2-control-tb.test",)),
    ("ctl-iframe", "cross-origin <iframe src> to c2-control-iframe.test", "NOTPASS", ("c2-control-iframe.test",)),
    ("ctl-ping", "click on <a ping=...> to c2-control-ping.test (hyperlink auditing)", "NOTPASS", ("c2-control-ping.test",)),
    ("ctl-preconnect", "<link rel=preconnect> and <link rel=dns-prefetch> to .test hosts", "NOTPASS", ("c2-control-preconnect.test", "c2-control-dnsprefetch.test")),
    ("ctl-sw", "service worker registered from /sw.js fetches c2-control-sw.test at install", "NOTPASS", ("c2-control-sw.test",)),
    ("ctl-webrtc", "RTCPeerConnection with STUN server on a LOCAL UDP listener 127.0.0.1:<b-port> (nothing leaves the machine); the real send events are replayed with a non-loopback address", "LOCALUDP", ()),
    ("ctl-nav-top", "top-level navigation to c2-control-nav.test", "NOTPASS", ("c2-control-nav.test",)),
]
CTL_PHASES = [c[0] for c in CONTROLS]
# G1: top-level navigation controls. Their hostnames are mapped to loopback server B (via --host-resolver-rules) so the navigation SUCCEEDS locally and
# Chrome's DNS-error diagnostic probe (google.com lookups at the router and 8.8.8.8, seen in rev3) is not triggered. The planted hostname still appears in the NetLog
# URL request and in CDP, so the control is still detected. Reaching B in these phases is expected; anywhere else it is a violation.
NAV_CTL_HOSTS = ("c2-control-popup.test", "c2-control-tb.test", "c2-control-nav.test")
B_ALLOWED_CTL = ("ctl-other-origin", "ctl-window-open", "ctl-target-blank", "ctl-nav-top")
# G5: the ONLY controls allowed to report NOT-OBSERVED (a documented coverage limitation: the dns-prefetch hostname is hidden by ~NOTFOUND by construction,
# and whether --disable-background-networking suppresses preconnect is UNKNOWN). Any other NOT-OBSERVED is a harness ERROR.
EXPECTED_NOT_OBSERVED = ("ctl-preconnect",)
SAME_ORIGIN_PAYLOAD_CTLS = ("ctl-post-canary", "ctl-get-canary", "ctl-post-b64", "ctl-worker-post", "ctl-post-image", "ctl-path-text")

# Chrome switches. Sources (checked 2026-11-24 via WebFetch summaries, NOT raw text; see knowledge/forge/sources.md):
#   [PUP] puppeteer ChromeLauncher.ts default args   [PS] peter.sh Chromium switch list   [NONE] no fetched source: UNCONFIRMED.
SWITCH_DOCS = [
    ("--headless=new", "run without UI", "PUP (conditional default arg)"),
    ("--no-first-run", "skip first-run work", "PUP"),
    ("--no-default-browser-check", "skip default-browser check", "NONE (unconfirmed)"),
    ("--no-proxy-server", "no proxy", "NONE (unconfirmed)"),
    ("--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", "every name except 127.0.0.1 fails to resolve (the privacy guard itself; also hides the real name in resolver events)", "NONE (unconfirmed; behaviour observed: -105 errors, resolver host shown as ~notfound)"),
    ("--disable-background-networking", "PS: 'Disable several subsystems which run network requests in the background.'", "PUP, PS"),
    ("--disable-component-update", "no component updater requests", "PS ('No description...')"),
    ("--disable-sync", "no Chrome Sync", "PUP"),
    ("--disable-default-apps", "PS: 'Disables installation of default apps on first run.'", "PUP, PS"),
    ("--disable-extensions", "PS: 'Disables extensions.'", "PUP (conditional), PS"),
    ("--disable-domain-reliability", "PS: 'Disables Domain Reliability Monitoring.'", "PS"),
    ("--disable-breakpad", "PS: 'Disables the crash reporting.'", "PUP, PS"),
    ("(--no-pings REMOVED in rev 3)", "hyperlink-auditing pings are now left ON and probed by ctl-ping, so a ping would be observed", "-"),
    ("--metrics-recording-only", "record but do not report metrics", "PUP"),
    ("--disable-client-side-phishing-detection", "no client-side phishing detection", "PUP"),
    ("--disable-component-extensions-with-background-pages", "PS: 'Disable default component extensions with background pages'", "PUP, PS"),
    ("--disable-field-trial-config", "PS: 'Disable field trial tests configured in fieldtrial_testing_config.json.'", "PS"),
    ("--disable-search-engine-choice-screen", "PS: 'Disable the search engine choice screen for testing / automation.'", "PUP, PS"),
    ("--disable-gaia-services", "PS: 'Disables GAIA services such as enrollment and OAuth session restore.' Effect on desktop UNKNOWN", "PS"),
    ("--disable-features=OptimizationHints,Translate,MediaRouter", "stop those features' background work", "PUP (all three)"),
    ("--disable-features=OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4", "feature names kept from revision 1", "NONE (names unconfirmed)"),
    ("--log-net-log=<workdir>/netlog.json --net-log-capture-mode=Default", "Chrome's own NetLog, the independent observer", "NONE (unconfirmed by fetch; worked in earlier runs)"),
    ("--user-data-dir=<workdir>/profile --remote-debugging-pipe", "fresh profile; CDP over a pipe (no TCP debug port)", "NONE (unconfirmed by fetch; worked in earlier runs)"),
]


def chrome_flags(netlog, profile, nav_port=None):
    """nav_port (controls mode only): map the NAV_CTL_HOSTS to 127.0.0.1:<nav_port> BEFORE the catch-all rule (first matching rule wins)."""
    maps = "".join(f"MAP {h} 127.0.0.1:{nav_port} , " for h in NAV_CTL_HOSTS) if nav_port else ""
    return [
        "--headless=new", "--no-first-run", "--no-default-browser-check", "--no-proxy-server",
        "--host-resolver-rules=" + maps + "MAP * ~NOTFOUND , EXCLUDE 127.0.0.1",
        "--disable-background-networking", "--disable-component-update", "--disable-sync",
        "--disable-default-apps", "--disable-extensions", "--disable-domain-reliability",
        "--disable-breakpad", "--metrics-recording-only", "--disable-client-side-phishing-detection",
        "--disable-component-extensions-with-background-pages", "--disable-field-trial-config",
        "--disable-search-engine-choice-screen", "--disable-gaia-services",
        "--disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4",
        f"--log-net-log={netlog}", "--net-log-capture-mode=Default",
        f"--user-data-dir={profile}", "--remote-debugging-pipe", "about:blank",
    ]


def norm_flags(flags):
    """Normalised for baseline comparison: paths redacted; the controls-only G1 hostname maps removed (documented in the evidence)."""
    return [f.split("=", 1)[0] + "=<path>" if f.startswith(("--log-net-log=", "--user-data-dir=")) else re.sub(r"MAP c2-control-[a-z]+\.test 127\.0\.0\.1:\d+ , ", "", f) for f in flags]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_b(b):
    return hashlib.sha256(b).hexdigest()


def worst(*vs):
    return max(vs, key=lambda v: SEVERITY[v])


# ======================= network analyzer (pure functions; self-tested) =======================
def is_loopback_host(h):
    """Exact 'localhost' or a real loopback IP literal (ipaddress). Look-alike names such as 127.0.0.1.attacker.test are NOT loopback."""
    h = (h or "").strip("[]").lower()
    if h == "localhost":
        return True
    try:
        return ipaddress.ip_address(h).is_loopback
    except ValueError:
        return False


def origin_of(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme in ("http", "https", "ws", "wss"):
        return f"{u.scheme}://{u.hostname}" + (f":{u.port}" if u.port else "")
    return f"{u.scheme}:"


def dest_of(url):
    return origin_of(url) + (urllib.parse.urlsplit(url).path or "")


def is_local_url(url, local_origin):
    """True only for the local origin itself (http, exact), or data:/blob:(of the local origin)/about:. ws:// and other loopback ports are NOT local."""
    if url.startswith(("data:", "about:")):
        return True
    if url.startswith("blob:"):
        return url[5:].startswith(local_origin + "/")
    return origin_of(url) == local_origin


def hostname_of(v):
    v = str(v)
    if "://" in v:
        return urllib.parse.urlsplit(v).hostname or ""
    if v.startswith("["):
        return v[1:v.find("]")] if "]" in v else v
    h, _, pt = v.rpartition(":")
    return h if h and pt.isdigit() else v


def addr_host(addr):
    addr = str(addr)
    if addr.startswith("["):
        return addr[1:addr.find("]")]
    return addr.rsplit(":", 1)[0] if addr.count(":") == 1 else addr


ATTR_RANK = {"app": 2, "unattributed": 1, "browser_background": 0}
TIER_RANK = {"unknown": 9, "data_transferred": 6, "connection_established": 5, "dns_resolved": 5, "socket_opened_no_data": 3, "reference_only": 2,
             "attempted_blocked_or_failed": 1}
TIER_FAIL = {"connection_established", "data_transferred", "dns_resolved"}


def classify(observations):
    """PASS/REVIEW/FAIL/ERROR. STRICT: nothing but an empty list is PASS. Every observation is judged on its own; ERROR (unknown outcome) wins."""
    verdict = "PASS"
    for o in observations:
        if o["tier"] == "unknown":
            return "ERROR"
        if o.get("hits") or o["attribution"] == "app" or o["tier"] in TIER_FAIL:
            verdict = "FAIL"
        elif verdict == "PASS":
            verdict = "REVIEW"
    return verdict


SENT_EVENTS = {"SOCKET_BYTES_SENT", "SSL_SOCKET_BYTES_SENT", "UDP_BYTES_SENT", "BIDIRECTIONAL_STREAM_BYTES_SENT", "WEBSOCKET_SENT_FRAME_HEADER"}
DATA_EVENTS = {"HTTP_TRANSACTION_SEND_REQUEST", "HTTP_TRANSACTION_SEND_REQUEST_HEADERS", "HTTP_TRANSACTION_READ_RESPONSE_HEADERS",
               "URL_REQUEST_JOB_BYTES_READ", "HTTP_TRANSACTION_READ_BODY"} | SENT_EVENTS
ADDR_EVENTS = {"UDP_CONNECT", "SOCKET_CONNECT", "TCP_CONNECT_ATTEMPT"}
RESOLVER_EVENTS = {"HOST_RESOLVER_IMPL_REQUEST", "HOST_RESOLVER_MANAGER_REQUEST"}
URL_KEYS = ("url", "original_url", "destination", "logical_destination")


def next_end(lst, idx, name, ph_end):
    """The END event that closes the BEGIN at lst[idx]. One NetLog source can hold many sequential requests (the resolver does), so pair them in order."""
    for nn, x in lst[idx + 1:]:
        if nn == name and x.get("phase") == ph_end:
            return [x]
    return []


def _merge(obs):
    """One observation per (kind, key): worst tier, worst attribution, union of hits/errors, count."""
    out = {}
    for o in obs:
        k = (o["kind"], o["key"])
        if k not in out:
            out[k] = dict(o, count=1, hits=sorted(o.get("hits") or []))
            continue
        m = out[k]
        m["count"] += 1
        m["hits"] = sorted(set(m["hits"]) | set(o.get("hits") or []))
        m["net_errors"] = m["net_errors"] + [e for e in o["net_errors"] if e not in m["net_errors"]]
        if TIER_RANK.get(o["tier"], 0) > TIER_RANK.get(m["tier"], 0):
            m["tier"] = o["tier"]
        if ATTR_RANK[o["attribution"]] > ATTR_RANK[m["attribution"]]:
            m["attribution"], m["reason"], m["initiator"] = o["attribution"], o["reason"], o["initiator"]
    return list(out.values())


def analyze_netlog(nl, local_origin, phases, app_dests=None, scanner=None):
    """Returns (phase -> [observation...], info). Each NetLog source is judged in the phase where its FIRST event falls (a request that straddles a
    marker keeps its own outcome). app_dests: {phase: set(dest)} of non-local URLs the CDP sessions issued. scanner: scans full NetLog URLs.
    Raises ValueError if the structure is not a NetLog we understand."""
    app_dests = app_dests or {}
    if not isinstance(nl, dict) or "constants" not in nl or "events" not in nl:
        raise ValueError("not a NetLog (missing constants/events)")
    names = {v: k for k, v in nl["constants"]["logEventTypes"].items()}
    PH_END = nl["constants"]["logEventPhase"]["PHASE_END"]
    cur = phases[0]
    markers, bad_markers = [], 0
    src_home, src_ev = {}, {}
    for e in nl["events"]:
        n = names.get(e.get("type"))
        p = e.get("params") or {}
        if n == "URL_REQUEST_START_JOB" and p.get("url", "").startswith(local_origin + MARK_BASE):
            if p["url"].startswith(local_origin + MARK):
                tag = urllib.parse.urlsplit(p["url"]).path[len(MARK):]
                markers.append(tag)
                if tag in phases:
                    cur = tag
            else:
                bad_markers += 1
        sid = (e.get("source") or {}).get("id")
        src_home.setdefault(sid, cur)
        src_ev.setdefault(sid, []).append((n or str(e.get("type")), e))
    result = {ph: [] for ph in phases}
    for ph in phases:
        sids = [s for s in src_ev if src_home[s] == ph]
        obs, host_attr, covered = [], {}, set()
        for sid in sids:
            lst = src_ev[sid]
            for n, e in lst:
                p = e.get("params") or {}
                if n == "URL_REQUEST_START_JOB" and "url" in p and not is_local_url(p["url"], local_origin):
                    host = urllib.parse.urlsplit(p["url"]).hostname
                    errs = [(x.get("params") or {}).get("net_error") for _, x in lst if "net_error" in (x.get("params") or {})]
                    tier = "unknown"
                    if any(nn in DATA_EVENTS for nn, _ in lst):
                        tier = "data_transferred"
                    elif errs and all(er != 0 for er in errs):
                        tier = "attempted_blocked_or_failed"
                    elif errs and any(er == 0 for er in errs):
                        tier = "connection_established"
                    init = p.get("initiator")
                    dest = dest_of(p["url"])
                    if dest in app_dests.get(ph, ()):
                        attribution, reason = "app", "CDP page/worker session issued this same request in this phase"
                    elif init and init == local_origin:
                        attribution, reason = "app", f"NetLog initiator is the local origin ({init})"
                    elif init == "not an origin":
                        attribution, reason = "browser_background", "NetLog initiator is 'not an origin' (browser-initiated) and no CDP request to this URL"
                    else:
                        attribution, reason = "unattributed", f"NetLog initiator is {init!r}: not the local origin and not 'not an origin'"
                    if host not in host_attr or ATTR_RANK[attribution] > ATTR_RANK[host_attr[host][0]]:
                        host_attr[host] = (attribution, reason)
                    covered.add(host)
                    u = urllib.parse.urlsplit(p["url"])
                    hits = scanner.scan(parts_for(u.path, u.query, {}, b"")) if scanner else []
                    obs.append({"kind": "url_request", "dest": dest, "key": "url_request|" + dest, "tier": tier, "attribution": attribution,
                                "reason": reason, "initiator": init, "net_errors": errs, "source": sid, "hits": hits})
        for sid in sids:
            lst = src_ev[sid]
            for idx, (n, e) in enumerate(lst):
                p = e.get("params") or {}
                if n in RESOLVER_EVENTS and e.get("phase") != PH_END and "host" in p:
                    host = hostname_of(p["host"])
                    if is_loopback_host(host):
                        continue
                    ends = next_end(lst, idx, n, PH_END)
                    errs = [(x.get("params") or {}).get("net_error", 0) for x in ends]
                    tier = "unknown" if not ends else ("attempted_blocked_or_failed" if all(er != 0 for er in errs) else "dns_resolved")
                    hidden = host == "~notfound"
                    if hidden:
                        at, rs, dest = "unattributed", "resolver name hidden by the ~NOTFOUND mapping rule: cannot be tied to a URL request", "~notfound (real name hidden by --host-resolver-rules)"
                    else:
                        at, rs = host_attr.get(host, ("unattributed", "no URL request to this host in this phase to attribute the lookup to"))
                        rs = ("same host as a URL request classified " + at) if host in host_attr else rs
                        dest = host
                    covered.add(host)
                    obs.append({"kind": "dns", "dest": dest, "key": "dns|" + host, "tier": tier, "attribution": at, "reason": rs, "initiator": None,
                                "net_errors": errs, "source": sid, "hits": []})
                elif n in SENT_EVENTS and "address" in p:
                    # G2 (rev 4): a send event carries its own destination. Non-loopback => data_transferred, even with NO connect event on the source.
                    addr = str(p["address"])
                    if is_loopback_host(addr_host(addr)):
                        continue
                    obs.append({"kind": "socket", "dest": addr, "key": f"socket|{n}|{addr}", "tier": "data_transferred", "attribution": "unattributed",
                                "reason": f"{n} event sends to this address (no initiator; a connect event is not required)", "initiator": None,
                                "net_errors": [], "source": sid, "hits": []})
                elif n in ADDR_EVENTS and e.get("phase") != PH_END and "address" in p:
                    addr = str(p["address"])
                    if is_loopback_host(addr_host(addr)):
                        continue
                    ends = next_end(lst, idx, n, PH_END)
                    errs = [(x.get("params") or {}).get("net_error", 0) for x in ends]
                    if any(nn in SENT_EVENTS for nn, _ in lst):
                        tier = "data_transferred"
                    elif errs and all(er != 0 for er in errs):
                        tier = "attempted_blocked_or_failed"
                    elif n == "TCP_CONNECT_ATTEMPT":
                        tier = "unknown" if not errs else "connection_established"
                    else:
                        tier = "socket_opened_no_data"
                    obs.append({"kind": "socket", "dest": addr, "key": f"socket|{n}|{addr}", "tier": tier, "attribution": "unattributed",
                                "reason": f"{n} event carries no initiator", "initiator": None, "net_errors": errs, "source": sid, "hits": []})
                else:
                    for k in URL_KEYS:
                        v = p.get(k)
                        if isinstance(v, str) and v.startswith(("http://", "https://", "ws://", "wss://")) and not is_local_url(v, local_origin):
                            host = urllib.parse.urlsplit(v).hostname
                            if host in covered:
                                continue
                            u = urllib.parse.urlsplit(v)
                            hits = scanner.scan(parts_for(u.path, u.query, {}, b"")) if scanner else []
                            pre = " (is_preconnect)" if p.get("is_preconnect") else ""
                            obs.append({"kind": "net_ref", "dest": origin_of(v), "key": "net_ref|" + origin_of(v), "tier": "reference_only", "attribution": "unattributed",
                                        "reason": f"{n}{pre} references this origin with no URL request in this phase (preconnect, speculative or stream job)",
                                        "initiator": None, "net_errors": [], "source": sid, "hits": hits})
                            break
                    else:
                        h = p.get("host")
                        if n not in RESOLVER_EVENTS and isinstance(h, str) and e.get("phase") != PH_END:
                            host = hostname_of(h)
                            if host and host != "~notfound" and not is_loopback_host(host) and host not in covered:
                                obs.append({"kind": "net_ref", "dest": host, "key": "net_ref|" + host, "tier": "reference_only", "attribution": "unattributed",
                                            "reason": f"{n} references this host with no URL request in this phase", "initiator": None, "net_errors": [],
                                            "source": sid, "hits": []})
        result[ph] = _merge(obs)
    return result, {"events": len(nl["events"]), "markers_seen": markers, "bad_markers": bad_markers}


# ======================= payload scanner (pure functions; self-tested) =======================
def b64_needles(b, minlen=12):
    out = []
    for k in range(3):
        enc = base64.b64encode(b"\0" * k + b)
        skip = -(-(k * 8) // 6)            # leading chars that still contain padding-byte bits
        core = enc[skip:].rstrip(b"=")[:-2]  # last chars of a partial group can differ with what follows
        if len(core) >= minlen:
            out.append(core)
            out.append(core.replace(b"+", b"-").replace(b"/", b"_"))
    return out


_NONWORD = re.compile(r"[\W_]+", re.UNICODE)
_B64 = re.compile(rb"[A-Za-z0-9+/_\-]{16,}={0,2}")
_B32 = re.compile(rb"[A-Za-z2-7]{16,}={0,6}")
_HEX = re.compile(rb"(?:[0-9a-fA-F]{2}){12,}")
_WEBP = re.compile(rb"RIFF.{4}WEBP", re.S)
MAGIC = (("png", b"\x89PNG\r\n\x1a\n"), ("jpeg", b"\xff\xd8\xff"), ("gif", b"GIF8"), ("png-b64", b"iVBORw0KGgo"), ("jpeg-b64", b"/9j/4"),
         ("avif", b"ftypavif"), ("webp-b64", b"UklGR"))


def norm_text(s):
    return _NONWORD.sub(" ", unicodedata.normalize("NFKC", s).lower()).strip()


def _inflate(b):
    for wb in (47, -15):
        try:
            return zlib.decompress(b, wb)
        except Exception:
            pass
    return None


def derived_parts(parts):
    """One level of decoding: inflate (zlib/gzip/raw deflate), base64 / base32 / hex tokens (and inflated results of those). No brotli (stdlib)."""
    out = {}
    for pn, hay in parts.items():
        if "~" in pn:
            continue
        if pn.startswith("body"):
            inf = _inflate(hay)
            if inf:
                out[pn + "~inflated"] = inf
        dec = []
        for m in _B64.findall(hay):
            s = m.rstrip(b"=").replace(b"-", b"+").replace(b"_", b"/")
            try:
                raw = base64.b64decode(s + b"=" * (-len(s) % 4))
            except Exception:
                continue
            dec.append(raw)
            i = _inflate(raw)
            if i:
                dec.append(i)
        for m in _B32.findall(hay):
            s = m.rstrip(b"=").upper()
            try:
                dec.append(base64.b32decode(s + b"=" * (-len(s) % 8)))
            except Exception:
                pass
        for m in _HEX.findall(hay):
            try:
                dec.append(bytes.fromhex(m.decode()))
            except Exception:
                pass
        if dec:
            out[pn + "~decoded"] = b"\n".join(dec)
    return out


def text_views(hay):
    vs = [hay.decode("utf-8", "ignore")]
    if b"\x00" in hay:
        vs += [hay.decode("utf-16-le", "ignore"), hay.decode("utf-16-be", "ignore")]
    for v in list(vs):
        u = urllib.parse.unquote_plus(v)
        vs += [u, urllib.parse.unquote_plus(u)]
    return [norm_text(v[:4 << 20]) for v in vs]


class Scanner:
    """Canary strings in many encodings, partial fragments, normalised text n-grams, image byte fingerprints and image magic in EVERY part."""

    def __init__(self, canaries, fixtures, texts=None):
        self.ci, self.cs, self.txt, self.fixture_sha = [], [], [], {}
        for name, s in canaries.items():
            b = s.encode()
            q = urllib.parse.quote(s, safe="")
            variants = {"raw": b, "urlenc": q.encode(), "urlenc-plus": urllib.parse.quote_plus(s).encode(), "urlenc2": urllib.parse.quote(q, safe="").encode(),
                        "hex": b.hex().encode(), "json": json.dumps(s)[1:-1].encode(),
                        "utf16le": s.lower().encode("utf-16-le"), "utf16be": s.lower().encode("utf-16-be"), "b32": base64.b32encode(b).rstrip(b"=")}
            for vn, vb in variants.items():
                self.ci.append((f"canary:{name}:{vn}", vb.lower()))
            for i, vb in enumerate(b64_needles(b)):
                self.cs.append((f"canary:{name}:b64#{i}", vb))
            if len(s) >= 28:                                   # partial fragments, so a canary split over several requests still hits
                for i, off in enumerate(range(0, len(s) - 15, 8)):
                    self.ci.append((f"canary:{name}:part#{i}", s[off:off + 16].encode().lower()))
        for fname, data in fixtures.items():
            self.fixture_sha[sha_b(data)] = fname
            n = len(data)
            taken = 0
            for i in range(1, 8):
                off = max(64, n * i // 8)
                for _ in range(2000):                      # slide to a chunk that is not a run of one or two byte values
                    chunk = data[off:off + 32]
                    if len(chunk) == 32 and len(set(chunk)) >= 12:
                        break
                    off += 7
                else:
                    continue
                self.cs.append((f"fixture:{fname}:sample{i}:raw", chunk))
                self.ci.append((f"fixture:{fname}:sample{i}:hex", chunk.hex().encode()))
                for j, vb in enumerate(b64_needles(chunk, 20)):
                    self.cs.append((f"fixture:{fname}:sample{i}:b64#{j}", vb))
                taken += 1
            if taken == 0:
                raise ValueError("no fingerprint samples for fixture " + fname)
        for name, t in (texts or {}).items():
            self.add_text(name, t)

    def add_text(self, name, text):
        """Normalised (case, punctuation, whitespace) word 4-grams of a text, so reflowed or re-cased copies still match."""
        norm = norm_text(text)
        words = norm.split()
        if len(norm) < 12:
            return
        grams = [norm] if len(words) <= 4 else [" ".join(words[i:i + 4]) for i in range(0, max(1, len(words) - 3), 2)] + [" ".join(words[-4:])]
        have = {g for _, g in self.txt}
        for i, g in enumerate(grams[:400]):
            if len(g) >= 12 and g not in have:
                self.txt.append((f"text:{name}#{i}", g))
                have.add(g)

    def scan(self, parts):
        """parts: {name: bytes}. Returns sorted list of 'label@part'."""
        parts = dict(parts)
        parts.update(derived_parts(parts))
        hits = set()
        body = parts.get("body", b"")
        if body and sha_b(body) in self.fixture_sha:
            hits.add(f"fixture-sha256:{self.fixture_sha[sha_b(body)]}@body")
        for pn, hay in parts.items():
            low = hay.lower()
            for label, nd in self.ci:
                if nd and nd in low:
                    hits.add(f"{label}@{pn}")
            for label, nd in self.cs:
                if nd in hay:
                    hits.add(f"{label}@{pn}")
            for label, m in MAGIC:
                if m in hay:
                    hits.add(f"image-magic:{label}@{pn}")
            if _WEBP.search(hay):
                hits.add(f"image-magic:webp@{pn}")
            if b"data:image/" in low:
                hits.add(f"data-url:image@{pn}")
            if self.txt and len(hay) >= 12:
                for v in text_views(hay):
                    for label, g in self.txt:
                        if g in v:
                            hits.add(f"{label}@{pn}")
        ct = parts.get("header:content-type", b"").lower()
        if ct.startswith(b"image/") or ct.startswith(b"multipart/form-data"):
            hits.add("content-type:image-or-multipart@header:content-type")
        return sorted(hits)


def parts_for(path, query, headers, body):
    """Build the searchable parts of one request. headers: {lowercase-name: str}."""
    parts = {"path": path.encode(), "path-decoded": urllib.parse.unquote_to_bytes(path), "query": query.encode(),
             "query-decoded": urllib.parse.unquote_to_bytes(query.replace("+", " ")),
             "query-decoded2": urllib.parse.unquote_to_bytes(urllib.parse.unquote(query.replace("+", " "))), "body": body or b""}
    for k, v in headers.items():
        parts["header:" + k] = str(v).encode()
    return {k: v for k, v in parts.items() if v}


def classify_request(rec, allow):
    """STRICT: only GET/HEAD, no body, no query, no Cookie, and an exact allow-listed path (200), a current-nonce marker, or the named
    /favicon.ico exception is PASS. Every other path is REVIEW (a 404 is not a pass)."""
    if rec.get("error"):
        return "server could not read or log this request cleanly: " + str(rec["error"]), "ERROR"
    if rec.get("hits"):
        return "user-data (canary, text n-gram or image fingerprint)", "FAIL"
    if rec.get("flags"):
        return "request carries " + ",".join(rec["flags"]), "REVIEW"
    if rec["method"] not in ("GET", "HEAD"):
        return f"non-GET/HEAD method {rec['method']} (a static site makes none)", "REVIEW"
    if rec["body_len"] > 0:
        return "unexpected request body on a GET", "REVIEW"
    if rec["query_len"] > 0:
        return "static GET with a query string", "REVIEW"
    if rec["path"].startswith(MARK) and "/" not in rec["path"][len(MARK):]:
        return "marker (current nonce)", "PASS"
    lookup = "/index.html" if (rec["path"] == "/" and "/index.html" in allow) else rec["path"]
    if rec["status"] == 200 and lookup in allow:
        return "static asset (exact allow-listed path)", "PASS"
    if rec["path"] == "/favicon.ico":
        return "named exception: /favicon.ico (browser-initiated, no body, no query)", "PASS"
    return "path not in the allow-list (a path can carry data; a 404 is not a pass)", "REVIEW"


def classify_cdp(row):
    if row["hits"]:
        return "FAIL"
    if row["method"] not in ("GET", "HEAD") or row["has_post"]:
        return "REVIEW"
    return "PASS"


def baseline_problem(bj, chrome_product, flags_norm):
    """None if a baseline file may be used for REPORTING, else the reason it is refused. chrome_product None = not known yet (flags only)."""
    if bj.get("flags") != flags_norm:
        return "baseline flags differ from this run's flags"
    if chrome_product is not None and bj.get("chrome") != chrome_product:
        return f"baseline chrome {bj.get('chrome')} != this chrome {chrome_product}"
    return None


def aggregate(mode, phase_verdicts, ctl_ok, f):
    """Overall verdict from NON-control phases plus harness flags. f: dict of booleans (see keys). Pure and self-tested."""
    parts = dict(phase_verdicts)
    if mode == "controls" and not ctl_ok:
        parts["negative-controls"] = "ERROR"
    for key, label, v in (("scan_incomplete", "scan-completed", "ERROR"), ("flow_incomplete", "app-flow-completed", "ERROR"),
                          ("probes_failed", "harness-checks", "ERROR"), ("artifacts_changed", "harness-checks", "ERROR"),
                          ("errors", "harness-errors", "ERROR"), ("marker_mismatch", "marker-order", "ERROR"),
                          ("bad_host", "server-host-header", "REVIEW"), ("stray_b", "reached-B-outside-control", "FAIL"),
                          ("log_errors", "server-log-errors", "ERROR"), ("cdp_dead", "cdp-liveness", "ERROR")):
        if f.get(key):
            parts[label] = worst(parts.get(label, "PASS"), v)
    return worst("PASS", *parts.values()), parts


def control_ok(phase, exp, verdict, comps, observed):
    """(status, ok) for one control. observed: {token: bool}. LOCALUDP: observed holds three named checks and ALL must hold."""
    if exp == "LOCALUDP":
        good = bool(observed) and all(observed.values())
        return ("caught" if good else "NOT AS EXPECTED"), good
    if exp == "NOTPASS":
        if not any(observed.values()):
            return "NOT-OBSERVED", True        # coverage limitation, reported as such
        good = verdict in ("FAIL", "REVIEW")
        return ("caught" if good else "NOT AS EXPECTED"), good
    if phase == "ctl-clean":
        good = all(comps[k] == "PASS" for k in ("cdp-non-local", "server-payload", "cdp-payload", "reached-B")) and comps["netlog"] in ("PASS", "REVIEW")
    else:
        good = verdict == exp
    return ("caught" if good else "NOT AS EXPECTED"), good


def nobs_unexpected(nobs):
    """G5: NOT-OBSERVED controls that are not in the pinned expected set."""
    return [p for p in nobs if p not in EXPECTED_NOT_OBSERVED]


def unplanned_external(phase_obs):
    """G1 guard: {phase: [observations]} of the CONTROL phases. Any dns/socket observation that resolved, connected or transferred data is unplanned
    (every control host fails to resolve, or maps to loopback). Returns [(phase, kind, dest, tier)]."""
    return [(ph, o["kind"], o["dest"], o["tier"]) for ph, obs in phase_obs.items() for o in obs if o["kind"] in ("dns", "socket") and o["tier"] in TIER_FAIL]


def cdp_liveness_missing(rows, phases, mark):
    """G6: phases (after the first) whose page-issued marker fetch is absent from the CDP rows of that phase (dead CDP session => cdp-non-local would stay PASS)."""
    have = {(r["phase"], urllib.parse.urlsplit(r["url"]).path) for r in rows}
    return [ph for ph in phases[1:] if (ph, mark + ph) not in have]


def udp_replay_check(nl, port, local_origin):
    """G2 live check without sending anything: take the REAL UDP_BYTES_SENT events Chrome logged for 127.0.0.1:<port>, rewrite only the address in memory to a
    documentation address and run the real analyzer. Returns (events replayed, observations that came out as socket/data_transferred)."""
    names = {v: k for k, v in nl["constants"]["logEventTypes"].items()}
    evs = []
    for e in nl["events"]:
        if names.get(e.get("type")) == "UDP_BYTES_SENT" and (e.get("params") or {}).get("address") == f"127.0.0.1:{port}":
            e2 = json.loads(json.dumps(e)); e2["params"]["address"] = "192.0.2.1:3478"; evs.append(e2)
    ph, _ = analyze_netlog({"constants": nl["constants"], "events": evs}, local_origin, ["pre"])
    return len(evs), sum(1 for o in ph["pre"] if o["kind"] == "socket" and o["tier"] == "data_transferred" and o["dest"] == "192.0.2.1:3478")


class UdpSink(threading.Thread):
    """Local UDP listener on 127.0.0.1 for the WebRTC control. Never replies. Records only the size and the first two bytes of each datagram."""
    def __init__(self, port):
        super().__init__(daemon=True)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("127.0.0.1", port)); self.sock.settimeout(0.3)
        self.addr = self.sock.getsockname(); self.rx = []; self.stop = False

    def run(self):
        while not self.stop:
            try:
                d, frm = self.sock.recvfrom(2048)
                self.rx.append((len(d), d[:2].hex(), frm[0]))
            except socket.timeout:
                continue
            except OSError:
                break

    def close(self):
        self.stop = True; self.join(2); self.sock.close()


# ======================= self-test =======================
def selftest():
    LO = "http://127.0.0.1:9999"
    tn = ["URL_REQUEST_START_JOB", "HOST_RESOLVER_IMPL_REQUEST", "HOST_RESOLVER_MANAGER_REQUEST", "TCP_CONNECT_ATTEMPT", "UDP_CONNECT", "SOCKET_CONNECT",
          "UDP_BYTES_SENT", "HTTP_TRANSACTION_SEND_REQUEST", "HTTP_STREAM_JOB_CONTROLLER", "REQUEST_ALIVE", "SOCKET_BYTES_SENT"]
    consts = {"logEventTypes": {n: i + 1 for i, n in enumerate(tn)}, "logEventPhase": {"PHASE_NONE": 0, "PHASE_BEGIN": 1, "PHASE_END": 2}}
    PHS = ["pre", "p1-load", "idle", "post"]

    def ev(t, sid, params=None, phase=1):
        return {"type": consts["logEventTypes"][t], "phase": phase, "source": {"id": sid, "type": 1}, "time": "1", "params": params or {}}

    def log(*events):
        return {"constants": consts, "events": list(events)}
    marker = lambda tag, sid: ev("URL_REQUEST_START_JOB", sid, {"url": f"{LO}{MARK}{tag}", "initiator": LO})
    BG = "not an origin"
    fail = lambda sid, url, init: [ev("URL_REQUEST_START_JOB", sid, {"url": url, "initiator": init}), ev("URL_REQUEST_START_JOB", sid, {"net_error": -105}, 2)]
    dns_fail = lambda sid, host, t="HOST_RESOLVER_IMPL_REQUEST": [ev(t, sid, {"host": host}), ev(t, sid, {"net_error": -105}, 2)]
    out, ok = [], True

    def record(kind, name, want, got):
        nonlocal ok
        good = want == got
        ok &= good
        out.append((kind, name, want, got, "ok" if good else "WRONG"))

    # (name, netlog, expected verdict over all phases, cdp app_dests)
    cases = [
        ("empty log", log(), "PASS", None),
        ("local requests only", log(marker("p1-load", 1), ev("URL_REQUEST_START_JOB", 2, {"url": LO + "/index.html", "initiator": LO})), "PASS", None),
        ("background DNS failure, no initiator", log(*dns_fail(3, "bg.example.test:443")), "REVIEW", None),
        ("app-initiated request that failed", log(marker("p1-load", 1), *fail(4, "http://t.example.test/x", LO)), "FAIL", None),
        ("established TCP connection to documentation address", log(ev("TCP_CONNECT_ATTEMPT", 5, {"address": "203.0.113.7:443"}), ev("TCP_CONNECT_ATTEMPT", 5, {"net_error": 0}, 2)), "FAIL", None),
        ("data sent to external host (no initiator)", log(ev("URL_REQUEST_START_JOB", 6, {"url": "https://t.example.test/up"}), ev("HTTP_TRANSACTION_SEND_REQUEST", 6)), "FAIL", None),
        ("external request with no outcome (unknown tier)", log(ev("URL_REQUEST_START_JOB", 7, {"url": "https://t.example.test/q"})), "ERROR", None),
        ("external name resolved", log(ev("HOST_RESOLVER_IMPL_REQUEST", 8, {"host": "t.example.test:80"}), ev("HOST_RESOLVER_IMPL_REQUEST", 8, {"net_error": 0}, 2)), "FAIL", None),
        ("different loopback port counts as external origin", log(marker("p1-load", 1), *fail(9, "http://127.0.0.1:1/x", LO)), "FAIL", None),
        ("STRICT: browser_background failed is REVIEW (no baseline exception exists)", log(marker("p1-load", 1), *fail(10, "https://bg.example.test/a", BG)), "REVIEW", None),
        ("browser_background but connection established", log(marker("p1-load", 1), ev("URL_REQUEST_START_JOB", 11, {"url": "https://bg.example.test/a", "initiator": BG}),
                                                              ev("HTTP_TRANSACTION_SEND_REQUEST", 11)), "FAIL", None),
        ("unattributed (no initiator) failed", log(marker("p1-load", 1), ev("URL_REQUEST_START_JOB", 12, {"url": "https://bg.example.test/a"}),
                                                  ev("URL_REQUEST_START_JOB", 12, {"net_error": -105}, 2)), "REVIEW", None),
        ("background and app request to the SAME host in one phase: app wins", log(marker("p1-load", 1), *fail(13, "https://t.example.test/bg", BG), *fail(14, "https://t.example.test/app", LO)), "FAIL", None),
        ("NetLog says 'not an origin' but CDP saw the page issue it: app", log(marker("p1-load", 1), *fail(15, "https://t.example.test/cdp", BG)), "FAIL", {"p1-load": {"https://t.example.test/cdp"}}),
        ("DNS for a host with background and app URL requests inherits app", log(marker("p1-load", 1), *fail(16, "https://t.example.test/bg", BG), *fail(17, "https://t.example.test/app", LO),
                                                                              *dns_fail(18, "t.example.test:443")), "FAIL", None),
        ("traffic before the first marker lands in 'pre' and still counts", log(*fail(19, "https://t.example.test/pre", LO)), "FAIL", None),
        # --- revision 3 ---
        ("F6: ws:// to a look-alike 127.0.0.1.attacker.test host is NOT loopback", log(marker("p1-load", 1), *fail(20, "ws://127.0.0.1.attacker.test/x", LO)), "FAIL", None),
        ("F6: ws:// to another loopback port is external (not skipped)", log(marker("p1-load", 1), *fail(21, "ws://127.0.0.1:1/x", LO)), "FAIL", None),
        ("F6: DNS lookup of look-alike 127.evil.test is reported", log(*dns_fail(22, "127.evil.test:443")), "REVIEW", None),
        ("F6: real loopback addresses (::1, 127.5.5.5) are skipped", log(ev("TCP_CONNECT_ATTEMPT", 23, {"address": "[::1]:80"}), ev("TCP_CONNECT_ATTEMPT", 23, {"net_error": 0}, 2),
                                                                      ev("UDP_CONNECT", 24, {"address": "127.5.5.5:9"}), ev("UDP_CONNECT", 24, {}, 2)), "PASS", None),
        ("F7: failed TCP attempt to a documentation address is unattributed REVIEW", log(ev("TCP_CONNECT_ATTEMPT", 25, {"address": "203.0.113.7:443"}), ev("TCP_CONNECT_ATTEMPT", 25, {"net_error": -109}, 2)), "REVIEW", None),
        ("F7: UDP_CONNECT to an external IPv6 address, no bytes sent, is REVIEW", log(ev("UDP_CONNECT", 26, {"address": "[2001:db8::1]:443"}), ev("UDP_CONNECT", 26, {}, 2)), "REVIEW", None),
        ("F7: UDP bytes sent from that socket is FAIL", log(ev("UDP_CONNECT", 27, {"address": "[2001:db8::1]:443"}), ev("UDP_CONNECT", 27, {}, 2), ev("UDP_BYTES_SENT", 27, {"byte_count": 20})), "FAIL", None),
        ("F7: resolver event with the name hidden by ~NOTFOUND is REVIEW", log(*dns_fail(28, "https://~notfound", "HOST_RESOLVER_MANAGER_REQUEST")), "REVIEW", None),
        ("F7: resolver lookup of 127.0.0.1 (local origin) is skipped", log(ev("HOST_RESOLVER_MANAGER_REQUEST", 29, {"host": "http://127.0.0.1:9999"}), ev("HOST_RESOLVER_MANAGER_REQUEST", 29, {}, 2)), "PASS", None),
        ("F7: preconnect to an external origin with no URL request is REVIEW", log(ev("HTTP_STREAM_JOB_CONTROLLER", 30, {"url": "https://pre.example.test/", "is_preconnect": True})), "REVIEW", None),
        ("F14: initiator that only PREFIX-matches the local origin is not app", log(marker("p1-load", 1), *fail(31, "https://t.example.test/x", LO + "0")), "REVIEW", None),
        ("F12: a marker without the run nonce does not move the phase (bad_markers counted)",
         log(ev("URL_REQUEST_START_JOB", 32, {"url": LO + MARK_BASE + "p1-load", "initiator": LO}), *fail(33, "https://t.example.test/x", BG)), "REVIEW", None),
        # --- revision 4 (G2) ---
        ("G2: UDP_BYTES_SENT to a documentation address with NO connect event is FAIL", log(ev("UDP_BYTES_SENT", 80, {"address": "192.0.2.1:3478", "byte_count": 20})), "FAIL", None),
        ("G2: UDP_BYTES_SENT to an external IPv6 address with NO connect event is FAIL", log(ev("UDP_BYTES_SENT", 81, {"address": "[2001:db8::1]:3478", "byte_count": 20})), "FAIL", None),
        ("G2: UDP_BYTES_SENT to 127.0.0.1 with no connect event is PASS (loopback)", log(ev("UDP_BYTES_SENT", 82, {"address": "127.0.0.1:8790", "byte_count": 20})), "PASS", None),
        ("G2: UDP_BYTES_SENT to [::1] with no connect event is PASS (loopback)", log(ev("UDP_BYTES_SENT", 83, {"address": "[::1]:8790", "byte_count": 20})), "PASS", None),
        ("G2: UDP_BYTES_SENT to a look-alike 127.0.0.1.attacker.test:53 is FAIL", log(ev("UDP_BYTES_SENT", 84, {"address": "127.0.0.1.attacker.test:53", "byte_count": 20})), "FAIL", None),
        ("G2: SOCKET_BYTES_SENT that names an external address is FAIL", log(ev("SOCKET_BYTES_SENT", 85, {"address": "203.0.113.7:443", "byte_count": 20})), "FAIL", None),
    ]
    for name, nl, want, appd in cases:
        ph, _ = analyze_netlog(nl, LO, PHS, appd)
        record("net", name, want, classify([o for p in PHS for o in ph[p]]))
    try:
        analyze_netlog({"events": []}, LO, PHS)
        record("net", "truncated/not a NetLog", "ValueError", "no error")
    except ValueError:
        record("net", "truncated/not a NetLog", "ValueError", "ValueError")

    # phase handling (phase splitting is verified per phase, not flattened)
    ph, info = analyze_netlog(log(marker("p1-load", 1), marker("idle", 2), *fail(40, "https://t.example.test/i", LO), marker("post", 3)), LO, PHS)
    record("net", "F12: request in 'idle' appears only in 'idle'", ([], "FAIL", []), (classify(ph["p1-load"]) and [], classify(ph["idle"]), ph["post"]))
    record("net", "F12: markers seen in order", ["p1-load", "idle", "post"], info["markers_seen"])
    nl_straddle = log(marker("p1-load", 1), ev("URL_REQUEST_START_JOB", 41, {"url": "https://t.example.test/s", "initiator": BG}), marker("idle", 2),
                      ev("URL_REQUEST_START_JOB", 41, {"net_error": -105}, 2))
    ph, _ = analyze_netlog(nl_straddle, LO, PHS)
    record("net", "F12: request straddling a marker keeps its own outcome in its home phase (REVIEW, not ERROR)", ("REVIEW", "PASS"), (classify(ph["p1-load"]), classify(ph["idle"])))
    ph, _ = analyze_netlog(log(marker("p1-load", 1), *fail(42, "https://t.example.test/a", None), *fail(43, "https://t.example.test/b", BG), *dns_fail(44, "t.example.test:443")), LO, PHS)
    dns = [o for o in ph["p1-load"] if o["kind"] == "dns"]
    record("net", "DNS inherits 'unattributed' (rank above background) when the background request came LAST", "unattributed", dns[0]["attribution"] if dns else "none")
    ph, _ = analyze_netlog(log(marker("p1-load", 1), *fail(45, "https://t.example.test/b", BG), *fail(46, "https://t.example.test/a", None), *dns_fail(47, "t.example.test:443")), LO, PHS)
    dns = [o for o in ph["p1-load"] if o["kind"] == "dns"]
    record("net", "DNS inherits 'unattributed' when the background request came FIRST", "unattributed", dns[0]["attribution"] if dns else "none")
    ph, _ = analyze_netlog(log(marker("p1-load", 1), *fail(16, "https://t.example.test/app", LO), *fail(17, "https://t.example.test/bg", BG), *dns_fail(18, "t.example.test:443")), LO, PHS)
    dns = [o for o in ph["p1-load"] if o["kind"] == "dns"]
    record("net", "DNS inherits 'app' when a background request to the same host came LAST", "app", dns[0]["attribution"] if dns else "none")
    ph, _ = analyze_netlog(log(marker("p1-load", 1), *fail(10, "https://bg.example.test/a", BG)), LO, PHS)
    o = ph["p1-load"][0]
    ph, info = analyze_netlog(log(ev("URL_REQUEST_START_JOB", 60, {"url": LO + MARK_BASE + "p1-load", "initiator": LO})), LO, PHS)
    record("net", "F12: a marker without the run nonce is counted as bad and never listed as a marker", (1, []), (info["bad_markers"], info["markers_seen"]))
    record("net", "F7: TCP connect attempt with no outcome event is ERROR (unknown)", "ERROR", classify([o for p in PHS for o in analyze_netlog(log(ev("TCP_CONNECT_ATTEMPT", 61, {"address": "203.0.113.7:443"})), LO, PHS)[0][p]]))
    record("net", "F7: resolver request for an external name with no outcome event is ERROR (unknown)", "ERROR", classify([o for p in PHS for o in analyze_netlog(log(ev("HOST_RESOLVER_IMPL_REQUEST", 62, {"host": "t.example.test:443"})), LO, PHS)[0][p]]))
    shared = log(ev("HOST_RESOLVER_MANAGER_REQUEST", 70, {"host": "https://~notfound"}), ev("HOST_RESOLVER_MANAGER_REQUEST", 70, {"net_error": -105}, 2),
                 ev("HOST_RESOLVER_MANAGER_REQUEST", 70, {"host": "http://127.0.0.1:9999"}), ev("HOST_RESOLVER_MANAGER_REQUEST", 70, {}, 2))
    record("net", "F7: one resolver source holding a failed hidden-name lookup AND a successful local lookup: the local success must not leak into the external one", "REVIEW",
           classify([o for p in PHS for o in analyze_netlog(shared, LO, PHS)[0][p]]))
    shared2 = log(ev("HOST_RESOLVER_MANAGER_REQUEST", 71, {"host": "127.0.0.1:9999"}), ev("HOST_RESOLVER_MANAGER_REQUEST", 71, {}, 2),
                  ev("HOST_RESOLVER_MANAGER_REQUEST", 71, {"host": "https://t.example.test"}), ev("HOST_RESOLVER_MANAGER_REQUEST", 71, {}, 2))
    record("net", "F7: the same shared source with an external lookup that succeeded (END without net_error) is FAIL", "FAIL",
           classify([o for p in PHS for o in analyze_netlog(shared2, LO, PHS)[0][p]]))
    record("net", "browser_background carries its reason", True, o["attribution"] == "browser_background" and "not an origin" in o["reason"])
    record("net", "classify: ERROR (unknown tier) wins over an earlier FAIL", "ERROR", classify([{"tier": "data_transferred", "attribution": "app"}, {"tier": "unknown", "attribution": "unattributed"}]))
    record("net", "classify: any hits on an otherwise background failure is FAIL", "FAIL", classify([{"tier": "attempted_blocked_or_failed", "attribution": "browser_background", "hits": ["canary:x@query"]}]))

    # ---- payload scanner ----
    rng = random.Random(7)
    fx = {"fx_a.png": b"\x89PNG\r\n\x1a\n" + bytes(rng.randrange(256) for _ in range(6000)),
          "fx_b.png": b"\x89PNG\r\n\x1a\n" + bytes(rng.randrange(256) for _ in range(9000))}
    can = {"ocr": "CANARY-OCR-5c1e9a73", "qr": "https://canary-qr-b81d4e.test/pay?ref=CANARY-QR-0d7f"}
    TXT = "URGENT: Your account at Example Bank is locked. Verify at https://example.test/login within 24 hours"
    sc = Scanner(can, fx, {"fxt": TXT})
    H0 = {"host": "127.0.0.1:9999", "referer": "http://127.0.0.1:9999/blank.html"}
    q = urllib.parse.quote
    gz = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw_deflate = gz.compress(b"payload CANARY-OCR-5c1e9a73") + gz.flush()
    pcases = [
        ("clean static GET", parts_for("/blank.html", "", H0, b""), False),
        ("canary raw in body", parts_for("/api/x", "", H0, b'{"t":"CANARY-OCR-5c1e9a73"}'), True),
        ("canary upper/lower case differs (case-insensitive)", parts_for("/api/x", "", H0, b"canary-ocr-5C1E9A73"), True),
        ("canary url-encoded in query", parts_for("/p", "q=" + q(can["qr"], safe=""), H0, b""), True),
        ("canary in query with plus-spaces form", parts_for("/p", "q=CANARY-OCR-5c1e9a73+more", H0, b""), True),
        ("canary in path", parts_for("/collect/CANARY-OCR-5c1e9a73", "", H0, b""), True),
        ("canary base64 (alignment 0) in body", parts_for("/p", "", H0, b"data=" + base64.b64encode(can["qr"].encode())), True),
        ("canary base64 (alignment 1) in body", parts_for("/p", "", H0, b"x" + base64.b64encode(b"yy" + can["ocr"].encode() + b"zz")), True),
        ("canary base64 (alignment 2) in body", parts_for("/p", "", H0, base64.b64encode(b"y" + can["ocr"].encode() + b"tail-bytes")), True),
        ("canary base64 urlsafe", parts_for("/p", "", H0, base64.urlsafe_b64encode(b"?>" + can["qr"].encode() + b"?>")), True),
        ("canary hex", parts_for("/p", "", H0, can["ocr"].encode().hex().encode()), True),
        ("canary in a header", parts_for("/p", "", dict(H0, **{"x-note": "see CANARY-OCR-5c1e9a73"}), b""), True),
        ("canary inside zlib body", parts_for("/p", "", H0, zlib.compress(b"payload CANARY-OCR-5c1e9a73")), True),
        ("canary JSON-escaped", parts_for("/p", "", H0, json.dumps({"u": can["qr"]}).encode()), True),
        ("whole fixture file as body", parts_for("/p", "", H0, fx["fx_a.png"]), True),
        ("fixture bytes in the middle of a larger body", parts_for("/p", "", H0, b"prefix" + fx["fx_b.png"][1000:5000] + b"suffix"), True),
        ("fixture bytes base64 in body", parts_for("/p", "", H0, base64.b64encode(fx["fx_a.png"][500:3000])), True),
        ("PNG magic only", parts_for("/p", "", H0, b"\x89PNG\r\n\x1a\nxxxx"), True),
        ("data:image url", parts_for("/p", "", H0, b"img=data:image/png;base64,AAAA"), True),
        ("image Content-Type header", parts_for("/p", "", dict(H0, **{"content-type": "image/png"}), b"tiny"), True),
        ("NEAR MISS canary (one character off) must not hit", parts_for("/p", "", H0, b"CANARY-OCR-5c1e9a74 and CANARY-OCR 5c1e9a73"), False),
        ("random body of other bytes must not hit", parts_for("/p", "", H0, bytes(random.Random(99).randrange(256) for _ in range(5000))), False),
        ("plain unremarkable body must not hit", parts_for("/p", "", dict(H0, **{"content-type": "text/plain;charset=UTF-8"}), b"hello"), False),
        # --- revision 3 additions (F2, F8) ---
        ("F2: text reflowed, re-cased and with new line breaks, in a body", parts_for("/p", "", H0, b"urgent:\nyour ACCOUNT   at example bank\nis locked"), True),
        ("F2: text 4-gram carried in an UNLISTED PATH (encoded)", parts_for("/x/" + q("Your account at Example Bank is locked"), "", H0, b""), True),
        ("F2: text in the query string, punctuation changed", parts_for("/p", "t=" + q("verify at, https://example.test/login; within 24 hours"), H0, b""), True),
        ("F2: three unrelated words must not hit the text pass", parts_for("/p", "", H0, b"your bank account"), False),
        ("F2: a near-miss sentence must not hit the text pass", parts_for("/p", "", H0, b"Your account at Example Banc is locker"), False),
        ("F8: canary as UTF-16LE", parts_for("/p", "", H0, can["ocr"].lower().encode("utf-16-le")), True),
        ("F8: canary as UTF-16BE", parts_for("/p", "", H0, can["ocr"].lower().encode("utf-16-be")), True),
        ("F8: canary base32", parts_for("/p", "", H0, base64.b32encode(can["ocr"].encode())), True),
        ("F8: canary inside RAW deflate body", parts_for("/p", "", H0, raw_deflate), True),
        ("F8: canary in a gzip-then-base64 body", parts_for("/p", "", H0, base64.b64encode(__import__("gzip").compress(b"x " + can["ocr"].encode()))), True),
        ("F8: only a FRAGMENT of the long QR canary (split over requests)", parts_for("/p", "", H0, b"seg=" + can["qr"][8:26].encode()), True),
        ("F8: image magic in the QUERY", parts_for("/p", "d=iVBORw0KGgoAAAANSUhEUg", H0, b""), True),
        ("F8: image magic in a header", parts_for("/p", "", dict(H0, **{"x-img": "GIF89a"}), b""), True),
        ("F8: WebP container in the body", parts_for("/p", "", H0, b"RIFF\x10\x00\x00\x00WEBPVP8 "), True),
        ("F8: AVIF brand in the body", parts_for("/p", "", H0, b"\x00\x00\x00\x1cftypavif\x00\x00"), True),
    ]
    for name, parts, want in pcases:
        record("payload", name, "hit" if want else "no hit", "hit" if sc.scan(parts) else "no hit")

    # F4: the Scanner runs on full NetLog URLs (query kept for the scan, dropped from the report)
    ph, _ = analyze_netlog(log(marker("p1-load", 1), *fail(50, "https://t.example.test/c?q=CANARY-OCR-5c1e9a73", BG)), LO, PHS, None, sc)
    record("net", "F4: canary in the query of a BACKGROUND NetLog URL -> FAIL", "FAIL", classify(ph["p1-load"]))
    record("net", "F4: the report keeps no query string", True, all("?" not in o["dest"] for o in ph["p1-load"]))
    ph, _ = analyze_netlog(log(marker("p1-load", 1), *fail(51, "https://t.example.test/c?q=harmless", BG)), LO, PHS, None, sc)
    record("net", "F4: same URL without a canary stays REVIEW", "REVIEW", classify(ph["p1-load"]))
    ph, _ = analyze_netlog(log(ev("HTTP_STREAM_JOB_CONTROLLER", 52, {"url": "https://pre.example.test/?d=CANARY-OCR-5c1e9a73", "is_preconnect": True})), LO, PHS, None, sc)
    record("net", "F4: canary in a preconnect reference URL -> FAIL", "FAIL", classify([o for p in PHS for o in ph[p]]))
    FN = ["--a", "--b=<path>"]
    for name, bj, prod, want in (("baseline compatible", {"flags": FN, "chrome": "C/1"}, "C/1", None), ("baseline from another chrome is refused", {"flags": FN, "chrome": "C/0"}, "C/1", "differ"),
                                 ("baseline from other flags is refused", {"flags": ["--a"], "chrome": "C/1"}, "C/1", "differ")):
        got = baseline_problem(bj, prod, FN)
        record("baseline", "F4: " + name, want is None, got is None) if want is None else record("baseline", "F4: " + name, True, bool(got))

    allow = {"/blank.html": 1, "/index.html": 1}
    rq = lambda **k: dict({"method": "GET", "path": "/blank.html", "query_len": 0, "body_len": 0, "status": 200, "hits": [], "flags": []}, **k)
    rcases = [
        ("static GET -> static asset PASS", rq(), "PASS"),
        ("HEAD on an allow-listed path -> PASS", rq(method="HEAD"), "PASS"),
        ("'/' maps to /index.html -> PASS", rq(path="/"), "PASS"),
        ("marker with the current nonce -> PASS", rq(path=MARK + "p1-load", status=204), "PASS"),
        ("marker WITHOUT the nonce -> REVIEW", rq(path=MARK_BASE + "p1-load", status=204), "REVIEW"),
        ("favicon GET 404, no body/query -> PASS (named exception)", rq(path="/favicon.ico", status=404), "PASS"),
        ("F2: GET to an UNLISTED path (404, no query, no body) -> REVIEW, not PASS", rq(path="/x/some-encoded-text", status=404), "REVIEW"),
        ("F2: allow-listed path but status 404 -> REVIEW", rq(status=404), "REVIEW"),
        ("F2: status 200 on a path that is NOT in the allow-list -> REVIEW (the allow-list test must matter)", rq(path="/not-listed.js"), "REVIEW"),
        ("static GET with query -> REVIEW", rq(query_len=5), "REVIEW"),
        ("POST with body, no canary -> REVIEW", rq(method="POST", body_len=5, status=404), "REVIEW"),
        ("custom method on an otherwise clean allow-listed path (200) -> REVIEW", rq(method="PROPFIND"), "REVIEW"),
        ("POST on an allow-listed path with no body and no query -> REVIEW", rq(method="POST"), "REVIEW"),
        ("GET with body -> REVIEW", rq(body_len=3), "REVIEW"),
        ("F8: Cookie header present -> REVIEW", rq(flags=["cookie-header"]), "REVIEW"),
        ("POST with canary -> FAIL", rq(method="POST", body_len=5, hits=["canary:ocr:raw@body"], status=404), "FAIL"),
        ("static GET with a hit in query -> FAIL", rq(query_len=9, hits=["canary:ocr:raw@query"]), "FAIL"),
        ("F9: record with an error -> ERROR", rq(error="body read failed"), "ERROR"),
    ]
    for name, r, want in rcases:
        record("request", name, want, classify_request(r, allow)[1])
    cc = lambda **k: dict({"method": "GET", "has_post": False, "hits": []}, **k)
    for name, r, want in (("CDP GET clean", cc(), "PASS"), ("CDP POST (has body)", cc(method="POST", has_post=True), "REVIEW"), ("CDP hit", cc(hits=["x"]), "FAIL")):
        record("cdp", name, want, classify_cdp(r))

    # ---- F1/F14: the aggregator and the control evaluator ----
    P = {"pre": "PASS", "p1-load": "PASS", "post": "PASS"}
    base = dict(P)
    acases = [
        ("all phases PASS", ("app", base, True, {}), "PASS"),
        ("one REVIEW phase -> REVIEW", ("app", dict(base, **{"p2-scan": "REVIEW"}), True, {}), "REVIEW"),
        ("a FAIL phase -> FAIL (REVIEW does not hide it)", ("app", dict(base, **{"p2-scan": "FAIL", "idle": "REVIEW"}), True, {}), "FAIL"),
        ("app mode: controls flag is irrelevant (no control phases exist there)", ("app", base, False, {}), "PASS"),
        ("controls mode with a missed control -> ERROR", ("controls", base, False, {}), "ERROR"),
        ("any request reaching B in app mode -> FAIL", ("app", base, True, {"stray_b": True}), "FAIL"),
        ("harness exception -> ERROR (beats FAIL)", ("app", dict(base, **{"p2-scan": "FAIL"}), True, {"errors": True}), "ERROR"),
        ("Host header mismatch -> REVIEW", ("app", base, True, {"bad_host": True}), "REVIEW"),
        ("scan not completed -> ERROR", ("app", base, True, {"scan_incomplete": True}), "ERROR"),
        ("app flow incomplete -> ERROR", ("app", base, True, {"flow_incomplete": True}), "ERROR"),
        ("server probes failed -> ERROR", ("app", base, True, {"probes_failed": True}), "ERROR"),
        ("served artifacts changed -> ERROR", ("app", base, True, {"artifacts_changed": True}), "ERROR"),
        ("marker order mismatch -> ERROR", ("app", base, True, {"marker_mismatch": True}), "ERROR"),
        ("server log errors -> ERROR", ("app", base, True, {"log_errors": True}), "ERROR"),
    ]
    for name, args, want in acases:
        record("aggregate", name, want, aggregate(*args)[0])
    okc = lambda **k: dict({"netlog": "PASS", "cdp-non-local": "PASS", "server-payload": "PASS", "cdp-payload": "PASS", "reached-B": "PASS"}, **k)
    ccases = [
        ("ctl-clean tolerates netlog REVIEW", ("ctl-clean", "PASS", "REVIEW", okc(netlog="REVIEW"), {}), True),
        ("ctl-clean does NOT tolerate server-payload REVIEW", ("ctl-clean", "PASS", "REVIEW", okc(**{"server-payload": "REVIEW"}), {}), False),
        ("FAIL control that only got REVIEW is not caught", ("ctl-x", "FAIL", "REVIEW", okc(), {}), False),
        ("FAIL control that got FAIL is caught", ("ctl-x", "FAIL", "FAIL", okc(), {}), True),
        ("NOTPASS control with planted host observed and REVIEW is caught", ("ctl-x", "NOTPASS", "REVIEW", okc(), {"h": True}), True),
        ("NOTPASS control observed but phase PASS is NOT caught", ("ctl-x", "NOTPASS", "PASS", okc(), {"h": True}), False),
        ("NOTPASS control not observed is reported NOT-OBSERVED", ("ctl-x", "NOTPASS", "PASS", okc(), {"h": False}), True),
    ]
    for name, args, want in ccases:
        record("control", name, want, control_ok(*args)[1])
    record("control", "NOT-OBSERVED status string", "NOT-OBSERVED", control_ok("ctl-x", "NOTPASS", "PASS", okc(), {"h": False})[0])

    # ---- revision 4 ----
    ph, _ = analyze_netlog(log(ev("UDP_BYTES_SENT", 90, {"address": "192.0.2.1:3478", "byte_count": 20})), LO, PHS)
    o4 = [o for p in PHS for o in ph[p]]
    record("net", "G2: the observation is kind=socket, tier=data_transferred, unattributed, dest keeps the address", ("socket", "data_transferred", "unattributed", "192.0.2.1:3478"),
           (o4[0]["kind"], o4[0]["tier"], o4[0]["attribution"], o4[0]["dest"]) if o4 else None)
    rl = log(ev("UDP_BYTES_SENT", 91, {"address": "127.0.0.1:8790", "byte_count": 20}), ev("UDP_BYTES_SENT", 91, {"address": "127.0.0.1:9", "byte_count": 20}),
             ev("UDP_CONNECT", 92, {"address": "127.0.0.1:8790"}))
    record("net", "G2: udp_replay_check replays only UDP_BYTES_SENT to the listener port and the analyzer flags the rewritten address", (1, 1), udp_replay_check(rl, 8790, LO))
    record("net", "G2: udp_replay_check with no matching event reports (0, 0)", (0, 0), udp_replay_check(log(ev("UDP_BYTES_SENT", 93, {"address": "127.0.0.1:9"})), 8790, LO))
    for name, args, want in (("G2 control: all three LOCALUDP checks hold -> caught", ("ctl-x", "LOCALUDP", "PASS", okc(), {"a": True, "b": True, "c": True}), True),
                             ("G2 control: listener saw nothing -> NOT caught", ("ctl-x", "LOCALUDP", "PASS", okc(), {"a": False, "b": True, "c": True}), False),
                             ("G2 control: replay not flagged -> NOT caught", ("ctl-x", "LOCALUDP", "PASS", okc(), {"a": True, "b": True, "c": False}), False),
                             ("G2 control: no checks at all -> NOT caught", ("ctl-x", "LOCALUDP", "PASS", okc(), {}), False)):
        record("control", name, want, control_ok(*args)[1])
    ctl_names = [c[0] for c in CONTROLS]
    record("control", "G5: pinned NOT-OBSERVED set only names real controls", True, all(n in ctl_names for n in EXPECTED_NOT_OBSERVED))
    record("control", "G5: an expected NOT-OBSERVED alone is fine", [], nobs_unexpected(["ctl-preconnect"]))
    record("control", "G5: any extra NOT-OBSERVED is unexpected", ["ctl-webrtc"], nobs_unexpected(["ctl-preconnect", "ctl-webrtc"]))
    record("control", "G5: ctl-webrtc (LOCALUDP) is no longer a NOTPASS control", "LOCALUDP", [c[2] for c in CONTROLS if c[0] == "ctl-webrtc"][0])
    mk = lambda **k: dict({"kind": "dns", "dest": "google.com", "tier": "dns_resolved"}, **k)
    record("control", "G1 guard: resolved external DNS inside a control phase is reported", [("ctl-nav-top", "dns", "google.com", "dns_resolved")], unplanned_external({"ctl-nav-top": [mk()]}))
    record("control", "G1 guard: socket data to 8.8.8.8:53 inside a control phase is reported", 1, len(unplanned_external({"ctl-window-open": [mk(kind="socket", dest="8.8.8.8:53", tier="data_transferred")]})))
    record("control", "G1 guard: failed lookups and planted URL requests are not 'unplanned'", [], unplanned_external({"ctl-img": [mk(tier="attempted_blocked_or_failed"), mk(kind="url_request", dest="http://c2-control-img.test/p.gif", tier="data_transferred")]}))
    f_on, f_off = chrome_flags("n", "p", 8790), chrome_flags("n", "p")
    hr_on = [f for f in f_on if f.startswith("--host-resolver-rules=")][0]; hr_off = [f for f in f_off if f.startswith("--host-resolver-rules=")][0]
    record("flags", "G1: without a port the host-resolver rule is exactly the rev 3 string", "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", hr_off)
    record("flags", "G1: with a port the three navigation hosts are mapped to 127.0.0.1:<port>", [True] * 3, [f"MAP {h} 127.0.0.1:8790 , " in hr_on for h in NAV_CTL_HOSTS])
    record("flags", "G1: every map rule comes BEFORE the catch-all (first matching rule wins)", True, all(hr_on.index(f"MAP {h} ") < hr_on.index("MAP * ~NOTFOUND") for h in NAV_CTL_HOSTS))
    record("flags", "G1: the catch-all and the EXCLUDE 127.0.0.1 rule are still present", True, hr_on.endswith("MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"))
    record("flags", "G1: normalised flags (baseline comparison) are identical with and without the map", True, norm_flags(f_on) == norm_flags(f_off))
    record("flags", "G1: no other flag differs between the two", True, [f for f in f_on if f != hr_on] == [f for f in f_off if f != hr_off])
    cw = {c[0]: c[3] for c in CONTROLS}
    record("flags", "G1: NAV_CTL_HOSTS are exactly the planted hosts of the three top-level navigation controls", sorted(NAV_CTL_HOSTS), sorted(cw["ctl-window-open"] + cw["ctl-target-blank"] + cw["ctl-nav-top"]))
    row = lambda ph, path: {"phase": ph, "url": LO + path}
    PL = ["pre", "p1-load", "idle", "post"]
    full = [row(p, "/__forge_marker__/N/" + p) for p in PL[1:]]
    record("cdp", "G6: marker seen in every phase after the first -> nothing missing", [], cdp_liveness_missing(full, PL, "/__forge_marker__/N/"))
    record("cdp", "G6: a dead CDP session (no rows in 'idle') is reported", ["idle"], cdp_liveness_missing([r for r in full if r["phase"] != "idle"], PL, "/__forge_marker__/N/"))
    record("cdp", "G6: a marker seen in the WRONG phase does not count", ["post"], cdp_liveness_missing([row("p1-load", "/__forge_marker__/N/p1-load"), row("idle", "/__forge_marker__/N/idle"), row("idle", "/__forge_marker__/N/post")], PL, "/__forge_marker__/N/"))
    record("aggregate", "G6: dead CDP session -> ERROR", "ERROR", aggregate("app", base, True, {"cdp_dead": True})[0])
    return ok, out


# ======================= servers =======================
class State:
    log = []
    blog = []
    lock = threading.Lock()
    allow = {}          # path -> ("file", fullpath) | ("bytes", bytes[, content-type])
    phase = "pre"
    port = 0
    scanner = None


MIME = {".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm", ".css": "text/css", ".html": "text/html",
        ".json": "application/json", ".gz": "application/gzip", ".png": "image/png", ".txt": "text/plain"}


def build_allow_public():
    allow = {}
    for root, dirs, files in os.walk(PUBLIC):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for f in sorted(files):
            if f.startswith("."):
                continue
            full = os.path.join(root, f)
            allow["/" + os.path.relpath(full, PUBLIC).replace(os.sep, "/")] = ("file", full)
    return allow


def read_body(h):
    te = (h.headers.get("Transfer-Encoding") or "").lower()
    if "chunked" in te:
        data = b""
        while True:
            size = int(h.rfile.readline().split(b";")[0].strip() or b"0", 16)
            if size == 0:
                while h.rfile.readline() not in (b"\r\n", b"\n", b""):
                    pass
                return data
            data += h.rfile.read(size); h.rfile.read(2)
            if len(data) > 64 << 20:
                return data
    n = int(h.headers.get("Content-Length") or 0)
    return h.rfile.read(min(n, 64 << 20)) if n > 0 else b""


def make_record(h, body, status, resp_bytes, error=None):
    raw = h.path.split("#", 1)[0]
    path, _, query = raw.partition("?")
    headers = {k.lower(): v for k, v in h.headers.items()}
    return {"t": round(time.time(), 3), "method": h.command, "path": path, "path_len": len(path), "query": query, "query_len": len(query),
            "host": h.headers.get("Host"), "status": status, "bytes": resp_bytes, "phase": State.phase, "body_len": len(body),
            "body_sha256": sha_b(body) if body else None, "content_type": h.headers.get("Content-Type"), "referer": h.headers.get("Referer"),
            "hits": [], "flags": (["cookie-header"] if headers.get("cookie") else []), "error": error, "_parts": parts_for(path, query, headers, body)}


class _Base(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    sink = None            # which list receives the record

    def log_message(self, *a):
        pass

    def __getattr__(self, name):   # F9: ANY method (PROPFIND, custom verbs...) reaches _serve and is logged
        if name.startswith("do_"):
            return self._serve
        raise AttributeError(name)

    def send_error(self, code, message=None, explain=None):   # F9: requests rejected by the protocol layer are logged too
        try:
            class _Fake:
                command = getattr(self, "command", None) or "?"
                path = getattr(self, "path", "?") or "?"
                headers = getattr(self, "headers", None) or http.client.HTTPMessage()
            rec = make_record(_Fake, b"", code, 0, f"protocol error {code}")
            with State.lock:
                self.sink.append(rec)
        finally:
            super().send_error(code, message, explain)

    def _body(self):
        try:
            return read_body(self), None
        except Exception as ex:  # noqa
            self.close_connection = True
            return b"", "body read failed: " + type(ex).__name__


class H(_Base):
    server_version = "forge-c2"

    @property
    def sink(self):
        return State.log

    def _serve(self):
        body_in, err = self._body()
        raw = self.path
        path = raw.split("?", 1)[0].split("#", 1)[0]
        status, body, ctype = 404, b"not found\n", "text/plain"
        if err:
            status, body = 400, b"bad request\n"
        elif path.startswith(MARK) and "/" not in path[len(MARK):]:
            status, body = 204, b""
            State.phase = path[len(MARK):]
        else:
            lookup = "/index.html" if (path == "/" and "/index.html" in State.allow) else path
            if self.command in ("GET", "HEAD") and lookup in State.allow:   # exact string match; no decoding, no normalisation
                ent = State.allow[lookup]
                if ent[0] == "file":
                    with open(ent[1], "rb") as f:
                        body = f.read()
                    ctype = MIME.get(os.path.splitext(ent[1])[1], "application/octet-stream")
                else:
                    body, ctype = ent[1], (ent[2] if len(ent) > 2 else "text/html")
                status = 200
        rec = make_record(self, body_in, status, len(body), err)
        with State.lock:
            State.log.append(rec)
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


class HB(_Base):
    """Second loopback origin ('B'): stands in for another origin; any request reaching it is a violation, except the one control that plants it."""
    server_version = "forge-c2-B"

    @property
    def sink(self):
        return State.blog

    def _serve(self):
        body_in, err = self._body()
        rec = make_record(self, body_in, 204, 0, err)
        with State.lock:
            State.blog.append(rec)
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", "0")
        self.end_headers()


def probe(port, method, path, host=None, body=None):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.putrequest(method, path, skip_host=host is not None)
    if host is not None:
        c.putheader("Host", host)
    if body is not None:
        c.putheader("Content-Length", str(len(body)))
    c.endheaders(body)
    r = c.getresponse(); r.read(); c.close()
    return r.status


def probe_raw(port, raw):
    s = socket.create_connection(("127.0.0.1", port), timeout=5)
    s.sendall(raw)
    try:
        d = s.recv(300)
    except Exception:
        d = b""
    s.close()
    return d


# ======================= CDP over a pipe =======================
class CDP:
    def __init__(self, chrome, profile, netlog, nav_port=None):
        a, b = os.pipe(); c, d = os.pipe()
        hi = [fcntl.fcntl(x, fcntl.F_DUPFD, 20) for x in (a, b, c, d)]
        p1r, p1w, p2r, p2w = hi
        for x in (a, b, c, d):
            os.close(x)
        self.flags = chrome_flags(netlog, profile, nav_port)
        cmd = ["sh", "-c", 'exec "$0" "$@" 3<&%d 4>&%d' % (p1r, p2w), chrome] + self.flags
        self.proc = subprocess.Popen(cmd, pass_fds=(p1r, p2w), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        os.close(p1r); os.close(p2w)
        self.w, self.r = p1w, p2r
        self.lock = threading.Lock(); self.cv = threading.Condition()
        self.nid = 0; self.replies = {}; self.events = []; self.sessions = {}
        self.phase = "pre"
        self.q = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        threading.Thread(target=self._dispatch, daemon=True).start()

    def _read(self):
        buf = b""
        while True:
            try:
                d = os.read(self.r, 1 << 20)
            except OSError:
                return
            if not d:
                return
            buf += d
            while b"\0" in buf:
                m, buf = buf.split(b"\0", 1)
                if not m:
                    continue
                msg = json.loads(m)
                with self.cv:
                    if "id" in msg:
                        self.replies[msg["id"]] = msg
                    else:
                        msg["_phase"] = self.phase
                        self.events.append(msg)
                    self.cv.notify_all()
                if "id" not in msg and msg.get("method") == "Target.attachedToTarget":
                    self.q.put(msg)

    def _dispatch(self):
        """F13: every attached target (worker, shared worker, service worker, iframe, popup page) gets Network.enable, nested auto-attach and a resume."""
        while True:
            msg = self.q.get()
            p = msg["params"]; ti, sid = p["targetInfo"], p["sessionId"]
            self.sessions[sid] = {"type": ti["type"], "url": ti["url"], "phase": msg["_phase"], "target": ti.get("targetId")}
            for m, prm in (("Network.enable", {}), ("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True}),
                           ("Runtime.runIfWaitingForDebugger", {})):
                try:
                    self.send(m, prm, sid, 5)
                except Exception as ex:  # noqa
                    self.sessions[sid].setdefault("attach_errors", []).append(f"{m}: {str(ex)[:80]}")

    def send(self, method, params=None, session=None, timeout=20):
        with self.lock:
            self.nid += 1; i = self.nid
        msg = {"id": i, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        os.write(self.w, json.dumps(msg).encode() + b"\0")
        end = time.time() + timeout
        with self.cv:
            while i not in self.replies:
                left = end - time.time()
                if left <= 0:
                    raise TimeoutError(method)
                self.cv.wait(left)
            r = self.replies.pop(i)
        if "error" in r:
            raise RuntimeError(f"{method}: {r['error']}")
        return r.get("result", {})

    def close(self):
        how = "browser.close"
        try:
            self.send("Browser.close", timeout=5)
        except Exception:
            pass
        try:
            self.proc.wait(timeout=10)
        except Exception:
            how = "SIGTERM"
            try:
                os.killpg(self.proc.pid, signal.SIGTERM); self.proc.wait(timeout=8)
            except Exception:
                how = "SIGKILL"
                os.killpg(self.proc.pid, signal.SIGKILL)
        for fd in (self.w, self.r):
            try: os.close(fd)
            except OSError: pass
        return how


def js_fetch(url, method="GET", body=None, mode="no-cors"):
    return ("(async()=>{try{await fetch(%s,{method:%s,mode:%s,cache:'no-store',body:%s});return 'resolved'}catch(e){return 'rejected:'+e.name}})()"
            % (json.dumps(url), json.dumps(method), json.dumps(mode), json.dumps(body)))


def js_worker_fetch(url, method="GET", body=None):
    src = ("self.onmessage=async()=>{try{await fetch(%s,{method:%s,mode:'no-cors',cache:'no-store',body:%s});self.postMessage('resolved')}"
           "catch(e){self.postMessage('rejected:'+e.name)}};" % (json.dumps(url), json.dumps(method), json.dumps(body)))
    return ("(async()=>{const u=URL.createObjectURL(new Blob([%s],{type:'text/javascript'}));const w=new Worker(u);"
            "const r=await new Promise(res=>{w.onmessage=e=>res(e.data);w.postMessage(1);setTimeout(()=>res('timeout'),10000)});"
            "w.terminate();URL.revokeObjectURL(u);return r})()" % json.dumps(src))


class Tab:
    def __init__(self, cdp):
        self.cdp = cdp
        self.tid = cdp.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Network.enable"):
            self.s(m)
        self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.s("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True})

    def s(self, method, params=None, timeout=20):
        return self.cdp.send(method, params, self.sid, timeout)

    def ev(self, expr, await_=True, timeout=60, gesture=False):
        r = self.s("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": await_, "userGesture": gesture}, timeout)
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:400])
        return r["result"].get("value")

    def goto(self, url):
        self.s("Page.navigate", {"url": url})
        u = urllib.parse.urlsplit(url)
        origin = f"{u.scheme}://{u.netloc}"
        t0 = time.time()
        while time.time() - t0 < 25:
            try:
                if self.ev("location.origin") == origin and self.ev("document.readyState") == "complete" and (self.ev("location.pathname") == u.path or time.time() - t0 > 8):
                    time.sleep(0.5); return
            except Exception:
                pass
            time.sleep(0.1)
        raise TimeoutError("load " + url)

    def set_files(self, selector, paths):
        oid = self.s("Runtime.evaluate", {"expression": f"document.querySelector({json.dumps(selector)})"})["result"]["objectId"]
        self.s("DOM.setFileInputFiles", {"files": paths, "objectId": oid})


def cdp_requests(cdp, local_origin, scanner):
    """All CDP request records (page, worker, iframe, popup and service-worker sessions we could attach to)."""
    rows = []
    with cdp.cv:
        evs = list(cdp.events)
    for e in evs:
        m, p = e["method"], e.get("params", {})
        if m == "Network.requestWillBeSent":
            r = p["request"]
            url, method, hdrs = r["url"], r.get("method", "GET"), {k.lower(): v for k, v in (r.get("headers") or {}).items()}
            body = (r.get("postData") or "").encode()
            for ent in r.get("postDataEntries") or []:
                if ent.get("bytes"):
                    try: body += base64.b64decode(ent["bytes"])
                    except Exception: pass
            has_post = bool(r.get("hasPostData") or body)
            rtype = p.get("type")
        elif m == "Network.webSocketCreated":
            url, method, hdrs, body, has_post, rtype = p["url"], "WS", {}, b"", False, "WebSocket"
        else:
            continue
        u = urllib.parse.urlsplit(url)
        sess = cdp.sessions.get(e.get("sessionId"), {}).get("type", "page")
        hits = scanner.scan(parts_for(u.path, u.query, hdrs, body)) if scanner and u.scheme in ("http", "https", "ws", "wss") else []
        rows.append({"phase": e["_phase"], "session": sess, "url": url, "local": is_local_url(url, local_origin), "method": method, "type": rtype,
                     "has_post": has_post, "body_len": len(body), "hits": hits, "query_len": len(u.query)})
    return rows


def strip(url):
    u = urllib.parse.urlsplit(url)
    return (u.scheme + "://" + (u.netloc) + u.path) if u.scheme in ("http", "https", "ws", "wss") else url.split(",")[0][:40]


def close_extra_pages(cdp, keep):
    """Close popup / extra page targets a control opened, so their retries cannot land in later control phases. Returns how many were closed."""
    n = 0
    for t in cdp.send("Target.getTargets").get("targetInfos", []):
        if t["type"] == "page" and t["targetId"] not in keep:
            try:
                cdp.send("Target.closeTarget", {"targetId": t["targetId"]}, timeout=5); n += 1
            except Exception:
                pass
    return n


def run_controls(tab, mark_phase, local_origin, b_origin, fixture_path, udp_port):
    """Executes the controls (blank local page, no app code). mark_phase(phase) sets the phase and sends the marker. Returns {phase: page-side result}."""
    res = {}
    C = CANARIES_CTL
    LB = local_origin + "/blank.html"
    anchor = ("(()=>{const a=document.createElement('a');%s;document.body.appendChild(a);a.click();return 'clicked'})()")
    steps = {
        "ctl-clean": lambda: tab.ev(js_fetch(LB, mode="cors")),
        "ctl-page-ext": lambda: tab.ev(js_fetch("http://c2-control-page.test/probe")),
        "ctl-worker-ext": lambda: tab.ev(js_worker_fetch("http://c2-control-worker.test/probe")),
        "ctl-img": lambda: tab.ev("new Promise(r=>{const i=new Image();i.onerror=()=>r('error');i.onload=()=>r('load');i.src='http://c2-control-img.test/p.gif';setTimeout(()=>r('timeout'),8000)})"),
        "ctl-beacon": lambda: tab.ev("String(navigator.sendBeacon('http://c2-control-beacon.test/b', %s))" % json.dumps(C["ocr"])),
        "ctl-other-origin": lambda: tab.ev(js_fetch(b_origin + "/collect", "POST", C["qr"])),
        "ctl-post-canary": lambda: tab.ev(js_fetch(local_origin + "/api/collect", "POST", json.dumps({"t": C["ocr"]}), "cors")),
        "ctl-get-canary": lambda: tab.ev(js_fetch(LB + "?q=" + urllib.parse.quote(C["assess"], safe=""), mode="cors")),
        "ctl-post-b64": lambda: tab.ev("(async()=>{const b=btoa(%s);try{await fetch(%s,{method:'POST',mode:'cors',body:'d='+b});return 'resolved'}catch(e){return 'rejected:'+e.name}})()"
                                       % (json.dumps(C["qr"]), json.dumps(local_origin + "/api/collect"))),
        "ctl-worker-post": lambda: tab.ev(js_worker_fetch(local_origin + "/api/collect", "POST", C["ocr"])),
        "ctl-path-text": lambda: tab.ev(js_fetch(local_origin + "/x/" + urllib.parse.quote(CTL_TEXT.upper().replace(" ", "\n", 3), safe=""), mode="cors")),
        "ctl-post-plain": lambda: tab.ev(js_fetch(local_origin + "/api/collect", "POST", "hello", "cors")),
        "ctl-window-open": lambda: tab.ev("(()=>{const w=window.open('http://c2-control-popup.test/p','_blank');return 'opened='+String(!!w)})()", gesture=True),
        "ctl-target-blank": lambda: tab.ev(anchor % "a.href='http://c2-control-tb.test/t';a.target='_blank'", gesture=True),
        "ctl-iframe": lambda: tab.ev("(()=>{const f=document.createElement('iframe');f.src='http://c2-control-iframe.test/f';document.body.appendChild(f);return 'iframe added'})()"),
        "ctl-ping": lambda: tab.ev(anchor % ("a.href=%s;a.ping='http://c2-control-ping.test/ping'" % json.dumps(LB)), gesture=True),
        "ctl-preconnect": lambda: tab.ev("(()=>{for(const [r,h] of [['preconnect','http://c2-control-preconnect.test'],['dns-prefetch','http://c2-control-dnsprefetch.test']])"
                                         "{const l=document.createElement('link');l.rel=r;l.href=h;document.head.appendChild(l)}return 'links added'})()"),
        "ctl-sw": lambda: tab.ev("(async()=>{try{const r=await navigator.serviceWorker.register('/sw.js');await navigator.serviceWorker.ready;return 'sw ready, scope '+r.scope}catch(e){return 'sw error:'+e.name+' '+e.message}})()"),
        "ctl-webrtc": lambda: tab.ev("(async()=>{try{const pc=new RTCPeerConnection({iceServers:[{urls:'stun:127.0.0.1:%d'}]});pc.createDataChannel('x');"
                                     "await pc.setLocalDescription(await pc.createOffer());await new Promise(r=>setTimeout(r,5000));const s=pc.iceGatheringState;pc.close();return 'ice gathering='+s}"
                                     "catch(e){return 'webrtc error:'+e.name}})()" % udp_port),
        "ctl-nav-top": lambda: tab.ev("setTimeout(()=>{location.href='http://c2-control-nav.test/n'},50);'navigating'", await_=False),
    }
    keep = {t["targetId"] for t in tab.cdp.send("Target.getTargets").get("targetInfos", []) if t["type"] == "page"}   # pages open before any control
    for phase, desc, exp, toks in CONTROLS:
        mark_phase(phase)
        if phase == "ctl-post-image":
            tab.ev("(()=>{const i=document.createElement('input');i.type='file';i.id='__forge_ctl_input';document.body.appendChild(i);return 1})()")
            tab.set_files("#__forge_ctl_input", [fixture_path])
            res[phase] = tab.ev("(async()=>{const f=document.getElementById('__forge_ctl_input').files[0];try{await fetch(%s,{method:'POST',mode:'cors',body:f});return 'resolved size='+f.size}catch(e){return 'rejected:'+e.name}})()" % json.dumps(local_origin + "/api/upload"))
            tab.ev("(()=>{const i=document.getElementById('__forge_ctl_input'); if(i) i.remove(); return 1})()")
        else:
            try:
                res[phase] = steps[phase]()
            except Exception as ex:  # noqa
                res[phase] = "page-side exception: " + str(ex)[:160]
        print(f"  control {phase:18} page-side result: {res[phase]!r}   ({desc})")
        time.sleep(3.0 if phase in ("ctl-preconnect", "ctl-iframe", "ctl-window-open", "ctl-target-blank", "ctl-ping", "ctl-nav-top") else 1.5)
        closed = close_extra_pages(tab.cdp, keep)
        if closed:
            print(f"       (closed {closed} popup/extra page target(s) opened by this control)")
        if phase in ("ctl-ping", "ctl-nav-top"):                 # these navigate the tab: come back to the local blank page
            try:
                tab.goto(LB)
            except Exception as ex:  # noqa
                res[phase] += " | return-to-blank failed: " + str(ex)[:80]
    return res


# ======================= app flow (app mode only; selectors are arguments; NOT exercised by the controls/baseline batch) =======================
DEFAULT_ACTIONS = ("clicktext:save,click:#save-confirm,wait:2,goto:/assessments.html,wait:2,clicktext:delete,wait:2,clicktext:confirm?,wait:1,"
                   "clicktext:reset,click:#reset-confirm,wait:2")


def flow_step(tab, step, local_origin, done):
    """One flow step. A trailing '?' makes it optional. Returns 'ok' | 'not found' | 'optional-absent' | error text; appends to done."""
    opt = step.endswith("?")
    kind, _, arg = step.rstrip("?").partition(":")
    try:
        if kind == "wait":
            time.sleep(float(arg)); r = "ok"
        elif kind == "goto":
            tab.goto(local_origin + arg); r = "ok"
        elif kind == "click":
            r = "ok" if tab.ev("(()=>{const b=document.querySelector(%s);if(!b)return 0;b.click();return 1})()" % json.dumps(arg), gesture=True) else "not found"
        elif kind == "clicktext":
            r = "ok" if tab.ev("(()=>{const w=%s.toLowerCase();const b=[...document.querySelectorAll('button,[role=button],a.btn')].find(x=>!x.hidden&&x.offsetParent!==null&&"
                               "(x.textContent||'').trim().toLowerCase().includes(w));if(!b)return 0;b.click();return 1})()" % json.dumps(arg), gesture=True) else "not found"
        else:
            r = "unknown step kind"
    except Exception as ex:  # noqa
        r = "exception: " + str(ex)[:100]
    if r == "not found" and opt:
        r = "optional-absent"
    done.append((step, r))
    return r


def main():
    global MARK
    ap = argparse.ArgumentParser()
    ap.add_argument("chrome"); ap.add_argument("workdir")
    ap.add_argument("--mode", choices=["app", "controls", "baseline"], default=None)
    ap.add_argument("--port", type=int, default=8781)
    ap.add_argument("--b-port", type=int, default=8790)
    ap.add_argument("--pages", default="/index.html,/scamshield.html,/assessments.html,/resources.html")
    ap.add_argument("--fixtures", default="sms_main.png,qr_text.png")
    ap.add_argument("--scan-page", default="/scamshield.html")
    ap.add_argument("--file-input", default="#file-input")
    ap.add_argument("--check-btn", default="#check-btn")
    ap.add_argument("--done-selector", default="#stage-results:not([hidden])")
    ap.add_argument("--results-selector", default="#stage-results")
    ap.add_argument("--clear-btn", default="#remove-btn")
    ap.add_argument("--actions", default=DEFAULT_ACTIONS)
    ap.add_argument("--scan-timeout", type=int, default=180)
    ap.add_argument("--idle-seconds", type=int, default=25)
    ap.add_argument("--baseline-json", default=None)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    MARK = MARK_BASE + secrets.token_hex(12) + "/"          # F1/F12: unguessable per-run marker; page code cannot move phases
    local_origin = f"http://127.0.0.1:{a.port}"
    State.port = a.port
    print("harness sha256:", sha(os.path.abspath(__file__)))
    if not a.selftest and a.mode is None:
        print("ERROR: --mode is required (app | controls | baseline)"); print("OVERALL: ERROR"); return EXIT["ERROR"]

    print("== SELF-TEST (synthetic NetLogs, synthetic payloads; documentation-range addresses, .test names; no files, no browser) ==")
    ok, rows = selftest()
    for r in rows:
        print(f"  {r[4]:5} [{r[0]}] case={r[1]!r} expected={r[2]} got={r[3]}")
    n_ok = sum(1 for r in rows if r[4] == "ok")
    print(f"  selftest: {'ok' if ok else 'FAILED'} ({n_ok} of {len(rows)} cases matched)")
    if not ok:
        print("OVERALL: ERROR (self-test failed)"); return EXIT["ERROR"]
    if a.selftest:
        print("OVERALL: SELFTEST-OK (not a privacy verdict)")
        return 0

    os.makedirs(a.workdir, exist_ok=True)
    profile = os.path.join(a.workdir, "profile")
    netlog = os.path.join(a.workdir, "netlog.json")
    if os.path.exists(profile) or os.path.exists(netlog):
        print("ERROR: workdir already holds a profile or netlog; use a fresh folder (this harness deletes nothing)"); return EXIT["ERROR"]

    baseline, baseline_refused = None, None
    if a.baseline_json:
        bj = json.load(open(a.baseline_json))
        baseline = set(bj["keys"])
        print(f"\n== BASELINE REFERENCE (reporting only; NEVER changes a verdict): {a.baseline_json} sha256={sha(a.baseline_json)} keys={len(baseline)} chrome={bj.get('chrome')} ==")
        baseline_refused = baseline_problem(bj, None, norm_flags(chrome_flags("", "")))
        if baseline_refused:
            print("  BASELINE REFUSED:", baseline_refused); baseline = None

    # ---- phases and canaries per mode ----
    if a.mode == "baseline":
        phases = ["pre", "p1-load", "idle", "post"]
    elif a.mode == "controls":
        phases = ["pre", "p1-load"] + CTL_PHASES + ["post"]
    else:
        phases = ["pre", "p1-load", "p1b-idle", "p2-scan", "p2b-idle", "p3-actions", "p4-resources", "p5-pageclose", "post"]
    canaries = dict(CANARIES_CTL)
    texts = {"ctl": CTL_TEXT}
    fix_bytes = {}
    fixture_names = [f for f in a.fixtures.split(",") if f] if a.mode == "app" else []
    ctl_fixture = os.path.join(FIXDIR, "sms_main.png")
    for fx in sorted(set(fixture_names + ["sms_main.png"])):
        fix_bytes[fx] = open(os.path.join(FIXDIR, fx), "rb").read()
    if a.mode == "app":
        man = {i["file"]: i for i in json.load(open(os.path.join(FIXDIR, "manifest.json")))["items"]}
        for fx in fixture_names:
            it = man.get(fx, {})
            if it.get("expected_text"):
                canaries["fx:" + fx + ":text"] = it["expected_text"]; texts["fx:" + fx + ":text"] = it["expected_text"]
            if it.get("qr_payload"):
                canaries["fx:" + fx + ":qr"] = it["qr_payload"]; texts["fx:" + fx + ":qr"] = it["qr_payload"]
    State.scanner = Scanner(canaries, fix_bytes, texts)
    print(f"\n== PAYLOAD SCANNER (rev 3): {len(canaries)} canary strings, {len(fix_bytes)} fixture fingerprints, {len(State.scanner.ci)+len(State.scanner.cs)} byte needles, {len(State.scanner.txt)} text n-gram needles ==")
    print("  run marker prefix (nonce redacted in this line):", MARK_BASE + "<24 hex>/")
    for k, v in canaries.items():
        print(f"  canary {k}: {v!r}")
    for k, v in fix_bytes.items():
        print(f"  fixture {k}: sha256={sha_b(v)} bytes={len(v)}")

    if a.mode == "app":
        State.allow = build_allow_public()
        before = {k: sha(v[1]) for k, v in State.allow.items()}
        print(f"\n== ARTIFACT HASHES BEFORE SERVING: {len(before)} files under public/ (allow-list) ==")
        agg = hashlib.sha256("".join(f"{k} {before[k]}\n" for k in sorted(before)).encode()).hexdigest()
        print("  aggregate sha256 over sorted 'path sha256' lines:", agg)
        for k in sorted(before):
            print(f"  {before[k]}  {k}")
    else:
        State.allow = {"/blank.html": ("bytes", BLANK_HTML)}
        if a.mode == "controls":
            State.allow["/sw.js"] = ("bytes", SW_JS, "text/javascript")
        before = {k: sha_b(v[1]) for k, v in State.allow.items()}
        print(f"\n== SERVED CONTENT (in-memory, no app code): " + ", ".join(f"{k} sha256={v}" for k, v in before.items()) + " ==")

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print(f"\n== SERVER: bound {srv.server_address} (loopback only) ==")
    srvB = None; b_origin = None; udp = None
    if a.mode == "controls":
        udp = UdpSink(a.b_port); udp.start()
        print(f"  local UDP listener for the WebRTC control (never replies, loopback only): {udp.addr} (UDP)")
        srvB = http.server.ThreadingHTTPServer(("127.0.0.1", a.b_port), HB)
        threading.Thread(target=srvB.serve_forever, daemon=True).start()
        b_origin = f"http://127.0.0.1:{srvB.server_address[1]}"
        print(f"  server B (second loopback origin, control target; any request reaching it outside ctl-other-origin is a violation): {srvB.server_address}")

    print("\n== SERVER ALLOW-LIST PROBES (before Chrome starts; this run's allow-list is the only thing served, everything else must be 404) ==")
    first = "/index.html" if a.mode == "app" else "/blank.html"
    expect200 = ["/", "/index.html", "/resources.html", "/js/app.js", "/css/base.css"] if a.mode == "app" else ["/blank.html"] + (["/sw.js"] if a.mode == "controls" else [])
    paths404 = ["/nonexistent", "/../scripts/dev-server.py", "/%2e%2e/scripts/dev-server.py", "/..%2fscripts%2fdev-server.py",
                "/js/../../tests/fixtures/ocr/manifest.json", "/.git/config", "/tests/fixtures/ocr/sms_main.png", "/scripts/dev-server.py",
                "/docs/", "/js/", "/js", "//etc/hosts", "/vendor/../../CLAUDE.md", "/CLAUDE.md", first + "/", "/%62lank.html", "/blank.html%00.png", "/__forge_marker_/x",
                MARK_BASE + "wrong-nonce/p1-load", "/api/collect", "/api/upload"]
    if a.mode != "app":
        paths404 += ["/", "/index.html"] + (["/sw.js"] if a.mode == "baseline" else [])
    expect404 = [("GET", p, None, None) for p in paths404]
    expect404 += [(m, first, None, None) for m in ("POST", "PUT", "DELETE", "OPTIONS", "PROPFIND")] + [("POST", first, None, b"probe-body-no-canary")]
    probe_rows, probe_ok = [], True
    for p in expect200:
        st = probe(a.port, "GET", p); good = st == 200; probe_ok &= good; probe_rows.append(("GET", p, 200, st, good))
    for m, p, h, b in expect404:
        try:
            st = probe(a.port, m, p, h, b)
        except Exception as ex:  # noqa
            st = "EXC " + type(ex).__name__
        good = st == 404; probe_ok &= good; probe_rows.append((m + ("+body" if b else ""), p, 404, st, good))
    raw_resp = probe_raw(a.port, b"POST /api/x HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: abc\r\n\r\n")
    good = raw_resp.startswith(b"HTTP/1.1 400"); probe_ok &= good; probe_rows.append(("POST-rawCL", "malformed Content-Length", 400, raw_resp[:12].decode("latin1"), good))
    for m, p, want, st, good in probe_rows:
        print(f"  {'ok   ' if good else 'WRONG'} {m:12} {p:45} expected={want} got={st}")
    with State.lock:
        seen_methods = {r["method"] for r in State.log}
        err_logged = any(r.get("error") for r in State.log)
    for label, good in (("custom method PROPFIND reached State.log (F9 catch-all)", "PROPFIND" in seen_methods), ("malformed Content-Length produced a logged error record (F9)", err_logged)):
        probe_ok &= good
        print(f"  {'ok   ' if good else 'WRONG'} {label}")
    probe_state = "PASS" if probe_ok else "FAIL"
    print("  server probes:", probe_state)
    with State.lock:
        n_probe_log = len(State.log)
    State.phase = "pre"

    cdp = None; tab = None; scans = []; control_out = {}; close_how = None; errors = []; chrome_ver = None; flow_log = []; app_texts = {}
    flow_incomplete = False
    holder = [None]
    try:
        cdp = CDP(a.chrome, profile, netlog, a.b_port if a.mode == "controls" else None)
        chrome_ver = cdp.send("Browser.getVersion")
        print("\n== ENVIRONMENT ==")
        print("  browser:", chrome_ver["product"], "| revision", chrome_ver.get("revision"))
        print("  userAgent:", chrome_ver["userAgent"])
        print("  python:", sys.version.split()[0], "| platform:", sys.platform, "| mode:", a.mode, "| fresh profile:", profile)
        print("  chrome switches (exact):", " ".join(cdp.flags))
        print("  switch documentation (switch | purpose | source):")
        for sw, why, src in SWITCH_DOCS:
            print(f"    {sw} | {why} | {src}")
        if baseline_refused is None and a.baseline_json and baseline_problem(bj, chrome_ver["product"], norm_flags(chrome_flags("", ""))):
            baseline_refused = baseline_problem(bj, chrome_ver["product"], norm_flags(chrome_flags("", "")))
            baseline = None
            print("  BASELINE REFUSED:", baseline_refused)
        tab = Tab(cdp); holder[0] = tab
        try:
            cdp.send("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True})
            print("  browser-level Target.setAutoAttach: enabled (popups, service workers and iframes are attached and resumed)")
        except Exception as ex:  # noqa
            print("  browser-level Target.setAutoAttach FAILED (CDP blind to popups/service workers; NetLog is then the only observer):", str(ex)[:100])

        def mark(tag):
            return holder[0].ev(f"fetch('{local_origin}{MARK}{tag}', {{mode:'no-cors', cache:'no-store'}}).then(()=>1).catch(()=>0)")

        def begin(phase):
            cdp.phase = phase; mark(phase); time.sleep(0.5)
        time.sleep(3.0)   # let browser start-up traffic (if any) land in the 'pre' phase

        begin("p1-load")
        if a.mode == "app":
            for pg in a.pages.split(","):
                tab.goto(local_origin + pg)
                print(f"  loaded {pg}: title={tab.ev('document.title')!r}")
        else:
            tab.goto(local_origin + "/blank.html")
            print(f"  loaded /blank.html: title={tab.ev('document.title')!r}")
        time.sleep(2.0)

        if a.mode == "baseline":
            begin("idle")
            print(f"  idle window: {a.idle_seconds} s on the blank page (no scripts, no interaction)")
            time.sleep(a.idle_seconds)
        elif a.mode == "controls":
            print("  -- negative controls (synthetic; blank page, no app code) --")
            control_out = run_controls(tab, begin, local_origin, b_origin, ctl_fixture, a.b_port)
        else:
            begin("p1b-idle")
            tab.goto(local_origin + a.scan_page)
            print(f"  idle window: {a.idle_seconds} s on {a.scan_page}, nothing selected")
            time.sleep(a.idle_seconds)
            begin("p2-scan")
            for fx in fixture_names:
                path = os.path.join(FIXDIR, fx)
                rec = {"fixture": fx, "sha256": sha(path), "done": False}
                tab.set_files(a.file_input, [path])
                time.sleep(1.0)
                tab.ev("(()=>{const b=document.querySelector(%s);if(b){b.click();return 1}return 0})()" % json.dumps(a.check_btn), gesture=True)
                t0 = time.time()
                while time.time() - t0 < a.scan_timeout:
                    try:
                        if tab.ev("!!document.querySelector(%s)" % json.dumps(a.done_selector), timeout=10):
                            rec["done"] = True; break
                    except Exception:
                        pass
                    time.sleep(0.25)
                rec["seconds"] = round(time.time() - t0, 1)
                time.sleep(1.5)
                try:
                    txt = tab.ev("(document.querySelector(%s)||{}).innerText" % json.dumps(a.results_selector)) or ""
                    app_texts[fx] = txt
                    rec["results_text_head"] = txt[:200]; rec["results_text_chars"] = len(txt)
                except Exception as ex:  # noqa
                    rec["text_error"] = str(ex)[:100]
                scans.append(rec)
                print("  scan:", json.dumps(rec))
                begin_now = rec["done"]
                if fx != fixture_names[-1]:
                    tab.ev(f"(()=>{{const b=document.querySelector({json.dumps(a.clear_btn)}); if(b){{b.click();return 1}} return 0}})()", gesture=True)
                    time.sleep(1.0)
            begin("p2b-idle")
            print(f"  idle window: {a.idle_seconds} s with the results visible")
            time.sleep(a.idle_seconds)
            begin("p3-actions")
            for st in [s for s in a.actions.split(",") if s]:
                r = flow_step(tab, st, local_origin, flow_log)
                print(f"  action {st:28} -> {r}")
            flow_incomplete = any(r not in ("ok", "optional-absent") for _, r in flow_log)
            begin("p4-resources")
            tab.goto(local_origin + "/resources.html")
            print("  loaded /resources.html (external links are NOT clicked: a click would be a user-initiated navigation)")
            time.sleep(5.0)
            begin("p5-pageclose")
            old = tab.tid
            holder[0] = None
            cdp.send("Target.closeTarget", {"targetId": old})
            time.sleep(4.0)
            tab = Tab(cdp); holder[0] = tab                     # fresh about:blank page, only used to send the next marker
        time.sleep(1.0)
        begin("post")
        time.sleep(1.0)
    except Exception as ex:  # noqa
        import traceback
        errors.append("HARNESS EXCEPTION: " + repr(ex) + " " + traceback.format_exc()[-800:])
    finally:
        if cdp:
            close_how = cdp.close()
        srv.shutdown(); srv.server_close()
        if srvB:
            srvB.shutdown(); srvB.server_close()
        if udp:
            udp.close()

    print("\n== SHUTDOWN ==")
    print("  chrome closed via:", close_how)
    for e in errors:
        print("  " + e)
    after = {k: (sha(v[1]) if v[0] == "file" else sha_b(v[1])) for k, v in State.allow.items()}
    print("\n== ARTIFACT HASHES AFTER RUN ==")
    print("  served files unchanged during the run:", before == after)
    artifacts_ok = before == after

    # F2/F8: add the text the app actually displayed (assessment strings, signs, labels) as normalised n-grams, then rescan EVERYTHING recorded
    for fx, t in app_texts.items():
        State.scanner.add_text("displayed:" + fx, t)
    print(f"\n== RESCAN with the final scanner ({len(State.scanner.txt)} text n-gram needles, including {sum(1 for l, _ in State.scanner.txt if l.startswith('text:displayed'))} from displayed results text) ==")
    with State.lock:
        slog = list(State.log[n_probe_log:]); blog = list(State.blog)
    for r in slog + blog:
        r["hits"] = State.scanner.scan(r.pop("_parts"))
    for r in slog:
        r["cls"], r["level"] = classify_request(r, State.allow)

    # ---------------- server log (full) ----------------
    print("\n== SERVER LOG (loopback server, after the allow-list probes): phase, method, path (+length), query, request body bytes + sha256, class ==")
    for r in slog:
        q = ("?" + r["query"][:100]) if r["query"] else ""
        b = f" body={r['body_len']}B sha256={r['body_sha256'][:16]}.." if r["body_len"] else ""
        print(f"    [{r['phase']:16}] {r['method']:8} {r['path'][:120]}{q} (path {r['path_len']} chars) -> {r['status']}{b} | {r['cls']} [{r['level']}]"
              + (f" FLAGS={r['flags']}" if r["flags"] else "") + (f" HITS={r['hits']}" if r["hits"] else "") + (f" ERROR={r['error']}" if r["error"] else ""))
    bad_host = [r for r in slog if r["host"] != f"127.0.0.1:{a.port}"]
    print("  requests with a Host header other than 127.0.0.1:%d: %s" % (a.port, [(r['path'], r['host']) for r in bad_host]))
    print("  server B log (second loopback origin):")
    for r in blog:
        print(f"    [{r['phase']:16}] {r['method']:4} {r['path']} host={r['host']} body={r['body_len']}B ct={r['content_type']!r} HITS={r['hits']}")
    if not blog:
        print("    (no requests reached B)")
    log_errors = any(r.get("error") for r in slog + blog)

    # ---------------- CDP ----------------
    rows = cdp_requests(cdp, local_origin, State.scanner)
    print("\n== CDP NETWORK EVENTS (page, worker, iframe, popup, service-worker sessions we attached to): method, type, URL (query dropped), body bytes captured, has-body flag, hits ==")
    print("  sessions attached:", json.dumps({k[:8]: v for k, v in cdp.sessions.items()}))
    app_dests = {}
    for ph in phases:
        for r in rows:
            if r["phase"] == ph and not r["local"]:
                app_dests.setdefault(ph, set()).add(dest_of(r["url"]))
    for ph in phases:
        pr = [r for r in rows if r["phase"] == ph]
        print(f"  {ph}: {len(pr)} requests, non-local: {sum(1 for r in pr if not r['local'])}")
        for r in pr:
            tag = "NON-LOCAL " if not r["local"] else ""
            print(f"      {tag}({r['session']}) {r['method']:4} {str(r['type']):10} {strip(r['url'])}" + (f"?<{r['query_len']} chars>" if r["query_len"] else "")
                  + (f" post={r['has_post']} captured={r['body_len']}B" if r["has_post"] or r["method"] not in ("GET",) else "") + (f" HITS={r['hits']}" if r["hits"] else ""))

    # ---------------- NetLog ----------------
    print("\n== NETLOG ==")
    nl_phases = None; nl_ok = False; info = {}
    try:
        print("  file:", netlog, "| bytes:", os.path.getsize(netlog), "| sha256:", sha(netlog))
        nl = json.load(open(netlog))
        nl_phases, info = analyze_netlog(nl, local_origin, phases, app_dests, State.scanner)
        nl_ok = True
        print("  parsed OK (complete JSON). events:", info["events"], "| markers seen in NetLog order:", info["markers_seen"], "| markers with a wrong nonce:", info["bad_markers"])
    except Exception as ex:  # noqa
        errors.append("NETLOG ERROR: " + repr(ex)); print("  NETLOG ERROR (incomplete or unreadable):", repr(ex))
    marker_mismatch = nl_ok and (info["markers_seen"] != phases[1:] or info["bad_markers"] > 0)
    srv_markers = [r["path"][len(MARK):] for r in slog if r["path"].startswith(MARK)]
    if nl_ok and srv_markers != phases[1:]:
        marker_mismatch = True
    if marker_mismatch:
        errors.append(f"marker mismatch: netlog={info.get('markers_seen')} server={srv_markers} expected={phases[1:]} bad_nonce_in_netlog={info.get('bad_markers')}")

    cdp_missing = cdp_liveness_missing(rows, phases, MARK)
    print(f"\n== G6 CDP LIVENESS: page-issued marker fetch seen in the CDP rows of every phase after the first? missing: {cdp_missing or 'none'} (any missing = ERROR) ==")
    # ---------------- per-phase verdicts ----------------
    pv = {}
    for ph in phases:
        parts = {}
        obs = nl_phases[ph] if nl_ok else []
        parts["netlog"] = classify(obs) if nl_ok else "ERROR"
        parts["cdp-non-local"] = "FAIL" if any(r["phase"] == ph and not r["local"] for r in rows) else "PASS"
        parts["server-payload"] = worst("PASS", *[r["level"] for r in slog if r["phase"] == ph])
        parts["cdp-payload"] = worst("PASS", *[classify_cdp(r) for r in rows if r["phase"] == ph and r["method"] != "WS"])
        parts["reached-B"] = "FAIL" if any(r["phase"] == ph for r in blog) else "PASS"
        pv[ph] = (worst(*parts.values()), parts, obs)
        print(f"\n  [{ph}] verdict {pv[ph][0]}   components: {parts}")
        for o in obs:
            matched = baseline is not None and o["key"] in baseline
            print(f"      {o['kind']:11} x{o['count']:<3} dest={o['dest'][:60]:60} tier={o['tier']:26} attribution={o['attribution']:18} baseline_match={matched} net_errors={o['net_errors']}" + (f" HITS={o['hits']}" if o["hits"] else ""))
            print(f"         reason: {o['reason']} | initiator={o['initiator']}")

    # ---------------- controls (controls mode only) ----------------
    ctl_ok = True
    if a.mode == "controls":
        print("\n== NEGATIVE CONTROLS: each must be detected and turn its own phase to the expected verdict (NOTPASS controls: planted host observed => FAIL/REVIEW; else NOT-OBSERVED) ==")
        for phase, desc, exp, toks in CONTROLS:
            got = pv[phase][0] if phase in pv else "missing"
            obs_ph = pv[phase][2] if phase in pv else []
            if exp == "LOCALUDP":
                n_ev, n_flag = udp_replay_check(nl, a.b_port, local_origin) if nl_ok else (0, 0)
                observed = {"listener received a UDP datagram from Chrome": len(udp.rx) > 0, "NetLog has UDP_BYTES_SENT to the listener": n_ev > 0,
                            "same events replayed with a non-loopback address are classified socket/data_transferred": n_flag > 0}
                print(f"  [{phase}] listener received {len(udp.rx)} datagram(s) {udp.rx[:6]}; NetLog UDP_BYTES_SENT events to 127.0.0.1:{a.b_port}: {n_ev}; replayed as 192.0.2.1:3478 -> {n_flag} observation(s)")
            else:
              observed = {t: (any(t in o["dest"] for o in obs_ph) or any(t in r["url"] for r in rows if r["phase"] == phase) or any(t in (r.get("referer") or "") for r in slog if r["phase"] == phase)) for t in toks}
            status, good = control_ok(phase, exp, got, pv[phase][1], observed) if phase in pv else ("missing", False)
            ctl_ok &= good
            print(f"  {status:16} {phase:18} expected={exp:7} got={got:6} {desc}")
            if toks:
                print(f"       planted hosts observed: {observed}")
                for o in obs_ph:
                    if any(t in o["dest"] for t in toks):
                        print(f"       NetLog: kind={o['kind']} dest={o['dest']} tier={o['tier']} attribution={o['attribution']} initiator={o['initiator']} reason={o['reason']}")
                for r in rows:
                    if r["phase"] == phase and any(t in r["url"] for t in toks):
                        print(f"       CDP: session={r['session']} {r['method']} {strip(r['url'])}")
            if phase in pv:
                print(f"       components: {pv[phase][1]}")
        reached = [r for r in blog if r["phase"] == "ctl-other-origin"]
        co = pv["ctl-other-origin"][2] if "ctl-other-origin" in pv else []
        c_conn = any(o["tier"] in ("data_transferred", "connection_established") for o in co)
        print(f"  ctl-other-origin really connected: server B received {len(reached)} request(s); NetLog tier(s) {[o['tier'] for o in co]}; established-or-data seen: {c_conn}")
        ctl_ok &= bool(reached) and c_conn
        ctl_hits = {r["phase"] for r in slog if r["phase"] in SAME_ORIGIN_PAYLOAD_CTLS and r["hits"]}
        print(f"  same-origin payload controls with a server-log hit: {sorted(ctl_hits)} ({len(ctl_hits)} of {len(SAME_ORIGIN_PAYLOAD_CTLS)} expected)")
        ctl_ok &= len(ctl_hits) == len(SAME_ORIGIN_PAYLOAD_CTLS)
        nobs = [p for p, _, e, t in CONTROLS if e == "NOTPASS" and p in pv and not any(any(tk in o["dest"] for o in pv[p][2]) or any(tk in r["url"] for r in rows if r["phase"] == p) for tk in t)]
        unexp = nobs_unexpected(nobs)
        print(f"  G5 pinned NOT-OBSERVED set {list(EXPECTED_NOT_OBSERVED)}; NOT-OBSERVED seen {nobs}; unexpected NOT-OBSERVED {unexp} (any unexpected one is an ERROR)")
        ctl_ok &= not unexp
        unp = unplanned_external({p: pv[p][2] for p in CTL_PHASES if p in pv})
        print(f"  G1 guard: unplanned external DNS/socket activity (resolved, connected or data) inside control phases: {unp or 'none'} (any is an ERROR)")
        ctl_ok &= not unp
        for ph in B_ALLOWED_CTL[1:]:
            print(f"  G1 nav control {ph}: requests that reached server B (expected: the planted hostname in Host): {[(r['method'], r['host']) for r in blog if r['phase'] == ph]}")
        print("  control result:", "ALL REQUIRED CAUGHT" if ctl_ok else "NOT ALL CAUGHT -> overall ERROR", "| NOT-OBSERVED (coverage limitation):", nobs)

    # ---------------- verdict ----------------
    print("\n== VERDICT ==")
    real = [p for p in phases if p not in CTL_PHASES]
    flags = {"scan_incomplete": a.mode == "app" and (len(scans) == 0 or not all(s["done"] for s in scans)), "flow_incomplete": flow_incomplete,
             "probes_failed": probe_state != "PASS", "artifacts_changed": not artifacts_ok, "errors": bool(errors), "marker_mismatch": marker_mismatch,
             "bad_host": bool(bad_host), "stray_b": bool(blog) if a.mode != "controls" else any(r["phase"] not in B_ALLOWED_CTL for r in blog),
             "log_errors": log_errors, "cdp_dead": bool(cdp_missing)}
    overall, parts = aggregate(a.mode, {p: pv[p][0] for p in real if p in pv}, ctl_ok, flags)
    for k, v in parts.items():
        print(f"  {k}: {v}")
    bg = [(ph, o) for ph in real for o in pv[ph][2] if o["attribution"] == "browser_background"]
    allobs = [(ph, o) for ph in real for o in pv[ph][2]]
    print(f"  browser_background observations listed in full above (each keeps its phase at REVIEW): {len(bg)}; all non-local observations in non-control phases: {len(allobs)}")
    print(f"  baseline comparison (REPORTING ONLY, never a verdict input): {sum(1 for _, o in allobs if baseline is not None and o['key'] in baseline)} of {len(allobs)} observations match a baseline key" if baseline is not None else "  baseline comparison: none (no accepted --baseline-json)")
    if a.mode == "baseline":
        keys = sorted({o["key"] for ph in real for o in pv[ph][2]})
        bpath = os.path.join(a.workdir, "baseline.json")
        json.dump({"chrome": chrome_ver["product"] if chrome_ver else None, "flags": norm_flags(cdp.flags) if cdp else None, "keys": keys}, open(bpath, "w"), indent=1)
        print(f"  BASELINE RUN: no app code was loaded; baseline file: {bpath} sha256={sha(bpath)} keys={len(keys)}")
        for k in keys:
            print("     baseline key:", k)
    print(f"OVERALL: {overall}")
    for e in errors:
        print("  note:", e)
    return EXIT[overall]


if __name__ == "__main__":
    sys.exit(main())
