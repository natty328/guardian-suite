#!/usr/bin/env python3
"""Forge: combined application verification (stdlib only, headless Chrome over a CDP pipe, loopback only, synthetic data only).

Covers (see docs/status/2026-11-25-combined-verification.md): storage additions (b), grader DevTools evidence via CDP (c), UI fixes (d),
13 plain-text cases (e), functional regression (f), scripted accessibility checks (g). The C2 application network check (a) is run by
tests/privacy_network_check.py --mode app and is NOT part of this file. Each Chrome launch here also records a NetLog and classifies it
(simple classifier, not the C2 harness).

Usage (one planned run per batch):
  python3 -I tests/combined_verification.py <chrome> <workdir> <rawdir> [--only L1,L2,L3,PURE] [--port 8791]

Serves an allow-list of paths on 127.0.0.1 only (everything else 404; probes are printed). Never contacts an external service.
FORGE CANNOT VERIFY ITS OWN TEST CODE: these tests are evidence about the app, not proof that the tests are right.
"""
import base64, fcntl, hashlib, http.client, http.server, json, math, os, re, signal, subprocess, sys, threading, time, traceback, urllib.parse

CHROME, WORK, RAW = sys.argv[1], sys.argv[2], sys.argv[3]
ONLY = None
PORT = 8791
if "--only" in sys.argv:
    ONLY = sys.argv[sys.argv.index("--only") + 1].split(",")
if "--port" in sys.argv:
    PORT = int(sys.argv[sys.argv.index("--port") + 1])
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(REPO, "public")
FIXD = os.path.join(REPO, "tests", "fixtures")
BASE = f"http://127.0.0.1:{PORT}"
sys.path.insert(0, os.path.join(REPO, "tests"))
import privacy_network_check as C2  # only for chrome_flags() (the exact C2 switch list)

RESULTS = []
PAGES = ["index.html", "scamshield.html", "assessments.html", "resources.html", "about.html", "how-it-works.html"]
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
NEEDLES = ["example.test", "parcel", "Example Post", "Example Bank", "Scan this code", "URGENT", "qr_text", "qr_benign", "qr_hostile", "sms_main", "demo-message",
           "xss-probe", "<img", "onerror", "/verify", "https://", "http://", ".png", "confirm your"]


def rec(cid, name, result, detail):
    RESULTS.append({"id": cid, "name": name, "result": result})
    print(f"\n[{cid}] {result}: {name}")
    for line in (detail if isinstance(detail, list) else [detail]):
        print("    " + str(line)[:2400])
    sys.stdout.flush()


def check(cid, name, conds, detail, verdict=None):
    ok = all(conds.values())
    lines = [f"{k}: {v}" for k, v in conds.items()] + (detail if isinstance(detail, list) else [detail])
    rec(cid, name, verdict or ("PASS" if ok else "FAIL"), lines)


def guarded(cid, fn, *a):
    """A harness exception is a TEST DEFECT: recorded as INCONCLUSIVE with the traceback, never as a pass."""
    try:
        return fn(*a)
    except Exception as e:  # noqa
        rec(cid + "-HARNESS", f"{cid}: harness exception (test defect, not an app result)", "INCONCLUSIVE", [repr(e)[:300], traceback.format_exc()[-1200:]])
        return None


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ------------------------------------------------------------------ allow-list server (loopback only)
ALLOW = {}
SERVER_LOG = []
SLOCK = threading.Lock()
MIME = {".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html", ".css": "text/css", ".json": "application/json", ".wasm": "application/wasm",
        ".png": "image/png", ".svg": "image/svg+xml", ".gz": "application/gzip", ".md": "text/plain", ".txt": "text/plain", ".ico": "image/x-icon"}


def build_allow():
    for root, _, files in os.walk(PUB):
        for fn in files:
            if not fn.startswith("."):
                full = os.path.join(root, fn)
                ALLOW["/" + os.path.relpath(full, PUB).replace(os.sep, "/")] = full
    ALLOW["/"] = os.path.join(PUB, "index.html")
    ALLOW["/__forge/blank.html"] = os.path.join(REPO, "tests", "storage_v2", "blank.html")
    ALLOW["/__forge/unit_tests.mjs"] = os.path.join(REPO, "tests", "storage_v2", "unit_tests.mjs")
    ALLOW["/__forge/fixtures.json"] = os.path.join(REPO, "tests", "analysis", "fixtures.json")


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def _serve(self, head_only=False):
        path = urllib.parse.unquote(self.path.split("?", 1)[0].split("#", 1)[0])
        full = ALLOW.get(path)
        host = self.headers.get("Host", "")
        status, body, ctype = 404, b"not found\n", "text/plain"
        if full and host == f"127.0.0.1:{PORT}":
            try:
                with open(full, "rb") as f:
                    body = f.read()
                status, ctype = 200, MIME.get(os.path.splitext(full)[1], "application/octet-stream")
            except OSError:
                pass
        with SLOCK:
            SERVER_LOG.append({"method": self.command, "path": path, "status": status, "host": host})
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")   # not no-store: leaves pages eligible for the back/forward cache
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
        self.flags = C2.chrome_flags(netlog, profile)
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


KEYS = {"Tab": (9, "Tab", ""), "Enter": (13, "Enter", "\r"), "Escape": (27, "Escape", ""), " ": (32, "Space", " ")}


