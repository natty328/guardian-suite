#!/usr/bin/env python3
"""Forge: ONE run of tests/analysis/run.html in headless Chrome over a CDP pipe. Standard library only.

Test-only allow-list server on 127.0.0.1: serves ONLY
  /tests/analysis/{run.html,run.mjs,fixtures.json}, /public/js/analysis/*.js, /public/js/contracts/*.js
Every other path returns 404 (no directory listing, no traversal). Does not modify public/ or fixtures.
Usage: python3 -B tests/analysis_fixture_run.py <chrome-path> [port]
"""
import fcntl, http.server, json, os, re, signal, subprocess, sys, threading, time, urllib.request, urllib.error

CHROME = sys.argv[1]
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8781
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOW = [
    re.compile(r"^/tests/analysis/(run\.html|run\.mjs|fixtures\.json|forge_dump\.html|forge_dump\.mjs)$"),
    re.compile(r"^/public/js/analysis/[A-Za-z0-9_-]+\.js$"),
    re.compile(r"^/public/js/contracts/[A-Za-z0-9_-]+\.js$"),
]
TYPES = {".html": "text/html; charset=utf-8", ".mjs": "text/javascript", ".js": "text/javascript", ".json": "application/json"}
SERVED = []


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        ok = any(r.match(path) for r in ALLOW)
        f = os.path.join(REPO, path.lstrip("/")) if ok else None
        if ok and os.path.isfile(f):
            body = open(f, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", TYPES.get(os.path.splitext(f)[1], "application/octet-stream"))
            self.send_header("Content-Length", str(len(body)))
            self.end_headers(); self.wfile.write(body)
            SERVED.append((self.path, 200))
        else:
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers()
            SERVED.append((self.path, 404))

    def log_message(self, *a):
        pass


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}"
    print("SERVER bind:", srv.server_address)

    print("\n== EXPOSURE PROBES ==")
    for p in ["/.git/HEAD", "/CLAUDE.md", "/docs/", "/", "/public/", "/tests/", "/tests/analysis/", "/public/js/analysis/../../../CLAUDE.md", "/%2e%2e/CLAUDE.md", "/public/js/analysis/%2e%2e/%2e%2e/%2e%2e/CLAUDE.md", "/netlify.toml", "/tests/analysis_fixture_run.py"]:
        try:
            r = urllib.request.urlopen(base + p, timeout=5); code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        print(f"GET {p} -> {code}")
    # raw-socket probe so the client does not normalise '..'
    import socket
    for p in ["/public/js/analysis/../../../CLAUDE.md", "/tests/analysis/../../CLAUDE.md"]:
        s = socket.create_connection(("127.0.0.1", PORT), 5)
        s.sendall(f"GET {p} HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n".encode())
        print(f"RAW GET {p} ->", s.recv(200).split(b"\r\n")[0].decode()); s.close()

    # ---- Chrome over pipe ----
    prof = os.path.join(os.environ["FORGE_WORK"], "profile")
    a, b = os.pipe(); c, d = os.pipe()
    hi = [fcntl.fcntl(x, fcntl.F_DUPFD, 20) for x in (a, b, c, d)]
    p1r, p1w, p2r, p2w = hi
    for x in (a, b, c, d):
        os.close(x)
    flags = ["--headless=new", "--no-first-run", "--no-default-browser-check", "--no-proxy-server",
             "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1",
             "--disable-background-networking", "--disable-component-update", "--disable-sync", "--disable-default-apps",
             "--disable-extensions", "--disable-domain-reliability", "--disable-breakpad",
             f"--user-data-dir={prof}", "--remote-debugging-pipe", "about:blank"]
    cmd = ["sh", "-c", 'exec "$0" "$@" 3<&%d 4>&%d' % (p1r, p2w), CHROME] + flags
    proc = subprocess.Popen(cmd, pass_fds=(p1r, p2w), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    os.close(p1r); os.close(p2w)
    W, R = p1w, p2r
    cv = threading.Condition(); replies = {}; events = []

    def reader():
        buf = b""
        while True:
            try: dd = os.read(R, 1 << 20)
            except OSError: return
            if not dd: return
            buf += dd
            while b"\0" in buf:
                m, buf = buf.split(b"\0", 1)
                if not m: continue
                msg = json.loads(m)
                with cv:
                    (replies.__setitem__(msg["id"], msg) if "id" in msg else events.append(msg))
                    cv.notify_all()
    threading.Thread(target=reader, daemon=True).start()
    nid = [0]

    def send(method, params=None, sid=None, timeout=20):
        nid[0] += 1; i = nid[0]
        msg = {"id": i, "method": method, "params": params or {}}
        if sid: msg["sessionId"] = sid
        os.write(W, json.dumps(msg).encode() + b"\0")
        end = time.time() + timeout
        with cv:
            while i not in replies:
                if end - time.time() <= 0: raise TimeoutError(method)
                cv.wait(end - time.time())
            r = replies.pop(i)
        if "error" in r: raise RuntimeError(f"{method}: {r['error']}")
        return r.get("result", {})

    result = None
    try:
        tid = send("Target.createTarget", {"url": "about:blank"})["targetId"]
        sid = send("Target.attachToTarget", {"targetId": tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "Network.enable"):
            send(m, sid=sid)
        send("Network.setCacheDisabled", {"cacheDisabled": True}, sid)
        n0 = len(SERVED)
        send("Page.navigate", {"url": base + "/tests/analysis/run.html"}, sid)
        end = time.time() + 30
        while time.time() < end:
            r = send("Runtime.evaluate", {"expression": "document.getElementById('summary') ? document.getElementById('summary').textContent : null", "returnByValue": True}, sid)
            v = r["result"].get("value")
            if v and v != "Running...":
                break
            time.sleep(0.3)
        js = """JSON.stringify({summary: document.getElementById('summary').textContent,
          rows: [...document.querySelectorAll('#rows tr')].map(tr => [...tr.children].map(td => td.textContent)),
          ua: navigator.userAgent})"""
        result = json.loads(send("Runtime.evaluate", {"expression": js, "returnByValue": True}, sid)["result"]["value"])
        time.sleep(0.5)
        # second page: full result dump (same session, same run)
        send("Page.navigate", {"url": base + "/tests/analysis/forge_dump.html"}, sid)
        end = time.time() + 30
        dumpstatus = None
        while time.time() < end:
            time.sleep(0.3)
            r = send("Runtime.evaluate", {"expression": "document.getElementById('status') ? document.getElementById('status').textContent : null", "returnByValue": True}, sid)
            dumpstatus = r["result"].get("value")
            if dumpstatus and dumpstatus != "Running...":
                break
        dumptext = send("Runtime.evaluate", {"expression": "document.getElementById('dump') ? document.getElementById('dump').textContent : null", "returnByValue": True}, sid)["result"].get("value")
        time.sleep(0.5)
        # fixtures (expected) for the report
        fx = json.load(open(os.path.join(REPO, "tests/analysis/fixtures.json")))["cases"]
        print("\n== UA ==", result["ua"])
        print("== SUMMARY ==", result["summary"])
        print("\n== PER-CASE (id | expected state, expected signs | page result | details) ==")
        byid = {c["id"]: c for c in fx}
        for cell in result["rows"]:
            cid = cell[0].split(":")[0]
            c = byid.get(cid, {})
            print(f"{cid} | expected state={c.get('expectedState')} signs={c.get('expectedSigns')} rule={c.get('expectedRule')} | {cell[1]} | {cell[2]}")
        print("\n== DUMP PAGE STATUS ==", dumpstatus)
        print("== DUMP BEGIN ==")
        print(dumptext)
        print("== DUMP END ==")
        fl = (dumptext or "").split("\n")
        print("\n== FIELD CHECK FAILS ==")
        print("\n".join(x for x in fl if x.startswith("FAIL ")) or "none")
        print("== FIELD CHECK COUNTS ==")
        for key in ("expectedRule", "expectedSummaryContains", "expectedCaveatContains", "expectedCoverageContains", "expectedQr:", "expectedQrKind", "expectedQrStatus", "expectedSummaryStartsWith"):
            tag = key if key.endswith(":") else key + ":"
            tag = tag if key != "expectedQr:" else "expectedQr:"
            n = sum(1 for x in fl if x.startswith(("PASS ", "FAIL ")) and (" " + tag) in x)
            print(f"{key.rstrip(':')}: {n}")
        print([x for x in fl if x.startswith("FIELD CHECK TOTAL")])
        # network
        reqs = []
        for ev in events:
            if ev.get("method") == "Network.requestWillBeSent":
                reqs.append((ev["params"]["request"]["method"], ev["params"]["request"]["url"]))
            if ev.get("method") == "Network.loadingFailed":
                reqs.append(("FAILED", ev["params"].get("errorText", "")))
        print("\n== CHROME-OBSERVED REQUESTS (Network.requestWillBeSent) ==")
        for m, u in reqs: print(m, u)
        print("non-loopback:", [u for m, u in reqs if m != "FAILED" and not u.startswith(base + "/")] or "none")
        print("\n== SERVER LOG (after navigation) ==")
        for p, s in SERVED[n0:]: print(s, p)
        cons = [e for e in events if e.get("method") in ("Runtime.exceptionThrown", "Log.entryAdded")]
        print("\n== console/exception events ==", json.dumps([e["params"] for e in cons])[:1500] if cons else "none")
    finally:
        try: send("Browser.close", timeout=5)
        except Exception: pass
        try: proc.wait(timeout=8)
        except Exception:
            try: os.killpg(proc.pid, signal.SIGKILL)
            except Exception: pass
        srv.shutdown()


main()
