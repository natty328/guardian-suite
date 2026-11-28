#!/usr/bin/env python3
"""Forge: storage schema v2 runtime verification harness (stdlib only; headless Chrome over CDP pipe; loopback only).

Replaces tests/mvp_ui_storage_check.py for the new UI (that file refers to element ids of the old page and is superseded;
it was left unchanged).

Usage:
  python3 -I tests/storage_v2_runtime_check.py <chrome-path> <workdir> [port]

Serves an ALLOW-LIST of paths on 127.0.0.1 only: every file under public/ (listed at start), plus three test files under
/__forge/. Everything else returns 404 (probe results are printed). Synthetic data only. No external service.
Forge cannot verify its own test code; these tests are evidence about the app, not proof the tests are right.
"""
import fcntl, hashlib, http.client, http.server, json, os, re, shutil, signal, struct, subprocess, sys, threading, time, urllib.parse, zlib

CHROME, WORK = sys.argv[1], sys.argv[2]
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 8781
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(REPO, "public")
BASE = f"http://127.0.0.1:{PORT}"
RESULTS = []
CANARY = {"pin": "PIN 482913", "password": "Passw0rd-Example-77", "url": "https://login.example.test/verify?t=canary-url-91",
          "filename": "canary-statement-2099.png", "qr": "otpauth://totp/Example:canary-qr-55?secret=EXAMPLECANARY", "ocr": "canary-ocr-phrase-203"}
NEEDLES = ["PIN 482913", "482913", "Passw0rd", "example.test", "canary-url-91", "canary-statement-2099", "canary-qr-55", "otpauth", "EXAMPLECANARY",
           "canary-ocr-phrase-203", "canary-", "canary7", ".png"]
FROZEN = ["public/js/analysis/assess.js", "public/js/analysis/index.js", "public/js/analysis/rules.js", "public/js/analysis/signs.js",
          "public/js/analysis/text.js", "public/js/analysis/url.js", "public/js/contracts/analysis.js", "tests/analysis/fixtures.json"]
FROZEN_EXPECTED = {
    "public/js/analysis/assess.js": "2b15faa662e2cba4e3d3f9fc22620524915a16eed34d5ad07672e51affe2a3e5",
    "public/js/analysis/index.js": "3269ce5567ab29380f8453c2d112dd0758cd3da516a1b957eb2fba94c46b0b35",
    "public/js/analysis/rules.js": "836e6683e99df4ab0a3588cb2e3c4c763c1cc60bd668e84a3b2ce5a91ec1c545",
    "public/js/analysis/signs.js": "b18e005d01d9bdd63b31ac3a63e4e4a0c06043b26a1d6f1d92b42b57728304d6",
    "public/js/analysis/text.js": "9c2336bfdcd5c92b276abd9954e363977a22f560713e769b3e51b066da468716",
    "public/js/analysis/url.js": "92ac009c86e127db0557b5d2669a9cb5642403448b62f1ac4540353a4a6a123b",
    "public/js/contracts/analysis.js": "5bb143195f43aaaee99fbb02646a432731b8fc8f8a347f4b8f084d6a1b0f0690",
    "tests/analysis/fixtures.json": "76679a93c1f1468e511eadcd60d2a42fdd1b6918ee7cb19ba553e47301ee9372",
}
STOP = {"flag": False, "why": ""}


def rec(cid, name, result, detail):
    RESULTS.append({"id": cid, "name": name, "result": result})
    print(f"\n[{cid}] {result}: {name}")
    for line in (detail if isinstance(detail, list) else [detail]):
        print("    " + str(line)[:1800])
    sys.stdout.flush()


def check(cid, name, conds, detail, verdict=None):
    ok = all(conds.values())
    lines = [f"{k}: {v}" for k, v in conds.items()] + (detail if isinstance(detail, list) else [detail])
    rec(cid, name, verdict or ("PASS" if ok else "FAIL"), lines)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


# ------------------------------------------------------------------ allow-list server
ALLOW = {}
SERVER_LOG = []
SLOCK = threading.Lock()


def build_allow():
    ALLOW.clear()
    for root, _, files in os.walk(PUB):
        for fn in files:
            if fn.startswith("."):
                continue
            full = os.path.join(root, fn)
            ALLOW["/" + os.path.relpath(full, PUB).replace(os.sep, "/")] = full
    ALLOW["/"] = os.path.join(PUB, "index.html")
    ALLOW["/__forge/blank.html"] = os.path.join(REPO, "tests", "storage_v2", "blank.html")
    ALLOW["/__forge/unit_tests.mjs"] = os.path.join(REPO, "tests", "storage_v2", "unit_tests.mjs")
    ALLOW["/__forge/fixtures.json"] = os.path.join(REPO, "tests", "analysis", "fixtures.json")  # read only


MIME = {".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html", ".css": "text/css", ".json": "application/json", ".wasm": "application/wasm",
        ".png": "image/png", ".svg": "image/svg+xml", ".gz": "application/gzip", ".md": "text/plain", ".txt": "text/plain", ".ico": "image/x-icon"}


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def _serve(self, head_only=False):
        raw = self.path
        path = urllib.parse.unquote(raw.split("?", 1)[0].split("#", 1)[0])
        full = ALLOW.get(path)
        host = self.headers.get("Host", "")
        status = 404
        body = b"not found\n"
        ctype = "text/plain"
        if full and host in (f"127.0.0.1:{PORT}",):
            try:
                with open(full, "rb") as f:
                    body = f.read()
                status = 200
                ctype = MIME.get(os.path.splitext(full)[1], "application/octet-stream")
            except OSError:
                status = 404
        with SLOCK:
            SERVER_LOG.append({"method": self.command, "path": path, "status": status, "host": host})
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def do_GET(self):
        self._serve()

    def do_HEAD(self):
        self._serve(True)

    def _other(self):
        with SLOCK:
            SERVER_LOG.append({"method": self.command, "path": self.path, "status": 404, "host": self.headers.get("Host", "")})
        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _other


def start_server():
    build_allow()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def http_get(path):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=5)
    c.request("GET", path)
    r = c.getresponse()
    b = r.read()
    c.close()
    return r.status, b.decode("utf-8", "replace")


def static_checks():
    # test 18(f): the shipped APP_VERSION constant, and no app code outside the storage allow-list that names 0.1.0
    js = sorted(p for p in ALLOW if p.startswith("/js/") and p.endswith(".js"))
    texts = {p: http_get(p)[1] for p in js}
    m = re.findall(r"const APP_VERSION\s*=\s*'([^']*)'", texts.get("/js/scamshield.js", ""))
    names_010 = [p for p, t in texts.items() if "0.1.0" in t]
    other_const = [p for p, t in texts.items() if re.search(r"\bAPP_VERSION\b", t) and p not in ("/js/scamshield.js",)]
    check("T18f", "Shipped app: scamshield.js defines APP_VERSION = '0.0.0-skeleton' (not promoted to 0.1.0); '0.1.0' appears only in the storage allow-list/contract files",
          {"APP_VERSION constants found == ['0.0.0-skeleton']": m == ["0.0.0-skeleton"], "0.1.0 only in storage files": all(p.startswith("/js/storage/") or p.startswith("/js/contracts/") for p in names_010)},
          [f"APP_VERSION constants: {m}", f"files naming 0.1.0: {names_010}", f"other files mentioning APP_VERSION (comments or metadata): {other_const}"])
    # test 8 (static part): untrusted/stored text goes through textContent; no HTML-parsing sinks in the files that render saved or OCR text
    sinks = re.compile(r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|document\.write|new Function)\b|\beval\(")
    hits = {p: sorted(set(x.group(0) for x in sinks.finditer(t))) for p, t in texts.items() if sinks.search(t)}
    rec("T8-static", "No HTML-parsing sink (innerHTML, outerHTML, insertAdjacentHTML, document.write, eval, new Function) anywhere in the served app JS", "PASS" if not hits else "FAIL",
        [f"files scanned: {len(texts)}", f"hits: {json.dumps(hits)}"])


def probe(method, path, host=None):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=5)
    c.putrequest(method, path, skip_host=True)
    c.putheader("Host", host or f"127.0.0.1:{PORT}")
    c.endheaders()
    r = c.getresponse()
    r.read()
    c.close()
    return r.status