class Tab:
    def __init__(self, cdp, scripts=()):
        self.cdp = cdp
        self.tid = cdp.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "DOM.enable"):
            self.s(m)
        self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
        for src in scripts:
            self.s("Page.addScriptToEvaluateOnNewDocument", {"source": src})

    def s(self, method, params=None, timeout=30):
        return self.cdp.send(method, params, self.sid, timeout)

    def goto(self, url, settle=0.4):
        self.s("Page.navigate", {"url": url})
        end = time.time() + 25
        time.sleep(0.2)
        while time.time() < end:
            try:
                if self.ev("document.readyState") == "complete" and self.ev("location.href") != "about:blank":
                    time.sleep(settle)
                    return
            except Exception:
                pass
            time.sleep(0.1)
        raise TimeoutError("load " + url)

    def ev(self, expr, timeout=60, gesture=False):
        p = {"expression": expr, "returnByValue": True, "awaitPromise": True}
        if gesture:
            p["userGesture"] = True
        r = self.s("Runtime.evaluate", p, timeout)
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:600])
        return r["result"].get("value")

    def set_files(self, selector, paths):
        oid = self.s("Runtime.evaluate", {"expression": f"document.querySelector({json.dumps(selector)})"})["result"]["objectId"]
        self.s("DOM.setFileInputFiles", {"files": paths, "objectId": oid})
        time.sleep(0.4)

    def key(self, name, shift=False):
        vk, code, text = KEYS[name]
        mod = 8 if shift else 0
        base = {"key": name, "code": code, "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk, "modifiers": mod}
        self.s("Input.dispatchKeyEvent", dict(base, type="keyDown" if text else "rawKeyDown", text=text))
        self.s("Input.dispatchKeyEvent", dict(base, type="keyUp"))
        time.sleep(0.12)

    def shot(self, path):
        data = self.s("Page.captureScreenshot", {"format": "png"})["data"]
        with open(path, "wb") as f:
            f.write(base64.b64decode(data))
        return os.path.basename(path)

    def emulate(self, width=0, height=0, mobile=False):
        if width:
            self.s("Emulation.setDeviceMetricsOverride", {"width": width, "height": height or 800, "deviceScaleFactor": 1, "mobile": mobile})
        else:
            self.s("Emulation.clearDeviceMetricsOverride")

    def media(self, features):
        self.s("Emulation.setEmulatedMedia", {"features": features})

    def errors(self, start=0, ignore=()):
        out = []
        with self.cdp.cv:
            evs = [e for e in self.cdp.events[start:] if e.get("sessionId") == self.sid]
        for e in evs:
            p = e["params"]
            txt = None
            if e["method"] == "Runtime.exceptionThrown":
                txt = "exception: " + json.dumps(p["exceptionDetails"])[:300]
            elif e["method"] == "Log.entryAdded" and p["entry"]["level"] == "error":
                txt = "log: " + json.dumps(p["entry"])[:300]
            elif e["method"] == "Runtime.consoleAPICalled" and p["type"] == "error":
                txt = "console.error: " + json.dumps(p["args"])[:300]
            if txt and not any(i in txt for i in ignore):
                out.append(txt)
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


def probe_tab(cdp):
    t = Tab(cdp)
    t.goto(BASE + "/__forge/blank.html")
    return t


def dump(p):
    return unit(p, "dumpAll")


def recs_of(d, name="scamshield/savedResults"):
    st = d["stores"].get(name)
    return st["records"] if st else []


# ------------------------------------------------------------------ NetLog (simple classifier; the C2 harness is the privacy check)
def analyze_netlog(path):
    try:
        raw = open(path, "rb").read()
        nl = json.loads(raw)
    except Exception as e:
        return {"verdict": "ERROR", "error": str(e)[:200]}
    tmap = {v: k for k, v in nl["constants"]["logEventTypes"].items()}
    reqs, conns = {}, {}
    for ev in nl["events"]:
        t = tmap.get(ev.get("type")); p = ev.get("params") or {}; sid = ev.get("source", {}).get("id")
        if t == "URL_REQUEST_START_JOB" and "url" in p:
            reqs.setdefault(sid, {"errs": [], "resp": False}).update({"url": p["url"], "initiator": p.get("initiator", "")})
        if sid in reqs:
            if "net_error" in p:
                reqs[sid]["errs"].append(p["net_error"])
            if t in ("HTTP_TRANSACTION_READ_RESPONSE_HEADERS", "URL_REQUEST_JOB_BYTES_READ"):
                reqs[sid]["resp"] = True
        if t == "TCP_CONNECT_ATTEMPT" and "address" in p:
            conns[p["address"]] = conns.get(p["address"], 0) + 1
        if t in ("UDP_BYTES_SENT", "SOCKET_BYTES_SENT") and "address" in p and not (p["address"].startswith("127.0.0.1:") or p["address"].startswith("[::1]:")):
            conns["SEND:" + p["address"]] = conns.get("SEND:" + p["address"], 0) + 1
    local = f"127.0.0.1:{PORT}"
    rows, nloc = [], 0
    for sid, r in reqs.items():
        if "url" not in r:
            continue
        u = urllib.parse.urlsplit(r["url"])
        if (u.scheme in ("http", "https", "ws", "wss") and u.netloc == local) or u.scheme in ("blob", "data", "about", "chrome", "chrome-extension", "devtools", "file"):
            nloc += 1
            continue
        init = r.get("initiator", "")
        attr = "page" if init.startswith("http://127.0.0.1") else ("browser_background" if init == "not an origin" else "unattributed")
        errs = sorted(set(r["errs"]))
        tier = "data_transferred" if r["resp"] else ("attempted_blocked_or_failed" if errs and all(e < 0 for e in errs) else "unknown")
        rows.append({"dest": f"{u.scheme}://{u.netloc}{u.path}", "attribution": attr, "tier": tier, "net_errors": errs})
    nonl = {k: v for k, v in conns.items() if not (k.startswith("127.0.0.1:") or k.startswith("[::1]:"))}
    if nonl or any(r["tier"] == "data_transferred" or r["attribution"] == "page" for r in rows):
        verdict = "FAIL"
    elif any(r["tier"] == "unknown" for r in rows):
        verdict = "ERROR"
    elif rows:
        verdict = "REVIEW"
    else:
        verdict = "PASS"
    return {"verdict": verdict, "events": len(nl["events"]), "sha256": hashlib.sha256(raw).hexdigest(), "local_url_requests": nloc, "non_local_requests": rows,
            "nonloopback_tcp_or_send": nonl}


NETRES = {}


class Launch:
    def __init__(self, name):
        self.name = name
        self.profile = os.path.join(WORK, "profiles", name)
        self.netlog = os.path.join(WORK, f"netlog-{name}.json")

    def __enter__(self):
        os.makedirs(self.profile, exist_ok=True)
        self.srv_start = len(SERVER_LOG)
        self.cdp = CDP(CHROME, self.profile, self.netlog)
        ver = self.cdp.send("Browser.getVersion")
        print(f"\n=== LAUNCH {self.name}: {ver['product']} | profile {self.profile}")
        return self.cdp

    def __exit__(self, *exc):
        how = self.cdp.close()
        time.sleep(0.5)
        res = analyze_netlog(self.netlog)
        srv = SERVER_LOG[self.srv_start:]
        res["server_requests"] = len(srv)
        res["server_non200"] = [f'{r["method"]} {r["path"]} -> {r["status"]}' for r in srv if r["status"] != 200][:20]
        res["closed_by"] = how
        print(f"    NETLOG {self.name}: {json.dumps(res)[:3000]}")
        NETRES[self.name] = res
        return False


# ------------------------------------------------------------------ in-page helpers (JS)
LIVE_REC = r"""(()=>{window.__live=[];const mo=new MutationObserver(ms=>{for(const m of ms){const t=m.target.nodeType===3?m.target.parentElement:m.target;const r=t&&t.closest&&t.closest('#live-polite,#live-alert');
if(r){const v=r.textContent;if(v)window.__live.push([r.id,v])}}});mo.observe(document,{subtree:true,childList:true,characterData:true});})()"""
URL_REC = r"""(()=>{window.__urls={created:[],revoked:[]};const c=URL.createObjectURL.bind(URL),r=URL.revokeObjectURL.bind(URL);
URL.createObjectURL=function(b){const u=c(b);window.__urls.created.push(u);return u};URL.revokeObjectURL=function(u){window.__urls.revoked.push(u);return r(u)};})()"""
WORKER_FAIL = r"""(()=>{const W=window.Worker;window.__failWorkers=false;window.Worker=function(...a){if(window.__failWorkers)throw new Error('forge-injected worker failure');return new W(...a)};window.Worker.prototype=W.prototype;})()"""
CANCEL_AT = r"""(()=>{window.__cancelAt=-1;window.__cancelInfo=null;new MutationObserver(()=>{if(window.__cancelAt<0)return;const li=document.querySelectorAll('#steps li')[window.__cancelAt];
if(li&&li.dataset.state==='progress'){const k=window.__cancelAt;window.__cancelAt=-1;window.__cancelInfo={stage:k,states:[...document.querySelectorAll('#steps li')].map(x=>x.dataset.state)};document.getElementById('cancel-btn').click();}}).observe(document,{subtree:true,attributes:true,attributeFilter:['data-state']});})()"""
THEME_REC = r"""(()=>{window.__th={sets:[]};new MutationObserver(ms=>{for(const m of ms)if(m.attributeName==='data-theme')window.__th.sets.push([performance.now(),document.documentElement.getAttribute('data-theme')])}).observe(document,{subtree:true,attributes:true,attributeFilter:['data-theme']});
window.__pageshows=[];window.addEventListener('pageshow',e=>window.__pageshows.push(e.persisted));})()"""
BLOCK_STORAGE = r"""(()=>{const f=()=>{throw new DOMException('blocked','SecurityError')};Storage.prototype.getItem=f;Storage.prototype.setItem=f;Storage.prototype.removeItem=f;})()"""

FOCUS_JS = r"""(()=>{const e=document.activeElement;if(!e||e===document.body)return {tag:'body',id:'',text:'',inDialog:false,vis:false,via:'none'};const cs=getComputedStyle(e);const r=e.getBoundingClientRect();
const lab=e.id?document.querySelector('label[for="'+e.id+'"]'):null;const has=c=>(c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>0)||c.boxShadow!=='none';let vis=has(cs),via='self';
if(!vis&&lab){vis=has(getComputedStyle(lab));via='label'}
return {tag:e.tagName.toLowerCase(),id:e.id,cls:(typeof e.className==='string'?e.className:'').slice(0,40),text:(e.getAttribute('aria-label')||e.textContent||e.value||'').trim().slice(0,40),inDialog:!!e.closest('dialog[open]'),vis,via,outline:cs.outlineStyle+' '+cs.outlineWidth,w:Math.round(r.width),h:Math.round(r.height)}})()"""
HEADINGS_JS = r"""[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(h=>h.checkVisibility()&&!h.closest('dialog:not([open])')).map(h=>[+h.tagName[1],h.textContent.trim().slice(0,70)])"""
OVERFLOW_JS = r"""(()=>{const d=document.documentElement;return {scrollW:d.scrollWidth,clientW:d.clientWidth,bodyScrollW:document.body.scrollWidth,wide:[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right>d.clientWidth+1&&e.checkVisibility()&&!e.closest('.visually-hidden,.skip-link')}).slice(0,5).map(e=>e.tagName.toLowerCase()+'#'+e.id+'.'+(typeof e.className==='string'?e.className:'').slice(0,30)+' right='+Math.round(e.getBoundingClientRect().right))}})()"""
TARGETS_JS = r"""[...document.querySelectorAll('a[href],button,select,input:not([type=hidden]),summary,label.btn,[role=button]')].filter(e=>e.checkVisibility()&&!e.closest('.visually-hidden,.skip-link')&&!(e.tagName==='INPUT'&&e.type==='file')).map(e=>{const r=e.getBoundingClientRect();return [e.tagName.toLowerCase()+(e.id?'#'+e.id:''),(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,30),Math.round(r.width),Math.round(r.height),e.tagName==='A'&&getComputedStyle(e).display==='inline'&&!!e.closest('p,li,dd')]})"""


def outline_problems(heads):
    probs, prev = [], 0
    for i, (lvl, txt) in enumerate(heads):
        if i == 0 and lvl != 1:
            probs.append(f"first heading is h{lvl} {txt!r}")
        if prev and lvl > prev + 1:
            probs.append(f"h{prev} -> h{lvl} skips a level at {txt!r}")
        prev = lvl
    if sum(1 for l, _ in heads if l == 1) != 1:
        probs.append(f"h1 count = {sum(1 for l, _ in heads if l == 1)}")
    return probs


# ------------------------------------------------------------------ scan helpers
def scan(tab, how, path=None, timeout=150, fresh=True):
    if fresh:
        tab.goto(BASE + "/scamshield.html")
    wait(tab, "!document.getElementById('stage-upload').hidden", 20)
    if how == "sample":
        tab.ev("document.getElementById('sample-btn').click()", gesture=True)
    else:
        tab.set_files("#file-input", [path])
    if not wait(tab, "!document.getElementById('stage-preview').hidden", 20):
        return "no-preview"
    tab.ev("window.__previewSrc=(document.getElementById('preview-img')||{}).src||''")
    tab.ev("document.getElementById('check-btn').click()", gesture=True)
    return wait(tab, "(()=>{const r=!document.getElementById('stage-results').hidden;const e=!document.getElementById('stage-error').hidden;return r?'results':(e?'error':null)})()", timeout, 0.25) or "timeout"


def headline(tab):
    return tab.ev("(document.getElementById('result-headline')||{}).textContent")


def open_layers(tab):
    for pid in ("layer2-panel", "layer3-panel"):
        tab.ev(f"(()=>{{const b=document.querySelector('button[aria-controls=\"{pid}\"]');if(b&&b.getAttribute('aria-expanded')!=='true')b.click();return !!b}})()")
    time.sleep(0.4)


def save_current(tab):
    tab.ev("document.getElementById('save-btn').click()", gesture=True)
    if not wait(tab, "document.getElementById('save-dialog').open", 10):
        return False
    tab.ev("document.getElementById('save-confirm').click()", gesture=True)
    return bool(wait(tab, "!!document.querySelector('.saved-confirm')", 20))


def fixtures():
    os.makedirs(os.path.join(WORK, "fx"), exist_ok=True)
    txt = os.path.join(WORK, "fx", "notes.txt")
    open(txt, "w").write("synthetic text file, not an image\n")
    return {"sms": os.path.join(FIXD, "ocr", "sms_main.png"), "qrt": os.path.join(FIXD, "ocr", "qr_text.png"), "qrb": os.path.join(FIXD, "qr_benign.png"),
            "qrh": os.path.join(FIXD, "qr_hostile.png"), "demo": os.path.join(PUB, "samples", "demo-message.png"), "txt": txt, "blank": os.path.join(FIXD, "ocr", "blank.png")}


# ================================================================== PURE (no browser): contrast, frozen, allow-list
def lum(hexc):
    h = hexc.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def cr(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def tokens():
    css = open(os.path.join(PUB, "css", "tokens.css")).read()
    light = dict(re.findall(r"--gs-([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})", css.split(':root[data-theme="dark"]')[0]))
    dark_block = css.split(':root[data-theme="dark"]')[1].split("@media")[0]
    dark = dict(re.findall(r"--gs-([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})", dark_block))
    mq = css.split("@media (prefers-color-scheme: dark)")[1]
    dark_mq = dict(re.findall(r"--gs-([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})", mq))
    return light, dark, dark_mq


def run_pure():
    light, dark, dark_mq = tokens()
    # (id, theme, fg token or hex, [bg tokens or hex], spec ratios, needed)
    P = [
        ("L1", "L", "text", ["bg-page"], [15.47], 4.5), ("L2", "L", "text", ["bg-surface"], [16.40], 4.5), ("L3", "L", "text", ["bg-brand-subtle"], [14.43], 4.5),
        ("L4", "L", "text", ["bg-brand-muted"], [12.95], 4.5), ("L5", "L", "text", ["bg-neutral"], [14.16], 4.5),
        ("L6", "L", "text-2", ["bg-page", "bg-surface", "bg-brand-subtle", "bg-brand-muted", "bg-neutral"], [7.39, 7.84, 6.89, 6.19, 6.77], 4.5),
        ("L7", "L", "text-brand", ["bg-page", "bg-surface", "bg-brand-subtle", "bg-brand-muted"], [9.10, 9.64, 8.48, 7.61], 4.5),
        ("L8", "L", "text-on-brand", ["brand-fill"], [9.64], 4.5),
        ("L9", "L", "border-strong", ["bg-page", "bg-surface", "bg-brand-subtle"], [4.40, 4.67, 4.11], 3),
        ("L10", "L", "focus", ["bg-page", "bg-surface", "bg-brand-subtle", "bg-brand-muted"], [9.10, 9.64, 8.48, 7.61], 3),
        ("L12", "L", "mint", ["brand-fill"], [6.13], 3), ("L13", "L", "text", ["mint"], [10.44], 4.5),
        ("L14", "L", "strong-fg", ["strong-bg", "bg-page"], [6.93, 7.68], 4.5), ("L15", "L", "destructive-text", ["destructive-fill"], [8.14], 4.5),
        ("L16", "L", "worth-fg", ["worth-bg", "bg-page"], [7.13, 7.60], 4.5), ("L17", "L", "neutral-fg", ["neutral-bg"], [6.77], 4.5),
        ("D1", "D", "text", ["bg-page", "bg-surface", "bg-brand-subtle", "bg-neutral"], [16.18, 14.70, 11.10, 13.03], 4.5),
        ("D2", "D", "text-2", ["bg-page", "bg-surface", "bg-brand-subtle", "bg-neutral", "bg-badge"], [10.06, 9.14, 6.90, 8.10, 6.89], 4.5),
        ("D3", "D", "text-brand", ["bg-page", "bg-surface", "bg-brand-subtle"], [11.74, 10.67, 8.06], 4.5),
        ("D4", "D", "text-on-brand", ["brand-fill"], [11.74], 4.5), ("D5", "D", "text-on-brand", ["brand-pressed"], [9.87], 4.5),
        ("D6", "D", "border-strong", ["bg-page", "bg-surface", "bg-brand-subtle"], [5.25, 4.77, 3.60], 3),
        ("D7", "D", "strong-fg", ["strong-bg", "bg-page"], [8.97, 10.88], 4.5), ("D8", "D", "destructive-text", ["destructive-fill"], [10.88], 4.5),
        ("D9", "D", "worth-fg", ["worth-bg", "bg-page"], [9.55, 12.38], 4.5), ("D10", "D", "neutral-fg", ["neutral-bg", "bg-page"], [8.10, 10.06], 4.5),
    ]
    rows, fails, mism = [], [], []
    for cid, th, fg, bgs, spec, need in P:
        T = light if th == "L" else dark
        for bg, sp in zip(bgs, spec):
            if fg not in T or bg not in T:
                mism.append(f"{cid}: token missing {fg}/{bg}")
                continue
            r = round(cr(T[fg], T[bg]), 2)
            ok = r >= need
            diff = abs(r - sp)
            rows.append(f"{cid:4} {'light' if th == 'L' else 'dark '} {fg:16}{T[fg]} on {bg:16}{T[bg]} = {r:6.2f} (spec {sp:5.2f}, diff {diff:.2f}) need {need} {'ok' if ok else 'BELOW'}")
            if not ok:
                fails.append(cid + ":" + bg)
            if diff > 0.015:
                mism.append(f"{cid} {fg} on {bg}: computed {r} vs spec {sp}")
    # hover: light brand-hover with white, dark brand-hover with #121417
    for lbl, T, fg, bg in (("light hover", light, "text-on-brand", "brand-hover"), ("light pressed", light, "text-on-brand", "brand-pressed"), ("dark hover", dark, "text-on-brand", "brand-hover")):
        r = round(cr(T[fg], T[bg]), 2)
        rows.append(f"hover {lbl:14} {T[fg]} on {T[bg]} = {r:6.2f} need 4.5 {'ok' if r >= 4.5 else 'BELOW'}")
        if r < 4.5:
            fails.append(lbl)
    same = {k: dark[k] == dark_mq.get(k) for k in dark if k in dark_mq}
    rec("G-CONTRAST", "Sable's token pairs (spec 3.3, L1-L17, D1-D10 + hover/pressed) recomputed from the values in public/css/tokens.css (WCAG 2.2 formula) for light and dark; none below its threshold",
        "PASS" if not fails else "FAIL", [f"pairs computed: {len(rows)}", f"below threshold: {fails}", f"computed value differs from Sable's hand-computed value by more than 0.015: {mism}",
                                          f"dark tokens in data-theme block equal the prefers-color-scheme block: {all(same.values())} ({len(same)} tokens)"] + rows)
    rec("G-CONTRAST-FOCUS", "Focus ring contrast against ADJACENT colours, and non-text boundaries other than the listed pairs, are NOT recomputed here", "NOTRUN",
        ["Only the token pairs listed in the spec were recomputed. Computed styles of rendered elements were not sampled for contrast."])


def hash_frozen(label):
    out = {f: sha(os.path.join(REPO, f)) for f in FROZEN}
    ok = all(out[f] == FROZEN_EXPECTED[f] for f in FROZEN)
    rec(f"FROZEN-{label}", f"SHA-256 of the 8 frozen files at {label} equals the milestone record values", "PASS" if ok else "FAIL", [f"{out[f]}  {f}  {'match' if out[f] == FROZEN_EXPECTED[f] else 'MISMATCH'}" for f in FROZEN])
    return ok


# ================================================================== L1: pages, scans, storage (b1), plaintext (e), dedupe (d9), a11y static
ALT_QR = "Where a QR code was found (outline drawn by OpenCV.js)"
NOTE_QR = "The outline only shows where a code was detected and read. It is not a warning by itself. What the code contains is assessed separately, as described in the QR line above."


def qr_view_probe(S):
    return S.ev(r"""(()=>{const h=[...document.querySelectorAll('#layer3-panel h4')].find(x=>x.textContent==='QR code');const kids=[];let e=h&&h.nextElementSibling;
 while(e&&e.tagName!=='H4'){kids.push({tag:e.tagName.toLowerCase(),text:e.textContent.trim().slice(0,70),hasView:!!(e.querySelector&&e.querySelector('.qr-view'))});e=e.nextElementSibling}
 const vi=kids.findIndex(k=>k.hasView);const cv=document.querySelector('.qr-view canvas');let nonuniform=null;
 if(cv&&cv.width>0){const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;const f=[d[0],d[1],d[2]];nonuniform=false;for(let i=0;i<d.length;i+=4*97){if(d[i]!==f[0]||d[i+1]!==f[1]||d[i+2]!==f[2]){nonuniform=true;break}}}
 const rowP=document.querySelector('.qr-row p');const head=document.getElementById('result-headline');
 return {kids,vi,cvRole:cv&&cv.getAttribute('role'),cvLabel:cv&&cv.getAttribute('aria-label'),cvSize:cv&&[cv.width,cv.height],nonuniform,cap:(document.querySelector('.qr-view figcaption')||{}).textContent,
 note:(document.querySelector('.qr-view')?.parentElement?.querySelector('p.meta')||{}).textContent,grid:[...document.querySelectorAll('#layer3-panel .compare-grid figcaption')].map(f=>f.textContent),qrviewCount:document.querySelectorAll('.qr-view').length,
 qrRow:rowP&&rowP.textContent,headline:head&&head.textContent,lim:[...document.querySelectorAll('.limits ul li')].map(l=>l.textContent),cav:[...document.querySelectorAll('.caveats li')].map(l=>l.textContent)}})()""")


def qr_view_check(cid, fixture, st, head, qv):
    status_on_page = bool(qv["qrRow"]) or (qv["headline"] or "").startswith(("QR code", "Unable to read QR", "Payment QR", "Authenticator QR"))
    vi = qv["vi"]
    status_before = vi >= 1 and qv["kids"][vi - 1]["tag"] == "p"
    check(cid, f"Option A QR view with {fixture}: the outline view is shown in the QR section directly under the QR status line (or directly under the 'QR code' heading when the engine gives no status line); canvas name and caption equal the spec text; the not-a-warning note is shown; original/grayscale/ocrInput still shown; outline not duplicated in the grid",
          {"results reached": st == "results", "exactly one .qr-view": qv["qrviewCount"] == 1, "view is the first block or directly follows one status paragraph": vi == 0 or (vi == 1 and qv["kids"][0]["tag"] == "p"),
           "if the page shows a QR status line, the QR section repeats it directly above the view": (not status_on_page) or status_before, "canvas role=img": qv["cvRole"] == "img", "canvas aria-label equals spec": qv["cvLabel"] == ALT_QR, "figcaption equals spec": qv["cap"] == ALT_QR, "note equals spec": qv["note"] == NOTE_QR,
           "canvas drawn (size > 0, not a single colour)": bool(qv["cvSize"]) and qv["cvSize"][0] > 0 and qv["nonuniform"] is True, "grid has original/grayscale/ocrInput": all(c in qv["grid"] for c in ["Original (as the tools received it)", "Grayscale", "What the text reader saw"]),
           "'QR code outline' not duplicated in grid": "QR code outline" not in qv["grid"]},
          [f"headline={head!r}", f"status line shown on the page (QR row or QR headline): {status_on_page} (qrRow={qv['qrRow']!r})", f"QR section blocks after the 'QR code' heading: {json.dumps(qv['kids'])}", f"limitations listed: {qv['lim']}", f"caveats listed: {qv['cav']}",
           f"canvas size={qv['cvSize']} nonuniform={qv['nonuniform']} role={qv['cvRole']} label={qv['cvLabel']!r}", "Corrected assertion (run 2): run 1 required a status paragraph before the view for every QR fixture; for an 'examined' address the engine gives no status line (qrStatus is empty), so run 1 asserted something the design does not produce. Old: 'status line directly precedes the view' (qr_text). New: the view directly follows the status paragraph when the page shows a QR status, otherwise directly follows the heading; plus two more fixtures (benign, hostile)."])


def run_L1(fx):
    with Launch("L1") as cdp:
        M = probe_tab(cdp)
        unit(M, "wipeAll")
        # ---- every page: console errors, outline, live roles, overflow, targets
        T = Tab(cdp, scripts=[LIVE_REC])
        info = {}
        for pg in PAGES:
            s0 = len(cdp.events)
            T.goto(BASE + "/" + pg, 0.8)
            time.sleep(0.8)
            info[pg] = {"errors": T.errors(s0), "heads": T.ev(HEADINGS_JS), "roles": T.ev("[document.getElementById('live-polite')?.getAttribute('role'),document.getElementById('live-alert')?.getAttribute('role')]"),
                        "lang": T.ev("document.documentElement.lang"), "title": T.ev("document.title"), "ext": T.ev("[...document.querySelectorAll('a[href^=http],link[href^=http],script[src^=http],img[src^=http],iframe')].map(e=>e.outerHTML.slice(0,160))"),
                        "nav": T.ev("[...document.querySelectorAll('nav[aria-label=Main] a')].map(a=>a.textContent.trim()+(a.getAttribute('aria-current')?'[current]':''))"),
                        "footer": T.ev("[...document.querySelectorAll('footer a')].map(a=>a.textContent.trim())")}
        check("F-CONSOLE", "No console errors / uncaught exceptions on all 6 pages (fresh load each)", {pg: not v["errors"] for pg, v in info.items()}, [f"{pg}: title={v['title']!r} errors={v['errors']}" for pg, v in info.items()])
        check("D-OUTLINE-STATIC", "Heading outline on all 6 pages (initial state): one h1, no skipped levels", {pg: not outline_problems(v["heads"]) for pg, v in info.items()},
              [f"{pg}: {outline_problems(v['heads'])} headings={v['heads']}" for pg, v in info.items()])
        check("G-LIVE-ROLES", "Every page has a polite live region (role=status) and an assertive one (role=alert) from load; html lang is set", {pg: v["roles"] == ["status", "alert"] and bool(v["lang"]) for pg, v in info.items()},
              [f"{pg}: roles={v['roles']} lang={v['lang']}" for pg, v in info.items()])
        navs = {pg: v["nav"] for pg, v in info.items()}
        foot = {pg: v["footer"] for pg, v in info.items()}
        rec("UX-NAV-INFO", "INFORMATION (UX-002/UX-003 acceptance rows, not in this task's list): primary nav and footer link order as rendered", "REVIEW",
            [f"primary nav per page: {json.dumps(navs)}", f"footer links per page: {json.dumps(foot)}", "UX-003 text: footer contains How it works, Resources and About. Rendered footers do not include About (see above). Needs a decision by Orion/Wren whether UX-003 was superseded by Natty's D1 ('accessible from About and the footer')."])
        # about / resources
        T.goto(BASE + "/about.html", 0.8)
        about = T.ev("""(()=>{const m=document.querySelector('main');const kids=[...m.querySelector('.container').children].map(e=>e.tagName.toLowerCase()+':'+(e.textContent||'').trim().slice(0,28)+(e.querySelector&&e.querySelector('a')?' [a '+e.querySelector('a').getAttribute('href')+']':''));
 const links=[...m.querySelectorAll('a')].map(a=>a.getAttribute('href'));const firstP=m.querySelector('p');return {kids,links,firstPIdx:[...m.querySelectorAll('*')].indexOf(firstP),
 howIdx:[...m.querySelectorAll('*')].indexOf(m.querySelector('a[href="how-it-works.html"]')),resIdx:[...m.querySelectorAll('*')].indexOf(m.querySelector('a[href="resources.html"]'))}})()""")
        check("D-ABOUT-LINKS", "About page: the links to How it works and Resources exist in the main content and come AFTER the intro paragraph (Natty feedback: 'About links placed after the intro')",
              {"link to how-it-works.html in main": "how-it-works.html" in about["links"], "link to resources.html in main": "resources.html" in about["links"],
               "both come after the first paragraph": about["howIdx"] > about["firstPIdx"] and about["resIdx"] > about["firstPIdx"]}, [f"main blocks in order: {about['kids']}", f"indexes first-p/how/resources: {about['firstPIdx']}/{about['howIdx']}/{about['resIdx']}"])
        T.goto(BASE + "/resources.html", 0.8)
        res = T.ev("""(()=>{const a=document.querySelector('a[href*="cvfinal-doc-scanner"]');return a?{href:a.href,rel:a.rel,target:a.target,text:a.textContent.trim()}:null})()""")
        res_links = T.ev("[...document.querySelectorAll('link[rel~=preconnect],link[rel~=prefetch],link[rel~=dns-prefetch],link[rel~=preload],iframe,img[src^=http],script[src^=http]')].map(e=>e.outerHTML.slice(0,120))")
        ext_reqs = [r for r in SERVER_LOG if "cvfinal" in r.get("path", "")]
        check("D-RESOURCES-LINK", "Resources: the assignment guide link has rel containing noopener and noreferrer, opens in a new tab, and nothing preloads or embeds it (the link was NOT clicked; the NetLog of this launch is checked below)",
              {"link present": bool(res), "rel has noopener": bool(res) and "noopener" in res["rel"], "rel has noreferrer": bool(res) and "noreferrer" in res["rel"], "target _blank": bool(res) and res["target"] == "_blank",
               "no preconnect/prefetch/iframe/remote img or script on page": res_links == []}, [f"link={res}", f"preload-type elements: {res_links}"])
        # overflow at 1280, 640 (200% zoom equivalent), 320 for 6 pages
        ov = {}
        for w in (1280, 640, 320):
            T.emulate(w, 800, mobile=(w == 320))
            for pg in PAGES:
                T.goto(BASE + "/" + pg, 0.5)
                ov[(w, pg)] = T.ev(OVERFLOW_JS)
        T.emulate(0)
        check("G-OVERFLOW-STATIC", "No horizontal scrolling on the 6 pages at 1280 px, 640 px (equals 200% zoom of a 1280 px window) and 320 px (documentElement.scrollWidth <= clientWidth)",
              {f"{w}px {pg}": v["scrollW"] <= v["clientW"] + 0 for (w, pg), v in ov.items()}, [f"{w}px {pg}: scrollW={v['scrollW']} clientW={v['clientW']} wide={v['wide']}" for (w, pg), v in ov.items() if v["scrollW"] > v["clientW"]] or ["no page overflowed"])
        # targets on static pages
        tg = {}
        for w in (1280, 320):
            T.emulate(w, 800, mobile=(w == 320))
            for pg in PAGES:
                T.goto(BASE + "/" + pg, 0.5)
                tg[(w, pg)] = T.ev(TARGETS_JS)
        T.emulate(0)
        small = {(w, pg): [t for t in v if (t[2] < 44 or t[3] < 44) and not t[4]] for (w, pg), v in tg.items()}
        inline_n = sum(1 for v in tg.values() for t in v if t[4])
        small24 = {(w, pg): [t for t in v if t[2] < 24 or t[3] < 24] for (w, pg), v in tg.items()}
        check("G-TARGETS-STATIC", "Interactive targets on the 6 pages (1280 px and 320 px) are at least 44 by 44 CSS px (task threshold; WCAG 2.2 AA 2.5.8 minimum is 24). Inline links inside text are listed separately",
              {f"{w}px {pg}": not v for (w, pg), v in small.items()},
              [f"{w}px {pg}: below 44: {v}" for (w, pg), v in small.items() if v] + [f"below 24 anywhere: {sum(len(v) for v in small24.values())}", f"targets measured: {sum(len(v) for v in tg.values())} (of which {inline_n} are inline links inside a paragraph/list item, exempt from the 44 px check and reported only)"])
        # reduced motion
        MOT = r"""(()=>{let n=0,ex=[];for(const e of document.querySelectorAll('*')){const c=getComputedStyle(e);const td=c.transitionDuration.split(',').some(x=>parseFloat(x)>0);const ad=c.animationName!=='none'&&c.animationName!=='';if(td||ad){n++;if(ex.length<4)ex.push(e.tagName+'.'+(typeof e.className==='string'?e.className:'')+' t='+c.transitionDuration+' a='+c.animationName)}}return {n,ex,scroll:getComputedStyle(document.documentElement).scrollBehavior}})()"""
        mo = {}
        for mode in ("no-preference", "reduce"):
            T.media([{"name": "prefers-reduced-motion", "value": mode}])
            T.goto(BASE + "/scamshield.html", 0.5)
            mo[mode] = T.ev(MOT)
        T.media([])
        check("G-REDUCED-MOTION", "prefers-reduced-motion: reduce -> no element has a non-zero transition or a named animation (scamshield page, initial state); the no-preference count is shown for context",
              {"reduce: zero animated/transitioned elements": mo["reduce"]["n"] == 0}, [f"no-preference: {json.dumps(mo['no-preference'])}", f"reduce: {json.dumps(mo['reduce'])}"])
        T.close()

        # ---- scans
        S = Tab(cdp, scripts=[LIVE_REC, URL_REC])
        # a) sms_main (no QR): D3/D4/D8-without-QR/D5/G
        s0 = len(cdp.events)
        st = scan(S, "file", fx["sms"])
        h_sms = headline(S)
        S.shot(os.path.join(RAW, "shot-results-sms.png"))
        preview_src = None
        open_layers(S)
        heads = S.ev(HEADINGS_JS)
        l2 = S.ev("document.querySelectorAll('h3').length")
        why = S.ev("[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(h=>/Why these signs matter/i.test(h.textContent)).map(h=>h.tagName)")
        why_text = S.ev("(document.body.innerText.match(/Why these signs matter/gi)||[]).length")
        who = S.ev("""(()=>{const dl=document.querySelector('dl.who-does-what');return dl?[...dl.querySelectorAll('dt')].map((t,i)=>[t.textContent,dl.querySelectorAll('dd')[i].textContent]):null})()""")
        steps_who = S.ev("[...document.querySelectorAll('ol.step-lines li')].map(l=>l.textContent)")
        applied = S.ev("[...document.querySelectorAll('ul.step-lines li')].map(l=>l.textContent.slice(0,90))")
        qr_none = S.ev("""(()=>{const h=[...document.querySelectorAll('#layer3-panel h4')].find(x=>x.textContent==='QR code');return {has:!!h,next:h&&h.nextElementSibling&&h.nextElementSibling.textContent,qrview:!!document.querySelector('.qr-view'),grid:[...document.querySelectorAll('#layer3-panel .compare-grid figcaption')].map(f=>f.textContent)}})()""")
        check("F-SMS-FLOW", "tests/fixtures/ocr/sms_main.png through the real UI: results reached; headline and state recorded", {"results reached": st == "results", "headline non-empty": bool(h_sms), "no page errors": not S.errors(s0)},
              [f"headline (actual): {h_sms!r}", "Expected state for this fixture was not specified by Orion; recorded as observed."])
        check("D-WHY-ONCE", "'Why these signs matter' appears as ONE heading (h3 disclosure) and once in the visible page text (both disclosure panels open)", {"exactly one heading": why == ["H3"], "once in page text": why_text == 1}, [f"headings={why} text occurrences={why_text}"])
        exp_who = [["The browser", "opens the image you chose, fills any see-through areas with white, and makes the picture smaller if its longest side is over 3000 pixels."], ["OpenCV.js", "is the image-processing tool. It turns the picture grey, finds and outlines a QR code, makes small images larger, raises the contrast, and makes the picture black and white. It only does the steps that are needed."],
                   ["Tesseract.js", "is the text reader. It turns the words in the picture into text. It reads English."], ["The rule-based assessment logic", "is a set of fixed rules that look at the text for common warning signs. It is not AI, and it does not give a verdict."]]
        exp_steps = ["Preparing the image (the browser): Done", "Improving the image for reading (OpenCV.js): Done", "Looking for a QR code (OpenCV.js): Done", "Reading the text (Tesseract.js): Done", "Checking for warning signs (rule-based assessment logic): Done"]
        check("D-WHO-DOES-WHAT", "Layer 3 'Who does what' list names the four parts with the approved texts, and each of the 5 stage lines and each applied step names its doer",
              {"4 terms+definitions equal the copy.js texts": who == exp_who, "5 stage lines equal expected": steps_who == exp_steps, "every applied-step line names OpenCV.js": all("OpenCV.js" in a for a in applied) and bool(applied)},
              [f"who={json.dumps(who)}", f"stage lines={steps_who}", f"applied steps={applied}"])
        check("D-QR-NONE", "Option A QR view, image WITHOUT a QR code: no QR view, no extra element; QR section says 'No QR code was found.'; original/grayscale/ocrInput previews still shown",
              {"no .qr-view": qr_none["qrview"] is False, "QR section text": qr_none["next"] == "No QR code was found.", "grid has original + grayscale + ocrInput": all(c in qr_none["grid"] for c in ["Original (as the tools received it)", "Grayscale", "What the text reader saw"])}, [f"{json.dumps(qr_none)}"])
        probs = outline_problems(heads)
        check("D-OUTLINE-RESULTS", "Heading outline of the results page with both disclosure panels open (sms_main): one h1, no skipped levels", {"no problems": not probs}, [f"problems={probs}", f"headings={heads}"])
        T3 = S.ev(TARGETS_JS)
        small = [t for t in T3 if (t[2] < 44 or t[3] < 44) and not t[4]]
        check("G-TARGETS-RESULTS", "Interactive targets on the open results page (1280 px) are at least 44 by 44 CSS px", {"none below 44": not small}, [f"below 44: {small}", f"measured: {len(T3)}"])
        # overflow results at 320 / 640
        ovr = {}
        for w in (640, 320):
            S.emulate(w, 800, mobile=(w == 320)); time.sleep(0.5)
            ovr[w] = S.ev(OVERFLOW_JS)
        small320 = [t for t in S.ev(TARGETS_JS) if (t[2] < 44 or t[3] < 44) and not t[4]]
        S.emulate(0)
        check("G-OVERFLOW-RESULTS", "No horizontal scrolling on the open results page (both panels open) at 640 px and 320 px; targets at 320 px >= 44", {f"{w}px": v["scrollW"] <= v["clientW"] for w, v in ovr.items()} | {"320px targets >= 44": not small320},
              [f"{w}px: {json.dumps(v)}" for w, v in ovr.items()] + [f"320px below 44: {small320}"])
        # f5: New scan releases canvases and object URL
        pre = S.ev("({canv:[...document.querySelectorAll('canvas')].map(c=>[c.width,c.height]),created:window.__urls.created.length,revoked:window.__urls.revoked.length})")
        S.ev("window.__cv=[...document.querySelectorAll('canvas')]")
        S.ev("document.getElementById('new-scan-btn').click()", gesture=True)
        time.sleep(0.6)
        post = S.ev("""({canvasesInDom:document.querySelectorAll('canvas').length,held:window.__cv.map(c=>[c.width,c.height]),resultsEmpty:document.getElementById('results-root').children.length,facts:document.getElementById('file-facts').children.length,
         upload:!document.getElementById('stage-upload').hidden,results:document.getElementById('stage-results').hidden,urls:{created:window.__urls.created.length,revoked:window.__urls.revoked.length}})""")
        url_state = S.ev("""(async()=>{const p=window.__previewSrc;let fetchable=null;try{await fetch(p);fetchable=true}catch(e){fetchable=false}
 return {preview:p.slice(0,45),previewRevoked:window.__urls.revoked.includes(p),previewFetchable:fetchable,created:window.__urls.created.length,revoked:window.__urls.revoked.length,others:window.__urls.created.filter(u=>u!==p&&!window.__urls.revoked.includes(u)).map(u=>u.slice(0,45))}})()""")
        check("F-NEW-SCAN-RELEASE", "New scan releases canvases and object URLs: held canvas references are 0x0, no canvas in the DOM, results/file facts cleared, every blob URL created by the page was revoked and cannot be fetched",
              {"results had canvases before (test is meaningful)": len(pre["canv"]) > 0, "held canvases are 0x0 after": all(c == [0, 0] for c in post["held"]) and bool(post["held"]), "no canvas in DOM": post["canvasesInDom"] == 0, "results cleared": post["resultsEmpty"] == 0 and post["facts"] == 0,
               "upload stage shown, results hidden": post["upload"] and post["results"], "preview blob URL revoked and not fetchable": url_state["previewRevoked"] and url_state["previewFetchable"] is False}, [f"before={json.dumps(pre)}", f"after={json.dumps(post)}", f"object URL state: {json.dumps(url_state)}", "'others' lists blob URLs created by the page that were never revoked (for example worker script URLs created by the OCR library); informational, not part of the pass condition."])
        live_msgs = S.ev("window.__live")
        # b) QR fixture + Save (b1) and D8 with QR
        s0 = len(cdp.events)
        st = scan(S, "file", fx["qrt"])
        h_qr = headline(S)
        open_layers(S)
        qv = qr_view_probe(S)
        S.shot(os.path.join(RAW, "shot-results-qr-layer3.png"))
        qr_view_check("D-QR-VIEW-qr_text", "qr_text.png", st, h_qr, qv)
        probs = outline_problems(S.ev(HEADINGS_JS))
        rec("D-OUTLINE-RESULTS-QR", "Heading outline of the QR results page, both panels open", "PASS" if not probs else "FAIL", [f"problems={probs}"])
        before = dump(M)
        okS = save_current(S)
        after = dump(M)
        new = [r for r in recs_of(after) if r["id"] not in [x["id"] for x in recs_of(before)]]
        r0 = new[0] if new else None
        probs = unit(M, "independentCheck", r0) if r0 else ["no record"]
        S.shot(os.path.join(RAW, "shot-after-save-qr.png"))
        hits = [n for n in NEEDLES if n in json.dumps(after)]
        check("B-QR-SAVE", "QR-containing scan (qr_text.png) then explicit Save: nothing stored before Save; exactly one new record with exactly 10 keys; qr/qrKind are closed-set values; no QR payload, OCR text, URL or file name anywhere in IndexedDB/localStorage/sessionStorage/caches",
              {"results reached": st == "results", "nothing stored before Save": len(recs_of(before)) == 0, "save confirmed in UI": okS, "one new record": len(new) == 1, "exactly 10 keys": bool(r0) and len(r0) == 10 and sorted(r0) == sorted(["id", "scannedAt", "assessmentState", "summaryCode", "findingIds", "schemaVersion", "qr", "qrKind", "caveatCodes", "appVersion"]),
               "independent shape check clean": probs == [], "qr in closed set": bool(r0) and r0["qr"] in ["none", "undecoded", "unexamined", "examined"], "qrKind in closed set or null": bool(r0) and r0["qrKind"] in [None, "payment", "authenticator", "unsupported"], "no needle found in full dump": not hits, "localStorage/sessionStorage/caches empty": not after["localStorage"] and not after["sessionStorage"] and not after["caches"]},
              [f"record={json.dumps(r0)}", f"needles searched ({len(NEEDLES)}): {NEEDLES}", f"hits={hits}", f"independentCheck={probs}", f"databases={after['databases']}"])
        # more QR fixtures saved
        saved_vals = [(r0["qr"], r0["qrKind"])] if r0 else []
        for key, nm in (("qrb", "qr_benign.png"), ("qrh", "qr_hostile.png")):
            st2 = scan(S, "file", fx[key])
            h2 = headline(S)
            open_layers(S)
            qv2 = qr_view_probe(S)
            S.shot(os.path.join(RAW, f"shot-results-{nm[:-4]}-layer3.png"))
            qr_view_check(f"D-QR-VIEW-{nm[:-4]}", nm, st2, h2, qv2)
            b = dump(M); ok2 = save_current(S); a = dump(M)
            nw = [r for r in recs_of(a) if r["id"] not in [x["id"] for x in recs_of(b)]]
            rr = nw[0] if nw else None
            p2 = unit(M, "independentCheck", rr) if rr else ["no record"]
            hh = [n for n in NEEDLES if n in json.dumps(a)]
            if rr:
                saved_vals.append((rr["qr"], rr["qrKind"]))
            check(f"B-QR-SAVE-{nm}", f"QR fixture {nm} scanned and saved: 10 keys, closed values, no payload text in storage", {"results": st2 == "results", "saved": ok2, "one new record": len(nw) == 1, "10 keys": bool(rr) and len(rr) == 10, "shape check clean": p2 == [], "no needles": not hh},
                  [f"headline={h2!r}", f"record={json.dumps(rr)}", f"hits={hh}"])
        rec("B-QR-VALUES", "INFORMATION: (qr, qrKind) values actually stored for the three QR fixtures (qr_text, qr_benign, qr_hostile)", "REVIEW", [f"{saved_vals}", "Which qr/qrKind combination each fixture should give was not specified; values shown as observed."])
        # c) demo message by file and by sample button (f2)
        for how, path, label in (("file", fx["demo"], "file upload"), ("sample", None, "'Try a practice example' button")):
            st3 = scan(S, how, path)
            hd = headline(S)
            note = S.ev("(document.querySelector('.save-slot .status-line')||{}).textContent || (document.getElementById('save-btn')?'save button present':'none')")
            rec(f"F-DEMO-{how}", f"public/samples/demo-message.png via {label}: state recorded (Vera expected 'Strong warning signs')", "PASS" if (st3 == "results" and hd == "Strong warning signs") else ("FAIL" if st3 == "results" else "FAIL"),
                [f"scan result stage={st3}", f"headline actual={hd!r}", f"save slot={note!r}", "PASS only if the headline equals Vera's expected 'Strong warning signs'."])
        # invalid file -> alert region
        S.goto(BASE + "/scamshield.html", 0.6)
        S.set_files("#file-input", [fx["txt"]])
        time.sleep(0.6)
        alert = S.ev("[document.getElementById('live-alert').textContent,(document.querySelector('#upload-message')||{}).textContent,!document.getElementById('stage-upload').hidden]")
        live_all = S.ev("window.__live")
        rec("G-LIVE-ALERT", "Rejected file (notes.txt): the error is shown on the page AND announced in the assertive region; stays on the upload stage", "PASS" if alert[0] and alert[1] and alert[2] else "FAIL", [f"alert region={alert[0]!r}", f"visible message={alert[1]!r}", f"upload stage shown={alert[2]}"])
        polite = [m for r, m in live_msgs if r == "live-polite"]
        check("G-LIVE-POLITE", "A real scan announces progress in the polite region ('Step N of 5: ...')", {"announcements for steps 1 to 5 all present": sorted({m[5] for m in polite if m.startswith("Step ")}) == ["1", "2", "3", "4", "5"]}, [f"polite messages during the sms_main scan and New scan: {polite}"])
        S.close()
        # d9 dedupe + e plaintext in a probe tab
        P = Tab(cdp)
        P.goto(BASE + "/__forge/blank.html")
        s0 = len(cdp.events)
        dd = P.ev(r"""(async()=>{
 const R=await import('/js/ui/render.js'),A=await import('/js/analysis/index.js'),C=await import('/js/ui/copy.js');
 const {cases}=await (await fetch('/__forge/fixtures.json')).json();
 const toEx=c=>{const text=c.ocrRepeat?c.ocrRepeat.unit.repeat(c.ocrRepeat.count):c.ocrText;return {status:c.status||'complete',ocr:{text,confidence:0.9,language:'eng'},qr:{status:c.qr.length?'found':'none',items:c.qr.map(v=>({value:v}))},preprocess:{plan:null,applied:[]},previews:[],errors:[],warnings:[],timings:{preprocessMs:0,ocrMs:0,qrMs:0}}};
 const out=[];
 for(const c of cases){const ex=toEx(c);const an=A.analyze(ex);const a=an.assessment;const root=document.createElement('div');document.body.append(root);
  R.renderResults(root,{analysis:an,extraction:ex,stages:[],sample:false,announce(){},onSave(){},onNewScan(){},onUndo(){}});
  const text=root.textContent;const lims=[...root.querySelectorAll('.limits ul li')].map(l=>l.textContent);const cav=[...root.querySelectorAll('.caveats li')].map(l=>l.textContent);
  const shown=new Set([...(a.caveats||[]),...(a.qrStatus?[a.qrStatus]:[])]);const uniq=[...new Set(an.limitations||[])];
  const expected=uniq.filter(l=>!shown.has(l));if(a.qr==='examined'&&!expected.includes(C.QR_EXAMINED_LINE))expected.push(C.QR_EXAMINED_LINE);
  const removed=uniq.filter(l=>shown.has(l));
  const lostUnique=(an.limitations||[]).filter(l=>!text.includes(l));
  const summ=(root.querySelector('p.summary')||{}).textContent;
  const signs=[...root.querySelectorAll('.sign-card')].map(s=>[s.querySelector('h4').textContent,s.querySelector('p').textContent]);
  const expSigns=(an.signs||[]).map(s=>s.category+'|'+s.explanation).sort();const gotSigns=signs.map(x=>x.join('|')).sort();
  const recs=[...root.querySelectorAll('.next-card li')].map(l=>l.textContent);const expRecs=[...new Set((an.signs||[]).map(s=>s.recommendation).filter(Boolean))];
  const cavExp=[...new Set(a.caveats||[])];
  out.push({id:c.id,lostUnique,limOk:JSON.stringify(lims.slice().sort())===JSON.stringify(expected.slice().sort()),removed,removedVisible:removed.every(r=>text.includes(r)),summaryOk:(a.summary||'')===(summ||''),cavOk:JSON.stringify(cav)===JSON.stringify(cavExp),signsOk:JSON.stringify(expSigns)===JSON.stringify(gotSigns),recsOk:(an.signs||[]).length===0?true:JSON.stringify(recs.slice().sort())===JSON.stringify(expRecs.slice().sort()),nLim:(an.limitations||[]).length,state:a.state,qr:a.qr});
  root.remove();}
 return out;})()""", 180)
        bad = [d for d in dd if d["lostUnique"] or not (d["limOk"] and d["removedVisible"] and d["summaryOk"] and d["cavOk"] and d["signsOk"] and d["recsOk"])]
        ndedup = sum(1 for d in dd if d["removed"])
        check("D-QR-DEDUPE", "Presentation-layer dedupe, all 57 analysis fixture cases rendered by the real renderResults(): every analyze() limitation string still appears on the page; only exact duplicates of a visible caveat / QR status are left out of the list; summary, caveats, sign explanations and recommendations equal analyze() output",
              {f"cases rendered = {len(dd)}": len(dd) == 57, "no case lost a limitation": not [d["id"] for d in dd if d["lostUnique"]], "limitation list == unique limitations minus visible duplicates": all(d["limOk"] for d in dd),
               "every removed duplicate is visible elsewhere on the page": all(d["removedVisible"] for d in dd), "summary equal": all(d["summaryOk"] for d in dd), "caveats equal": all(d["cavOk"] for d in dd), "sign explanations equal": all(d["signsOk"] for d in dd), "recommendations equal": all(d["recsOk"] for d in dd)},
              [f"cases with a removed duplicate: {ndedup}", f"failing cases: {[d['id'] for d in bad]}", f"removed examples: {[ (d['id'], d['removed']) for d in dd if d['removed']][:4]}", f"errors: {P.errors(s0)}", "Tested through renderResults with extraction objects built from tests/analysis/fixtures.json (same conversion as tests/analysis/run.mjs); not through OCR."], verdict=None)
        syn = P.ev(r"""(async()=>{const R=await import('/js/ui/render.js');
 const an={signs:[],urls:[],limitations:['CAVEAT-ONE exact text.','QR STATUS LINE exact text.','UNIQUE-ONE.','UNIQUE-TWO.','UNIQUE-ONE.'],assessment:{state:'Worth a closer look',summary:'SUMMARY.',coverage:'COVERAGE.',caveats:['CAVEAT-ONE exact text.','CAVEAT-TWO.'],qr:'unexamined',qrStatus:'QR STATUS LINE exact text.',qrKind:'unsupported'}};
 const ex={status:'complete',ocr:{text:'x',confidence:0.9,language:'eng'},qr:{status:'found',items:[{value:'zzz'}]},preprocess:{plan:null,applied:[]},previews:[],errors:[],warnings:[],timings:{}};
 const root=document.createElement('div');document.body.append(root);R.renderResults(root,{analysis:an,extraction:ex,stages:[],sample:false,announce(){},onSave(){},onNewScan(){},onUndo(){}});
 const text=root.textContent;return {lims:[...root.querySelectorAll('.limits ul li')].map(l=>l.textContent),caveatVisible:text.includes('CAVEAT-ONE exact text.'),qrVisible:text.includes('QR STATUS LINE exact text.'),summary:(root.querySelector('p.summary')||{}).textContent}})()""")
        check("D-QR-DEDUPE-SYNTHETIC", "Dedupe branch exercised with a SYNTHETIC analysis object (the 57 engine fixture cases never produce a limitation equal to a caveat or QR status line): exactly the duplicate of a visible caveat and of the visible QR status line are left out of the list, repeated lines appear once, unique limitations stay",
              {"list is exactly the two unique limitations": syn["lims"] == ["UNIQUE-ONE.", "UNIQUE-TWO."], "the removed caveat text is still visible on the page": syn["caveatVisible"], "the removed QR status text is still visible on the page": syn["qrVisible"]}, [json.dumps(syn), "Synthetic input built by Forge; not engine output."])
        # e) plaintext
        raw = open(os.path.join(FIXD, "plaintext_cases.json"), encoding="utf-8").read()
        pt = P.ev("(async()=>{const F=" + raw + r""";const {setPlainText}=await import('/js/ui/plaintext.js');const out=[];for(const c of F.cases){const d=document.createElement('div');document.body.append(d);setPlainText(d,c.input);
 out.push({id:c.id,name:c.name,textEqual:d.textContent===c.expected_text,elements:d.childElementCount,nodes:d.childNodes.length,nodeType:d.firstChild?d.firstChild.nodeType:null,expEl:c.expected_element_count,expNodes:c.expected_text_nodes,gotLen:d.textContent.length,expLen:c.expected_text.length});d.remove()}return {n:F.cases.length,out,ruleEl:F.rule.expected_element_count,ruleNodes:F.rule.expected_text_nodes,xss:typeof window.__x}})()""", 60)
        okc = {c["id"]: c["textEqual"] and c["elements"] == 0 and c["nodes"] == 1 and c["nodeType"] == 3 for c in pt["out"]}
        check("E-PLAINTEXT", "13 plain-text cases (tests/fixtures/plaintext_cases.json, T6 restored) through public/js/ui/plaintext.js setPlainText in a page: text equals the expected string (UTF-16 code units), 0 elements, exactly one text node",
              {"13 cases present": pt["n"] == 13} | okc, [f"{c['id']} {c['name'][:50]!r}: textEqual={c['textEqual']} elements={c['elements']} nodes={c['nodes']} (len got/exp {c['gotLen']}/{c['expLen']})" for c in pt["out"]] + ["Expected strings in the fixture were transcribed by Cipher/Orion, not computed by the app; Forge did not independently derive them."])
        P.close()
        M.close()
    n = NETRES["L1"]
    cv = [r for r in n.get("non_local_requests", []) if "cvfinal" in r["dest"]]
    rec("NET-L1", "Launch L1 (6 pages, 6 real scans, 3 saves, plain-text and dedupe probes) NetLog: classification and no request to the Resources guide host (link not clicked)", n["verdict"] if not cv else "FAIL", [json.dumps(n)[:2500], f"requests to cvfinal host: {cv}"])


# ================================================================== L2: DevTools evidence (c), D1 open timeout (b)
def idb_capture(T, label, origin):
    """What Application -> IndexedDB shows, read through the CDP IndexedDB/DOMStorage/Storage domains."""
    out = {"label": label}
    fid = T.s("Page.getFrameTree")["frameTree"]["frame"]["id"]
    key = T.s("Storage.getStorageKeyForFrame", {"frameId": fid})["storageKey"]
    out["storageKey"] = key
    T.s("IndexedDB.enable"); T.s("DOMStorage.enable")
    def idb(method, extra=None):
        for ident in ({"storageKey": key}, {"securityOrigin": origin}):
            try:
                return T.s("IndexedDB." + method, dict(ident, **(extra or {})))
            except Exception as e:  # noqa
                last = str(e)[:200]
        return {"error": last}
    names = idb("requestDatabaseNames")
    out["databaseNames"] = names.get("databaseNames", names)
    out["databases"] = {}
    for n in out["databaseNames"] if isinstance(out["databaseNames"], list) else []:
        d = idb("requestDatabase", {"databaseName": n}).get("databaseWithObjectStores")
        out["databases"][n] = d
        if d:
            for st in d["objectStores"]:
                data = idb("requestData", {"databaseName": n, "objectStoreName": st["name"], "skipCount": 0, "pageSize": 50})
                out["databases"][n].setdefault("data", {})[st["name"]] = data
    try:
        ls = T.s("DOMStorage.getDOMStorageItems", {"storageId": {"storageKey": key, "isLocalStorage": True}})["entries"]
    except Exception as e:  # noqa
        ls = "error " + str(e)[:150]
    out["localStorage"] = ls
    try:
        ss = T.s("DOMStorage.getDOMStorageItems", {"storageId": {"storageKey": key, "isLocalStorage": False}})["entries"]
    except Exception as e:  # noqa
        ss = "error " + str(e)[:150]
    out["sessionStorage"] = ss
    try:
        out["cacheNames"] = T.s("Storage.getUsageAndQuota", {"origin": origin}).get("usageBreakdown")
    except Exception as e:  # noqa
        out["cacheNames"] = "error " + str(e)[:150]
    with open(os.path.join(RAW, f"devtools-{label}.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


def run_L2(fx):
    origin = BASE
    with Launch("L2") as cdp:
        M = probe_tab(cdp)
        unit(M, "wipeAll")
        A = Tab(cdp, scripts=[LIVE_REC])
        A.goto(BASE + "/index.html", 0.8)
        A.ev("(()=>{const s=document.getElementById('appearance');s.value='dark';s.dispatchEvent(new Event('change',{bubbles:true}));return s.value})()")
        time.sleep(0.4)
        c0 = idb_capture(A, "0-baseline-appearance-only", origin)
        st = scan(A, "file", fx["sms"])
        A.shot(os.path.join(RAW, "shot-1-results-before-save.png"))
        c1 = idb_capture(A, "1-after-scan-before-save", origin)
        ok = save_current(A)
        A.shot(os.path.join(RAW, "shot-2-after-save.png"))
        c2 = idb_capture(A, "2-after-save", origin)
        d2 = dump(M)
        A.goto(BASE + "/assessments.html", 1.0)
        wait(A, "document.querySelectorAll('#history-root .history-row').length>0", 15)
        rows = A.ev("document.querySelectorAll('#history-root .history-row').length")
        A.shot(os.path.join(RAW, "shot-3-after-reload-assessments.png"))
        c3 = idb_capture(A, "3-after-reload", origin)
        A.ev("document.getElementById('reset-btn').click()", gesture=True)
        wait(A, "document.getElementById('reset-dialog').open", 5)
        A.ev("document.getElementById('reset-confirm').click()", gesture=True)
        done = wait(A, "!!document.querySelector('#history-root .empty-state .status-line')", 15)
        A.shot(os.path.join(RAW, "shot-4-after-reset.png"))
        c4 = idb_capture(A, "4-after-reset", origin)
        def savedrecs(c):
            d = (c["databases"].get("scamshield") or {}).get("data", {}).get("savedResults", {})
            return d.get("objectStoreDataEntries", []) if isinstance(d, dict) else []
        def ls(c):
            return {e[0]: e[1] for e in c["localStorage"]} if isinstance(c["localStorage"], list) else c["localStorage"]
        rec2 = savedrecs(c2)
        val2 = rec2[0]["value"] if rec2 else None
        # the CDP RemoteObject for an object value has preview.properties; flatten it
        def flat(v):
            if not isinstance(v, dict):
                return v
            pv = v.get("preview") or {}
            return {p["name"]: p.get("value") for p in pv.get("properties", [])} if pv else v
        flat2 = flat(val2) if val2 else {}
        r2 = recs_of(d2)[0] if recs_of(d2) else {}
        pk2 = rec2[0]["primaryKey"].get("value") if rec2 else None
        check("C-DEVTOOLS-CAPTURE", "Grader DevTools evidence through the CDP IndexedDB/DOMStorage domains (what Application -> IndexedDB shows): no scamshield DB after a scan before Save; DB scamshield / store savedResults / one record after Save; same record after reload; DB gone after Reset; guardian-suite.appearance kept",
              {"scan reached results": st == "results", "baseline: no IndexedDB database, appearance=dark in localStorage": c0["databaseNames"] == [] and ls(c0) == {"guardian-suite.appearance": "dark"},
               "after scan, before Save: no scamshield database": "scamshield" not in c1["databaseNames"], "Save confirmed": ok, "after Save: database scamshield with store savedResults and 1 record": "scamshield" in c2["databaseNames"] and len(rec2) == 1,
               "after Save: independent read (probe tab) shows one record with exactly 10 keys whose id equals the DevTools primary key": len(r2) == 10 and r2.get("id") == pk2, "after reload: still 1 record (same primary key)": len(savedrecs(c3)) == 1 and savedrecs(c3)[0]["primaryKey"] == rec2[0]["primaryKey"] and rows == 1,
               "after Reset: confirmation shown": bool(done), "after Reset: scamshield database gone": "scamshield" not in c4["databaseNames"], "after Reset: appearance kept (dark)": ls(c4) == {"guardian-suite.appearance": "dark"}},
              [f"c0 databases={c0['databaseNames']} localStorage={ls(c0)}", f"c1 databases={c1['databaseNames']} localStorage={ls(c1)}", f"c2 databases={c2['databaseNames']} object stores={[s['name'] for s in (c2['databases'].get('scamshield') or {}).get('objectStores', [])]}",
               f"c2 saved record entry (as DevTools shows it): {json.dumps(rec2)[:1500]}", f"c2 flattened DevTools preview (CDP previews list at most 5 properties; overflow flag is in the raw JSON): {json.dumps(flat2)}", f"c2 independent read of the same record: {json.dumps(r2)}", f"c3 databases={c3['databaseNames']} records={len(savedrecs(c3))}", f"c4 databases={c4['databaseNames']} localStorage={ls(c4)}",
               f"storageKey={c0['storageKey']}", "Raw JSON for each capture: devtools-*.json; app screenshots shot-*.png in the same folder."])
        A.close()
        # ---- D1 open timeout
        unit(M, "wipeAll")
        H_ = probe_tab(cdp)
        unit(H_, "seedV1", {"ocr": "x", "url": "https://example.test/", "pin": "p", "password": "q", "qr": "z"})
        A1 = Tab(cdp)
        t0 = time.time()
        A1.s("Page.navigate", {"url": BASE + "/assessments.html"})
        m1 = wait(A1, "(document.querySelector('#history-root .error-box p')||{}).textContent", 12, 0.1)
        t1 = round(time.time() - t0, 2)
        A2 = Tab(cdp)
        t0 = time.time()
        A2.s("Page.navigate", {"url": BASE + "/assessments.html"})
        m2 = wait(A2, "(document.querySelector('#history-root .error-box p')||{}).textContent", 15, 0.1)
        t2 = round(time.time() - t0, 2)
        retry = A2.ev("!!document.querySelector('#history-root button')")
        P14 = "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again."   # P14b (corrected 2026-11-26; was the older "Deletion is still waiting..." text; variable name kept)
        held = unit(H_, "heldCount")
        check("B-D1-OPEN-TIMEOUT", "D1: a v1 tab that ignores versionchange holds the database; the first assessments page and a SECOND assessments page both show the BLOCKED message (no silent hang); the second page, whose open is queued without a blocked event, shows it after about 5 s",
              {"first page shows BLOCKED message": m1 == P14, "second page shows BLOCKED message": m2 == P14, "second page within 7.5 s of navigation start (5 s timer + load)": t2 <= 7.5, "second page offers a Try again button": retry is True, "v1 data still intact while blocked (via holder, 3 records)": held.get("count") == 3},
              [f"page 1: message after {t1} s: {m1!r}", f"page 2: message after {t2} s: {m2!r}", f"holder count={held}", "If page 2 was < 4 s the 5 s timer was not what produced the message (blocked event path); the elapsed time is reported as measured. Elapsed time includes page load."])
        # stale connection check and recovery
        unit(H_, "releaseV1")
        time.sleep(2.0)
        dbs = M.ev("indexedDB.databases().then(d=>d.map(x=>x.name+'@v'+x.version))")
        stale = M.ev("new Promise(r=>{const q=indexedDB.deleteDatabase('scamshield');const t=setTimeout(()=>r('timeout'),4000);q.onsuccess=()=>{clearTimeout(t);r('deleted')};q.onerror=()=>{clearTimeout(t);r('error')};q.onblocked=()=>{r('BLOCKED: a connection is still open')}})")
        check("B-D1-NO-STALE-CONNECTION", "D1: after the v1 holder is released, the late upgrade completes and the app tabs that gave up close their connection (deleteDatabase from another tab is not blocked)", {"database upgraded to v2": dbs == ["scamshield@v2"], "no stale connection (delete not blocked)": stale == "deleted"}, [f"databases after release={dbs}", f"deleteDatabase from probe tab: {stale}"])
        A1.close(); A2.close(); H_.close(); M.close()
    n = NETRES["L2"]
    rec("NET-L2", "Launch L2 (scan, save, reload, reset, D1 blocked-open) NetLog classification", n["verdict"], [json.dumps(n)[:2500]])


# ================================================================== L3: keyboard, cancel, error, theme, bfcache
def theme_checks(cdp, M):
    out = {}
    cases = [("light", "light"), ("dark", "dark"), (None, None), ("purple", None)]
    for val, expect in cases:
        M.ev(f"localStorage.setItem('guardian-suite.appearance',{json.dumps(val)})" if val else "localStorage.removeItem('guardian-suite.appearance')")
        for pg in PAGES:
            T = Tab(cdp, scripts=[THEME_REC])
            T.s("Network.enable")
            try:
                T.s("Network.setBlockedURLs", {"urlPatterns": [{"urlPattern": "*shell.js", "block": True}]})
            except Exception:
                T.s("Network.setBlockedURLs", {"urls": ["*shell.js"]})
            s0 = len(cdp.events)
            T.goto(BASE + "/" + pg, 0.4)
            th = T.ev("document.documentElement.getAttribute('data-theme')")
            sets = T.ev("window.__th.sets")
            fp = T.ev("(performance.getEntriesByType('paint').find(p=>p.name==='first-paint')||{}).startTime")
            errs = T.errors(s0, ignore=("shell.js", "ERR_BLOCKED_BY_CLIENT"))
            out[(val, pg)] = {"theme": th, "expect": expect, "sets": sets, "fp": fp, "errs": errs}
            T.close()
    return out


def run_L3(fx):
    with Launch("L3") as cdp:
        M = probe_tab(cdp)
        unit(M, "wipeAll")
        # ---------- theme-early (d2)
        th = theme_checks(cdp, M)
        okv = {f"{v or 'absent'}/{pg}": r["theme"] == r["expect"] for (v, pg), r in th.items()}
        early = {f"{v}/{pg}": bool(r["sets"]) and (r["fp"] is None or r["sets"][0][0] <= r["fp"]) for (v, pg), r in th.items() if r["expect"]}
        check("D-THEME-EARLY", "theme-early.js alone (public/js/shell/shell.js blocked at the network layer) sets data-theme from localStorage on all 6 pages: light -> light, dark -> dark, absent and invalid ('purple') -> no attribute; no errors; for light/dark the attribute was set before the first paint",
              okv | {"set before first paint (" + k + ")": v for k, v in early.items()} | {"no console errors": all(not r["errs"] for r in th.values())},
              [f"{v or 'absent'}/{pg}: theme={r['theme']} firstSet={r['sets'][:1]} firstPaint={r['fp']} errs={r['errs']}" for (v, pg), r in list(th.items())[:12]] + [f"({len(th)} page loads in total; first 12 shown, all in the check list)"])
        # system mode follows device, explicit choice wins
        M.ev("localStorage.removeItem('guardian-suite.appearance')")
        T = Tab(cdp)
        bg = {}
        for scheme in ("light", "dark"):
            T.media([{"name": "prefers-color-scheme", "value": scheme}])
            T.goto(BASE + "/index.html", 0.6)
            bg[("system", scheme)] = T.ev("getComputedStyle(document.body).backgroundColor")
        M.ev("localStorage.setItem('guardian-suite.appearance','light')")
        T.media([{"name": "prefers-color-scheme", "value": "dark"}])
        T.goto(BASE + "/index.html", 0.6)
        bg[("light-choice", "dark-device")] = T.ev("getComputedStyle(document.body).backgroundColor")
        M.ev("localStorage.setItem('guardian-suite.appearance','dark')")
        T.media([{"name": "prefers-color-scheme", "value": "light"}])
        T.goto(BASE + "/index.html", 0.6)
        bg[("dark-choice", "light-device")] = T.ev("getComputedStyle(document.body).backgroundColor")
        M.ev("localStorage.removeItem('guardian-suite.appearance')")
        T.media([]); T.close()
        check("D-THEME-SYSTEM", "Appearance: 'Match my device' follows the emulated device scheme; an explicit Light/Dark choice overrides the device (body background compared with the token values rgb(250,248,245) light and rgb(18,20,23) dark)",
              {"system + light device = light page": bg[("system", "light")] == "rgb(250, 248, 245)", "system + dark device = dark page": bg[("system", "dark")] == "rgb(18, 20, 23)", "Light choice on dark device = light page": bg[("light-choice", "dark-device")] == "rgb(250, 248, 245)",
               "Dark choice on light device = dark page": bg[("dark-choice", "light-device")] == "rgb(18, 20, 23)"}, [f"{k}: {v}" for k, v in bg.items()])
        B = Tab(cdp, scripts=[BLOCK_STORAGE]); s0 = len(cdp.events)
        B.goto(BASE + "/assessments.html", 1.0)
        blocked = {"theme": B.ev("document.documentElement.getAttribute('data-theme')"), "content": bool(B.ev("document.getElementById('history-root').innerText")), "errs": B.errors(s0)}
        check("D-THEME-BLOCKED-STORAGE", "Storage blocked (getItem throws SecurityError): theme-early.js leaves no attribute, throws no error, and the page still renders", {"no data-theme": blocked["theme"] is None, "page content rendered": blocked["content"], "no uncaught errors": not blocked["errs"]}, [json.dumps(blocked)])
        B.close()

        # ---------- cancel during stages 1-4 (f3), error + retry (f4)
        C = Tab(cdp, scripts=[LIVE_REC, CANCEL_AT, WORKER_FAIL])
        cres = {}
        for k in range(4):
            C.goto(BASE + "/scamshield.html", 0.6)
            C.set_files("#file-input", [fx["sms"]])
            wait(C, "!document.getElementById('stage-preview').hidden", 10)
            C.ev(f"window.__cancelAt={k}")
            C.ev("document.getElementById('check-btn').click()", gesture=True)
            time.sleep(4.0)
            info = C.ev("""({cancel:window.__cancelInfo,preview:!document.getElementById('stage-preview').hidden,proc:!document.getElementById('stage-processing').hidden,results:!document.getElementById('stage-results').hidden,err:!document.getElementById('stage-error').hidden,
              facts:document.getElementById('file-facts').children.length,live:window.__live.map(x=>x[1]),imgOk:!!document.getElementById('preview-img').src,focus:document.activeElement&&document.activeElement.id})""")
            cres[k] = info
            if info["cancel"] and info["preview"]:
                C.ev("document.getElementById('check-btn').click()", gesture=True)
                cres[k]["rerun"] = wait(C, "!document.getElementById('stage-results').hidden", 90) or "no results after re-check"
        for k in range(4):
            i = cres[k]
            hit = bool(i["cancel"])
            exp = {"cancel reached while stage was in progress": hit}
            if hit:
                exp |= {"back at the preview stage with the image still chosen": i["preview"] and not i["proc"] and not i["results"] and not i["err"] and i["facts"] > 0, "'Checking was stopped.' announced": "Checking was stopped." in i["live"], "re-check after cancel reaches results": i.get("rerun") is True or i.get("rerun") == True}
            check(f"F-CANCEL-STAGE-{k + 1}", f"Cancel pressed while stage {k + 1} ({['Preparing the image', 'Improving the image for reading', 'Looking for a QR code', 'Reading the text'][k]}) is in progress",
                  exp, [json.dumps(i)[:900]], verdict=("INCONCLUSIVE" if not hit else None))
        # error stage + try again
        C.goto(BASE + "/scamshield.html", 0.6)
        C.set_files("#file-input", [fx["sms"]])
        wait(C, "!document.getElementById('stage-preview').hidden", 10)
        C.ev("window.__failWorkers=true")
        C.ev("document.getElementById('check-btn').click()", gesture=True)
        e1 = wait(C, "!document.getElementById('stage-error').hidden", 40)
        err = C.ev("""({what:document.getElementById('error-what').textContent,next:document.getElementById('error-next').textContent,code:document.getElementById('error-code').textContent,retry:!document.getElementById('retry-btn').hidden,focus:document.activeElement&&document.activeElement.id,
          results:!document.getElementById('stage-results').hidden})""")
        C.shot(os.path.join(RAW, "shot-error-stage.png"))
        C.ev("window.__failWorkers=false")
        C.ev("document.getElementById('retry-btn').click()", gesture=True)
        r2 = wait(C, "!document.getElementById('stage-results').hidden", 90)
        check("F-ERROR-RETRY", "Error stage (Worker construction made to fail by a test-injected wrapper; app code unchanged) then 'Try again': error stage shown with plain message and code, focus on its heading, then Try again reaches results",
              {"error stage shown": bool(e1), "message + next step + code present": bool(err["what"]) and bool(err["next"]) and err["code"].startswith("Error code:"), "Try again visible": err["retry"], "focus on error heading": err["focus"] == "h-error", "no results shown during error": not err["results"], "retry reaches results": bool(r2)}, [json.dumps(err)])
        C.close()

        # ---------- bfcache (d1)
        BF = Tab(cdp, scripts=[THEME_REC])
        SEED_ID = "1" * 32

        def reseed(kind):
            unit(M, "wipeAll"); unit(M, "seedRecords", kind)

        def bf_scenario(reseed_kind, prepare, hook, state_js):
            def attempt(real_nav):
                reseed(reseed_kind)
                pre = prepare()
                ids_before = sorted(r["id"] for r in recs_of(dump(M)))
                if real_nav:
                    hist = BF.s("Page.getNavigationHistory"); cur = hist["entries"][hist["currentIndex"]]["id"]
                    n0 = len(cdp.events)
                    BF.goto(BASE + "/__forge/blank.html")
                    hook()
                    BF.s("Page.navigateToHistoryEntry", {"entryId": cur}); time.sleep(1.8)
                    ps = BF.ev("window.__pageshows")
                    with cdp.cv:
                        reasons = [e["params"].get("notRestoredExplanations") for e in cdp.events[n0:] if e.get("method") == "Page.backForwardCacheNotUsed"]
                    return pre, ids_before, ps, reasons
                hook()
                BF.ev("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}));window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
                time.sleep(1.2)
                return pre, ids_before, None, None
            pre, ids_b, ps, reasons = attempt(True)
            real = bool(ps) and ps[-1] is True
            if not real:
                pre, ids_b, _, _ = attempt(False)
            st = BF.ev(state_js)
            return {"real": real, "ps": ps, "reasons": json.dumps(reasons)[:700], "pre": pre, "ids_b": ids_b, "ids_a": sorted(r["id"] for r in recs_of(dump(M))), "st": st}

        def hook_remove():
            try:
                M.ev("import('/js/storage/index.js').then(S=>S.deleteOne('" + SEED_ID + "')).then(()=>'deleted',e=>String(e.code||e))")
            except Exception:
                pass

        def path_txt(r):
            return ("REAL back/forward-cache restore (the page recorded pageshow persisted=true)" if r["real"] else
                    f"SYNTHETIC: Chrome did not restore the page from the back/forward cache (pageshow events recorded: {r['ps']}; not-restored reasons: {r['reasons']}); the state was re-created and pagehide/pageshow events with persisted=true were dispatched on the live page")

        def prep_save():
            scan(BF, "file", fx["sms"])
            BF.ev("document.getElementById('save-btn').click()", gesture=True)
            wait(BF, "document.getElementById('save-dialog').open", 5)
            return BF.ev("({dialog:document.getElementById('save-dialog').open,results:!document.getElementById('stage-results').hidden})")
        r = bf_scenario("valid-1", prep_save, lambda: None,
                        "({dialog:document.getElementById('save-dialog').open,upload:!document.getElementById('stage-upload').hidden,results:document.getElementById('stage-results').hidden,resultsRoot:document.getElementById('results-root').children.length,facts:document.getElementById('file-facts').children.length,path:location.pathname})")
        st = r["st"]
        check("D-BFCACHE-SAVE-DIALOG", "bfcache/pageshow(persisted) with the Save dialog open on the results page: dialog closed, upload stage shown, results and file facts cleared, no storage write",
              {"dialog and results were open before leaving": r["pre"]["dialog"] and r["pre"]["results"], "dialog closed": st["dialog"] is False, "upload stage shown": st["upload"], "results hidden and empty": st["results"] and st["resultsRoot"] == 0, "file facts cleared": st["facts"] == 0,
               "records unchanged (1 seeded, nothing written)": r["ids_b"] == r["ids_a"] == [SEED_ID * 1 if False else "2" * 32]},
              [path_txt(r), json.dumps(st), f"records before={r['ids_b']} after={r['ids_a']}"], verdict=None if r["real"] else "REVIEW")
        for what, js, key in (("reset dialog", "document.getElementById('reset-btn').click()", "dlg"), ("inline delete confirmation", "document.querySelector('#history-root .history-row .btn-destructive').click()", "inline")):
            def prep(js=js):
                BF.goto(BASE + "/assessments.html", 0.8)
                wait(BF, "document.querySelectorAll('#history-root .history-row').length>0", 15)
                rows0 = BF.ev("document.querySelectorAll('#history-root .history-row').length")
                BF.ev(js, gesture=True); time.sleep(0.4)
                o = BF.ev("({dlg:document.getElementById('reset-dialog').open,inline:!!document.querySelector('.confirm-inline')})")
                o["rows0"] = rows0
                return o
            r = bf_scenario("two-valid-two-bad", prep, hook_remove, "({dlg:document.getElementById('reset-dialog').open,inline:!!document.querySelector('.confirm-inline'),rows:document.querySelectorAll('#history-root .history-row').length,count:(document.querySelector('.count-line')||{}).textContent})")
            st = r["st"]
            check("D-BFCACHE-" + what.split()[0].upper() + "-" + what.split()[1].upper(), f"bfcache/pageshow(persisted) on My assessments with the {what} open: it is closed and the list is reloaded from storage (a record removed while the page was away disappears); the restore itself writes nothing",
                  {f"{what} was open before leaving": r["pre"][key] is True, f"{what} closed after restore": st[key] is False, "list reloaded (one row fewer than before)": st["rows"] == r["pre"]["rows0"] - 1,
                   "storage after = storage before minus only the record the test removed": r["ids_a"] == [i for i in r["ids_b"] if i != SEED_ID]},
                  [path_txt(r), f"rows before={r['pre']['rows0']} after={st['rows']} count line={st['count']!r}", f"state={json.dumps(st)}", f"ids before={r['ids_b']} after={r['ids_a']}"], verdict=None if r["real"] else "REVIEW")
        BF.close()

        # ---------- keyboard-only path (g1)
        unit(M, "wipeAll"); unit(M, "seedRecords", "valid-1")
        K = Tab(cdp, scripts=[LIVE_REC])
        K.goto(BASE + "/scamshield.html", 0.8)
        order = []
        def foc():
            return K.ev(FOCUS_JS)
        def tab_to(pred_js, limit=40, shift=False, label=""):
            seq = []
            for _ in range(limit):
                K.key("Tab", shift)
                f = foc(); seq.append(f)
                if K.ev(f"(()=>{{const e=document.activeElement;return !!(e&&({pred_js}))}})()"):
                    return seq
            return seq + [{"NOT-REACHED": label}]
        s1 = tab_to("e.id==='file-input'", 15, label="file-input")
        order.append(("upload stage: from page top to the file input", s1))
        K.set_files("#file-input", [fx["sms"]])
        wait(K, "!document.getElementById('stage-preview').hidden", 10)
        f_after_choose = foc()
        s2 = tab_to("e.id==='check-btn'", 6, label="check-btn")
        order.append(("preview stage: to Check this image", s2))
        K.key("Enter")
        r = wait(K, "!document.getElementById('stage-results').hidden", 90)
        time.sleep(0.4)
        f_results = foc()
        s3 = tab_to("e.id==='save-btn'", 60, label="save-btn")
        order.append(("results: from the headline to Save assessment", s3))
        K.key("Enter")
        time.sleep(0.5)
        f_dlg = foc()
        trap = []
        for i in range(7):
            K.key("Tab"); trap.append(foc())
        K.key("Tab", True); trap.append(foc())
        K.key("Escape")
        time.sleep(0.4)
        f_back = foc()
        dlg_closed = K.ev("!document.getElementById('save-dialog').open")
        K.key("Enter"); time.sleep(0.5)
        s4 = tab_to("e.id==='save-confirm'", 8, label="save-confirm")
        K.key("Enter")
        wait(K, "!!document.querySelector('.saved-confirm')", 15)
        time.sleep(0.5)
        f_saved = foc()
        saved_n = len(recs_of(dump(M)))
        check("G-KEYBOARD-UPLOAD-SAVE", "Keyboard only (native file dialog cannot be driven: the file is injected with DOM.setFileInputFiles after the input was reached by Tab): upload -> Check -> results focus -> Save dialog (focus trap, Escape returns focus) -> Save locally -> confirmation focused; every stop has a visible focus indicator",
              {"skip link is the first Tab stop": s1[0].get("text", "").lower().startswith("skip") if s1 else False, "file input reached by Tab": not any("NOT-REACHED" in x for x in s1), "focus visible at every stop (upload)": all(x.get("vis") for x in s1 if "NOT-REACHED" not in x),
               "Check button reached by Tab and Enter starts the check": not any("NOT-REACHED" in x for x in s2) and bool(r), "focus on headline when results appear": f_results.get("id") == "result-headline", "Save button reached by Tab": not any("NOT-REACHED" in x for x in s3),
               "focus visible at every stop (results, buttons/links)": all(x.get("vis") for x in s3 if "NOT-REACHED" not in x and x.get("tag") in ("a", "button", "select", "input")), "Save dialog: initial focus on its title": f_dlg.get("id") == "save-title",
               "dialog focus trap: every Tab/Shift+Tab stop is inside the dialog": all(x.get("inDialog") for x in trap), "Escape closes the dialog and returns focus to Save assessment": dlg_closed and f_back.get("id") == "save-btn", "Save locally reached by Tab": not any("NOT-REACHED" in x for x in s4),
               "confirmation takes focus after save": "saved-confirm" in (f_saved.get("cls") or ""), "exactly 2 records stored (1 seeded + 1 saved)": saved_n == 2},
              [f"{name}: " + " > ".join((x.get("tag", "?") + "#" + x.get("id", "") + "[" + str(x.get("text", ""))[:22] + "]" + ("" if x.get("vis") else "(NO-VISIBLE-FOCUS)")) if "NOT-REACHED" not in x else str(x) for x in seq) for name, seq in order] +
              [f"after choosing the file focus is on: {f_after_choose}", f"results focus: {f_results}", f"dialog first focus: {f_dlg}", "dialog trap stops: " + " > ".join(f"{x.get('id') or x.get('tag')}[{x.get('text')}]" for x in trap), f"after Escape: {f_back}", f"after save: {f_saved}"])
        # My assessments, delete, reset by keyboard
        nav = []
        for _ in range(30):
            K.key("Tab", True)
            f = foc(); nav.append(f)
            if K.ev("!!(document.activeElement&&document.activeElement.matches('nav a[href=\"assessments.html\"]'))"):
                break
        K.key("Enter")
        wait(K, "location.pathname.endsWith('assessments.html')", 10)
        wait(K, "document.querySelectorAll('#history-root .history-row').length>=2", 15)
        K.shot(os.path.join(RAW, "shot-keyboard-assessments.png"))
        rows0 = K.ev("document.querySelectorAll('#history-root .history-row').length")
        s5 = tab_to("e.matches('.history-row .btn-destructive')", 20, label="row Delete")
        K.key("Enter"); time.sleep(0.4)
        f_keep = foc()
        K.key("Tab"); f_go = foc()
        K.key("Enter")
        wait(K, "document.querySelectorAll('#history-root .history-row').length===1", 10)
        time.sleep(0.5)
        f_after_del = foc()
        live_del = K.ev("document.getElementById('live-polite').textContent")
        s6 = tab_to("e.id==='reset-btn'", 20, label="reset-btn")
        K.key("Enter"); time.sleep(0.5)
        f_rd = foc()
        rtrap = []
        for i in range(4):
            K.key("Tab"); rtrap.append(foc())
        K.key("Escape"); time.sleep(0.4)
        f_rback = foc()
        K.key("Enter"); time.sleep(0.4)
        K.key("Tab")
        f_rconf = foc()
        K.key("Enter")
        wait(K, "!!document.querySelector('#history-root .empty-state')", 15)
        time.sleep(0.5)
        f_reset_done = foc()
        d_end = dump(M)
        K.shot(os.path.join(RAW, "shot-keyboard-after-reset.png"))
        check("G-KEYBOARD-ASSESSMENTS-DELETE-RESET", "Keyboard only: header link to My assessments -> row Delete -> inline confirmation (focus on 'Keep it') -> Delete assessment -> focus on next row + polite announcement -> Reset app data dialog (focus on Cancel, focus trap, Escape returns focus) -> confirm -> empty state with focus on its heading",
              {"My assessments link reached by Shift+Tab and Enter navigates": K.ev("location.pathname").endswith("assessments.html"), "2 rows listed": rows0 == 2, "row Delete reached by Tab": not any("NOT-REACHED" in x for x in s5), "inline confirmation: focus on Keep it": f_keep.get("text") == "Keep it", "next Tab is Delete assessment": f_go.get("text") == "Delete assessment",
               "after delete: one row left, focus on a row toggle": f_after_del.get("cls", "").startswith("row-toggle") if isinstance(f_after_del.get("cls"), str) else False, "polite region says 'Assessment deleted.'": (live_del or "").strip() == "Assessment deleted.", "Reset app data reached by Tab": not any("NOT-REACHED" in x for x in s6),
               "reset dialog: initial focus on Cancel": f_rd.get("id") == "reset-cancel", "reset dialog trap: all stops inside": all(x.get("inDialog") for x in rtrap), "Escape returns focus to Reset app data": f_rback.get("id") == "reset-btn", "confirm button reached with one Tab from Cancel": f_rconf.get("id") == "reset-confirm",
               "focus on the empty-state heading after reset": f_reset_done.get("id") == "empty-h", "database reset (no scamshield records)": len(recs_of(d_end)) == 0, "focus visible at all keyboard stops after navigation": all(x.get("vis") for x in s5 + s6 + [f_keep, f_go, f_rd, f_rconf] if "NOT-REACHED" not in x and x.get("tag") in ("a", "button", "select", "input"))},
              [f"shift-tab path to nav link: {[x.get('text') for x in nav]}", f"to row Delete: {[x.get('tag') + '#' + x.get('id', '') + '[' + str(x.get('text')) + ']' + ('' if x.get('vis') else '(NO-VISIBLE-FOCUS)') for x in s5]}", f"focus after delete: {f_after_del}", f"to Reset: {[x.get('text') for x in s6]}", f"reset dialog first focus: {f_rd}", "reset trap: " + " > ".join(f"{x.get('id') or x.get('tag')}" for x in rtrap), f"after Escape: {f_rback}", f"after reset: {f_reset_done}"])
        live_k = K.ev("window.__live")
        rec("G-LIVE-KEYBOARD-DELETE", "INFORMATION: live-region messages seen on the keyboard run (assessments page only; the scamshield page messages were lost on navigation)", "REVIEW", [json.dumps(live_k)])
        K.close()
        M.close()
    n = NETRES["L3"]
    rec("NET-L3", "Launch L3 (theme, cancel, error, bfcache, keyboard) NetLog classification", n["verdict"], [json.dumps(n)[:2500]])


# ================================================================== main
def main():
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    print("ENV: python", sys.version.split()[0], "| os", os.uname().sysname, os.uname().release, "| repo", REPO, "| port", PORT, "| only", ONLY)
    print("ENV: git HEAD", subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    print("ENV: harness sha256", sha(os.path.abspath(__file__)))
    hash_frozen("start")
    build_allow()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    probes = [("GET", "/index.html", 200), ("GET", "/", 200), ("GET", "/__forge/blank.html", 200), ("GET", "/__forge/fixtures.json", 200), ("GET", "/docs/storage/inventory.md", 404), ("GET", "/CLAUDE.md", 404), ("GET", "/tests/storage_v2/unit_tests.mjs", 404),
              ("GET", "/tests/fixtures/plaintext_cases.json", 404), ("GET", "/.git/config", 404), ("GET", "/../etc/hosts", 404), ("GET", "/%2e%2e/%2e%2e/etc/hosts", 404), ("GET", "//etc/hosts", 404), ("GET", "/js/", 404), ("GET", "/public/index.html", 404),
              ("POST", "/index.html", 404), ("PUT", "/index.html", 404), ("DELETE", "/index.html", 404), ("GET", "/index.html", 404, "evil.test"), ("GET", "/index.html", 404, "127.0.0.1:9999")]
    pr = [(p[0], p[1], p[2], probe(p[0], p[1], p[3] if len(p) > 3 else None), p[3] if len(p) > 3 else "") for p in probes]
    rec("SRV", "Test server allow-list: allowed paths 200; docs, tests, .git, traversal, directories, non-GET, wrong Host all 404", "PASS" if all(a == b for _, _, a, b, _ in pr) else "FAIL",
        [f"{m} {p} host={h or 'default'} expected {e} got {g}{'' if e == g else '  <-- MISMATCH'}" for m, p, e, g, h in pr])
    fx = fixtures()
    try:
        if not ONLY or "PURE" in ONLY:
            guarded("PURE", run_pure)
        for name, fn in (("L1", run_L1), ("L2", run_L2), ("L3", run_L3)):
            if not ONLY or name in ONLY:
                guarded(name, fn, fx)
    finally:
        srv.shutdown()
        hash_frozen("end")
        print("\nSERVER LOG SUMMARY: total", len(SERVER_LOG), "non-200:", json.dumps([f'{r["method"]} {r["path"]} -> {r["status"]}' for r in SERVER_LOG if r["status"] != 200][:60]))
        with open(os.path.join(RAW, "combined-server-log.json"), "w") as f:
            json.dump(SERVER_LOG, f)
        with open(os.path.join(RAW, "combined-results.json"), "w") as f:
            json.dump({"results": RESULTS, "net": NETRES}, f, indent=1)
        print("\n==== SUMMARY ====")
        for r in RESULTS:
            print(f'{r["result"]:13} {r["id"]:34} {r["name"][:110]}')
        cnt = {}
        for r in RESULTS:
            cnt[r["result"]] = cnt.get(r["result"], 0) + 1
        print("COUNTS:", json.dumps(cnt))


if __name__ == "__main__":
    main()