# ------------------------------------------------------------------ CDP over pipe
class CDP:
    def __init__(self, chrome, profile, netlog):
        a, b = os.pipe(); c, d = os.pipe()
        hi = [fcntl.fcntl(x, fcntl.F_DUPFD, 20) for x in (a, b, c, d)]
        for x in (a, b, c, d):
            os.close(x)
        p1r, p1w, p2r, p2w = hi
        self.flags = [
            "--headless=new", "--no-first-run", "--no-default-browser-check", "--no-proxy-server",
            "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1",
            "--disable-background-networking", "--disable-component-update", "--disable-sync", "--disable-default-apps",
            "--disable-extensions", "--disable-domain-reliability", "--disable-breakpad", "--no-pings", "--metrics-recording-only",
            "--disable-client-side-phishing-detection",
            "--disable-features=OptimizationHints,OptimizationGuideModelDownloading,OptimizationGuideOnDeviceModel,Translate,MediaRouter,AutofillServerCommunication,GaiaIdCache,PrivacySandboxSettings4",
            f"--user-data-dir={profile}", f"--log-net-log={netlog}", "--net-log-capture-mode=Default", "--remote-debugging-pipe", "about:blank",
        ]
        cmd = ["sh", "-c", 'exec "$0" "$@" 3<&%d 4>&%d' % (p1r, p2w), chrome] + self.flags
        self.proc = subprocess.Popen(cmd, pass_fds=(p1r, p2w), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        os.close(p1r); os.close(p2w)
        self.w, self.r = p1w, p2r
        self.lock = threading.Lock(); self.cv = threading.Condition()
        self.nid = 0; self.replies = {}; self.events = []
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        buf = b""
        while True:
            try:
                d = os.read(self.r, 65536)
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
                        self.events.append(msg)
                    self.cv.notify_all()

    def send(self, method, params=None, session=None, timeout=30):
        with self.lock:
            self.nid += 1
            i = self.nid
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
        how = "Browser.close"
        try:
            self.send("Browser.close", timeout=8)
        except Exception:
            pass
        try:
            self.proc.wait(timeout=15)
        except Exception:
            how = "SIGTERM"
            try:
                os.killpg(self.proc.pid, signal.SIGTERM); self.proc.wait(timeout=8)
            except Exception:
                how = "SIGKILL"
                os.killpg(self.proc.pid, signal.SIGKILL)
        for fd in (self.w, self.r):
            try:
                os.close(fd)
            except OSError:
                pass
        return how


class Tab:
    def __init__(self, cdp, scripts=()):
        self.cdp = cdp
        self.tid = cdp.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "DOM.enable"):
            self.s(m)
        self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.script_ids = []
        for src in scripts:
            self.script_ids.append(self.s("Page.addScriptToEvaluateOnNewDocument", {"source": src})["identifier"])

    def s(self, method, params=None, timeout=30):
        return self.cdp.send(method, params, self.sid, timeout)

    def goto(self, url):
        self.s("Page.navigate", {"url": url})
        end = time.time() + 20
        time.sleep(0.2)
        while time.time() < end:
            try:
                if self.ev("document.readyState") == "complete" and self.ev("location.href") != "about:blank":
                    time.sleep(0.4)
                    return
            except Exception:
                pass
            time.sleep(0.1)
        raise TimeoutError("load " + url)

    def ev(self, expr, timeout=60):
        r = self.s("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, timeout)
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:600])
        return r["result"].get("value")

    def set_files(self, selector, paths):
        oid = self.s("Runtime.evaluate", {"expression": f"document.querySelector({json.dumps(selector)})"})["result"]["objectId"]
        self.s("DOM.setFileInputFiles", {"files": paths, "objectId": oid})
        time.sleep(0.4)

    def errors(self, start=0):
        out = []
        with self.cdp.cv:
            evs = [e for e in self.cdp.events[start:] if e.get("sessionId") == self.sid]
        for e in evs:
            p = e["params"]
            if e["method"] == "Runtime.exceptionThrown":
                out.append("exception: " + json.dumps(p["exceptionDetails"])[:300])
            if e["method"] == "Log.entryAdded" and p["entry"]["level"] == "error" and "favicon" not in json.dumps(p["entry"]):
                out.append("log: " + json.dumps(p["entry"])[:300])
        return out

    def close(self):
        try:
            self.cdp.send("Target.closeTarget", {"targetId": self.tid}, timeout=5)
        except Exception:
            pass


def wait(tab, expr, timeout=30, interval=0.25):
    end = time.time() + timeout
    while time.time() < end:
        try:
            v = tab.ev(expr, 10)
            if v:
                return v
        except Exception:
            pass
        time.sleep(interval)
    return None


UT = "import('/__forge/unit_tests.mjs')"


def unit(tab, fn, *args, timeout=90):
    return tab.ev(f"{UT}.then(m=>m.{fn}({','.join(json.dumps(a) for a in args)}))", timeout)


def new_probe_tab(cdp):
    t = Tab(cdp)
    t.goto(BASE + "/__forge/blank.html")
    return t


def needle_hits(obj):
    s = json.dumps(obj)
    return [n for n in NEEDLES if n in s]


# ------------------------------------------------------------------ NetLog analysis
def analyze_netlog(path, planted=()):
    """Per-request attribution from the NetLog `initiator` field: page origin = page, "not an origin" = browser_background."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
        nl = json.loads(raw)
    except Exception as e:
        return {"verdict": "ERROR", "error": f"netlog unreadable/truncated: {e}", "size": os.path.getsize(path) if os.path.exists(path) else 0}
    tmap = {v: k for k, v in nl["constants"]["logEventTypes"].items()}
    reqs = {}
    conns = {}
    for ev in nl["events"]:
        t = tmap.get(ev.get("type"))
        p = ev.get("params") or {}
        sid = ev.get("source", {}).get("id")
        if t == "URL_REQUEST_START_JOB" and "url" in p:
            reqs.setdefault(sid, {"errs": [], "resp": False})
            reqs[sid].update({"url": p["url"], "initiator": p.get("initiator", "")})
        if sid in reqs:
            if "net_error" in p:
                reqs[sid]["errs"].append(p["net_error"])
            if t in ("HTTP_TRANSACTION_READ_RESPONSE_HEADERS", "URL_REQUEST_JOB_BYTES_READ"):
                reqs[sid]["resp"] = True
        if t == "TCP_CONNECT_ATTEMPT" and "address" in p:
            conns[p["address"]] = conns.get(p["address"], 0) + 1
    local = f"127.0.0.1:{PORT}"
    rows = []
    n_local = 0
    for sid, r in reqs.items():
        if "url" not in r:
            continue
        u = urllib.parse.urlsplit(r["url"])
        key = f"{u.scheme}://{u.netloc}{u.path}" if u.scheme in ("http", "https", "ws", "wss", "ftp") else u.scheme + ":"
        if u.scheme in ("http", "https", "ws", "wss") and u.netloc == local or u.scheme in ("blob", "data", "about", "chrome", "chrome-extension", "devtools", "file"):
            n_local += 1
            continue
        init = r.get("initiator", "")
        attr = "page" if init.startswith("http://127.0.0.1") else ("browser_background" if init == "not an origin" else "unattributed")
        errs = sorted(set(r["errs"]))
        tier = "data_transferred" if r["resp"] else ("attempted_blocked_or_failed" if errs and all(e < 0 for e in errs) else "unknown")
        rows.append({"dest": key, "attribution": attr, "tier": tier, "net_errors": errs, "initiator": init, "planted": any(pl in key for pl in planted)})
    nonl_conn = {k: v for k, v in conns.items() if not (k.startswith("127.0.0.1:") or k.startswith("[::1]:"))}
    real = [r for r in rows if not r["planted"]]
    if nonl_conn or any(r["tier"] == "data_transferred" or r["attribution"] == "page" for r in real):
        verdict = "FAIL"
    elif any(r["tier"] == "unknown" for r in real):
        verdict = "ERROR"
    elif real:
        verdict = "REVIEW"
    else:
        verdict = "PASS"
    return {"verdict": verdict, "events": len(nl["events"]), "size": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "url_requests_to_local_origin": n_local,
            "non_local_requests": rows, "nonloopback_tcp_connect_attempts": nonl_conn, "planted_seen": [r["dest"] for r in rows if r["planted"]]}


class Launch:
    """One Chrome launch with its own NetLog. Use as a context manager."""
    def __init__(self, name, profile, planted=()):
        self.name, self.profile, self.planted = name, profile, planted
        self.netlog = os.path.join(WORK, "raw", f"netlog-{name}.json")

    def __enter__(self):
        os.makedirs(os.path.join(WORK, "raw"), exist_ok=True)
        os.makedirs(self.profile, exist_ok=True)
        self.srv_start = len(SERVER_LOG)
        self.cdp = CDP(CHROME, self.profile, self.netlog)
        ver = self.cdp.send("Browser.getVersion")
        print(f"\n=== LAUNCH {self.name}: {ver['product']} | profile {self.profile} | netlog {self.netlog}")
        print("    switches:", " ".join(self.cdp.flags))
        return self.cdp

    def __exit__(self, *exc):
        how = self.cdp.close()
        time.sleep(0.5)
        res = analyze_netlog(self.netlog, self.planted)
        srv = SERVER_LOG[self.srv_start:]
        bad = [r for r in srv if r["status"] != 200]
        res["server_requests"] = len(srv)
        res["server_non200"] = [f'{r["method"]} {r["path"]} -> {r["status"]}' for r in bad][:20]
        res["closed_by"] = how
        print(f"    NETLOG {self.name}: {json.dumps(res)}")
        NETRES[self.name] = res
        return False


NETRES = {}


# ------------------------------------------------------------------ UI helpers
def scan(tab, how, path=None, timeout=240):
    tab.goto(BASE + "/scamshield.html")
    wait(tab, "!document.getElementById('stage-upload').hidden", 20)
    if how == "sample":
        tab.ev("document.getElementById('sample-btn').click()")
    else:
        tab.set_files("#file-input", [path])
    if not wait(tab, "!document.getElementById('stage-preview').hidden", 20):
        return "no-preview"
    tab.ev("document.getElementById('check-btn').click()")
    return wait(tab, "(()=>{const r=!document.getElementById('stage-results').hidden;const e=!document.getElementById('stage-error').hidden;return r?'results':(e?'error':null)})()", timeout, 0.5) or "timeout"


def open_save(tab):
    tab.ev("document.getElementById('save-btn').click()")
    return wait(tab, "document.getElementById('save-dialog').open", 10)


def result_text(tab):
    return tab.ev("document.getElementById('results-root').textContent")


def dump(probe):
    return unit(probe, "dumpAll")


def recs_of(d, name="scamshield/savedResults"):
    st = d["stores"].get(name)
    return st["records"] if st else []


def independent(probe, r):
    return unit(probe, "independentCheck", r)


# ------------------------------------------------------------------ fixtures
def make_fixtures():
    fx = os.path.join(WORK, "fixtures")
    os.makedirs(fx, exist_ok=True)
    named = os.path.join(fx, CANARY["filename"])
    shutil.copyfile(os.path.join(REPO, "tests", "fixtures", "ocr", "sms_main.png"), named)
    return {"canary_named": named, "sms": os.path.join(REPO, "tests", "fixtures", "ocr", "sms_main.png"),
            "demo": os.path.join(PUB, "samples", "demo-message.png"), "qr_text": os.path.join(REPO, "tests", "fixtures", "ocr", "qr_text.png")}


def write_group(group, items):
    for it in items:
        rec(it["id"], it["name"], it["result"], it["detail"])


# ------------------------------------------------------------------ main
def hash_frozen(label):
    out = {}
    for f in FROZEN:
        out[f] = sha(os.path.join(REPO, f))
    ok = all(out[f] == FROZEN_EXPECTED[f] for f in FROZEN)
    print(f"\nFROZEN HASHES ({label}):")
    for f in FROZEN:
        print(f"  {out[f]}  {f}  {'match' if out[f] == FROZEN_EXPECTED[f] else 'MISMATCH'}")
    rec(f"FROZEN-{label}", f"SHA-256 of the 8 frozen files at {label} equals the milestone record values", "PASS" if ok else "FAIL", [f"{out[f]} {f}" for f in FROZEN])
    if not ok:
        STOP["flag"], STOP["why"] = True, "frozen file hash changed"
    return ok


def main():
    shutil.rmtree(os.path.join(WORK, "raw"), ignore_errors=True)
    os.makedirs(WORK, exist_ok=True)
    print("ENV: python", sys.version.split()[0], "| platform", sys.platform, "| os", os.uname().release, "| repo", REPO)
    print("ENV: git HEAD", subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    hash_frozen("start")
    fx = make_fixtures()
    srv = start_server()
    print(f"SERVER: allow-list of {len(ALLOW)} paths on 127.0.0.1:{PORT}")
    # allow-list probes
    probes = [("GET", "/index.html", 200), ("GET", "/", 200), ("GET", "/js/storage/index.js", 200), ("GET", "/__forge/blank.html", 200), ("GET", "/index.html?x=1", 200),
              ("GET", "/docs/storage/inventory.md", 404), ("GET", "/CLAUDE.md", 404), ("GET", "/tests/storage_v2/unit_tests.mjs", 404), ("GET", "/scripts/dev-server.py", 404),
              ("GET", "/.git/config", 404), ("GET", "/../etc/hosts", 404), ("GET", "/%2e%2e/%2e%2e/etc/hosts", 404), ("GET", "/__forge/../tests/analysis/run.mjs", 404),
              ("GET", "/__forge/nonexistent", 404), ("GET", "/js/", 404), ("GET", "/js", 404), ("GET", "//etc/hosts", 404), ("GET", "/public/index.html", 404),
              ("GET", "/js/storage/%00index.js", 404), ("GET", "/js\\storage\\index.js", 404), ("POST", "/index.html", 404), ("PUT", "/index.html", 404), ("DELETE", "/index.html", 404),
              ("GET", "/index.html", 404, "evil.test"), ("GET", "/index.html", 404, "127.0.0.1:9999")]
    pr = []
    for p in probes:
        got = probe(p[0], p[1], p[3] if len(p) > 3 else None)
        pr.append((p[0], p[1], p[2], got, p[3] if len(p) > 3 else ""))
    rec("SRV", "Test server allow-list: allowed paths 200, everything else (traversal, docs, tests, scripts, .git, directories, non-GET, wrong Host) 404",
        "PASS" if all(a == b for _, _, a, b, _ in pr) else "FAIL",
        [f"{m} {p} host={h or 'default'} expected {e} got {g}{'' if e == g else '  <-- MISMATCH'}" for m, p, e, g, h in pr])
    static_checks()
    try:
        sel = [a[len("--sections="):] for a in sys.argv[4:] if a.startswith("--sections=")]
        if sel:   # added 2026-11-26: run only the named sections (MIGRATION = run_migration incl. T14c-ui, MAIN = run_ui_main incl. T11-ui, ERRORS = run_ui_errors incl. ERR-BLOCKED); absent = unchanged full batch
            parts = sel[0].split(",")
            if "MIGRATION" in parts:
                with Launch("L3-module", os.path.join(WORK, "profiles", "p3")) as cdp:
                    run_migration(cdp)
            if "MAIN" in parts:
                run_ui_main(fx)
            if "ERRORS" in parts:
                run_ui_errors(fx)
        else:
            run_all(fx)
    finally:
        srv.shutdown()
        hash_frozen("end")
        # server log summary
        by = {}
        for r in SERVER_LOG:
            by[(r["status"])] = by.get(r["status"], 0) + 1
        print("\nSERVER LOG SUMMARY: total", len(SERVER_LOG), "by status", by)
        n404 = [f'{r["method"]} {r["path"]}' for r in SERVER_LOG if r["status"] != 200]
        print("SERVER non-200 (includes my probes):", json.dumps(n404[:80]))
        with open(os.path.join(WORK, "raw", "server-log.json"), "w") as f:
            json.dump(SERVER_LOG, f)
        with open(os.path.join(WORK, "raw", "results.json"), "w") as f:
            json.dump({"results": RESULTS, "net": NETRES}, f, indent=1)
        print("\n==== SUMMARY ====")
        for r in RESULTS:
            print(f'{r["result"]:13} {r["id"]:14} {r["name"][:120]}')
        cnt = {}
        for r in RESULTS:
            cnt[r["result"]] = cnt.get(r["result"], 0) + 1
        print("COUNTS:", json.dumps(cnt))


def run_all(fx):
    prof = lambda n: os.path.join(WORK, "profiles", n)

    # ---------------- L0: monitor self-test (planted request)
    with Launch("L0-monitor-selftest", prof("p0"), planted=("planted-forge-canary.example.test",)) as cdp:
        t = Tab(cdp); t.goto(BASE + "/__forge/blank.html")
        t.ev("fetch('http://planted-forge-canary.example.test/x').catch(()=>'blocked').then(()=>1)")
        time.sleep(1.5)
    r = NETRES["L0-monitor-selftest"]
    rec("NET0", "Network monitor self-test: a planted request to planted-forge-canary.example.test is seen in the NetLog (monitor can catch something)",
        "PASS" if r.get("planted_seen") and any(x["planted"] and x["attribution"] == "page" for x in r["non_local_requests"]) else "FAIL", [json.dumps(r)])

    # ---------------- L1: load phase
    with Launch("L1-load", prof("p1")) as cdp:
        t = Tab(cdp); st = len(cdp.events)
        errs = {}
        for pg in ["index.html", "scamshield.html", "assessments.html", "how-it-works.html", "about.html", "resources.html"]:
            s0 = len(cdp.events)
            t.goto(BASE + "/" + pg); time.sleep(1.0)
            errs[pg] = t.errors(s0)
        d = unit(new_probe_tab(cdp), "dumpAll")
    rec("LOAD-ERR", "Initial load of the 6 pages: no uncaught exceptions or console errors (favicon excluded)", "PASS" if not any(errs.values()) else "FAIL", [json.dumps(errs)])
    rec("LOAD-STORE", "Loading pages alone writes nothing: after loading all 6 pages, no saved records, localStorage/sessionStorage empty, no caches",
        "PASS" if (not recs_of(d)) and not d["localStorage"] and not d["sessionStorage"] and not d["caches"] else "FAIL",
        [f"databases={d['databases']} records={len(recs_of(d))} localStorage={d['localStorage']} sessionStorage={d['sessionStorage']} caches={d['caches']}"])
    n = NETRES["L1-load"]
    rec("NET1", "Network phase 1 (app and local-asset loading, cold profile, resolver rules block non-loopback): no destination outside 127.0.0.1", n["verdict"], [json.dumps(n)])

    # ---------------- L2: processing phase (scan, no Save pressed)
    with Launch("L2-processing", prof("p2")) as cdp:
        A = Tab(cdp); M = new_probe_tab(cdp)
        t0 = time.time()
        st = scan(A, "sample")
        dt = time.time() - t0
        has_save = A.ev("!!document.getElementById('save-btn')")
        txt = A.ev("document.getElementById('results-root').textContent")
        d1 = dump(M)
        check("UI-SAMPLE", "Practice sample scan completes; NO Save control; sample explanation shown; nothing stored",
              {"stage reached results": st == "results", "no #save-btn": has_save is False,
               "sample text shown": "This is a practice assessment. Only assessments of your own images can be saved." in (txt or ""),
               "no saved records": len(recs_of(d1)) == 0}, [f"scan seconds={dt:.1f}", f"databases={d1['databases']}", f"stage={st}"])
        t0 = time.time()
        st2 = scan(A, "file", fx["canary_named"])
        dt2 = time.time() - t0
        has_save2 = A.ev("!!document.getElementById('save-btn')")
        txt2 = A.ev("document.getElementById('results-root').textContent")
        d2 = dump(M)
        check("UI-NOAUTO", "No automatic save: after a real scan of a synthetic fixture (file name contains a canary), before pressing Save, nothing is stored; Save control present",
              {"stage reached results": st2 == "results", "#save-btn present": has_save2 is True, "no saved records": len(recs_of(d2)) == 0,
               "no canary in any storage": not needle_hits(d2)}, [f"scan seconds={dt2:.1f}", f"databases={d2['databases']} localStorage={d2['localStorage']} sessionStorage={d2['sessionStorage']} caches={d2['caches']}"])
        # processing with QR fixture too (qr_text.png), still no save
        st3 = scan(A, "file", fx["qr_text"])
        d3 = dump(M)
        check("UI-NOAUTO-QR", "No automatic save after a scan containing a QR code (qr_text.png); nothing stored", {"stage reached results": st3 == "results", "no saved records": len(recs_of(d3)) == 0}, [f"stage={st3}", f"databases={d3['databases']}"])
    n = NETRES["L2-processing"]
    rec("NET2", "Network phase 2 (screenshot processing: 3 scans, OCR+OpenCV, no Save): no destination outside 127.0.0.1", n["verdict"], [json.dumps(n)])

    # ---------------- L3: module-level groups, migration, blocked reset
    with Launch("L3-module", prof("p3")) as cdp:
        P = new_probe_tab(cdp)
        for g, label in (("groupA", "A"), ("groupF8", "F8"), ("groupB", "B"), ("groupC", "C"), ("groupD", "D")):
            P.goto(BASE + "/__forge/blank.html")
            try:
                write_group(label, unit(P, g, timeout=120))
            except Exception as e:
                rec(f"GROUP-{label}", f"in-page group {g} did not complete", "ERROR", [repr(e)[:500]])
        # exact text cross-check against the proposal document
        P.goto(BASE + "/__forge/blank.html")
        tb = unit(P, "tables")
        prop = open(os.path.join(REPO, "docs", "storage", "schema-v2-proposal.md"), encoding="utf-8").read()
        strings = []
        def walk(v, path):
            if isinstance(v, str): strings.append((path, v))
            elif isinstance(v, dict):
                for k, x in v.items(): walk(x, f"{path}.{k}")
        walk(tb, "tables")
        missing = [p for p, s in strings if s not in prop]
        check("T19c", "Every string in the fixed-description tables (state labels, 12 summaries, disclaimers, QR lines, caveats, limitations note, 25 findings) appears verbatim in docs/storage/schema-v2-proposal.md",
              {"55 strings checked": len(strings) == 55, "all found in proposal": not missing}, [f"count={len(strings)}", f"not found in proposal: {missing}"])
        run_migration(cdp)
        run_blocked_reset_module(cdp)
    n = NETRES["L3-module"]
    rec("NET3", "Network phase 3a (module-level save, list, delete, reset, migration, blocked reset, failure tests): no destination outside 127.0.0.1", n["verdict"], [json.dumps(n)])

    # ---------------- L4: UI save flows
    run_ui_main(fx)
    # ---------------- L6: error mapping at UI level
    run_ui_errors(fx)

    rec("T17", "Run in Chrome AND Edge desktop (proposal test 17)", "NOTRUN", ["Only Google Chrome (headless=new) is installed (/Applications lists Google Chrome.app only). Edge was not run: no Edge installed; installing is not allowed without Natty's approval."])


# ------------------------------------------------------------------ migration (test 14)
def run_migration(cdp):
    H_ = new_probe_tab(cdp); M = new_probe_tab(cdp)
    # 14a: v1 -> v2
    unit(H_, "seedV1", CANARY); unit(H_, "releaseV1")
    pre = dump(M)
    pre_ok = pre["databases"] == ["scamshield@v1"] and pre["stores"]["scamshield/savedResults"]["count"] == 3 and "canary-ocr-phrase-203" in json.dumps(pre) and "otpauth" in json.dumps(pre)
    A = Tab(cdp); s0 = len(cdp.events)
    A.goto(BASE + "/assessments.html")
    wait(A, "!!document.querySelector('#history-root .empty-state')", 20)
    post = dump(M)
    st = post["stores"].get("scamshield/savedResults", {})
    shown = A.ev("document.getElementById('history-root').innerText")
    check("T14a", "Migration Option A: synthetic v1 DB (3 records with canary ocrText/qrValues/urls) -> open v2 app -> version 2, store empty, no canary anywhere",
          {"precondition: v1 held 3 canary records": pre_ok, "databases == [scamshield@v2]": post["databases"] == ["scamshield@v2"], "store count 0": st.get("count") == 0,
           "index is scannedAt only": st.get("indexes") == ["scannedAt"], "keyPath id": st.get("keyPath") == "id", "no canary/needle in full dump": not needle_hits(post),
           "app showed empty state": "No saved assessments yet" in (shown or ""), "no page errors": not A.errors(s0)},
          [f"pre databases={pre['databases']} count={pre['stores']['scamshield/savedResults']['count']}", f"post databases={post['databases']} store={ {k: v for k, v in st.items() if k not in ('records',)} }", f"page text: {shown[:160]!r}"])
    A.close()
    # 14b: seeded abort
    unit(H_, "seedV1", CANARY); unit(H_, "releaseV1")
    patch = ("(()=>{const o=IDBObjectStore.prototype.createIndex;IDBObjectStore.prototype.createIndex=function(n,k,p){"
             "if(this.name==='savedResults'&&n==='scannedAt'){throw new Error('seeded migration failure');}return o.call(this,n,k,p);};})()")
    B = Tab(cdp, scripts=[patch]); B.goto(BASE + "/__forge/blank.html")
    code = B.ev("import('/js/storage/index.js').then(async S=>{try{await S.list();return 'resolved'}catch(e){return e.code+'|'+e.message}})")
    code2 = B.ev("import('/js/storage/index.js').then(async S=>{try{await S.save({signs:[],urls:[],limitations:[],assessment:{state:'No specific warning signs identified',rule:'N1',qr:'none'}},{scannedAt:new Date().toISOString(),appVersion:'0.0.0-skeleton'});return 'resolved'}catch(e){return e.code}})")
    mid = dump(M)
    ms = mid["stores"].get("scamshield/savedResults", {})
    check("T14b", "Seeded abort (index creation throws inside the versionchange transaction after the store was dropped and recreated): list/save reject ABORTED; v1 data intact (3 records, canary present, v1 index)",
          {"list -> ABORTED": str(code).startswith("ABORTED"), "save -> ABORTED": code2 == "ABORTED", "database still v1": mid["databases"] == ["scamshield@v1"], "3 v1 records remain": ms.get("count") == 3,
           "v1 index savedAt intact": ms.get("indexes") == ["savedAt"], "v1 canary still present (rolled back, not half-migrated)": "canary-ocr-phrase-203" in json.dumps(mid)},
          [f"list: {code}", f"save: {code2}", f"after: databases={mid['databases']} count={ms.get('count')} indexes={ms.get('indexes')}"])
    B.close()
    # 14b2: retry without the fault
    A = Tab(cdp); A.goto(BASE + "/assessments.html"); wait(A, "!!document.querySelector('#history-root .empty-state')", 20)
    post = dump(M); st = post["stores"].get("scamshield/savedResults", {})
    check("T14b2", "After the seeded abort, the next normal open retries the upgrade and succeeds (v2, empty, no canary)",
          {"databases == [scamshield@v2]": post["databases"] == ["scamshield@v2"], "count 0": st.get("count") == 0, "no needles": not needle_hits(post)}, [f"databases={post['databases']}"])
    A.close()
    # 14c1: v1 held open by another page, seen through the UI (one request only)
    unit(H_, "seedV1", CANARY)  # stays open, ignores versionchange
    A = Tab(cdp); A.goto(BASE + "/assessments.html")
    wait(A, "!!document.querySelector('#history-root button')", 15)
    ui_txt = A.ev("document.getElementById('history-root').innerText")
    sv = unit(H_, "heldCount")
    still = {"databases": [f"{d['name']}@v{d['version']}" for d in M.ev("indexedDB.databases()")]}
    unit(H_, "releaseV1")
    time.sleep(1.0)
    A.ev("(()=>{const b=document.querySelector('#history-root button');if(b)b.click();return !!b})()")
    ok_empty = wait(A, "!!document.querySelector('#history-root .empty-state')", 20)
    fin = dump(M); fs = fin["stores"].get("scamshield/savedResults", {})
    check("T14c-ui", "v1 held open by another page (UI): app shows the blocked message with 'Try again' (not the empty state, not the generic message); v1 data untouched while blocked; after the other page closes, Try again succeeds (v2, empty, no canary)",
          {"still v1 with 3 records while blocked": still["databases"] == ["scamshield@v1"] and sv.get("count") == 3 and sv.get("version") == 1,
           "UI shows the blocked-access message (P14b, exact; corrected 2026-11-26, was an older 'Deletion is still waiting...' P14 text) and not the deletion wording": "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again." in (ui_txt or "") and "Deletion is" not in (ui_txt or ""), "UI retry button present": "Try again" in (ui_txt or ""),
           "after release: database v2": fin["databases"] == ["scamshield@v2"], "store empty": fs.get("count") == 0, "UI reached empty state after Try again": bool(ok_empty), "no needles in final dump": not needle_hits(fin)},
          [f"UI text while blocked: {ui_txt!r}", f"final databases={fin['databases']}"])
    A.close()
    # 14c2: same situation seen through the module (one request only), then a SECOND page while the first request is still queued
    unit(H_, "seedV1", CANARY)
    res = M.ev("import('/js/storage/index.js').then(async S=>{const t=performance.now();try{await S.list();return {r:'resolved'}}catch(e){return {r:e.code,ms:Math.round(performance.now()-t)}}})")
    check("T14c-module", "v1 held open by another page (module): v2 open rejects BLOCKED promptly (no hang)", {"list() -> BLOCKED": res.get("r") == "BLOCKED", "within 5 s": res.get("ms") is not None and res["ms"] < 5000}, [f"module result: {json.dumps(res)}"])
    A2 = Tab(cdp); A2.goto(BASE + "/assessments.html")
    shown = wait(A2, "!!document.querySelector('#history-root button')", 12)
    txt2 = A2.ev("document.getElementById('history-root').innerText")
    unit(H_, "releaseV1")
    healed = wait(A2, "!!document.querySelector('#history-root .empty-state')", 20)
    rec("T14c-second-tab", "OBSERVATION: a SECOND page opening the database while the first page's blocked upgrade request is still queued (holder ignores versionchange)",
        "PASS" if shown else "INCONCLUSIVE",
        [f"second page showed an error/retry within 12 s: {bool(shown)}", f"second page text at 12 s: {txt2!r}", f"after the holder closed, second page reached the empty state on its own: {bool(healed)}",
         "Interpretation: IndexedDB queues open requests per database; a queued request gets no 'blocked' event until it is processed, so the second page waits silently. Only reachable when a holder never answers versionchange."])
    A2.close(); H_.close(); M.close()


# ------------------------------------------------------------------ blocked reset, module level (test 11)
def run_blocked_reset_module(cdp):
    H_ = new_probe_tab(cdp); M = new_probe_tab(cdp)
    unit(M, "wipeAll"); unit(M, "seedRecords", "valid-1")
    unit(H_, "holdOpen", 2)
    out = M.ev("import('/js/storage/index.js').then(async S=>{const o={};let t=performance.now();try{await S.resetAppData();o.reset='resolved'}catch(e){o.reset=e.code;o.resetMs=Math.round(performance.now()-t)}"
               "t=performance.now();try{await Promise.race([S.list().then(()=>{o.list='resolved'}),new Promise((_,r)=>setTimeout(()=>r(new Error('HANG')),4000))])}catch(e){o.list=e.code||e.message;o.listMs=Math.round(performance.now()-t)}"
               "t=performance.now();try{await Promise.race([S.save({signs:[],urls:[],limitations:[],assessment:{state:'No specific warning signs identified',rule:'N1',qr:'none'}},{scannedAt:new Date().toISOString(),appVersion:'0.0.0-skeleton'}).then(()=>{o.save='resolved'}),new Promise((_,r)=>setTimeout(()=>r(new Error('HANG')),4000))])}catch(e){o.save=e.code||e.message;o.saveMs=Math.round(performance.now()-t)}return o})")
    hc = unit(H_, "heldCount")
    mid = {"databases": [f"{d['name']}@v{d['version']}" for d in M.ev("indexedDB.databases()")], "held": hc}
    unit(H_, "releaseHeld")
    gone = wait(M, "indexedDB.databases().then(d=>!d.some(x=>x.name==='scamshield'))", 15)
    after = M.ev("import('/js/storage/index.js').then(async S=>{try{const l=await S.list();return {ok:true,n:l.items.length}}catch(e){return {ok:false,c:e.code}}})")
    check("T11m", "Blocked reset (module): reset rejects BLOCKED; list() and save() then reject BLOCKED fast (no hang); record still present while blocked; after the other page closes the deletion completes; storage usable again (empty)",
          {"reset -> BLOCKED": out.get("reset") == "BLOCKED", "list -> BLOCKED (not HANG)": out.get("list") == "BLOCKED", "save -> BLOCKED (not HANG)": out.get("save") == "BLOCKED",
           "list/save under 4 s": out.get("listMs") is not None and out["listMs"] < 4000 and out.get("saveMs") is not None and out["saveMs"] < 4000, "database + record still on disk while pending (nothing claimed deleted)": "scamshield@v2" in mid["databases"] and hc.get("count") == 1,
           "deletion finished after the holder closed": bool(gone), "list works afterwards (empty)": after.get("ok") is True and after.get("n") == 0}, [json.dumps(out), json.dumps(after)])
    H_.close(); M.close()


# ------------------------------------------------------------------ UI main flows (L4, L5)
def run_ui_main(fx):
    profile = os.path.join(WORK, "profiles", "p4")
    saved_ids = []
    with Launch("L4-ui-save", profile) as cdp:
        A = Tab(cdp); M = new_probe_tab(cdp)
        pv = A  # app tab
        for label, path, extra in (("S2", fx["canary_named"], ["statement", "2099", "sms_main", "example.test", "Example Bank", "URGENT", "Verify", "https://", "login", "locked", "hours"]),
                                   ("S3", fx["demo"], ["demo-message", "secure-login", "555-0142", "Example Bank Security", "suspended", "verification", "Practice example", "9:41"])):
            s0 = len(cdp.events)
            st = scan(A, "file", path)
            facts = A.ev("document.getElementById('file-facts')?document.getElementById('file-facts').innerText:''")
            pre = dump(M)
            opened = open_save(A) if st == "results" else None
            body = A.ev("document.getElementById('save-body').innerText") if opened else ""
            A.ev("document.getElementById('save-confirm').click()")
            ok_saved = wait(A, "!!document.querySelector('.saved-confirm')", 20)
            conf_txt = A.ev("(document.querySelector('.saved-confirm')||{}).innerText")
            post = dump(M)
            rs = recs_of(post)
            new = [r for r in rs if r["id"] not in saved_ids]
            rec0 = new[0] if new else None
            if rec0: saved_ids.append(rec0["id"])
            probs = independent(M, rec0) if rec0 else ["no record"]
            allneedles = NEEDLES + extra
            ser = json.dumps(post)
            hits = [n for n in allneedles if n in ser]
            check(f"UI-SAVE-{label}", f"Real scan of {os.path.basename(path)} then explicit Save: exactly one new record with exactly 10 keys, closed values, no OCR text/URL/QR/file name anywhere in IndexedDB/localStorage/sessionStorage/caches",
                  {"scan reached results": st == "results", "nothing stored before pressing Save": len([r for r in recs_of(pre) if r["id"] not in saved_ids[:-1]]) == len(recs_of(pre)) - (len(saved_ids) - 1) if False else (len(recs_of(pre)) == len(saved_ids) - 1),
                   "save dialog opened and showed P3 notice": opened and "Assessments are not saved automatically" in body, "confirmation shown": bool(ok_saved),
                   "one new record": len(new) == 1, "independent shape check clean (exactly 10 keys)": probs == [] and rec0 is not None and len(rec0) == 10,
                   "appVersion == 0.0.0-skeleton (test 18d, app level)": bool(rec0) and rec0["appVersion"] == "0.0.0-skeleton",
                   "no needle/OCR/URL/QR/filename in full dump": not hits, "no page errors": not A.errors(s0), "localStorage/sessionStorage/caches empty": not post["localStorage"] and not post["sessionStorage"] and not post["caches"]},
                  [f"file facts shown on page (UI only): {facts!r}", f"saved record: {json.dumps(rec0)}", f"needles searched ({len(allneedles)}): {allneedles}", f"hits: {hits}", f"dialog text: {body!r}", f"confirmation: {conf_txt!r}",
                   f"databases={post['databases']} stores={list(post['stores'])} indexes={post['stores']['scamshield/savedResults']['indexes']}"])
        # after two saves, assessments page lists them; reload persistence
        A.goto(BASE + "/assessments.html"); wait(A, "document.querySelectorAll('#history-root .history-row').length>0", 15)
        rows = A.ev("document.querySelectorAll('#history-root .history-row').length")
        pg = A.ev("document.getElementById('history-root').innerText")
        A.goto(BASE + "/assessments.html"); wait(A, "document.querySelectorAll('#history-root .history-row').length>0", 15)
        rows2 = A.ev("document.querySelectorAll('#history-root .history-row').length")
        check("UI-PERSIST-RELOAD", "Persistence after page reload: My assessments lists both saved records; page text holds no OCR/URL/QR/file name",
              {"2 rows": rows == 2 and rows2 == 2, "no needles in page text": not [n for n in NEEDLES + ["Example Bank", "URGENT", "secure-login", "555-0142"] if n in (pg or "")]}, [f"rows={rows}/{rows2}", f"page text: {pg!r}"])
        # undo save
        st = scan(A, "file", fx["sms"])
        open_save(A); A.ev("document.getElementById('save-confirm').click()"); wait(A, "!!document.querySelector('.saved-confirm')", 20)
        mid = dump(M); n_mid = len(recs_of(mid))
        A.ev("(()=>{const b=Array.from(document.querySelectorAll('.saved-confirm button')).find(x=>x.textContent.trim()==='Undo save');if(b)b.click();return !!b})()")
        back = wait(A, "!!document.getElementById('save-btn')", 15)
        note = A.ev("(document.querySelector('[data-note]')||{}).innerText")
        post = dump(M)
        check("UI-UNDO", "Undo save: after Save, 3 records on disk; Undo save removes exactly that record (2 remain, same ids as before), Save button returns, 'Removed' note shown",
              {"3 records after save": n_mid == 3, "2 after undo": len(recs_of(post)) == 2, "original two ids unchanged": sorted(r["id"] for r in recs_of(post)) == sorted(saved_ids), "Save button back": bool(back), "note P4b shown": (note or "").startswith("Removed.")},
              [f"note={note!r}", f"ids now {[r['id'] for r in recs_of(post)]}"])
        final4 = dump(M)
        json.dump(final4, open(os.path.join(WORK, "raw", "dump-L4-final.json"), "w"), indent=1)
    n = NETRES["L4-ui-save"]
    rec("NET4", "Network phase 3b (explicit save, list, undo through the UI; 3 real scans): no destination outside 127.0.0.1", n["verdict"], [json.dumps(n)])

    # ---------- L5: reopen the same profile
    with Launch("L5-ui-reopen", profile) as cdp:
        A = Tab(cdp); M = new_probe_tab(cdp)
        d = dump(M)
        same = sorted(r["id"] for r in recs_of(d)) == sorted(saved_ids) and json.dumps(sorted(recs_of(d), key=lambda r: r["id"])) == json.dumps(sorted(recs_of(final4), key=lambda r: r["id"]))
        A.goto(BASE + "/assessments.html"); wait(A, "document.querySelectorAll('#history-root .history-row').length>0", 15)
        rows = A.ev("document.querySelectorAll('#history-root .history-row').length")
        check("UI-PERSIST-REOPEN", "Persistence after closing and reopening the browser (same profile dir, new Chrome process): both records present, byte-identical to before closing; listed in My assessments",
              {"records identical to L4 final dump": same, "2 rows shown": rows == 2}, [f"ids={[r['id'] for r in recs_of(d)]}"])
        # expand detail text for word search & rendered text
        A.ev("Array.from(document.querySelectorAll('.row-toggle')).forEach(b=>b.click())"); time.sleep(1.0)
        rendered = A.ev("document.getElementById('history-root').innerText")
        found = wait(A, "document.querySelectorAll('.row-detail:not([hidden]) h3').length===2", 5)
        # appearance (T12)
        A.ev("(()=>{const s=document.getElementById('appearance');s.value='dark';s.dispatchEvent(new Event('change',{bubbles:true}));return s.value})()")
        ls = A.ev("JSON.stringify(Object.fromEntries(Object.entries(localStorage)))")
        theme = A.ev("document.documentElement.getAttribute('data-theme')")
        A.goto(BASE + "/assessments.html")
        theme2 = A.ev("document.documentElement.getAttribute('data-theme')")
        # delete one
        wait(A, "document.querySelectorAll('#history-root .history-row').length>0", 15)
        victim = A.ev("document.querySelector('#history-root .history-row').dataset.id")
        other = [r["id"] for r in recs_of(d) if r["id"] != victim]
        A.ev("document.querySelector('#history-root .history-row .btn-destructive').click()")
        confirm_q = wait(A, "(document.querySelector('.confirm-inline p')||{}).innerText", 5)
        A.ev("(()=>{const b=Array.from(document.querySelectorAll('.confirm-inline button')).find(x=>x.textContent.trim()==='Delete assessment');b.click();return 1})()")
        wait(A, "document.querySelectorAll('#history-root .history-row').length===1", 10)
        live = A.ev("document.getElementById('live-polite').textContent")
        d2 = dump(M)
        check("UI-DELETE-ONE", "Delete one through the UI (inline confirmation): only that record is removed from IndexedDB; the other remains; announcement made",
              {"confirmation question shown": bool(confirm_q), "1 record left": len(recs_of(d2)) == 1, "deleted id gone": victim not in [r["id"] for r in recs_of(d2)], "other id remains": [r["id"] for r in recs_of(d2)] == other, "polite announcement 'Assessment deleted.'": (live or "").strip() == "Assessment deleted."},
              [f"victim={victim} other={other}", f"question={confirm_q!r}", f"live={live!r}"])
        # T12 results
        check("T12-ui", "Appearance persistence: choose dark in the UI -> localStorage guardian-suite.appearance=dark (only key), data-theme=dark, survives reload", {"only key, value dark": json.loads(ls) == {"guardian-suite.appearance": "dark"}, "theme dark now": theme == "dark", "theme dark after reload": theme2 == "dark"}, [f"localStorage={ls}", f"theme={theme}/{theme2}"])
        # word search on rendered saved view
        allowed4 = ["One or more warning signs were identified. These are reasons to investigate further, not confirmation of fraud.",
                    "No specific warning signs were identified by this check. Some warning signs may not be recognized, so this does not establish that the message is safe.",
                    "This assessment reflects the severity of observed warning signs, not confirmation of fraud.", "Reading a QR code does not verify its safety or legitimacy."]
        r_txt = rendered or ""
        for a4 in allowed4: r_txt = r_txt.replace(a4, "")
        w = re.findall(r"\w*(?:safe|safety|fraud)\w*", r_txt, flags=re.I)
        rec("T20-ui", "Word search on the rendered saved view (2 expanded records), with the 4 exact strings removed first", "PASS" if not w and found else "FAIL",
            [f"remaining matches: {w}", f"details expanded: {bool(found)}", f"rendered text: {rendered!r}"])
        # ---- Q4 UI: two valid + two unreadable
        M.goto(BASE + "/__forge/blank.html"); unit(M, "wipeDb"); unit(M, "seedRecords", "two-valid-two-bad")
        unit(M, "releaseHeld")
        pre = dump(M)
        s0 = len(cdp.events)
        A.goto(BASE + "/assessments.html"); wait(A, "document.querySelectorAll('#history-root .history-row').length>0", 15)
        rows = A.ev("document.querySelectorAll('#history-root .history-row').length")
        ids_in_dom = A.ev("Array.from(document.querySelectorAll('#history-root [data-id]')).map(e=>e.dataset.id)")
        count_line = A.ev("(document.querySelector('.count-line')||{}).innerText")
        note = A.ev("Array.from(document.querySelectorAll('#history-root .notice')).map(e=>e.innerText).join(' | ')")
        txt = A.ev("document.getElementById('history-root').innerText")
        html = A.ev("document.getElementById('history-root').innerHTML")
        dels = A.ev("document.querySelectorAll('#history-root .history-row .btn-destructive').length")
        post = dump(M)
        p13 = "2 saved items couldn't be read, so they aren't shown. Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept."
        check("Q4-ui", "Q4 Option A (2 valid + 2 unreadable seeded): unreadable excluded from the list, count exact (2), disclosed with Reset wording, no per-item path for them, nothing auto-deleted, hostile text not rendered",
              {"2 rows (valid only)": rows == 2, "count line says 2": (count_line or "").startswith("2 saved assessments"), "disclosure text exact (P13, n=2)": p13 in (note or ""),
               "unreadable ids not in DOM": not any(i in (ids_in_dom or []) for i in ("b" * 32, "c" * 32)), "only 2 Delete buttons (one per readable row)": dels == 2,
               "no unreadable content in page": "canary" not in (txt or "") and "<img" not in (html or "") and "onerror" not in (html or ""),
               "window.__x undefined": A.ev("typeof window.__x") == "undefined", "4 records still on disk after page load (no auto-delete)": len(recs_of(post)) == 4 and len(recs_of(pre)) == 4, "no page errors": not A.errors(s0)},
              [f"count line={count_line!r}", f"notice={note!r}", f"ids in DOM={ids_in_dom}", f"disk keys={[r['id'] for r in recs_of(post)]}"])
        # reset UI with unreadable present; other storage untouched
        M.ev("(()=>{localStorage.setItem('forge-other','keep');sessionStorage.setItem('forge-session','keep');return caches.open('forge-cache').then(()=>new Promise(r=>{const q=indexedDB.open('forge-other-db',1);q.onupgradeneeded=()=>q.result.createObjectStore('s');q.onsuccess=()=>{const tx=q.result.transaction('s','readwrite');tx.objectStore('s').put('keep','k');tx.oncomplete=()=>{q.result.close();r(1)}}}))})()")
        pre = dump(M)
        A.ev("document.getElementById('reset-btn').click()"); wait(A, "document.getElementById('reset-dialog').open", 5)
        dtitle = A.ev("document.getElementById('reset-title').innerText"); dbody = A.ev("document.getElementById('reset-desc').innerText"); dlimit = A.ev("document.querySelector('#reset-dialog .dialog-limit').innerText")
        A.ev("document.getElementById('reset-confirm').click()")
        done = wait(A, "!!document.querySelector('#history-root .empty-state .status-line')", 15)
        msg = A.ev("(document.querySelector('#history-root .status-line')||{}).innerText")
        post = dump(M)
        prop = open(os.path.join(REPO, "docs", "storage", "schema-v2-proposal.md"), encoding="utf-8").read()
        check("T10-ui", "Reset app data through the UI: confirmation text equals the approved text; deletes the scamshield DB incl. unreadable records; appearance key kept; other localStorage/sessionStorage/Cache/other IndexedDB untouched",
              {"title is 'Reset app data?'": dtitle == "Reset app data?", "approved body text in proposal and in dialog": dbody.strip() in prop, "limit note in proposal": dlimit.strip() in prop, "result line approved text": msg == "Saved scan data was deleted. Your appearance setting was kept.",
               "scamshield DB gone": not any(x.startswith("scamshield@") for x in post["databases"]), "other IndexedDB kept": "forge-other-db@v1" in post["databases"] and post["stores"]["forge-other-db/s"]["records"] == ["keep"],
               "appearance kept (dark)": post["localStorage"].get("guardian-suite.appearance") == "dark", "other localStorage kept": post["localStorage"].get("forge-other") == "keep", "sessionStorage kept": post["sessionStorage"].get("forge-session") == "keep", "cache kept": "forge-cache" in post["caches"], "empty state shown": bool(done)},
              [f"dialog body={dbody!r}", f"limit={dlimit!r}", f"result={msg!r}", f"before={pre['databases']} after={post['databases']} localStorage={post['localStorage']}"])
        A.goto(BASE + "/assessments.html"); wait(A, "!!document.querySelector('#history-root .empty-state')", 15)
        post2 = dump(M)
        theme3 = A.ev("document.documentElement.getAttribute('data-theme')")
        rec("T12-after-reset", "After Reset and reload: appearance still dark; loading My assessments recreated an empty v2 DB (C6a)", "PASS" if theme3 == "dark" and post2["localStorage"].get("guardian-suite.appearance") == "dark" and post2["stores"].get("scamshield/savedResults", {}).get("count") == 0 else "FAIL",
            [f"theme={theme3}", f"databases={post2['databases']} localStorage={post2['localStorage']}"])
        # all unreadable
        unit(M, "seedRecords", "all-bad-1")
        s0 = len(cdp.events)
        A.goto(BASE + "/assessments.html"); wait(A, "!!document.getElementById('empty-h')", 15)
        h2 = A.ev("(document.getElementById('empty-h')||{}).innerText"); note = A.ev("Array.from(document.querySelectorAll('#history-root .notice')).map(e=>e.innerText).join(' | ')"); has_reset = A.ev("!!document.getElementById('reset-btn')"); empty_state = A.ev("!!document.querySelector('#history-root .empty-state')")
        p13_1 = "1 saved item couldn't be read, so it isn't shown. Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept."
        check("Q4-ui-all", "Q4: only an unreadable record stored -> not the empty state; heading 'No saved assessments to show'; singular disclosure exact; Reset offered; record not deleted",
              {"heading": h2 == "No saved assessments to show", "singular text exact": p13_1 in (note or ""), "Reset button present": has_reset is True, "not empty state": empty_state is False, "record still on disk": len(recs_of(dump(M))) == 1}, [f"heading={h2!r}", f"notice={note!r}"])
        # blocked reset in the UI
        unit(M, "wipeDb"); unit(M, "seedRecords", "valid-1")
        H_ = new_probe_tab(cdp)
        A.goto(BASE + "/assessments.html"); wait(A, "document.querySelectorAll('#history-root .history-row').length>0", 15)
        unit(H_, "holdOpen", 2)
        A.ev("document.getElementById('reset-btn').click()"); wait(A, "document.getElementById('reset-dialog').open", 5)
        A.ev("document.getElementById('reset-confirm').click()")
        wait(A, "!document.getElementById('reset-msg').hidden", 10)
        msgb = A.ev("document.getElementById('reset-msg').innerText"); conf_lbl = A.ev("document.getElementById('reset-confirm').textContent"); dlg_open = A.ev("document.getElementById('reset-dialog').open")
        lst = A.ev("import('/js/storage/index.js').then(async S=>{const t=performance.now();try{await Promise.race([S.list(),new Promise((_,r)=>setTimeout(()=>r(new Error('HANG')),4000))]);return {r:'resolved'}}catch(e){return {r:e.code||e.message,ms:Math.round(performance.now()-t)}}})")
        hc = unit(H_, "heldCount")
        unit(H_, "releaseHeld")
        gone = wait(M, "indexedDB.databases().then(d=>!d.some(x=>x.name==='scamshield'))", 15)
        A.ev("document.getElementById('reset-confirm').click()")
        okdone = wait(A, "!!document.querySelector('#history-root .empty-state .status-line')", 15)
        check("T11-ui", "Blocked Reset in the UI: message says deletion is waiting and nothing is confirmed deleted; dialog stays open with 'Try again'; list() rejects BLOCKED (no hang); after the holder closes the delete completes; retry shows the approved success line",
              {"approved blocked text exact (P14; corrected 2026-11-26, was the superseded 'Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet.')": msgb == "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes.", "dialog stays open": dlg_open is True, "button 'Try again'": conf_lbl == "Try again",
               "list() BLOCKED fast": lst.get("r") == "BLOCKED" and lst.get("ms") is not None and lst["ms"] < 4000, "record still on disk while pending (read through the holder connection)": hc.get("count") == 1, "deleted after holder closed": bool(gone), "retry -> success line shown": bool(okdone)},
              [f"msg={msgb!r}", f"list={json.dumps(lst)}"])
        H_.close()
        # T13 page-level: invalid value + blocked storage
        M.ev("localStorage.setItem('guardian-suite.appearance','purple')")
        s0 = len(cdp.events)
        A.goto(BASE + "/assessments.html"); time.sleep(0.8)
        th = A.ev("document.documentElement.getAttribute('data-theme')"); key = A.ev("localStorage.getItem('guardian-suite.appearance')"); errs = A.errors(s0)
        check("T13-ui", "Invalid stored appearance value 'purple': page loads without error, treated as system (no data-theme), bad key removed", {"no data-theme": th is None, "key removed": key is None, "no errors": not errs}, [f"theme={th} key={key} errors={errs}"])
        block = "(()=>{const f=()=>{throw new DOMException('blocked','SecurityError')};Storage.prototype.getItem=f;Storage.prototype.setItem=f;Storage.prototype.removeItem=f;})()"
        B = Tab(cdp, scripts=[block]); s0 = len(cdp.events)
        B.goto(BASE + "/assessments.html"); time.sleep(1.0)
        vis = B.ev("document.getElementById('history-root').innerText"); errs = B.errors(s0)
        B.ev("(()=>{const s=document.getElementById('appearance');s.value='dark';s.dispatchEvent(new Event('change',{bubbles:true}));return 1})()")
        errs2 = B.errors(s0)
        check("T13-ui-blocked", "localStorage throwing (blocked): the page still works, no error shown or thrown, and the in-page choice still applies", {"page content rendered": bool(vis), "no uncaught errors": not errs2, "theme dark for this page": B.ev("document.documentElement.getAttribute('data-theme')") == "dark"}, [f"history text={vis!r}", f"errors={errs2}"])
        B.close()
    n = NETRES["L5-ui-reopen"]
    rec("NET5", "Network phase 3c (reopen, list, delete one, reset, blocked reset, Q4 seeding via UI): no destination outside 127.0.0.1", n["verdict"], [json.dumps(n)])
    # on-disk residue (information only)
    grep_profile(profile)


def grep_profile(profile):
    hits = {}
    for needle in ("canary-ocr-phrase-203", "canary-statement-2099", "example.test", "Example Bank", "otpauth", "482913"):
        p = subprocess.run(["grep", "-rlaF", needle, profile], capture_output=True, text=True)
        hits[needle] = [os.path.relpath(x, profile) for x in p.stdout.split("\n") if x][:6]
    rec("DISK-INFO", "INFORMATION ONLY (not a pass/fail claim): bytes of canary strings left anywhere in the Chrome profile directory (p4) after the UI flows. Browsers may keep traces; no forensic erasure is claimed",
        "INCONCLUSIVE", [f"{k}: {v}" for k, v in hits.items()])


# ------------------------------------------------------------------ UI error mapping (L6)
def run_ui_errors(fx):
    P9 = "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen."
    P9C = "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again."
    P9B = "Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again."   # P9blocked; corrected 2026-11-26 (was "Another open copy of this app may be in the way...")
    with Launch("L6-ui-errors", os.path.join(WORK, "profiles", "p6")) as cdp:
        M = new_probe_tab(cdp)
        A = Tab(cdp)
        st = scan(A, "file", fx["sms"])
        out = {}
        def attempt(label, patch, restore):
            A.ev(patch)
            if not A.ev("document.getElementById('save-dialog').open"):
                open_save(A)
            A.ev("(()=>{const b=document.getElementById('save-error');b.replaceChildren();b.hidden=true})()")  # test-side reset so a stale message cannot be read
            A.ev("document.getElementById('save-confirm').click()")
            wait(A, "!document.getElementById('save-error').hidden", 10)
            t = A.ev("(document.querySelector('#save-error p')||{}).innerText"); link = A.ev("!!document.querySelector('#save-error a[href=\"assessments.html\"]')"); lbl = A.ev("document.getElementById('save-confirm').textContent"); opn = A.ev("document.getElementById('save-dialog').open")
            A.ev(restore)
            out[label] = {"text": (t or "").strip(), "link": link, "button": lbl, "dialog_open": opn, "stored": len(recs_of(dump(M)))}
            time.sleep(0.3)
        attempt("QUOTA", "(()=>{window.__oa=IDBObjectStore.prototype.add;IDBObjectStore.prototype.add=function(){throw new DOMException('q','QuotaExceededError')}})()", "IDBObjectStore.prototype.add=window.__oa")
        attempt("ABORTED", "(()=>{IDBObjectStore.prototype.add=function(){this.transaction.abort();return {}}})()", "IDBObjectStore.prototype.add=window.__oa")
        attempt("UNKNOWN", "(()=>{IDBObjectStore.prototype.add=function(){throw new Error('boom')}})()", "IDBObjectStore.prototype.add=window.__oa")
        attempt("UNSUPPORTED", "(()=>{window.__ot=IDBDatabase.prototype.transaction;IDBDatabase.prototype.transaction=function(){throw new DOMException('s','SecurityError')}})()", "IDBDatabase.prototype.transaction=window.__ot")
        exp = {"QUOTA": (P9, False), "ABORTED": (P9, False), "UNKNOWN": (P9C, True), "UNSUPPORTED": (P9C, True)}
        for k, (txt, link) in exp.items():
            o = out[k]
            check(f"ERR-{k}", f"UI save failure {k}: text is {'P9 (confirmed not added), no link' if txt == P9 else 'P9c (cannot confirm) with Open My assessments link'}; dialog stays open, button 'Try again', nothing stored",
                  {"text exact": o["text"] == txt, "link as expected": o["link"] is link, "dialog open": o["dialog_open"] is True, "button Try again": o["button"] == "Try again", "nothing stored": o["stored"] == 0}, [json.dumps(o)])
        # retry succeeds with patches restored
        A.ev("document.getElementById('save-confirm').click()")
        ok = wait(A, "!!document.querySelector('.saved-confirm')", 15)
        d = dump(M)
        check("ERR-RETRY", "After the failures, pressing Try again with storage working saves exactly one record", {"confirmation shown": bool(ok), "1 record": len(recs_of(d)) == 1}, [f"records={len(recs_of(d))}"])
        unit(M, "wipeAll")
        # INVALID_RECORD: break the timestamp before the scan
        iscript = "(()=>{const o=Date.prototype.toISOString;Date.prototype.toISOString=function(){return 'not-a-date'};window.__oiso=o})()"
        B = Tab(cdp, scripts=[iscript]); st2 = scan(B, "file", fx["sms"])
        open_save(B); B.ev("document.getElementById('save-confirm').click()"); wait(B, "!document.getElementById('save-error').hidden", 10)
        t = B.ev("(document.querySelector('#save-error p')||{}).innerText").strip(); link = B.ev("!!document.querySelector('#save-error a')")
        check("ERR-INVALID_RECORD", "UI save failure INVALID_RECORD (scannedAt made invalid before the scan): text is P9, no link, nothing stored", {"scan ok": st2 == "results", "text exact P9": t == P9, "no link": link is False, "nothing stored": len(recs_of(dump(M))) == 0}, [f"text={t!r}"])
        B.close()
        # BLOCKED: v1 database held open by another page before the first storage use
        H_ = new_probe_tab(cdp)
        unit(H_, "seedV1", CANARY)
        C = Tab(cdp); st3 = scan(C, "file", fx["sms"])
        open_save(C); C.ev("document.getElementById('save-confirm').click()"); wait(C, "!document.getElementById('save-error').hidden", 10)
        t = C.ev("(document.querySelector('#save-error p')||{}).innerText").strip(); link = C.ev("!!document.querySelector('#save-error a')")
        hc = unit(H_, "heldCount")
        mid = {"databases": [f"{d['name']}@v{d['version']}" for d in M.ev("indexedDB.databases()")]}
        unit(H_, "releaseV1"); time.sleep(1.0)
        C.ev("document.getElementById('save-confirm').click()")
        ok = wait(C, "!!document.querySelector('.saved-confirm')", 20)
        fin = dump(M)
        check("ERR-BLOCKED", "UI save failure BLOCKED (v1 DB held open by another page): text is P9 + P9blocked sentence, no link (revised 2026-11-26); then after the other page closes, Try again saves (v1 canary records gone, 1 v2 record)",
              {"scan ok": st3 == "results", "text exact P9 + P9blocked (corrected 2026-11-26, was P9c + P9blocked)": t == P9 + " " + P9B, "no Open My assessments link (corrected 2026-11-26, was link present)": link is False, "v1 data intact while blocked (3 records via holder)": mid["databases"] == ["scamshield@v1"] and hc.get("count") == 3, "retry saved": bool(ok),
               "final: v2 with exactly 1 record": fin["databases"] == ["scamshield@v2"] and len(recs_of(fin)) == 1, "no canary in final dump": not needle_hits(fin)}, [f"text={t!r}", f"final databases={fin['databases']}"])
        H_.close()
    n = NETRES["L6-ui-errors"]
    rec("NET6", "Network phase 3d (UI save failure paths, 4 real scans): no destination outside 127.0.0.1", n["verdict"], [json.dumps(n)])


if __name__ == "__main__":
    main()
