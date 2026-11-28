#!/usr/bin/env python3
"""Forge: combined verification 2 (2026-11-25): local header runtime, D4 conditional checks, P9/F8, regressions.
Stdlib only, headless Chrome over a CDP pipe, loopback only (127.0.0.1), synthetic data only. Never contacts an external service.

Usage (one planned run per batch):
  python3 -I tests/combined_verification_2.py <chrome> <workdir> <rawdir> [--only LA,LB,LC,PURE] [--port 8791]

What it serves (allow-list; everything else is a 404 whose BODY is public/404.html, see STATUS note in the evidence file):
  every non-dot file under public/, "/", the extensionless aliases of the HTML pages (not /index, not /404), and test-only paths under
  /__forge/ and a few probe files whose URLs deliberately fall under a real header rule (see PROBE_ROUTES).
Response headers come from netlify.toml, parsed with tomllib, applied PER PATH under the spec's matching assumption (exact, or dir/* at any
depth). THIS IS OUR LOCAL MODEL OF NETLIFY: real wildcard depth (F1) and real 404 header behaviour (F2) can only be confirmed on a
hosted preview, which is not authorized.

Reuses CDP/Tab/Launch/rec/check from tests/combined_verification.py (imported; its argv parsing gives CHROME, WORK, RAW, PORT).
FORGE CANNOT VERIFY ITS OWN TEST CODE: these tests are evidence about the app, not proof that the tests are right.
"""
import base64, difflib, hashlib, http.server, json, os, re, sys, threading, time, tomllib, traceback, urllib.parse

if len(sys.argv) < 4:
    sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combined_verification as CV  # noqa: E402  (argv: chrome, workdir, rawdir, --only, --port)
import header_coverage_check as HC  # noqa: E402

CHROME, WORK, RAW, PORT, BASE = CV.CHROME, CV.WORK, CV.RAW, CV.PORT, CV.BASE
REPO, PUB, FIXD = CV.REPO, CV.PUB, CV.FIXD
ONLY = CV.ONLY
rec, check, guarded = CV.rec, CV.check, CV.guarded
PROBES_DIR = os.path.join(REPO, "tests", "h_probes")
DECISION = open(os.path.join(REPO, "docs", "privacy", "d4-owner-decision-2026-11-25.md"), encoding="utf-8").read()

EXPECTED_B = ("data:application/octet-stream;base64",)   # ADR-0002 Concern B: one expected connect-src violation (data:) per OpenCV init
RULES = tomllib.load(open(os.path.join(REPO, "netlify.toml"), "rb"))["headers"]
POL = HC.spec_policies()
HEADERS_ON = [True]          # a global switch used only for the no-CSP timing baseline
SERVER_LOG, SLOCK = [], threading.Lock()

# ---- 2026-11-26 (Natty-authorized): the no-header baseline probes no longer try REAL external names. They go to a CONTROLLED loopback destination:
# the test-only name EXT_HOST is mapped by --host-resolver-rules to the local server B (127.0.0.1:B_PORT) in the dedicated launch "LAW" only.
EXT_HOST = "probe-ext.test"
B_PORT = (int(sys.argv[sys.argv.index("--b-port") + 1]) if "--b-port" in sys.argv else PORT + 1)
EXT = f"http://{EXT_HOST}:{B_PORT}"
EXTWS = f"ws://{EXT_HOST}:{B_PORT}"
B_LOG = []
EXT_MAP_ON = [False]

# URL (virtual) -> file. Probe routes: headers come from the rule matching the URL, or from HDR_ALIAS (header copy of another rule's strings).
PROBE_ROUTES = {
    "/__forge/blank.html": os.path.join(REPO, "tests", "storage_v2", "blank.html"),
    "/__forge/unit_tests.mjs": os.path.join(REPO, "tests", "storage_v2", "unit_tests.mjs"),
    "/__forge/fixtures.json": os.path.join(REPO, "tests", "analysis", "fixtures.json"),
    "/__forge/qr_benign.png": os.path.join(FIXD, "qr_benign.png"),
    "/workers/opencv/h5-probe.js": os.path.join(PROBES_DIR, "opencv-probe.js"),          # real rule /workers/opencv/*  (W-OPENCV)
    "/__forge/weak-opencv-probe.js": os.path.join(PROBES_DIR, "opencv-probe.js"),        # no header (weaker baseline)
    "/__forge/ocr-probe.js": os.path.join(PROBES_DIR, "ocr-probe.js"),                   # header copy of /workers/tesseract/worker.min.js
    "/__forge/weak-ocr-probe.js": os.path.join(PROBES_DIR, "ocr-probe.js"),
    "/js/__forge-inert-probe.js": os.path.join(PROBES_DIR, "inert-probe.js"),            # real rule /js/*  (INERT-SCRIPT)
    "/__forge/weak-inert-probe.js": os.path.join(PROBES_DIR, "inert-probe.js"),
    "/__forge/nocsp-sink-worker.js": os.path.join(PROBES_DIR, "sink-worker.js"),
    "/js/__forge-eval-probe.js": os.path.join(PROBES_DIR, "page-eval-probe.js"),
    "/assets/__forge-script.svg": os.path.join(PROBES_DIR, "svg-with-script.svg"),       # real rule /assets/*  (INERT-ASSET, sandbox)
    "/__forge/svg-noheader.svg": os.path.join(PROBES_DIR, "svg-with-script.svg"),
}
HDR_ALIAS = {"/__forge/ocr-probe.js": "/workers/tesseract/worker.min.js"}
MIME = dict(CV.MIME, **{".svg": "image/svg+xml"})
ALLOW = {}
NOT_FOUND_BODY = open(os.path.join(PUB, "404.html"), "rb").read()


_orig_chrome_flags = CV.C2.chrome_flags


def _flags_with_ext(netlog, profile, nav_port=None):
    """Only while a LaunchCtl is starting: put the single controlled mapping BEFORE the catch-all (first matching rule wins). Everything else still fails to resolve."""
    fl = list(_orig_chrome_flags(netlog, profile, nav_port))
    if EXT_MAP_ON[0]:
        fl = [("--host-resolver-rules=" + f"MAP {EXT_HOST} 127.0.0.1:{B_PORT} , " + f.split("=", 1)[1]) if f.startswith("--host-resolver-rules=") else f for f in fl]
    return fl


CV.C2.chrome_flags = _flags_with_ext


def build_allow():
    for root, _, files in os.walk(PUB):
        for fn in files:
            if not fn.startswith("."):
                full = os.path.join(root, fn)
                rel = "/" + os.path.relpath(full, PUB).replace(os.sep, "/")
                ALLOW[rel] = full
                if rel.endswith(".html") and rel not in ("/index.html", "/404.html"):
                    ALLOW[rel[:-5]] = full        # pretty-URL alias (our model); /index and /404 are NOT aliased (known gap)
    ALLOW["/"] = os.path.join(PUB, "index.html")
    ALLOW.update(PROBE_ROUTES)


def rule_for(path):
    p = HDR_ALIAS.get(path, path)
    m = [r for r in RULES if HC.matches(r["for"], p)]
    return m[0] if len(m) == 1 else None


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def _serve(self, head_only=False):
        raw = self.path
        path = urllib.parse.unquote(raw.split("?", 1)[0].split("#", 1)[0])
        host = self.headers.get("Host", "")
        status, body, ctype, hdrs, note = 404, NOT_FOUND_BODY, "text/html", {}, "404-page-body-no-headers"
        if host != f"127.0.0.1:{PORT}":
            status, body, ctype, note = 404, b"bad host\n", "text/plain", "bad-host"
        elif path == "/__forge/sink":
            status, body, ctype, note = 200, b"ok\n", "text/plain", "sink"
        elif path in ALLOW:
            try:
                with open(ALLOW[path], "rb") as f:
                    body = f.read()
                if ALLOW[path].startswith(PROBES_DIR) and ALLOW[path].endswith(".js"):
                    body = body.replace(b"__EXTWS__", EXTWS.encode()).replace(b"__EXT__", EXT.encode())     # controlled destination, see EXT_HOST
                status, ctype, note = 200, MIME.get(os.path.splitext(ALLOW[path])[1], "application/octet-stream"), "file"
                r = rule_for(path) if HEADERS_ON[0] else None
                hdrs = dict(r["values"]) if r else {}
            except OSError:
                status, body, ctype, note = 404, b"unreadable\n", "text/plain", "unreadable"
        with SLOCK:
            SERVER_LOG.append({"method": self.command, "path": path if path != "/__forge/sink" else raw[:120], "status": status, "host": host, "note": note,
                               "csp": hdrs.get("Content-Security-Policy"), "nhdr": len(hdrs), "t": time.time()})
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        for k, v in hdrs.items():
            self.send_header(k, v)
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def do_GET(self):
        self._serve()

    def do_HEAD(self):
        self._serve(True)

    def _other(self):
        with SLOCK:
            SERVER_LOG.append({"method": self.command, "path": self.path[:120], "status": 404, "host": self.headers.get("Host", ""), "note": "non-GET", "csp": None, "nhdr": 0, "t": time.time()})
        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _other


class HB(http.server.BaseHTTPRequestHandler):
    """Server B: the controlled stand-in for 'another origin'. Loopback only. Logs EVERY request. Only the Host EXT_HOST:B_PORT is served (200, synthetic body); anything else is 404."""
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def _serve(self):
        host = self.headers.get("Host", "")
        path = self.path.split("?", 1)[0]
        ok = host == f"{EXT_HOST}:{B_PORT}"
        body = (b"/* forge synthetic B */\n" if path.endswith(".js") else b"forge synthetic B\n") if ok else b"bad host\n"
        with SLOCK:
            B_LOG.append({"method": self.command, "path": self.path[:120], "host": host, "status": 200 if ok else 404, "upgrade": self.headers.get("Upgrade"), "t": time.time()})
        self.send_response(200 if ok else 404)
        self.send_header("Content-Type", "application/javascript" if path.endswith(".js") else "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_GET = do_HEAD = do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _serve


def b_hits(since=0, tag=None):
    with SLOCK:
        rows = B_LOG[since:]
    return [f'{r["method"]} {r["host"]}{r["path"]}' for r in rows]


def probe(method, path, host=None):
    import http.client
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=5)
    c.putrequest(method, path, skip_host=True)
    c.putheader("Host", host or f"127.0.0.1:{PORT}")
    c.endheaders()
    r = c.getresponse()
    body = r.read()
    hdr = {k.lower(): v for k, v in r.getheaders()}
    c.close()
    return r.status, hdr, len(body)


def sink_hits(tag=None, since=0):
    with SLOCK:
        rows = SERVER_LOG[since:]
    return [r["path"] for r in rows if r["path"].startswith("/__forge/sink") and (tag is None or f"tag={tag}" in r["path"])]


# ------------------------------------------------------------------ in-page scripts
VIOL_JS = r"""(()=>{window.__v=[];document.addEventListener('securitypolicyviolation',e=>window.__v.push({d:e.effectiveDirective,b:String(e.blockedURI||'').slice(0,100),disp:e.disposition,s:String(e.sourceFile||'').slice(-60)}),true)})()"""
# Fault injection for the P9/F8, P4c and P9b tests. Flags are flipped from the harness after the page is ready.
FAULT_JS = r"""(()=>{window.__fault=null;window.__failDelete=false;window.__lie=false;
const add=IDBObjectStore.prototype.add;
IDBObjectStore.prototype.add=function(...a){const f=window.__fault;
 if(f==='QUOTA')throw new DOMException('forge quota','QuotaExceededError');
 if(f==='UNKNOWN')throw new Error('forge unknown');
 if(f==='ABORTED'){const r=add.apply(this,a);try{this.transaction.abort()}catch(e){};return r}
 return add.apply(this,a)};
const del=IDBObjectStore.prototype.delete;
IDBObjectStore.prototype.delete=function(...a){if(window.__failDelete)throw new DOMException('forge delete failure','QuotaExceededError');return del.apply(this,a)};
const d=Object.getOwnPropertyDescriptor(IDBTransaction.prototype,'oncomplete');
Object.defineProperty(IDBTransaction.prototype,'oncomplete',{configurable:true,get(){return d.get.call(this)},set(fn){
 if(window.__lie){const self=this;d.set.call(this,function(ev){window.__lie=false;const h=self.onabort;if(h)h.call(self,ev)})}else d.set.call(this,fn)}});
const idb=Object.getOwnPropertyDescriptor(window,'indexedDB');
if(idb&&idb.get){window.__noIdb=false;Object.defineProperty(window,'indexedDB',{configurable:true,get(){if(window.__noIdb)throw new DOMException('forge storage blocked','SecurityError');return idb.get.call(window)}})}
})()"""
# WeakRef, not a strong list: a strong reference would itself keep the detached results tree (and the closures that hold the OCR text) alive and
# invalidate the heap check (found in development run 4: the harness, not the app, was the retainer).
CANVAS_REC = r"""(()=>{window.__cv=[];const ce=document.createElement.bind(document);document.createElement=function(t,...a){const e=ce(t,...a);if(String(t).toLowerCase()==='canvas')window.__cv.push(new WeakRef(e));return e}})()"""
OPEN_REC = r"""(()=>{window.__open=[];const o=window.open;window.open=function(...a){window.__open.push(String(a[0]));return null}})()"""
WORKER_INSTALL = r"""(()=>{try{
 self.addEventListener('securitypolicyviolation',e=>console.log('CSPV '+JSON.stringify({d:e.effectiveDirective,b:String(e.blockedURI||'').slice(0,80),disp:e.disposition})),true);
 console.log('INSTALLED listener');
 if(__CANARY__){const F=self.Function;self.Function=new Proxy(F,{construct(t,a,n){console.log('FNCANARY construct '+JSON.stringify(a).slice(0,100));return Reflect.construct(t,a,n===self.Function?t:n)},apply(t,th,a){console.log('FNCANARY call '+JSON.stringify(a).slice(0,100));return Reflect.apply(t,th,a)}});console.log('INSTALLED Function canary')}
}catch(e){console.log('INSTALL-ERR '+e)}})()"""


def jq(s):
    return json.dumps(s)


# ------------------------------------------------------------------ worker watcher (CDP auto-attach; the real worker files are NOT modified)
class Watch:
    """Attaches to every worker the page starts, pauses it, installs a securitypolicyviolation listener (and, for the OCR worker only, a
    Function canary) through Runtime.evaluate, resumes it, and records console output, Log entries, exceptions and requests per worker."""

    def __init__(self, cdp, tab):
        self.cdp, self.tab = cdp, tab
        self.sessions = {}
        with cdp.cv:
            self.idx = len(cdp.events)
        self.run = True
        self.errors = []
        tab.s("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True})
        self.th = threading.Thread(target=self.loop, daemon=True)
        self.th.start()

    def loop(self):
        while self.run:
            with self.cdp.cv:
                evs = self.cdp.events[self.idx:]
                self.idx += len(evs)
            for e in evs:
                try:
                    self.handle(e)
                except Exception as ex:  # noqa
                    self.errors.append(repr(ex)[:200])
            time.sleep(0.01)

    def stop(self):
        time.sleep(0.4)
        self.run = False
        self.th.join(3)

    def handle(self, e):
        m, p, sid = e.get("method"), e.get("params", {}), e.get("sessionId")
        if m == "Target.attachedToTarget":
            ti, ns = p["targetInfo"], p["sessionId"]
            r = {"type": ti["type"], "url": ti["url"], "console": [], "log": [], "exc": [], "reqs": [], "resp": [], "t0": time.time()}
            self.sessions[ns] = r
            canary = ti["type"] == "worker" and ti["url"].endswith("/workers/tesseract/worker.min.js")
            for meth, prm in (("Runtime.enable", {}), ("Log.enable", {}), ("Network.enable", {}),
                              ("Runtime.evaluate", {"expression": WORKER_INSTALL.replace("__CANARY__", "true" if canary else "false")}),
                              ("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True}),
                              ("Runtime.runIfWaitingForDebugger", {})):
                try:
                    self.cdp.send(meth, prm, ns, 10)
                except Exception as ex:  # noqa
                    r.setdefault("attach_errors", []).append(f"{meth}: {str(ex)[:80]}")
            return
        r = self.sessions.get(sid)
        if r is None:
            return
        if m == "Runtime.consoleAPICalled":
            r["console"].append(" ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", []))[:300])
        elif m == "Log.entryAdded":
            r["log"].append(f'{p["entry"].get("source")}/{p["entry"].get("level")}: {p["entry"].get("text", "")[:240]}')
        elif m == "Runtime.exceptionThrown":
            r["exc"].append(json.dumps(p.get("exceptionDetails", {}))[:240])
        elif m == "Network.requestWillBeSent":
            r["reqs"].append(p["request"]["url"].split("?")[0])
        elif m == "Network.responseReceived":
            r["resp"].append((p["response"]["url"].split("?")[0], p["response"].get("status")))

    def workers(self, suffix=None):
        return {s: r for s, r in self.sessions.items() if r["type"] in ("worker", "shared_worker", "service_worker") and (suffix is None or r["url"].split("?")[0].endswith(suffix))}


def new_tab(cdp, extra=(), watch=False, viol=True):
    scripts = [CV.LIVE_REC] + ([VIOL_JS] if viol else []) + list(extra)
    T = CV.Tab(cdp, scripts=scripts)
    T.s("Network.enable")
    T.watch = Watch(cdp, T) if watch else None
    return T


def doc_headers(T, i0, suffix):
    """Headers of the Document response whose URL path ends with suffix, from CDP Network.responseReceived (browser-side view)."""
    with T.cdp.cv:
        evs = [e for e in T.cdp.events[i0:] if e.get("method") == "Network.responseReceived" and e.get("sessionId") == T.sid]
    for e in evs:
        resp = e["params"]["response"]
        if e["params"].get("type") == "Document" and urllib.parse.unquote(urllib.parse.urlsplit(resp["url"]).path) == urllib.parse.unquote(suffix):
            return {k.lower(): v for k, v in resp["headers"].items()}, resp["status"]
    return None, None


def viol(T):
    return T.ev("window.__v||[]")


def wait_idle(T, s=0.4):
    time.sleep(s)


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def accuracy(expected, got):
    e, g = " ".join(expected.split()), " ".join(got.split())
    ew, gw = e.split(), g.split()
    wa = max(0.0, 1 - lev(ew, gw) / max(1, len(ew)))
    ca = max(0.0, 1 - lev(e, g) / max(1, len(e)))
    return {"exact": e == g, "word_acc": round(wa, 4), "char_acc": round(ca, 4), "word_dist": lev(ew, gw), "char_dist": lev(e, g)}


OCR_TEXT_JS = r"""(()=>{const h=[...document.querySelectorAll('h4')].find(x=>x.textContent==='Text we read');if(!h)return null;let n=h.nextElementSibling;const b=n&&n.querySelector('.evidence-block');return b?b.textContent:null})()"""
FIND_TEXT_JS = r"""((t)=>{const out=[];for(const e of document.querySelectorAll('body *')){if(e.textContent===t&&![...e.children].some(c=>c.textContent===t)){const w=e.closest('[data-wording]');out.push({tag:e.tagName.toLowerCase(),id:e.id,marker:w?w.dataset.wording:null,vis:e.checkVisibility(),inDialog:!!e.closest('dialog'),dialogOpen:!!e.closest('dialog[open]'),theme:document.documentElement.getAttribute('data-theme')})}}return out})"""
CONTRAST_JS = r"""((t)=>{function p(c){const m=c.match(/rgba?\(([^)]+)\)/);if(!m)return null;const q=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return {r:q[0],g:q[1],b:q[2],a:q.length>3?q[3]:1}}
function L(c){const f=v=>{v/=255;return v<=0.03928?v/12.92:((v+0.055)/1.055)**2.4};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b)}
function bg(el){let n=el;while(n){const c=p(getComputedStyle(n).backgroundColor);if(c&&c.a>0.99)return c;n=n.parentElement}return p(getComputedStyle(document.body).backgroundColor)}
for(const e of document.querySelectorAll('body *')){if(e.textContent===t&&![...e.children].some(c=>c.textContent===t)&&e.checkVisibility()){const fg=p(getComputedStyle(e).color),b=bg(e);if(!fg||!b)return null;const a=L(fg),c=L(b);return Math.round(((Math.max(a,c)+0.05)/(Math.min(a,c)+0.05))*100)/100}}return null})"""


def find_text(T, text):
    return T.ev(f"{FIND_TEXT_JS}({jq(text)})")


def contrast_of(T, text):
    return T.ev(f"{CONTRAST_JS}({jq(text)})")


def set_theme(M, value):
    if value:
        M.ev(f"localStorage.setItem('guardian-suite.appearance',{jq(value)})")
    else:
        M.ev("localStorage.removeItem('guardian-suite.appearance')")


def dec_has(text):
    """Guard against a typo in this file: every expected wording string must occur verbatim in the owner decision document."""
    return text in DECISION


# ------------------------------------------------------------------ expected wording: transcribed from docs/privacy/d4-owner-decision-2026-11-25.md (NOT from copy.js)
W = {
    "P1a": "Assessments are not saved automatically.",
    "P3-title": "Save this assessment?",
    "P3a": "Assessments are not saved automatically. You choose whether to save this one.",
    "P3-keeps": ["When you checked (date and time)", "The overall result", "A short summary and the kinds of warning signs noted",
                 "Notes about anything that could not be read or checked",
                 "Technical information used to manage your saved assessment (a random ID, app version and data-format version)."],
    "P3-notkeeps": ["Your image or its file name", "The text read from your image", "Any links or QR code contents"],
    "P3-where1": "Your saved assessment will be stored locally in this browser.",
    "P3-where2": "If you share this browser profile with someone else, they may be able to view your saved assessments.",
    "P3-delete": "You can delete it at any time from My assessments.",
    "P4": "Saved in this browser. You can find it in My assessments.",
    "P4b": "Removed. This saved assessment is no longer in My assessments.",
    "P4c": "We couldn't remove this saved assessment. You can check My assessments and try deleting it there.",
    "P5": "This result is not saved automatically. If you want to keep a summary for later, choose Save assessment.",
    "P6": "Saved assessments are stored in this browser. You can delete individual assessments from your history, or use Reset app data to delete all saved assessments.",
    "P8": "A saved assessment keeps a short summary only: the date and time, the overall result, the kinds of warning signs noted and any limits. It does not include your image, the text read from it, or any links or QR code contents.",
    "T17": "Delete this saved assessment? It will be removed from My assessments.",
    "P13": "Reset app data removes both your readable and unreadable saved assessments. Your appearance setting is kept.",
    "T16": "Deletes all saved assessments in this browser, including any that could not be read. Your appearance setting is kept.",
    "O5": "Your browser may keep traces outside the app's control; browser site settings can clear more.",
    "P14": "Deletion is waiting for other open copies of Guardian Suite to close. Please close any other Guardian Suite tabs or windows. Saved assessments can't be shown until deletion finishes.",
    "P9": "We couldn't save this assessment, and it was not added to My assessments. Your result is still on screen.",
    "P9c": "We couldn't confirm whether this assessment was saved. Your result is still on screen. To check, open My assessments in a new tab. If it is there, you don't need to save it again.",
    "P14b": "Another open Guardian Suite tab or window may be preventing your saved assessments from opening. Close any other Guardian Suite tabs or windows and try again.",   # tenth owner set, 2026-11-26 (docs/privacy/d4-wording-review.md); not in the 2026-11-25 decision file
    "P9blocked": "Another open Guardian Suite tab or window may be preventing this assessment from being saved. Close any other Guardian Suite tabs or windows and try again.",
    "P9b": "We couldn't open your saved assessments. Your browser may be preventing access to saved data. You can still check images without saving an assessment.",
    "Res-intro": "Links on this page are chosen by the project team and open in a new tab. Guardian Suite displays web addresses found in your images as text, not as clickable links.",
    "P11-1": ["Assessments are not saved automatically. If you choose to save one, this browser keeps a short summary: when you checked, the overall result, the kinds of warning signs noted and any limits.",
              "The saved assessment does not include your image, its file name, the text read from it, or any links or QR code contents.",
              "You can manage and delete your saved assessments in My assessments."],
    "P11-2": "Your browser remembers your appearance choice when browser storage is available. This preference is separate from your saved assessments. Reset app data keeps it.",
    "P11-3": ["While you check an image, Guardian Suite temporarily uses your image preview, extracted text and processing information to display your assessment.",
              "Starting a new scan, choosing a different image or removing the image clears the previous assessment and its associated image data from the application's active session."],
    "P11-4": ["Your browser may keep traces outside the app's control; browser site settings can clear more.",
              "Guardian Suite manages its own saved assessments, but your browser and operating system may retain other information independently. Reset app data is not designed to securely erase all traces of activity from your device."],
    "QR-caption": "Where a QR code was found (outline drawn by OpenCV.js)",
    "QR-note": "The outline shows where a QR code was detected and read. It is not a warning by itself. The contents of the QR code are considered separately in your assessment, when they can be checked.",
}
CONDITIONAL = {"P3-where2", "P14", "P14b", "P11-3", "P9blocked", "P4c", "P9b", "Res-intro"}


def flat_wording():
    for k, v in W.items():
        for s in (v if isinstance(v, list) else [v]):
            yield k, s


def run_pure(fx):
    miss = [(k, s[:60]) for k, s in flat_wording() if not dec_has(s)]
    # the two sentences that the decision quotes inside a larger block or splits across lines are checked separately
    check("W-SELF", "Every expected wording string used by this file occurs verbatim in the owner decision document (guards against a typo in the test itself)",
          {"all strings found in docs/privacy/d4-owner-decision-2026-11-25.md": not miss}, [f"not found: {miss}", f"{sum(1 for _ in flat_wording())} strings checked", "sha256 of the decision file: " + hashlib.sha256(DECISION.encode()).hexdigest()])
    rows = []
    for p in (list(PROBE_ROUTES) + ["/", "/about", "/index.html"]):
        r = rule_for(p) if p not in ("/__forge/blank.html",) else None
        rows.append(f"{p:36} rule={'-' if not r else r['for']:40} header-copy-of={HDR_ALIAS.get(p, '-')}")
    rec("SRV-MAP", "Test-only routes and the header rule each one gets (information)", "REVIEW", rows[:30] + ["REVIEW = information only, not a pass criterion"])


# ================================================================== LA: local header runtime (H1 .. H10)
PAGE_URLS = ["/", "/index.html", "/about", "/about.html", "/how-it-works", "/how-it-works.html", "/assessments", "/assessments.html",
             "/resources", "/resources.html", "/scamshield", "/scamshield.html", "/404.html"]
DOCS7 = ["/index.html", "/about.html", "/how-it-works.html", "/assessments.html", "/resources.html", "/scamshield.html", "/404.html"]
INJECT_JS = r"""(async()=>{const r={};const s=document.createElement('script');s.textContent='window.__inl=1';document.head.appendChild(s);
const i=new Image();i.src='https://example.test/forge-img.png';document.body.appendChild(i);
try{await fetch('https://example.test/forge',{mode:'no-cors'});r.fetch='resolved'}catch(e){r.fetch='rejected:'+e.name}
document.body.setAttribute('style','color:red');await new Promise(x=>setTimeout(x,400));r.inl=window.__inl||0;return r})()"""
LOAD_QR_JS = r"""(async()=>{const b=await (await fetch('/__forge/qr_benign.png')).blob();const bm=await createImageBitmap(b);const c=document.createElement('canvas');c.width=bm.width;c.height=bm.height;
const x=c.getContext('2d');x.drawImage(bm,0,0);const d=x.getImageData(0,0,c.width,c.height);window.__qr={w:c.width,h:c.height,buf:d.data.buffer};return [c.width,c.height]})()"""


def probe_worker(T, url, tag, timeout=120, noinit=False):
    js = ("(async()=>{const w=new Worker(%s);const r=await new Promise(res=>{w.onmessage=e=>res(e.data);w.onerror=e=>res({workerError:String(e.message||'error event')});"
          "setTimeout(()=>res({timeout:true}),%d);w.postMessage({tag:%s,noinit:%s,w:window.__qr?window.__qr.w:0,h:window.__qr?window.__qr.h:0,buf:window.__qr?window.__qr.buf.slice(0):null})});w.terminate();return r})()") % (jq(url), timeout * 1000, jq(tag), "true" if noinit else "false")
    return T.ev(js, timeout + 20)


def csp_dirs(v):
    return [x["d"] for x in v]


def summarize_probe(r):
    lines = [f"  {k}: {v}" for k, v in (r.get("res") or {}).items()] + [f"  (raw keys: {sorted(r)}; fatal={r.get('fatal')}; workerError={r.get('workerError')}; timeout={r.get('timeout')})"]
    return lines + [f"  violations ({len(r.get('viol', []))}): " + "; ".join(f"{x['d']}|{x['b'][:40]}" for x in r.get("viol", []))]


def worker_summary(wt):
    rows = []
    for sid, r in wt.items():
        cons = [c for c in r["console"] if c.startswith(("CSPV", "FNCANARY", "INSTALL"))]
        rows.append(f"worker {r['url'].split('?')[0]}: console={cons[:12]} log={r['log'][:6]} exceptions={r['exc'][:3]} attach_errors={r.get('attach_errors')} requests={sorted(set(r['reqs']))[:8]}")
    return rows


def run_LA(fx):
    print("\n##### LA: local header runtime")
    with CV.Launch("LA") as cdp:
        M = CV.probe_tab(cdp)
        CV.unit(M, "wipeAll")
        set_theme(M, "dark")
        # ---- server probes (allow-list; everything else 404)
        pr = [("GET", "/nope", 404), ("GET", "/.DS_Store", 404), ("GET", "/index", 404), ("GET", "/404", 404), ("GET", "/vendor/new.js", 404), ("GET", "/../netlify.toml", 404),
              ("GET", "/netlify.toml", 404), ("GET", "/tests/header_coverage_check.py", 404), ("POST", "/api/x", 404), ("PUT", "/index.html", 404), ("GET", "/index.html", 200), ("GET", "/about", 200)]
        rows, okp = [], True
        for m, p, want in pr:
            st, hd, n = probe(m, p)
            okp &= st == want
            rows.append(f"{'ok   ' if st == want else 'WRONG'} {m:5} {p:34} expected={want} got={st} csp={'yes' if hd.get('content-security-policy') else 'no'} body={n}b")
        st, hd, n = probe("GET", "/index.html", host="evil.test")
        okp &= st == 404
        rows.append(f"{'ok   ' if st == 404 else 'WRONG'} GET   /index.html with Host: evil.test       expected=404 got={st}")
        check("SRV-PROBES", "Local header server: allow-list only, everything else 404 (the 404 body is public/404.html, with no headers), non-GET 404, wrong Host 404, loopback only", {"all probes as expected": okp}, rows)

        # ---- H1: every page and alias; header equals the rule AND the spec policy class; no violations; no console errors; theme before paint
        bad, rows = [], []
        for u in PAGE_URLS:
            T = new_tab(cdp, extra=(CV.THEME_REC,))
            i0 = len(cdp.events)
            T.goto(BASE + u, 0.6)
            hdr, st = doc_headers(T, i0, u)
            cls = HC.expected_class(u)
            rule = rule_for(u)
            want_csp = POL.get(cls)
            got_csp = (hdr or {}).get("content-security-policy")
            comp_ok = bool(rule) and all((hdr or {}).get(k.lower()) == v for k, v in rule["values"].items())
            v = viol(T)
            errs = T.errors(i0)
            th = T.ev("document.documentElement.getAttribute('data-theme')")
            sets = T.ev("window.__th.sets")
            fp = T.ev("(performance.getEntriesByType('paint').find(p=>p.name==='first-paint')||{}).startTime")
            early = bool(sets) and (fp is None or sets[0][0] <= fp)
            coi = T.ev("crossOriginIsolated")
            ok = (st == 200 and got_csp == want_csp and "\n" not in (got_csp or "") and comp_ok and not v and not errs and th == "dark" and early and coi is False)
            if not ok:
                bad.append(u)
            rows.append(f"{u:20} status={st} class={cls} csp==spec:{got_csp == want_csp} one-value:{'\n' not in (got_csp or '')} all-rule-headers-seen:{comp_ok} violations={len(v)} console-errors={len(errs)} dark-before-paint={early} crossOriginIsolated={coi}")
            T.close()
        check("H1", "Every page and alias under its real header set: CSP equals the spec policy for its class (single value), every rule header received, no securitypolicyviolation, no console error, stored dark theme applied before first paint, crossOriginIsolated false (H9 page)",
              {"pages with a problem": not bad}, [f"problem URLs: {bad}"] + rows + ["browser-side view: CDP Network.responseReceived of the Document"])
        set_theme(M, None)

        # ---- H1b: the violation listener can fail
        rows, bad = [], []
        for u in DOCS7:
            T = new_tab(cdp)
            T.goto(BASE + u, 0.5)
            r = T.ev(INJECT_JS)
            v = viol(T)
            d = {x["d"] for x in v}
            need = {"script-src-elem": any(x["d"] == "script-src-elem" and x["b"] == "inline" for x in v),
                    "img-src": any(x["d"] == "img-src" and "example.test" in x["b"] for x in v),
                    "connect-src": any(x["d"] == "connect-src" and "example.test" in x["b"] for x in v),
                    "style-src-attr": any(x["d"].startswith("style-src") and x["b"] == "inline" for x in v)}
            if not all(need.values()) or r.get("inl"):
                bad.append(u)
            rows.append(f"{u:20} inline-script-ran={r.get('inl')} fetch={r.get('fetch')} events={[(x['d'], x['b'][:28]) for x in v]} all-four-caught={all(need.values())}")
            T.close()
        check("H1b", "The violation listener can fail: on each of 7 pages a planted inline script, off-origin image, off-origin fetch and inline style attribute each produce their own event (nothing external is contacted: CSP blocks before any request, and every non-loopback name fails to resolve anyway)",
              {"pages where any planted fault was missed": not bad}, [f"problem pages: {bad}"] + rows)

        # ---- H5b (a): eval / new Function on every page, with a positive control on a no-CSP page
        rows, bad = [], []
        for u in DOCS7:
            T = new_tab(cdp)
            T.goto(BASE + u, 0.5)
            T.ev("new Promise(r=>{const s=document.createElement('script');s.src='/js/__forge-eval-probe.js';s.onload=()=>r(1);s.onerror=()=>r(0);document.head.appendChild(s)})")
            time.sleep(0.3)
            r = T.ev("window.__evalProbe")
            v = viol(T)
            time.sleep(0.4)
            st_ran = T.ev("window.__stRan===1")
            v = viol(T)
            blocked = r and r["newFunction"].startswith("blocked") and r["eval"].startswith("blocked") and not st_ran
            ev_v = [x for x in v if x["d"] == "script-src" and x["b"] == "eval"]
            if not blocked or len(ev_v) < 3:
                bad.append(u)
            rows.append(f"{u:20} {r} setTimeout(string) ran={st_ran} violations(eval)={len(ev_v)} (expected >= 3: new Function, eval, setTimeout string)")
            T.close()
        T = new_tab(cdp)
        T.goto(BASE + "/__forge/blank.html", 0.4)
        T.ev("new Promise(r=>{const s=document.createElement('script');s.src='/js/__forge-eval-probe.js';s.onload=()=>r(1);s.onerror=()=>r(0);document.head.appendChild(s)})")
        time.sleep(0.3)
        time.sleep(0.4)
        ctl = T.ev("window.__evalProbe")
        ctl_st = T.ev("window.__stRan===1")
        ctl_ok = bool(ctl) and ctl["newFunction"].startswith("allowed") and ctl["eval"].startswith("allowed") and ctl_st
        T.close()
        check("H5b-pages", "'unsafe-eval' is not available on any page: new Function, eval and setTimeout(string) are blocked with a violation on all 7 pages; a no-CSP control page allows them (so the probe can fail)",
              {"blocked on every page": not bad, "control page (no CSP) allows eval and new Function": ctl_ok}, [f"problem pages: {bad}"] + rows + [f"control (no CSP): {ctl} setTimeout(string) ran={ctl_st}", "Test-assertion correction (test defect, not a loosening): the first dev run asserted that setTimeout(string) THROWS synchronously; Chrome accepts the call and blocks it when the timer fires (violation reported, code never runs). Old: r.setTimeoutString startswith blocked. New: window.__stRan is not set AND >= 3 eval violations (new Function, eval, setTimeout string). The control page must run the string (stronger control)."])

        # ---- core flow under the headers, with a worker watcher on the real workers (H1 core flow, H5 real worker, H6, H7, H9)
        MAN = {i["file"]: i for i in json.load(open(os.path.join(FIXD, "ocr", "manifest.json")))["items"]}
        flow, vv, errs_all = [], [], []
        T = new_tab(cdp, watch=True)
        W0 = len(SERVER_LOG)
        i_scan0 = len(cdp.events)
        t0 = time.time()
        res1 = CV.scan(T, "file", fx["sms"])
        dt1 = round(time.time() - t0, 1)
        flow.append(f"scan sms_main.png -> {res1} in {dt1} s; headline={CV.headline(T)!r}")
        CV.open_layers(T)
        ocr_sms = T.ev(OCR_TEXT_JS)
        acc_sms = accuracy(MAN["sms_main.png"]["expected_text"], ocr_sms or "")
        vv += viol(T)
        saved = CV.save_current(T)
        flow.append(f"save -> {saved}")
        vv += viol(T)
        # demo-message.png through the practice-example button (same OCR path)
        t0 = time.time()
        res2 = CV.scan(T, "sample")
        dt2 = round(time.time() - t0, 1)
        CV.open_layers(T)
        ocr_demo = T.ev(OCR_TEXT_JS)
        flow.append(f"practice example (demo-message.png) -> {res2} in {dt2} s; headline={CV.headline(T)!r}")
        vv += viol(T)
        # qr_text.png: OpenCV QR decode inside the real worker
        t0 = time.time()
        res3 = CV.scan(T, "file", fx["qrt"])
        dt3 = round(time.time() - t0, 1)
        CV.open_layers(T)
        qr_txt = T.ev("document.querySelector('.qr-view')?'qr-view present':'no qr-view'")
        qr_line = T.ev("(()=>{const p=[...document.querySelectorAll('#layer3-panel p')].map(x=>x.textContent).filter(t=>/QR code was read|decoded/.test(t));return p})()")
        flow.append(f"scan qr_text.png -> {res3} in {dt3} s; qr view: {qr_txt}; qr lines: {qr_line}")
        vv += viol(T)
        saved2 = CV.save_current(T)
        vv += viol(T)
        T.goto(BASE + "/assessments.html", 0.6)
        rows_n = CV.wait(T, "document.querySelectorAll('.history-row').length||null", 15)
        T.goto(BASE + "/assessments.html", 0.6)
        rows_n2 = CV.wait(T, "document.querySelectorAll('.history-row').length||null", 15)
        vv += viol(T)
        T.ev("document.querySelector('.history-row .btn-destructive').click()", gesture=True)
        CV.wait(T, "!!document.querySelector('.confirm-inline')", 10)
        T.ev("document.querySelector('.confirm-inline .btn-destructive').click()", gesture=True)
        after_del = CV.wait(T, "document.querySelectorAll('.history-row').length===1?1:null", 15)
        flow.append(f"assessments: rows={rows_n} (2 saved), after reload={rows_n2}, after inline delete of one={after_del} (expected 1)")
        vv += viol(T)
        T.ev("document.getElementById('reset-btn')&&document.getElementById('reset-btn').click()", gesture=True)
        if CV.wait(T, "document.getElementById('reset-dialog').open", 5):
            T.ev("document.getElementById('reset-confirm').click()", gesture=True)
        empty = CV.wait(T, "!!document.getElementById('empty-h')&&document.getElementById('empty-h').textContent", 15)
        flow.append(f"after Reset: empty-state heading = {empty!r}")
        vv += viol(T)
        errs_all = T.errors(i_scan0, ignore=EXPECTED_B)
        errs_b = [e for e in T.errors(i_scan0) if e not in errs_all]
        T.watch.stop()
        wk = T.watch.workers()
        wo = T.watch.workers("/workers/opencv/opencv-worker.js")
        wt = T.watch.workers("/workers/tesseract/worker.min.js")
        # browser-side response headers of the two worker entry scripts (any session)
        with cdp.cv:
            allresp = [e for e in cdp.events[i_scan0:] if e.get("method") == "Network.responseReceived"]
        wscripts = {}
        for e in allresp:
            u = urllib.parse.urlsplit(e["params"]["response"]["url"]).path
            if u in ("/workers/opencv/opencv-worker.js", "/workers/tesseract/worker.min.js", "/vendor/opencv/opencv.js"):
                wscripts[u] = {k.lower(): v for k, v in e["params"]["response"]["headers"].items()}.get("content-security-policy")
        srv = SERVER_LOG[W0:]
        offsite = [r for r in srv if r["host"] != f"127.0.0.1:{PORT}"]
        tess_paths = sorted({r["path"] for r in srv if "tesseract" in r["path"]})
        lang = [r for r in srv if r["path"].endswith("eng.traineddata.gz")]
        non200 = [f'{r["method"]} {r["path"]} {r["status"]}' for r in srv if r["status"] != 200 and not r["path"].startswith("/__forge/sink")]
        flow_ok = (res1 == "results" and res2 == "results" and res3 == "results" and saved and saved2 and rows_n == 2 and rows_n2 == 2 and after_del == 1 and empty == "No saved assessments yet")
        check("H1-core", "Core flow on the real pages under real headers (upload, process, save, reload list, delete, Reset; practice example; QR image): flow completes with no page-level securitypolicyviolation and no console error",
              {"flow completed as expected": flow_ok, "no page-level securitypolicyviolation": not vv, "no console error other than the documented OpenCV data: init violation": not errs_all, "no request with another Host": not offsite},
              flow + [f"page violations: {vv}", f"console errors (other): {errs_all}", f"console errors that are the documented ADR-0002 Concern B data: violation of the OpenCV init (ignored in the condition above but REPORTED): {len(errs_b)} entries, first: {errs_b[:1]}", f"requests not under 404-page-body rule: {non200}"])
        # OpenCV worker (H5, real file)
        cspv_o = [c for r in wo.values() for c in r["console"] if c.startswith("CSPV")]
        data_v = [c for c in cspv_o if '"d":"connect-src"' in c and '"b":"data' in c]
        check("H5-real", "OpenCV.js starts and decodes a QR code inside the REAL /workers/opencv/opencv-worker.js under its W-OPENCV header ('unsafe-eval' scoped there): scans reach results, the QR was read, the worker's CSP header is W-OPENCV, and the only violations are the expected data: connect-src ones",
              {"worker session for /workers/opencv/opencv-worker.js seen": len(wo) >= 1, "scan with QR reached results": res3 == "results",
               "worker entry served with the W-OPENCV CSP": wscripts.get("/workers/opencv/opencv-worker.js") == POL["W-OPENCV"],
               "all worker violations are connect-src data: (Concern B)": bool(cspv_o) and len(data_v) == len(cspv_o) and not any("eval" in c for c in cspv_o)},
              worker_summary(wo) + [f"CSPV lines: {len(cspv_o)}; connect-src data: lines: {len(data_v)}", f"browser-side CSP of worker entry scripts: {wscripts}"])
        # OCR worker (H6, H7, real file) with the NEW language data
        cspv_t = [c for r in wt.values() for c in r["console"] if c.startswith("CSPV")]
        canary = [c for r in wt.values() for c in r["console"] if c.startswith("FNCANARY")]
        installed = [c for r in wt.values() for c in r["console"] if c.startswith("INSTALLED")]
        allowed_prefix = ("/workers/tesseract/", "/vendor/tesseract/")
        bad_paths = [p for p in tess_paths if not p.startswith(allowed_prefix)]
        check("H6", "OCR inside the REAL /workers/tesseract/worker.min.js under W-OCR with the NEW language data (eng.traineddata.gz, official 4.1.0): it starts, loads the core and language data from same-origin paths only, returns text, and raises no violation",
              {"worker session seen and instrumented (listener installed before its script ran)": len(wt) >= 1 and bool(installed), "scan results reached": res1 == "results" and res2 == "results",
               "worker entry served with the W-OCR CSP": wscripts.get("/workers/tesseract/worker.min.js") == POL["W-OCR"],
               "language data requested and served (200)": bool(lang) and all(r["status"] == 200 for r in lang), "all tesseract requests under /workers/tesseract/ or /vendor/tesseract/": not bad_paths,
               "zero violations seen by the worker": not cspv_t, "OCR text non-empty": bool(ocr_sms)},
              worker_summary(wt) + [f"tesseract-related requests: {tess_paths}", f"language data: {[(r['path'], r['status']) for r in lang]}", f"scan durations (new 10.8 MB language data, cold profile): sms {dt1} s, demo {dt2} s, qr {dt3} s"])
        check("H7", "No eval in Tesseract: a Function canary installed in the real OCR worker before its script ran logged no call, and no 'unsafe-eval' violation occurred",
              {"canary was installed": any("canary" in c for c in installed), "no new Function / Function() call observed": not canary, "no eval violation": not any("eval" in c for c in cspv_t)},
              [f"canary lines: {canary}", f"installed: {installed}", "limitation: the canary wraps self.Function only; code that reaches Function through another path would not be seen"])
        # OCR text versus expected (record result text vs expected)
        demo_lines = ["Example Bank Security Team:", "we detected an unauthorized", "login attempt. Your account", "will be suspended today.", "To keep access, reply with the", "verification code we just sent",
                      "you. Act now, this link expires", "in 30 minutes:", "https://secure-login.example.test"]
        demo_exp = " ".join(demo_lines)
        gw = set(re.findall(r"[A-Za-z0-9]+", (ocr_demo or "").lower()))
        ew = [w.lower() for w in re.findall(r"[A-Za-z0-9]+", demo_exp)]
        recall = round(sum(1 for w in ew if w in gw) / len(ew), 4)
        verdict_sms = "PASS" if acc_sms["exact"] else ("REVIEW" if acc_sms["word_acc"] >= 0.90 else "FAIL")
        rec("OCR-sms", "OCR result for sms_main.png with the new language data versus expected text from tests/fixtures/ocr/manifest.json (rule from tests/ocr_local_smoke.py: exact = PASS, word accuracy >= 0.90 = REVIEW, else FAIL)", verdict_sms,
            [f"expected: {MAN['sms_main.png']['expected_text']!r}", f"got     : {ocr_sms!r}", f"accuracy: {acc_sms}"])
        verdict_demo = "PASS" if recall == 1.0 else ("REVIEW" if recall >= 0.90 else "FAIL")
        rec("OCR-demo", "OCR result for demo-message.png (practice example) versus the 9 bubble lines in tests/gen_demo_sample.swift (rule defined here: word recall of the expected words; 1.0 = PASS, >= 0.90 = REVIEW, else FAIL; extra text from the phone chrome is allowed)", verdict_demo,
            [f"expected lines: {demo_lines}", f"got: {ocr_demo!r}", f"word recall of expected words: {recall}"])
        T.close()

        # (the worker-probe block H5/H8/H6b/H8b moved to run_LAW on 2026-11-26; see below)

        # ---- H10: INERT-ASSET sandbox: a script inside an SVG opened directly does not run (with a no-header control)
        T = new_tab(cdp)
        S3 = len(SERVER_LOG)
        T.goto(BASE + "/__forge/svg-noheader.svg", 0.8)
        title_w = T.ev("document.title")
        time.sleep(0.6)
        T.goto(BASE + "/assets/__forge-script.svg", 0.8)
        title_p = T.ev("document.title")
        time.sleep(0.6)
        sk = sink_hits("svg", S3)
        check("H10", "INERT-ASSET headers: an SVG with a script, opened directly under /assets/* (default-src 'none'; sandbox), does not run its script; the same SVG with no header does (control)",
              {"control (no header): script ran (sink hit and title)": title_w == "svg-script-ran" and len(sk) >= 1, "proposed: script did not run (title unchanged)": title_p != "svg-script-ran", "proposed: only the control hit the sink": len(sk) == 1},
              [f"control title={title_w!r}; proposed title={title_p!r}; sink hits={sk}", "normal loads of every script, stylesheet, image and importScripts under INERT headers are covered by H1 and H1-core above"])
        T.close()
        rec("H11", "Returning browser with a cached worker script gets a new CSP after a header change", "NOTRUN", ["needs a header change between two visits; not executed in this batch"])
        rec("H2-H4", "Route coverage on a hosted preview (Part B), platform extras (drawer script, HSTS, real 404 headers, content types, pinned hash) and precedence observation", "NOTRUN", ["need a Netlify deploy preview; none is authorized. Wildcard depth (F1) and 404 header behaviour (F2) therefore remain UNCONFIRMED."])
        M.close()


# ================================================================== LAW: worker probes, proposed header vs no-header baseline, controlled destination (moved out of LA 2026-11-26)
class LaunchCtl(CV.Launch):
    """Launch with EXT_HOST mapped to server B; its NetLog is analysed with the CONTROLLED-destination accounting (never a blanket exception)."""
    def __enter__(self):
        EXT_MAP_ON[0] = True
        self.b0 = len(B_LOG)
        try:
            return super().__enter__()
        finally:
            EXT_MAP_ON[0] = False

    def __exit__(self, *exc):
        how = self.cdp.close()
        time.sleep(0.5)
        res = analyze_netlog_controlled(self.netlog)
        srv = SERVER_LOG[self.srv_start:]
        res["server_requests"] = len(srv)
        res["server_non200"] = [f'{r["method"]} {r["path"]} -> {r["status"]}' for r in srv if r["status"] != 200][:20]
        res["closed_by"] = how
        with SLOCK:
            bl = list(B_LOG[self.b0:])
        res["server_b_requests"] = len(bl)
        res["server_b_bad_host"] = [r for r in bl if r["status"] != 200]
        print(f"    NETLOG {self.name} (controlled accounting): {json.dumps(res)[:3000]}")
        CV.NETRES[self.name] = res
        return False


def analyze_netlog_controlled(path):
    """CV.analyze_netlog, then ONLY rows whose destination is exactly EXT_HOST:B_PORT are separated as 'controlled' (listed, counted, never dropped).
    verdict_unmodified = CV's own verdict (what the old classifier would say). verdict_excluding_controlled = the same rule applied to every OTHER row and socket.
    A connection to a non-loopback address, a data-transfer row or a page-attributed row to ANY other destination is still FAIL."""
    r = CV.analyze_netlog(path)
    if "non_local_requests" not in r:
        return r
    rows = r["non_local_requests"]
    ctrl = [x for x in rows if urllib.parse.urlsplit(x["dest"]).scheme in ("http", "ws") and urllib.parse.urlsplit(x["dest"]).netloc == f"{EXT_HOST}:{B_PORT}"]
    rest = [x for x in rows if x not in ctrl]
    nonl = r["nonloopback_tcp_or_send"]
    if nonl or any(x["tier"] == "data_transferred" or x["attribution"] == "page" for x in rest):
        v = "FAIL"
    elif any(x["tier"] == "unknown" for x in rest):
        v = "ERROR"
    elif rest:
        v = "REVIEW"
    else:
        v = "PASS"
    r["verdict_unmodified"] = r["verdict"]
    r["verdict_excluding_controlled"] = v
    r["controlled_rows"] = ctrl
    r["non_controlled_rows"] = rest
    r["verdict"] = v if r["verdict"] != "ERROR" else "ERROR"
    return r


def _nl(events, extra_types=()):
    types = {"URL_REQUEST_START_JOB": 1, "TCP_CONNECT_ATTEMPT": 2, "HTTP_TRANSACTION_READ_RESPONSE_HEADERS": 3, "UDP_BYTES_SENT": 4, "SOCKET_BYTES_SENT": 5, "REQUEST_ALIVE": 6}
    return {"constants": {"logEventTypes": types}, "events": events}


def _write_nl(nl, name):
    p = os.path.join(WORK, name)
    with open(p, "w") as f:
        json.dump(nl, f)
    return p


def ctl_selftest():
    """Synthetic NetLogs (documentation addresses, .test names, nothing sent anywhere): the controlled accounting must still catch a forbidden external destination."""
    L = f"http://127.0.0.1:{PORT}"
    def req(sid, url, init, resp=False, err=None):
        ev = [{"type": 1, "source": {"id": sid}, "params": {"url": url, "initiator": init}}]
        if resp:
            ev.append({"type": 3, "source": {"id": sid}, "params": {}})
        if err is not None:
            ev.append({"type": 6, "source": {"id": sid}, "params": {"net_error": err}})
        return ev
    ctrl = f"{EXT}/x"
    cases = [
        ("S1 request to the controlled destination only, page-initiated, answered", req(1, ctrl, L, resp=True), "PASS", 1),
        ("S2 page-initiated request to https://example.test/ that failed (-105)", req(2, "https://example.test/x", L, err=-105), "FAIL", 0),
        ("S3 page-initiated request to https://example.test/ that was answered", req(3, "https://example.test/x", L, resp=True), "FAIL", 0),
        ("S4 same host name but ANOTHER port is not the controlled destination", req(4, f"http://{EXT_HOST}:{B_PORT + 5}/x", L, resp=True), "FAIL", 0),
        ("S5 controlled host name on https is not the controlled destination", req(5, f"https://{EXT_HOST}:{B_PORT}/x", L, resp=True), "FAIL", 0),
        ("S6 TCP connect attempt to a documentation address", [{"type": 2, "source": {"id": 6}, "params": {"address": "192.0.2.1:443"}}], "FAIL", 0),
        ("S7 UDP bytes sent to a documentation address", [{"type": 4, "source": {"id": 7}, "params": {"address": "192.0.2.1:3478", "byte_count": 20}}], "FAIL", 0),
        ("S8 controlled request plus an external one: the external one still FAILs", req(8, ctrl, L, resp=True) + req(9, "https://example.test/y", L, resp=True), "FAIL", 1),
        ("S9 browser-background failed request only (no controlled rows)", req(10, "https://clients2.example.test/t", "not an origin", err=-105), "REVIEW", 0),
    ]
    out = []
    for name, ev, want, nctrl in cases:
        got = analyze_netlog_controlled(_write_nl(_nl(ev), "ctl-selftest.json"))
        ok = got["verdict"] == want and len(got.get("controlled_rows", [])) == nctrl
        out.append((name, want, got["verdict"], len(got.get("controlled_rows", [])), nctrl, ok))
    return out


def replay_check(netlog_path):
    """G2-style in-memory replay: take the REAL NetLog of launch LAW and rewrite ONLY the host of every request to the controlled destination into example.test
    (still page-initiated, same events). The same analyzer must then report FAIL. Nothing is sent anywhere."""
    nl = json.load(open(netlog_path))
    t = {v: k for k, v in nl["constants"]["logEventTypes"].items()}
    n = 0
    for e in nl["events"]:
        p = e.get("params") or {}
        if t.get(e.get("type")) == "URL_REQUEST_START_JOB" and f"{EXT_HOST}:{B_PORT}" in str(p.get("url", "")):
            p["url"] = p["url"].replace(f"http://{EXT_HOST}:{B_PORT}", "https://example.test").replace(f"ws://{EXT_HOST}:{B_PORT}", "wss://example.test"); n += 1
    got = analyze_netlog_controlled(_write_nl(nl, "ctl-replay.json"))
    return n, got["verdict"], len(got.get("controlled_rows", [])), len(got.get("non_controlled_rows", []))


def run_LAW(fx):
    print("\n##### LAW: worker probes under the proposed header vs the no-header baseline (controlled destination %s -> server B 127.0.0.1:%d)" % (EXT, B_PORT))
    import http.client
    brows, bok = [], True
    for m, p, host, want in (("GET", "/", f"{EXT_HOST}:{B_PORT}", 200), ("GET", "/x.js", f"{EXT_HOST}:{B_PORT}", 200), ("GET", "/", f"127.0.0.1:{B_PORT}", 404), ("GET", "/", "example.test", 404),
                             ("GET", "/", f"{EXT_HOST}:{B_PORT + 1}", 404), ("POST", "/", f"{EXT_HOST}:{B_PORT}", 200)):
        c = http.client.HTTPConnection("127.0.0.1", B_PORT, timeout=5)
        c.putrequest(m, p, skip_host=True); c.putheader("Host", host); c.putheader("Content-Length", "0"); c.endheaders()
        r = c.getresponse(); r.read(); c.close()
        brows.append(f"{'ok   ' if r.status == want else 'WRONG'} {m:4} {p:8} Host: {host:28} expected={want} got={r.status}")
        bok &= r.status == want
    check("LAW-B-PROBE", "Server B (loopback only, 127.0.0.1:%d) answers only the exact Host %s:%d; any other Host gets 404 (probe results; these requests are before the launch and are not counted in the windows below)" % (B_PORT, EXT_HOST, B_PORT),
          {"all probes as expected": bok}, brows + ["POST with the right Host is answered like GET: B logs and serves every method for its one Host (it is a stand-in destination, not an application server); B has no files and no allow-list of paths: its body is a fixed synthetic string"])
    with LaunchCtl("LAW") as cdp:
        BASEB = len(B_LOG)
        # ---- worker probes (H5 probes, H8, H5b workers, H6b, H8b, H9) ; each against the real header AND a deliberately weaker baseline
        T = new_tab(cdp, watch=True)
        T.goto(BASE + "/scamshield.html", 0.6)
        T.ev(LOAD_QR_JS)
        S0 = len(SERVER_LOG)
        BW0 = len(B_LOG)
        weak = probe_worker(T, "/__forge/weak-opencv-probe.js", "H8-baseline", noinit=True)
        BW1 = len(B_LOG)
        prop = probe_worker(T, "/workers/opencv/h5-probe.js", "H8-proposed")
        bw_oc, bp_oc = b_hits(BW0)[:BW1 - BW0], b_hits(BW1)
        sink_w, sink_p = sink_hits("H8-baseline", S0), sink_hits("H8-proposed", S0)
        pv = prop.get("viol", [])
        pr_ = prop.get("res", {})
        nested_keys = [k for k in pr_ if k.startswith("nested Worker")]
        need_dirs = {"connect-src": any(x["d"] == "connect-src" and EXT_HOST in x["b"] for x in pv), "script-src (importScripts)": any(x["d"].startswith("script-src") and EXT_HOST in x["b"] for x in pv),
                     "worker-src (nested)": any(x["d"] == "worker-src" for x in pv), "connect-src data: (init, Concern B)": any(x["d"] == "connect-src" and x["b"].startswith("data") for x in pv)}
        check("H5", "OpenCV probe worker at /workers/opencv/h5-probe.js (real rule /workers/opencv/*, so the exact W-OPENCV header): init succeeds, QRCodeDetector decodes the synthetic QR; fetch, XHR, WebSocket and importScripts to an external name and a same-origin fetch are blocked with their own violations; eval and new Function ARE allowed here (scoped exception)",
              {"init succeeded": bool(prop.get("init")) and prop["init"].get("hasQr") == "function", "QR decoded to the fixture payload": prop.get("qr") == "https://example.test/verify",
               "external fetch / XHR / WebSocket / importScripts not completed": all(str(pr_.get(k, "")).startswith(("threw", "error", "rejected")) or "error" in str(pr_.get(k, "")) for k in
                    (f"fetch external {EXT}/", "XHR external", "importScripts external", "WebSocket external")),
               "same-origin fetch also blocked (connect-src 'none')": str(pr_.get("fetch same-origin sink", "")).startswith("threw"), "sink received nothing from the proposed run": not sink_p, "proposed: the controlled destination (server B) received nothing": not bp_oc,
               "violations by directive": all(need_dirs.values()), "eval and new Function allowed in this worker": str(pr_.get("eval", "")).startswith("allowed") and str(pr_.get("new Function", "")).startswith("allowed"),
               "crossOriginIsolated false in the worker (H9)": prop.get("cross") is False},
              ["PROPOSED:"] + summarize_probe(prop) + [f"init: {prop.get('init')}  qr: {prop.get('qr')!r}  needed directives: {need_dirs}", f"sink hits (proposed): {sink_p}"])
        check("H8", "Nested workers from the OpenCV worker policy: with the W-OPENCV header none of the nested workers (copy of the entry, opencv.js, a no-CSP fixture that fetches a loopback sink) starts and the sink receives nothing; the deliberately weaker baseline (same probe, no CSP header) DOES start them and the sink receives hits, so the test can fail",
              {"baseline: the controlled destination (server B) received requests (probes can reach a destination; the detector has something to see)": len(bw_oc) >= 1, "proposed: the controlled destination received nothing": not bp_oc, "baseline: no-CSP fixture worker started and reached the sink": any("probe=nested-worker-ran" in h for h in sink_w), "baseline: sink received hits": len(sink_w) >= 2,
               "baseline: no violations": not weak.get("viol"),
               "proposed: every nested worker got an error event (none started)": all(str(pr_.get(k, "")).startswith("error event") for k in nested_keys), "proposed: worker-src violations present": need_dirs["worker-src (nested)"],
               "proposed: sink received nothing": not sink_p},
              ["BASELINE (no CSP header):"] + summarize_probe(weak) + [f"raw baseline result: {json.dumps(weak)[:900]}", f"sink hits (baseline): {sink_w}", "PROPOSED nested rows: " + json.dumps({k: pr_.get(k) for k in nested_keys}),
               f"SharedWorker: {pr_.get('SharedWorker')}; serviceWorker.register: {pr_.get('serviceWorker.register')} (N/A means not exposed to dedicated workers, not a pass)"])
        # OCR header-copy probe (H6b, H5b worker b, H9)
        S1 = len(SERVER_LOG)
        BO0 = len(B_LOG)
        weak_o = probe_worker(T, "/__forge/weak-ocr-probe.js", "H6b-baseline")
        BO1 = len(B_LOG)
        prop_o = probe_worker(T, "/__forge/ocr-probe.js", "H6b-proposed")
        bo_w, bo_p = b_hits(BO0)[:BO1 - BO0], b_hits(BO1)
        po, wo_ = prop_o.get("res", {}), weak_o.get("res", {})
        pv_o = prop_o.get("viol", [])
        xo_hits = [r["path"] for r in SERVER_LOG[S1:] if r["path"] == "/x"]
        check("H6b+H5b-ocr", "OCR policy probes (test copy at /__forge/ocr-probe.js carrying the exact W-OCR header strings; NOT the real worker path): off-origin fetch, importScripts and nested worker are blocked; eval and new Function are blocked (no 'unsafe-eval'); WebAssembly.compile is allowed ('wasm-unsafe-eval'); a same-origin fetch IS allowed (known residual, visible in the server log). A no-CSP baseline allows the nested worker and new Function",
              {"baseline: the controlled destination received requests": len(bo_w) >= 1, "proposed: the controlled destination received nothing": not bo_p, "baseline: nested worker did NOT get an error event (it ran or stayed silent)": not str(wo_.get("nested Worker /workers/tesseract/worker.min.js", "")).startswith("error event"), "baseline: new Function allowed": str(wo_.get("new Function", "")).startswith("allowed"),
               "proposed: external fetch not completed": str(po.get(f"fetch external {EXT}/", "")).startswith("threw"), "proposed: importScripts external blocked": str(po.get("importScripts external", "")).startswith("threw"),
               "proposed: nested worker got an error event": str(po.get("nested Worker /workers/tesseract/worker.min.js", "")).startswith("error event"),
               "proposed: new Function blocked": str(po.get("new Function", "")).startswith("threw") and "EvalError" in str(po.get("new Function", "")), "proposed: eval blocked": str(po.get("eval", "")).startswith("threw"),
               "proposed: WebAssembly.compile allowed": po.get("WebAssembly.compile (8-byte empty module)") == "allowed",
               "proposed: same-origin fetch allowed (residual) and logged by the server": str(po.get("fetch same-origin /x?probe=synthetic (known residual)", "")).startswith("status") and bool(xo_hits),
               "proposed: violations include connect-src, script-src and worker-src": {"connect-src", "worker-src"} <= {x["d"] for x in pv_o} and any(x["d"].startswith("script-src") for x in pv_o),
               "crossOriginIsolated false (H9, OCR copy)": prop_o.get("cross") is False},
              ["BASELINE (no CSP):"] + summarize_probe(weak_o) + ["PROPOSED:"] + summarize_probe(prop_o) + [f"server saw same-origin probe requests: {xo_hits}"])
        # inert-script worker (H5b worker c, H8b)
        S2 = len(SERVER_LOG)
        BI0 = len(B_LOG)
        weak_i = probe_worker(T, "/__forge/weak-inert-probe.js", "H8b-baseline")
        BI1 = len(B_LOG)
        prop_i = probe_worker(T, "/js/__forge-inert-probe.js", "H8b-proposed")
        bi_w, bi_p = b_hits(BI0)[:BI1 - BI0], b_hits(BI1)
        pi, wi = prop_i.get("res", {}), weak_i.get("res", {})
        s_i = sink_hits("H8b-proposed", S2)
        s_iw = sink_hits("H8b-baseline", S2)
        check("H8b+H5b-inert", "A page-started script from an INERT-SCRIPT path (test copy at /js/__forge-inert-probe.js, real rule /js/*) gets default-src 'none': fetch, nested worker, eval and new Function are blocked and the sink receives nothing; the no-CSP baseline allows all of them",
              {"baseline: the controlled destination received the external fetch": len(bi_w) >= 1, "proposed: the controlled destination received nothing": not bi_p, "baseline: fetch reached the sink": len(s_iw) >= 2, "baseline: new Function allowed": str(wi.get("new Function", "")).startswith("allowed"),
               "proposed: same-origin fetch blocked": str(pi.get("fetch same-origin sink", "")).startswith("threw"), "proposed: nested no-CSP worker got an error event": str(pi.get("nested Worker no-CSP fixture", "")).startswith("error event"),
               "proposed: new Function and eval blocked": str(pi.get("new Function", "")).startswith("threw") and str(pi.get("eval", "")).startswith("threw"), "proposed: sink received nothing": not s_i,
               "crossOriginIsolated false (H9, inert worker)": prop_i.get("cross") is False},
              ["BASELINE:"] + summarize_probe(weak_i) + ["PROPOSED:"] + summarize_probe(prop_i) + [f"sink hits baseline={s_iw} proposed={s_i}"])
        # real files started as workers by the page (information; they are INERT-SCRIPT)
        info = []
        for u in ("/vendor/opencv/opencv.js", "/js/app.js"):
            r = T.ev("(async(u)=>{const w=new Worker(u);const r=await new Promise(res=>{w.onmessage=e=>res('message');w.onerror=e=>res('error event: '+String(e.message||'').slice(0,80));setTimeout(()=>res('no event in 6 s'),6000)});w.terminate();return r})(%s)" % jq(u), 40)
            info.append(f"new Worker({u}) -> {r}")
        rec("H8b-real", "Real script files started as workers by the page (information only: opencv.js and app.js are served with the INERT-SCRIPT header; app.js uses import syntax so it cannot run as a classic worker)", "REVIEW", info + ["REVIEW = information, no pass criterion"])
        T.watch.stop()
        T.close()

        bb = b_hits(BASEB)
        rec("LAW-B", "Server B (controlled destination) request list for this launch (information; the per-window assertions are inside H5, H8, H6b+H5b-ocr and H8b+H5b-inert)", "REVIEW",
            [f"B requests in this launch: {len(bb)}", *bb[:60], "REVIEW = information, not a pass criterion"])
    # ---- after Chrome is closed: the NetLog of LAW exists. Detection must still work for a forbidden external destination (synthetic and replayed evidence).
    st = ctl_selftest()
    check("LAW-SELF", "Controlled-destination accounting still detects forbidden destinations (synthetic NetLogs, documentation addresses, .test names; nothing is sent): an external name that failed or was answered, another port, https on the controlled host, a TCP connect or UDP send to a documentation address, and an external request next to a controlled one are all FAIL; only the exact http/ws destination is separated",
          {n: ok for n, _, _, _, _, ok in st}, [f"{n}: want {w} got {g} controlled_rows={c} (want {cw})" for n, w, g, c, cw, ok in st])
    nl = CV.NETRES.get("LAW") or {}
    path = os.path.join(WORK, "netlog-LAW.json")
    try:
        n, v, nc, nn = replay_check(path)
        check("LAW-REPLAY", "G2-style replay on the REAL NetLog of launch LAW: the controlled destination rewritten IN MEMORY to https://example.test (same page-initiated events) is reported FAIL by the same analyzer (nothing is sent anywhere)",
              {"requests rewritten > 0": n > 0, "analyzer verdict on the rewritten log is FAIL": v == "FAIL", "after rewriting no row is separated as controlled": nc == 0},
              [f"rewritten URL_REQUEST_START_JOB events: {n}; verdict: {v}; controlled rows: {nc}; non-controlled rows: {nn}"])
    except Exception as ex:  # noqa
        rec("LAW-REPLAY", "G2-style replay on the real LAW NetLog", "ERROR", [repr(ex)[:300]])
    ctrl_rows = nl.get("controlled_rows", [])
    check("LAW-NET", "Launch LAW NetLog under the controlled accounting: every non-loopback row is either the controlled destination (counted below) or a browser-background/unattributed failed lookup; no other page-attributed row, no connection to a non-loopback address, no data sent to one",
          {"NetLog parsed (not ERROR)": nl.get("verdict") != "ERROR" and "verdict" in nl, "no non-loopback TCP connect or send": not nl.get("nonloopback_tcp_or_send"), "no page-attributed row to any other destination": not any(x["attribution"] == "page" for x in nl.get("non_controlled_rows", [])),
           "controlled rows seen (the baselines reached B)": len(ctrl_rows) > 0, "server B bad-host requests": not nl.get("server_b_bad_host")},
          [f"verdict_unmodified={nl.get('verdict_unmodified')} verdict_excluding_controlled={nl.get('verdict_excluding_controlled')}", f"controlled rows ({len(ctrl_rows)}): " + json.dumps(ctrl_rows)[:1200],
           "non-controlled rows: " + json.dumps(nl.get("non_controlled_rows", []))[:1500],
           "NOTE: the unmodified classifier FAILs this launch BY DESIGN (the baselines are meant to reach the controlled destination). The controlled rows are listed, not dropped."])

# ================================================================== LB helpers
def ex_text(T, key, text, rows, bad, marker="auto", where=""):
    """Expect exactly this text in a visible element; record marker, visibility and rendered contrast. marker: 'auto' = by CONDITIONAL set."""
    want = ("conditional-d4" if key in CONDITIONAL else "approved-d4") if marker == "auto" else marker
    f = find_text(T, text)
    c = contrast_of(T, text) if f else None
    ok = bool(f) and any(x["vis"] for x in f) and (want is None or any(x["marker"] == want for x in f)) and (c is None or c >= 4.5)
    th = f[0]["theme"] if f else None
    rows.append(f"{'ok  ' if ok else 'MISS'} {key:12} {where:22} theme={th} marker={[x['marker'] for x in f]} visible={[x['vis'] for x in f]} contrast={c} text={text[:70]!r}")
    if not ok:
        bad.append(f"{key}@{where}")
    return ok


def theme_both(T, fn):
    """Run fn() for the light and the dark appearance on the SAME page state (attribute set directly, as the app's own applyAppearance does)."""
    out = []
    for th in ("light", "dark"):
        T.ev(f"document.documentElement.setAttribute('data-theme','{th}')")
        time.sleep(0.15)
        out.append(fn(th))
    T.ev("document.documentElement.removeAttribute('data-theme')")
    return out


def click_by_text(T, selector, text):
    return T.ev(f"(()=>{{const b=[...document.querySelectorAll({jq(selector)})].find(x=>x.textContent.trim()=={jq(text)});if(b){{b.click();return true}}return false}})()", gesture=True)


def count_recs(M):
    d = CV.dump(M)
    return CV.recs_of(d)


def open_save_dialog(T):
    T.ev("document.getElementById('save-btn').click()", gesture=True)
    return CV.wait(T, "document.getElementById('save-dialog').open", 10)


def save_error_info(T):
    return T.ev(r"""(()=>{const b=document.getElementById('save-error');const parts=[...b.querySelectorAll('p span')].map(s=>[s.textContent,s.dataset.wording||null]);
const a=b.querySelector('a');return {hidden:b.hidden,text:b.querySelector('p')?b.querySelector('p').textContent:b.textContent,parts,link:a?{href:a.getAttribute('href'),target:a.target,rel:a.rel,text:a.textContent}:null,
confirm:document.getElementById('save-confirm').textContent,cancel:document.getElementById('save-cancel').textContent,dialogOpen:document.getElementById('save-dialog').open,
resultStillOnScreen:!document.getElementById('stage-results').hidden&&!!document.getElementById('result-headline'),focus:document.activeElement&&document.activeElement.id||document.activeElement.tagName,
live:[...(window.__live||[])].slice(-3)}})()""")


# ================================================================== LB-1: wording matrix (static pages, both appearances)
def lb_wording_static(cdp, M, fx):
    rows, bad = [], []
    # about
    T = new_tab(cdp)
    T.goto(BASE + "/about.html", 0.5)
    for key in ("P11-1", "P11-3", "P11-4"):
        for s in W[key]:
            theme_both(T, lambda th, s=s, key=key: ex_text(T, key + ("(P1/O5 first para)" if key == "P11-4" and s == W[key][0] else ""), s, rows, bad, where=f"about {th}", marker="conditional-d4" if key == "P11-3" else "approved-d4"))
    theme_both(T, lambda th: ex_text(T, "P11-2", W["P11-2"], rows, bad, where=f"about {th}", marker="approved-d4"))
    v = viol(T); T.close()
    # resources
    T = new_tab(cdp)
    T.goto(BASE + "/resources.html", 0.5)
    lead = T.ev("(()=>{const p=document.querySelector('p.lead');const s=p.querySelector('[data-wording]');return {text:p.textContent,span:s?s.textContent:null,marker:s?s.dataset.wording:null}})()")
    ok_ri = lead["text"] == W["Res-intro"] and lead["marker"] == "conditional-d4" and lead["span"] == "Guardian Suite displays web addresses found in your images as text, not as clickable links."
    rows.append(f"{'ok  ' if ok_ri else 'MISS'} Res-intro    resources              text-equal={lead['text'] == W['Res-intro']} conditional-span={lead['marker']} span={lead['span'][:50] if lead['span'] else None!r}")
    if not ok_ri:
        bad.append("Res-intro@resources")
    for th in ("light", "dark"):
        T.ev(f"document.documentElement.setAttribute('data-theme','{th}')")
        c = contrast_of(T, lead["text"])  # the paragraph is not a leaf (has a span): measured on the span instead
        c2 = contrast_of(T, lead["span"])
        rows.append(f"     Res-intro contrast {th}: span={c2}")
        if c2 is not None and c2 < 4.5:
            bad.append(f"Res-intro contrast {th}")
    v += viol(T); T.close()
    # scamshield upload
    T = new_tab(cdp)
    T.goto(BASE + "/scamshield.html", 0.5)
    theme_both(T, lambda th: ex_text(T, "P1a", W["P1a"], rows, bad, where=f"upload {th}", marker="approved-d4"))
    v += viol(T); T.close()
    # assessments with one valid record (list state): P6, T16, O5 and the Reset dialog
    CV.unit(M, "wipeAll")
    CV.unit(M, "seedRecords", "valid-1")
    T = new_tab(cdp)
    T.goto(BASE + "/assessments.html", 0.5)
    CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    for key in ("P6", "T16", "O5"):
        theme_both(T, lambda th, key=key: ex_text(T, key, W[key], rows, bad, where=f"list {th}", marker="approved-d4"))
    order_ok = T.ev("(()=>{const a=document.getElementById('reset-help'),b=document.getElementById('reset-limit');return !!a&&!!b&&a.textContent&&a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING&&b.compareDocumentPosition(document.getElementById('reset-btn'))&Node.DOCUMENT_POSITION_FOLLOWING})()")
    rows.append(f"     O5 sits directly beneath T16 and above the Reset button: {bool(order_ok)}")
    if not order_ok:
        bad.append("O5 order")
    # row detail P8
    T.ev("document.querySelector('.row-toggle').click()", gesture=True)
    CV.wait(T, "document.querySelector('.row-detail:not([hidden]) .meta')", 10)
    theme_both(T, lambda th: ex_text(T, "P8", W["P8"], rows, bad, where=f"row detail {th}", marker="approved-d4"))
    # T17 inline confirmation
    T.ev("document.querySelector('.history-row .btn-destructive').click()", gesture=True)
    CV.wait(T, "!!document.querySelector('.confirm-inline')", 10)
    theme_both(T, lambda th: ex_text(T, "T17", W["T17"], rows, bad, where=f"inline delete {th}", marker="approved-d4"))
    click_by_text(T, ".confirm-inline button", "Keep it")
    # reset dialog O5 (dialog state)
    T.ev("document.getElementById('reset-btn').click()", gesture=True)
    CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    theme_both(T, lambda th: ex_text(T, "O5", W["O5"], rows, bad, where=f"reset dialog {th}", marker=None))
    first_focus = T.ev("document.activeElement.id")
    rows.append(f"     Reset dialog opens with focus on: {first_focus!r} (expected reset-cancel)")
    T.ev("document.getElementById('reset-cancel').click()", gesture=True)
    v += viol(T); T.close()
    # P13 (unreadable records): plural and singular, exact count sentence + approved P13 sentence
    for kind, n, sent in (("two-valid-two-bad", 2, "2 saved items couldn't be read, so they aren't shown."), ("all-bad-1", 1, "1 saved item couldn't be read, so it isn't shown.")):
        CV.unit(M, "wipeAll")
        CV.unit(M, "seedRecords", kind)
        T = new_tab(cdp)
        T.goto(BASE + "/assessments.html", 0.5)
        CV.wait(T, "document.getElementById('empty-h')||document.querySelector('.history-row')", 15)
        full = sent + " " + W["P13"]
        theme_both(T, lambda th: ex_text(T, "P13", full, rows, bad, where=f"{kind} {th}", marker="approved-d4"))
        v += viol(T); T.close()
    check("W-STATIC", "Approved wording is present, visible, correctly marked (approved-d4 / conditional-d4) and has rendered contrast >= 4.5 in the light and the dark appearance: About (P11-1..P11-4), Resources (Res-intro), Upload (P1a), My assessments list (P6, T16, O5, P8, T17), Reset dialog (O5), unreadable-record notice (P13 plural and singular)",
          {"every expected text found with the expected marker": not bad, "no securitypolicyviolation": not v}, [f"problems: {bad}"] + rows + [f"violations: {v}", "contrast is computed by the harness from computed styles (nearest opaque background); information if it looks wrong"])
    CV.unit(M, "wipeAll")


# ================================================================== LB-2: Save dialog wording, results, P5, P4, P4b (normal flow, both appearances)
def lb_save_flow(cdp, M, fx):
    rows, bad = [], []
    T = new_tab(cdp, extra=(FAULT_JS,))
    r = CV.scan(T, "file", fx["sms"])
    rec_ok = r == "results"
    # P5 before save, both appearances
    theme_both(T, lambda th: ex_text(T, "P5", W["P5"], rows, bad, where=f"results {th}", marker="approved-d4"))
    btn = T.ev("(()=>{const b=document.getElementById('save-btn');return b?b.textContent.trim():null})()")
    rows.append(f"Save button label: {btn!r} (expected 'Save assessment')")
    p5_pos = T.ev("(()=>{const p=[...document.querySelectorAll('p')].find(x=>x.textContent===" + jq(W["P5"]) + ");const a=document.querySelector('.actions');return p&&a?!!(p.compareDocumentPosition(a)&Node.DOCUMENT_POSITION_FOLLOWING):null})()")
    rows.append(f"P5 sits above the actions: {p5_pos}")
    # dialog
    dlg_ok = open_save_dialog(T)
    for th in ("light", "dark"):
        T.ev(f"document.documentElement.setAttribute('data-theme','{th}')")
        ex_text(T, "P3-title", W["P3-title"], rows, bad, where=f"dialog {th}", marker="approved-d4")
        ex_text(T, "P3a", W["P3a"], rows, bad, where=f"dialog {th}", marker="approved-d4")
        for s in W["P3-keeps"]:
            ex_text(T, "P3-keeps", s, rows, bad, where=f"dialog {th}", marker="approved-d4")
        for s in W["P3-notkeeps"]:
            ex_text(T, "P3-notkeeps", s, rows, bad, where=f"dialog {th}", marker="approved-d4")
        ex_text(T, "P3-where1", W["P3-where1"], rows, bad, where=f"dialog {th}", marker="approved-d4")
        ex_text(T, "P3-where2", W["P3-where2"], rows, bad, where=f"dialog {th}", marker="conditional-d4")
        ex_text(T, "P3-delete", W["P3-delete"], rows, bad, where=f"dialog {th}", marker="approved-d4")
    T.ev("document.documentElement.removeAttribute('data-theme')")
    labels = T.ev("[document.getElementById('save-confirm').textContent,document.getElementById('save-cancel').textContent]")
    bullets = T.ev("[...document.querySelectorAll('#save-body ul')].map(u=>[...u.children].map(li=>li.textContent))")
    rows.append(f"dialog buttons: {labels} (expected ['Save locally', 'Cancel']); lists: {bullets}")
    lists_ok = bullets == [W["P3-keeps"], W["P3-notkeeps"]]
    labels_ok = labels == ["Save locally", "Cancel"]
    # save -> P4 confirm; P5 afterwards (record behaviour)
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    saved = CV.wait(T, "!!document.querySelector('.saved-confirm')", 20)
    theme_both(T, lambda th: ex_text(T, "P4", W["P4"], rows, bad, where=f"after save {th}", marker="approved-d4"))
    p5_after = find_text(T, W["P5"])
    live = T.ev("(window.__live||[]).slice(-4)")
    undo_label = T.ev("[...document.querySelectorAll('.saved-confirm button, .saved-confirm a')].map(x=>x.textContent.trim())")
    rows.append(f"AFTER SUCCESSFUL SAVE: P5 element(s) still present: {p5_after}; confirmation controls: {undo_label}; live: {live}")
    # undo -> P4b
    click_by_text(T, ".saved-confirm button", "Undo save")
    CV.wait(T, "!!document.getElementById('save-btn')", 10)
    time.sleep(0.4)
    theme_both(T, lambda th: ex_text(T, "P4b", W["P4b"], rows, bad, where=f"after undo {th}", marker="approved-d4"))
    p5_undo = find_text(T, W["P5"])
    rows.append(f"AFTER UNDO: P5 present: {bool(p5_undo)}; Save button back: {T.ev('!!document.getElementById(\"save-btn\")')}")
    cnt = len(count_recs(M))
    # sample (practice) result: P5 absent, sampleNoSave present
    T2 = new_tab(cdp)
    r2 = CV.scan(T2, "sample")
    p5_sample = find_text(T2, W["P5"])
    nosave = find_text(T2, "This is a practice assessment. Only assessments of your own images can be saved.")
    has_save = T2.ev("!!document.getElementById('save-btn')")
    rows.append(f"practice example result: P5 present={bool(p5_sample)} (expected False); practice notice present={bool(nosave)}; Save button present={has_save} (expected False)")
    v = viol(T) + viol(T2)
    T.close(); T2.close()
    check("W-SAVE-FLOW", "Save flow wording in the intended locations, both appearances: P5 above the actions; Save assessment / Save locally / Cancel; Save dialog title, intro, 5 + 3 bullets, where1, where2 (conditional), delete; P4 after Save; P4b after Undo; practice result has no P5 and no Save",
          {"ok scan": rec_ok, "dialog opened": bool(dlg_ok), "button labels": btn == "Save assessment" and labels_ok, "lists equal the decision wording": lists_ok, "P5 above actions": bool(p5_pos), "saved": bool(saved),
           "all texts found with expected markers": not bad, "record count after Undo is 0": cnt == 0, "practice: no P5, no Save, notice shown": (not p5_sample) and bool(nosave) and not has_save, "no violations": not v},
          [f"problems: {bad}"] + rows + [f"violations: {v}"])
    # P5 (2026-11-26 correction: the 2026-11-25 row was REVIEW 'P5-after-save' recording that P5 stayed visible; Natty's decision: hidden after a confirmed save, restored after a confirmed Undo)
    p5_vis_after = bool(p5_after) and any(x["vis"] for x in p5_after)
    p5_vis_undo = bool(p5_undo) and any(x["vis"] for x in p5_undo)
    check("P5-after-save", "P5 hidden after a confirmed successful Save (P4 shown) and restored after a confirmed Undo (P4b shown); never present on the practice result",
          {"P5 not visible after Save": not p5_vis_after, "P5 elements after Save": len(p5_after) == 0 or not p5_vis_after, "P5 visible again after Undo": p5_vis_undo, "no P5 on practice result": not p5_sample},
          [f"after Save: {p5_after}", f"after Undo: {p5_undo}", f"practice: {p5_sample}"])


# ================================================================== LB-3: P9 / P9c / P9blocked mapping, end to end, recovery, duplicates (Natty's five points)
CANARY = {"ocr": "synthetic-text", "url": "https://v1.example.test/", "pin": "PIN 0", "password": "synthetic", "qr": "synthetic"}


def fault_case(cdp, M, fx, code):
    """One failed Save with an injected fault; returns what the page showed and what storage holds. Nothing external is contacted."""
    T = new_tab(cdp, extra=(FAULT_JS,))
    held = None
    if code == "BLOCKED":
        CV.unit(M, "seedV1", CANARY)      # a v1 tab that ignores versionchange (the same technique as combined run 1, B-D1)
    r = CV.scan(T, "file", fx["sms"])
    if code in ("QUOTA", "UNKNOWN", "ABORTED"):
        T.ev(f"window.__fault={jq(code)}")
    elif code == "UNSUPPORTED":
        T.ev("window.__noIdb=true")
    open_save_dialog(T)
    t0 = time.time()
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    CV.wait(T, "!document.getElementById('save-error').hidden", 25)
    dt = round(time.time() - t0, 2)
    info = save_error_info(T)
    info["seconds"] = dt
    base_txt = W["P9"] if code in ("QUOTA", "ABORTED", "BLOCKED") else W["P9c"]   # corrected 2026-11-26: BLOCKED shows P9
    info["contrast"] = {"base": theme_both(T, lambda th: contrast_of(T, base_txt))}
    if code == "BLOCKED":
        info["contrast"]["blocked"] = theme_both(T, lambda th: contrast_of(T, W["P9blocked"]))
    if code == "BLOCKED":
        held = CV.unit(M, "heldCount")
        stored = {"v1 holder count": held}
        # follow the instruction in P9c ("open My assessments in a new tab") while the other copy is STILL open
        T2 = new_tab(cdp, extra=(FAULT_JS,))
        t1 = time.time()
        T2.goto(BASE + "/assessments.html", 0.3)
        msg = CV.wait(T2, "document.querySelector('#history-root .error-box p')&&document.querySelector('#history-root .error-box p').textContent", 15)
        stored["follow-the-P9c-instruction (new tab, My assessments, other copy still open)"] = {"seconds": round(time.time() - t1, 2), "message": msg, "buttons": T2.ev("[...document.querySelectorAll('#history-root button')].map(b=>b.textContent)"),
                                                                                              "lists the saved assessments": bool(T2.ev("document.querySelectorAll('.history-row').length"))}
        T2.close()
    else:
        stored = {"records after failure": len(count_recs(M))}
    return T, info, stored, r


def run_LB_p9(cdp, M, fx):
    CV.unit(M, "wipeAll")
    # 1. the mapping function itself, every code
    mp = M.ev("""import('/js/ui/messages.js').then(m=>{const o={};for(const c of ['QUOTA','ABORTED','INVALID_RECORD','BLOCKED','UNSUPPORTED','UNKNOWN','NOT_FOUND',undefined,'SOMETHING_ELSE']){const f=m.saveFailure(c);o[String(c)]={base:f.base,blocked:f.blocked,notConfirmed:f.notConfirmed,text:f.text}}return o})""")
    table, bad = [], []
    for c, v in mp.items():
        want_p9 = c in ("QUOTA", "ABORTED", "INVALID_RECORD", "BLOCKED")   # corrected 2026-11-26: BLOCKED is P9 + P9blocked, no link (old: BLOCKED = P9c + P9blocked, with link)
        want_base = W["P9"] if want_p9 else W["P9c"]
        want_blocked = W["P9blocked"] if c == "BLOCKED" else None
        want_text = want_base + (" " + W["P9blocked"] if c == "BLOCKED" else "")
        ok = v["base"] == want_base and v["blocked"] == want_blocked and v["text"] == want_text and v["notConfirmed"] == (not want_p9)
        if not ok:
            bad.append(c)
        table.append(f"{c:15} -> {'P9 (established failure)' if v['base'] == W['P9'] else 'P9c (unconfirmed)' if v['base'] == W['P9c'] else 'OTHER'}; blocked sentence={'yes' if v['blocked'] else 'no'}; offers Open My assessments link={v['notConfirmed']}; matches approved wording/order={ok}")
    check("P9-MAP", "Actual error-code -> message mapping (messages.js saveFailure), compared with the approved P9 / P9c / P9blocked strings and the rule 'P9 only for QUOTA, ABORTED, INVALID_RECORD'",
          {"mapping equals the approved texts and order for every code": not bad}, [f"mismatches: {bad}"] + table + [f"BLOCKED combined text, verbatim: {mp['BLOCKED']['text']!r}"])
    # 2. end to end per code
    summary = []
    e2e_rows = {}
    for code, want_base, want_blocked, want_link in (("QUOTA", "P9", False, False), ("ABORTED", "P9", False, False), ("UNKNOWN", "P9c", False, True), ("UNSUPPORTED", "P9c", False, True), ("BLOCKED", "P9", True, False)):   # corrected 2026-11-26 (old: "P9c", True, True)
        CV.unit(M, "wipeAll") if code != "BLOCKED" else None
        T, info, stored, r = fault_case(cdp, M, fx, code)
        e2e_rows[code] = (T, info, stored)
        text = info["text"]
        exp = W[want_base] + (" " + W["P9blocked"] if want_blocked else "")
        marks = info["parts"]
        mk_ok = marks[:1] == [[W[want_base], "approved-d4"]] and (not want_blocked or marks[1:2] == [[W["P9blocked"], "conditional-d4"]])
        link_ok = bool(info["link"]) == want_link and (not want_link or (info["link"]["href"] == "assessments.html" and info["link"]["target"] == "_blank" and "noopener" in info["link"]["rel"] and "noreferrer" in info["link"]["rel"]))
        none_written = (stored.get("records after failure") == 0) if "records after failure" in stored else (stored["v1 holder count"].get("version") == 1)
        cs = [c for v in info["contrast"].values() for c in v]
        ok = (r == "results" and text == exp and mk_ok and link_ok and info["confirm"] == "Try again" and info["dialogOpen"] and info["resultStillOnScreen"] and none_written and all(c is not None and c >= 4.5 for c in cs))
        summary.append((code, ok))
        rec(f"P9-E2E-{code}", f"End to end, injected {code} on Save: exact approved text{' + P9blocked in the same paragraph, in that order' if want_blocked else ''}, correct markers, {'Open My assessments link (new tab, noopener noreferrer)' if want_link else 'no link'}, Try again button, dialog still open, result still on screen; what storage holds afterwards",
            "PASS" if ok else "FAIL",
            [f"shown: {text!r}", f"expected: {exp!r}", f"parts (text, marker): {marks}", f"link: {info['link']}", f"buttons: confirm={info['confirm']!r} cancel={info['cancel']!r}; dialog open={info['dialogOpen']}; result on screen={info['resultStillOnScreen']}; focus={info['focus']}",
             f"time to message: {info['seconds']} s", f"rendered contrast (light, dark): {info['contrast']}", f"storage after the failure: {stored}  (what the code establishes: see the analysis section of the evidence file)", f"live region (last): {info['live']}"])
    # 3. recovery and duplicates
    # BLOCKED: release the v1 holder, wait for the queued upgrade, then Try again
    T, info, stored = e2e_rows["BLOCKED"]
    fol = stored.get("follow-the-P9c-instruction (new tab, My assessments, other copy still open)", {})
    # 2026-11-26 correction (old assertion: REVIEW row recording that the new tab showed P14, the deletion wording, for a blocked OPEN).
    # New: no pending Reset exists in that tab, so the approved P14b must be shown, never P14; and the failed-save box must not offer the link.
    links_in_box = bool(info["link"])
    rec("P9-BLOCKED-FOLLOW", "BLOCKED Save, then My assessments opened in a new tab while the other copy is still open (no Reset pending anywhere): the new tab shows exactly P14b (blocked access), NOT the P14 deletion wording; the failed-save box offered no Open My assessments link. (2026-11-26 correction: old row was REVIEW because P14 was shown)",
        "PASS" if (fol.get("message") == W["P14b"] and fol.get("message") != W["P14"] and not links_in_box and "Try again" in (fol.get("buttons") or []) and not fol.get("lists the saved assessments")) else "FAIL",
        [f"new-tab message after {fol.get('seconds')} s: {fol.get('message')!r}", f"equals P14b: {fol.get('message') == W['P14b']}; equals P14: {fol.get('message') == W['P14']}", f"buttons: {fol.get('buttons')}; lists the saved assessments: {fol.get('lists the saved assessments')}",
         f"failed-save box offered a link: {links_in_box}"])
    CV.unit(M, "releaseV1")
    time.sleep(2.5)
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    ok_saved = CV.wait(T, "!!document.querySelector('.saved-confirm')", 25)
    n_after = len(count_recs(M))
    rec("P9-RECOVER-BLOCKED", "BLOCKED recovery: after the other copy is released, Try again saves exactly once (no duplicate, no leftover from the queued upgrade)", "PASS" if ok_saved and n_after == 1 else "FAIL",
        [f"saved confirmation shown: {bool(ok_saved)}", f"records afterwards: {n_after} (expected 1)"])
    for c in ("QUOTA", "ABORTED", "UNKNOWN", "UNSUPPORTED"):
        T, info, stored = e2e_rows[c]
        if c in ("QUOTA", "ABORTED", "UNKNOWN"):
            T.ev("window.__fault=null")
        else:
            T.ev("window.__noIdb=false")
        CV.unit(M, "wipeAll")
        T.ev("document.getElementById('save-confirm').click()", gesture=True)
        ok_s = CV.wait(T, "!!document.querySelector('.saved-confirm')", 25)
        n = len(count_recs(M))
        rec(f"P9-RECOVER-{c}", f"{c} recovery: with the fault removed, Try again saves exactly once", "PASS" if ok_s and n == 1 else "FAIL", [f"saved: {bool(ok_s)}", f"records: {n} (expected 1)"])
    # 4. artificial: storage reports failure AFTER a successful commit (no natural path was found); shows that retry is not idempotent
    CV.unit(M, "wipeAll")
    T = new_tab(cdp, extra=(FAULT_JS,))
    r = CV.scan(T, "file", fx["sms"])
    T.ev("window.__lie=true")
    open_save_dialog(T)
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    CV.wait(T, "!document.getElementById('save-error').hidden", 25)
    info = save_error_info(T)
    after_fail = count_recs(M)
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    CV.wait(T, "!!document.querySelector('.saved-confirm')", 25)
    after_retry = count_recs(M)
    ids = [x.get("id") for x in after_retry]
    shown = info["text"]
    rec("P9-DUP", "ARTIFICIAL fault (the test makes the browser report an abort AFTER a real commit; no natural path to this was found): the app shows P9 'not added' while the record exists, and Try again then stores a SECOND record with a different random id (no idempotency)",
        "PASS" if (len(after_fail) == 1 and len(after_retry) == 2 and len(set(ids)) == 2) else "FAIL",
        [f"message shown after the lie: {shown!r}", f"records after the failed attempt: {len(after_fail)}; after Try again: {len(after_retry)}; distinct ids: {len(set(ids))}", "PASS here means 'the duplicate was reproduced under the injected fault'; it does not say a duplicate can happen in normal use"])
    T.close()
    for c, (T, _, _) in e2e_rows.items():
        try:
            T.close()
        except Exception:
            pass
    CV.unit(M, "wipeAll")
    return summary


# ================================================================== LB-4: P4c failed Undo
def run_LB_p4c(cdp, M, fx):
    CV.unit(M, "wipeAll")
    T = new_tab(cdp, extra=(FAULT_JS,))
    r = CV.scan(T, "file", fx["sms"])
    saved = CV.save_current(T)
    n0 = len(count_recs(M))
    T.ev("window.__failDelete=true")
    click_by_text(T, ".saved-confirm button", "Undo save")
    time.sleep(1.2)
    st = T.ev(r"""(()=>{const n=document.querySelector('[data-note]');return {note:n?n.textContent:null,marker:n?n.dataset.wording:null,confirmStill:!!document.querySelector('.saved-confirm'),saveBtn:!!document.getElementById('save-btn'),
      removedShown:[...document.querySelectorAll('p')].some(p=>p.textContent.startsWith('Removed.')),live:(window.__live||[]).slice(-3),polite:document.getElementById('live-polite').textContent}})()""")
    n1 = len(count_recs(M))
    c_p4c = theme_both(T, lambda th: contrast_of(T, W["P4c"]))
    ok_fail = all(c is not None and c >= 4.5 for c in c_p4c) and st["note"] == W["P4c"] and st["marker"] == "conditional-d4" and st["confirmStill"] and not st["saveBtn"] and not st["removedShown"] and n1 == 1 and any(W["P4c"] in x[1] for x in st["live"])
    rec("P4c", "Failed Undo (delete rejected by an injected storage error): the approved P4c message appears (conditional marker), the app does NOT report success (no 'Removed...', the Save button is not restored, the confirmation stays), the record is still stored, and the message is announced",
        "PASS" if ok_fail else "FAIL", [f"note={st['note']!r} marker={st['marker']}", f"confirmation still shown={st['confirmStill']}; Save button restored={st['saveBtn']}; 'Removed.' text shown={st['removedShown']}", f"records before={n0} after failed undo={n1}", f"live: {st['live']}", f"rendered contrast of the P4c note (light, dark): {c_p4c}"])
    T.ev("window.__failDelete=false")
    click_by_text(T, ".saved-confirm button", "Undo save")
    CV.wait(T, "!!document.getElementById('save-btn')", 10)
    n2 = len(count_recs(M))
    p4b = find_text(T, W["P4b"])
    check("P4c-RECOVER", "After the fault is removed the same Undo succeeds: P4b shown, Save button restored, record gone (the P4c wording does not promise success: 'you can check My assessments and try deleting it there')",
          {"P4b shown": bool(p4b), "record removed": n2 == 0, "P4c note replaced": T.ev("!document.querySelector('[data-note]') || document.querySelector('[data-note]').textContent===" + jq(W["P4b"]))}, [f"records now={n2}", f"viol={viol(T)}"])
    T.close()


# ================================================================== LB-5: P9b storage unavailable
def run_LB_p9b(cdp, M, fx):
    CV.unit(M, "wipeAll")
    T = new_tab(cdp, extra=(FAULT_JS, "window.__noIdb=true"))
    T.goto(BASE + "/assessments.html", 0.5)
    box = CV.wait(T, "document.querySelector('#history-root .error-box p')&&document.querySelector('#history-root .error-box p').textContent", 15)
    info = T.ev(r"""(()=>{const b=document.querySelector('#history-root .error-box');return {marker:b?b.dataset.wording:null,retry:[...document.querySelectorAll('#history-root button')].map(x=>x.textContent),
      empty:!!document.getElementById('empty-h'),text:document.getElementById('history-root').textContent}})()""")
    claims_deleted = bool(re.search(r"delet|remov|gone|lost", box or "", re.I))
    th = theme_both(T, lambda t: contrast_of(T, W["P9b"]))
    ok1 = box == W["P9b"] and info["marker"] == "conditional-d4" and "Try again" in info["retry"] and not info["empty"] and not claims_deleted
    rec("P9b-MESSAGE", "Storage unavailable (indexedDB access throws SecurityError): My assessments shows exactly the approved P9b text (conditional marker), a Try again button, NOT the empty state, and nothing implying saved assessments were deleted", "PASS" if ok1 else "FAIL",
        [f"shown: {box!r}", f"marker={info['marker']} buttons={info['retry']} empty-state-shown={info['empty']} mentions deletion={claims_deleted}", f"contrast light/dark: {th}", f"violations: {viol(T)}"])
    T.close()
    # analysis still works without saving
    T = new_tab(cdp, extra=(FAULT_JS, "window.__noIdb=true"))
    r = CV.scan(T, "file", fx["sms"])
    head = CV.headline(T)
    open_save_dialog(T)
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    CV.wait(T, "!document.getElementById('save-error').hidden", 15)
    info = save_error_info(T)
    ok2 = r == "results" and bool(head) and info["text"] == W["P9c"] and info["resultStillOnScreen"]
    rec("P9b-ANALYSIS", "Storage unavailable: a scan still completes and shows its result; pressing Save then shows the P9c text (UNSUPPORTED code) and the result stays on screen (analysis works without saving)", "PASS" if ok2 else "FAIL",
        [f"scan: {r}; headline: {head!r}", f"save error text: {info['text']!r}", f"result still on screen: {info['resultStillOnScreen']}", f"violations: {viol(T)}"])
    T.close()


# ================================================================== LB-6: P14 and blocked Reset (two recovery paths)
def p14_present(T):
    return T.ev("(()=>{const t=document.body.textContent;return t.includes(" + jq(W["P14"]) + ")})()")


def box_info(T):
    return T.ev(r"""(()=>{const e=document.querySelector('#history-root .error-box');return {text:e&&e.querySelector('p')?e.querySelector('p').textContent:null,marker:e?e.dataset.wording:null,buttons:[...document.querySelectorAll('#history-root button')].map(x=>x.textContent),
      live:(window.__live||[]).slice(-3),empty:!!document.getElementById('empty-h'),rows:document.querySelectorAll('.history-row').length}})()""")


def run_LB_p14(cdp, M, fx):
    """2026-11-26 rewrite (old assertions: scenario A expected the superseded A.resetBlocked text and FAILed against P14; scenario B expected P14 on a load-blocked open).
    New: P14 only with a Reset pending in THIS tab (dialog and, after a reload of the list, My assessments); P14b for blocked access without one; recovery in both cases."""
    out = []
    P14, P14B = W["P14"], W["P14b"]
    # ---- A: confirmed pending Reset (this tab), another copy holds the database
    CV.unit(M, "wipeAll"); CV.unit(M, "seedRecords", "valid-1"); CV.unit(M, "holdOpen", 2)
    T = new_tab(cdp, extra=(FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.5)
    rows0 = CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    T.ev("document.getElementById('reset-btn').click()", gesture=True)
    CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True)
    CV.wait(T, "!document.getElementById('reset-msg').hidden", 15)
    dlg = T.ev(r"""(()=>{const p=document.querySelector('#reset-msg p');return {msg:document.getElementById('reset-msg').textContent,marker:p?p.dataset.wording:null,confirm:document.getElementById('reset-confirm').textContent,cancel:document.getElementById('reset-cancel').textContent,
       open:document.getElementById('reset-dialog').open,live:(window.__live||[]).slice(-3),pageRows:document.querySelectorAll('.history-row').length,pending:null}})()""")
    cdlg = theme_both(T, lambda th: contrast_of(T, P14))
    pend = T.ev("import('/js/storage/index.js').then(S=>S.isResetPending())")
    T.ev("document.getElementById('reset-cancel').click()", gesture=True)
    time.sleep(0.4)
    after_close = T.ev("({rows:document.querySelectorAll('.history-row').length,p14:document.body.textContent.includes(%s),errorBox:!!document.querySelector('#history-root .error-box')})" % jq(P14))
    # My assessments while pending: the list is only re-read by load(); a SYNTHETIC pageshow(persisted=true) event triggers the app's own pageshow handler (bfcache restore path), clearly not a real bfcache restore
    T.ev("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
    CV.wait(T, "!!document.querySelector('#history-root .error-box')", 15)
    mine = box_info(T)
    cmine = theme_both(T, lambda th: contrast_of(T, P14))
    # page-level Try again while still blocked -> same message
    T.ev("(()=>{const b=[...document.querySelectorAll('#history-root button')].find(x=>x.textContent==='Try again');b.click()})()", gesture=True)
    time.sleep(1.0)
    CV.wait(T, "!!document.querySelector('#history-root .error-box')", 15)
    mine2 = box_info(T)
    # recovery in this tab: close the blocking copy, the queued delete completes, Try again on the page reaches the empty state
    CV.unit(M, "releaseHeld")
    time.sleep(2.0)
    T.ev("(()=>{const b=[...document.querySelectorAll('#history-root button')].find(x=>x.textContent==='Try again');b.click()})()", gesture=True)
    doneA = CV.wait(T, "!!document.getElementById('empty-h')&&document.getElementById('empty-h').textContent", 20)
    dbsA = M.ev("indexedDB.databases().then(d=>d.map(x=>x.name+'@v'+x.version))")
    pendA = T.ev("import('/js/storage/index.js').then(S=>S.isResetPending())")
    okA = (dlg["msg"] == P14 and dlg["marker"] == "conditional-d4" and dlg["confirm"] == "Try again" and dlg["cancel"] == "Close" and dlg["open"] and pend is True and all(c is not None and c >= 4.5 for c in cdlg))
    rec("P14-A-DIALOG", "Confirmed pending Reset (this tab; another copy holds the database): the Reset dialog shows exactly P14 (conditional marker), buttons Try again / Close, dialog stays open, isResetPending() true. (2026-11-26 correction: old assertion expected the superseded text 'Deletion is waiting for other open copies of this app. Close them to finish. Nothing has been confirmed deleted yet.' and the old row FAILed against P14)",
        "PASS" if okA else "FAIL", [f"dialog message (verbatim): {dlg['msg']!r}", f"marker={dlg['marker']} buttons={dlg['confirm']!r}/{dlg['cancel']!r} open={dlg['open']}; isResetPending()={pend}", f"contrast P14 in dialog (light, dark): {cdlg}", f"live region (last): {dlg['live']}",
                                    f"rows on the page behind the dialog: {dlg['pageRows']} (before: {rows0})"])
    okM = (not after_close["errorBox"] and mine["text"] == P14 and mine["marker"] == "conditional-d4" and "Try again" in mine["buttons"] and not mine["empty"] and mine2["text"] == P14 and all(c is not None and c >= 4.5 for c in cmine))
    rec("P14-A-MYASSESSMENTS", "While that Reset is pending in this tab, My assessments shows exactly P14 once the list is read again (SYNTHETIC pageshow(persisted) event used to trigger the app's own reload path; a page Try again while still blocked shows P14 again). Recorded observation: right after closing the dialog the OLD list stays on screen with no P14 until the list is re-read",
        "PASS" if okM else "FAIL", [f"after closing the dialog (before any re-read): {after_close}", f"after synthetic pageshow: text={mine['text']!r} marker={mine['marker']} buttons={mine['buttons']} empty-state={mine['empty']} live={mine['live']}", f"after page 'Try again' while still blocked: {mine2['text'] == P14} buttons={mine2['buttons']}",
                                    f"contrast P14 on the page (light, dark): {cmine}", "limitation: a real bfcache restore was not produced; the synthetic event calls the same handler."])
    okRA = doneA == "No saved assessments yet" and dbsA == ["scamshield@v2"] and pendA is False
    rec("P14-A-RECOVER", "Pending Reset, recovery: after the blocking copy closes, Try again on the page reaches the empty state; the pending flag is cleared; database re-created empty", "PASS" if okRA else "FAIL", [f"heading={doneA!r}", f"databases={dbsA}", f"isResetPending()={pendA}"])
    out.append(("A", okA and okM and okRA))
    T.close()
    # ---- A2: the dialog's own Try again recovers (same as the earlier scenario A recovery path)
    CV.unit(M, "wipeAll"); CV.unit(M, "seedRecords", "valid-1"); CV.unit(M, "holdOpen", 2)
    T = new_tab(cdp, extra=(FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.5)
    CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    T.ev("document.getElementById('reset-btn').click()", gesture=True); CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True); CV.wait(T, "!document.getElementById('reset-msg').hidden", 15)
    CV.unit(M, "releaseHeld"); time.sleep(2.0)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True)
    done = CV.wait(T, "!!document.getElementById('empty-h')&&document.getElementById('empty-h').textContent", 20)
    st = T.ev("[...document.querySelectorAll('.status-line')].map(x=>x.textContent)")
    rec("P14-A-RECOVER-DIALOG", "Pending Reset, recovery through the dialog: after the blocking copy closes, the dialog's Try again completes the Reset (empty state and the approved done line)", "PASS" if done == "No saved assessments yet" and st == ["Saved scan data was deleted. Your appearance setting was kept."] else "FAIL", [f"heading={done!r}", f"status lines={st}"])
    T.close()
    # ---- B: blocked access WITHOUT a pending Reset (v1 copy holds the database; the open needs an upgrade): P14b, never P14
    CV.unit(M, "wipeAll"); CV.unit(M, "seedV1", CANARY)
    T1 = new_tab(cdp, extra=(FAULT_JS,))
    t0 = time.time(); T1.goto(BASE + "/assessments.html", 0.3)
    m1 = CV.wait(T1, "document.querySelector('#history-root .error-box p')&&document.querySelector('#history-root .error-box p').textContent", 15); d1 = round(time.time() - t0, 2)
    b1 = box_info(T1)
    T2 = new_tab(cdp, extra=(FAULT_JS,))
    t0 = time.time(); T2.goto(BASE + "/assessments.html", 0.3)
    m2 = CV.wait(T2, "document.querySelector('#history-root .error-box p')&&document.querySelector('#history-root .error-box p').textContent", 15); d2 = round(time.time() - t0, 2)
    b2 = box_info(T2)
    c14b = theme_both(T1, lambda th: contrast_of(T1, P14B))
    nop14 = [not T.ev("document.body.textContent.includes(%s)" % jq(P14)) for T in (T1, T2)]
    nodel = [not re.search(r"delet|remov", (b["text"] or ""), re.I) for b in (b1, b2)]
    okB = (m1 == P14B and m2 == P14B and b1["marker"] == "conditional-d4" and "Try again" in b1["buttons"] and "Try again" in b2["buttons"] and not b1["empty"] and not b2["empty"] and all(nop14) and all(nodel) and all(c is not None and c >= 4.5 for c in c14b))
    rec("P14b-OPEN-BLOCKED", "Blocked access without a pending Reset (another copy holds the database; first tab, and a second tab whose open is queued): exactly P14b (conditional marker), Try again, not the empty state, P14 (deletion) text absent, no word about deleting/removing",
        "PASS" if okB else "FAIL", [f"tab 1 after {d1} s: {m1!r}", f"tab 2 after {d2} s: {m2!r}", f"markers={b1['marker']}/{b2['marker']} buttons={b1['buttons']}/{b2['buttons']} live1={b1['live']}", f"P14 text absent in both tabs: {nop14}; no deletion/removal wording: {nodel}", f"contrast P14b (light, dark): {c14b}"])
    # recovery: closing the blocking copy; Try again on each tab
    CV.unit(M, "releaseV1"); time.sleep(2.5)
    rr = []
    for T in (T1, T2):
        T.ev("(()=>{const b=[...document.querySelectorAll('#history-root button')].find(x=>x.textContent==='Try again');b.click()})()", gesture=True)
        rr.append(CV.wait(T, "!!document.getElementById('empty-h')&&document.getElementById('empty-h').textContent", 20))
    dbsB = M.ev("indexedDB.databases().then(d=>d.map(x=>x.name+'@v'+x.version))")
    rec("P14b-RECOVER", "Blocked access without a pending Reset, recovery: after the blocking copy closes, Try again in each tab reaches the list state (v1 upgraded to an empty v2, as before)", "PASS" if rr == ["No saved assessments yet"] * 2 and dbsB == ["scamshield@v2"] else "FAIL", [f"headings={rr}", f"databases={dbsB}"])
    out.append(("B", okB and rr == ["No saved assessments yet"] * 2))
    T1.close(); T2.close()
    # ---- B2: a new tab opened while a Reset from a CLOSED tab is still queued: this tab cannot know about it -> P14b expected (information the page has)
    CV.unit(M, "wipeAll"); CV.unit(M, "seedRecords", "valid-1"); CV.unit(M, "holdOpen", 2)
    T = new_tab(cdp, extra=(FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.5); CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    T.ev("document.getElementById('reset-btn').click()", gesture=True); CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True); CV.wait(T, "!document.getElementById('reset-msg').hidden", 15)
    T.close()
    T = new_tab(cdp, extra=(FAULT_JS,))
    t0 = time.time(); T.goto(BASE + "/assessments.html", 0.3)
    shown = CV.wait(T, "document.querySelector('#history-root .error-box p')&&document.querySelector('#history-root .error-box p').textContent", 15); dt = round(time.time() - t0, 2)
    CV.unit(M, "releaseHeld"); time.sleep(2.5)
    T.ev("(()=>{const b=[...document.querySelectorAll('#history-root button')].find(x=>x.textContent==='Try again');b.click()})()", gesture=True)
    rb2 = CV.wait(T, "!!document.getElementById('empty-h')&&document.getElementById('empty-h').textContent", 15)
    rec("P14-B2-NEWTAB-QUEUED-RESET", "A NEW tab opened while a Reset from a closed tab is still queued (the page has no way to know about it): recorded exactly. Expected under the owner's narrowed condition: P14b, not P14. After the blocking copy closes, Try again reaches the empty state (the queued Reset completed)",
        "PASS" if shown == P14B and rb2 == "No saved assessments yet" else "FAIL", [f"shown after {dt} s: {shown!r}", f"equals P14b: {shown == P14B}; equals P14: {shown == P14}", f"after release and Try again: {rb2!r}"])
    T.close()
    CV.unit(M, "wipeAll")
    return out


# ================================================================== LB-7: P11-3 active-session data lifecycle
def heap_find(T, needles):
    """Full V8 heap snapshot of the PAGE (after a forced GC); searches in Python so the needles never exist in page-side script source."""
    cdp = T.cdp
    T.s("HeapProfiler.enable")
    T.s("HeapProfiler.collectGarbage")
    time.sleep(0.3)
    with cdp.cv:
        i0 = len(cdp.events)
    T.s("HeapProfiler.takeHeapSnapshot", {"reportProgress": False}, 300)
    time.sleep(1.0)
    with cdp.cv:
        evs = cdp.events[i0:]
    chunks = []
    for e in evs:
        if e.get("method") == "HeapProfiler.addHeapSnapshotChunk" and e.get("sessionId") == T.sid:
            chunks.append(e["params"]["chunk"])
            e["params"] = {"chunk": ""}
    data = "".join(chunks)
    T.last_snapshot = data
    return len(data), {n: (n in data) for n in needles}


def retainer_paths(data, needle=None, node_name=None, limit=2, max_depth=40):
    """Shortest strong-reference path from the heap root to a string containing `needle`, or to an object node named `node_name`
    (parsed from the V8 heap snapshot JSON). Returns a list of readable paths. For diagnosis only; never a pass criterion."""
    from collections import deque
    snap = json.loads(data)
    meta = snap["snapshot"]["meta"]
    nf, ef = meta["node_fields"], meta["edge_fields"]
    ntypes, etypes = meta["node_types"][0], meta["edge_types"][0]
    nodes, edges, strs = snap["nodes"], snap["edges"], snap["strings"]
    NF, EF = len(nf), len(ef)
    it, inm, iec = nf.index("type"), nf.index("name"), nf.index("edge_count")
    et, en, eto = ef.index("type"), ef.index("name_or_index"), ef.index("to_node")
    n = len(nodes) // NF
    first = [0] * (n + 1)
    acc = 0
    for i in range(n):
        first[i] = acc
        acc += nodes[i * NF + iec] * EF
    first[n] = acc
    targets = []
    for i in range(n):
        t = ntypes[nodes[i * NF + it]]
        name = strs[nodes[i * NF + inm]]
        if needle is not None and t in ("string", "concatenated string", "sliced string") and needle in name:
            targets.append(i)
        elif node_name is not None and t in ("object", "native") and name == node_name:
            targets.append(i)
    tset = set(targets)
    parent = {0: None}
    dq = deque([0])
    found = []
    while dq and len(found) < limit:
        u = dq.popleft()
        if u in tset and u != 0:
            found.append(u)
            continue
        for k in range(first[u], first[u + 1], EF):
            if etypes[edges[k + et]] == "weak":
                continue
            v = edges[k + eto] // NF
            if v not in parent:
                parent[v] = (u, k)
                dq.append(v)
    out = []
    for tnode in found:
        path, cur = [], tnode
        while parent.get(cur):
            u, k = parent[cur]
            etype = etypes[edges[k + et]]
            ename = edges[k + en] if etype in ("element", "hidden") else strs[edges[k + en]]
            nt = ntypes[nodes[cur * NF + it]]
            nname = strs[nodes[cur * NF + inm]]
            path.append(f"--{etype}:{str(ename)[:40]}--> [{nt}] {nname[:60]!r}")
            cur = u
        path.reverse()
        out.append(" ".join(path[-max_depth:]))
    return {"targets_total": len(targets), "paths": out}


def obj_count(T, ctor):
    # objectGroup + release: an un-released queryObjects result is a DevTools GC root that keeps every object it lists alive (found in development run 4)
    pid = T.s("Runtime.evaluate", {"expression": f"{ctor}.prototype", "objectGroup": "forge-q"})["result"]["objectId"]
    q = T.s("Runtime.queryObjects", {"prototypeObjectId": pid, "objectGroup": "forge-q"})
    n = T.s("Runtime.callFunctionOn", {"objectId": q["objects"]["objectId"], "functionDeclaration": "function(){return this.length}", "returnByValue": True})["result"]["value"]
    T.s("Runtime.releaseObjectGroup", {"objectGroup": "forge-q"})
    return n


def snap_state(T, needles):
    T.s("HeapProfiler.collectGarbage")
    html = T.ev("document.documentElement.outerHTML")
    size, heap = heap_find(T, needles)
    st = T.ev(r"""({canvases:(window.__cv||[]).map(r=>{const c=r.deref();return c?[c.width,c.height,c.isConnected]:'collected'}),urls:window.__urls?{created:window.__urls.created.length,revoked:window.__urls.revoked.length,live:window.__urls.created.filter(u=>!window.__urls.revoked.includes(u)).length}:null,
      resultsChildren:document.getElementById('results-root').childElementCount,facts:document.getElementById('file-facts').childElementCount,steps:[...document.querySelectorAll('#steps li')].map(l=>l.dataset.state),
      previewSrc:[document.getElementById('preview-img').getAttribute('src'),document.getElementById('processing-img').getAttribute('src')],stage:['upload','preview','processing','error','results'].filter(n=>!document.getElementById('stage-'+n).hidden)})""")
    objs = {c: obj_count(T, c) for c in ("File", "Blob", "HTMLCanvasElement", "ImageData")}
    workers = [t["url"].split("?")[0] for t in T.cdp.send("Target.getTargets")["targetInfos"] if t["type"] == "worker"]
    return {"dom": {n: (n in html) for n in needles}, "heap": heap, "heap_bytes": size, "state": st, "objs": objs, "workers": workers}


def chooser_pick(T, click_js, path):
    cdp = T.cdp
    T.s("Page.setInterceptFileChooserDialog", {"enabled": True})
    with cdp.cv:
        i0 = len(cdp.events)
    T.ev(click_js, gesture=True)
    end = time.time() + 10
    while time.time() < end:
        with cdp.cv:
            evs = [e for e in cdp.events[i0:] if e.get("method") == "Page.fileChooserOpened" and e.get("sessionId") == T.sid]
        if evs:
            T.s("DOM.setFileInputFiles", {"files": [path], "backendNodeId": evs[0]["params"]["backendNodeId"]})
            time.sleep(0.5)
            T.s("Page.setInterceptFileChooserDialog", {"enabled": False})
            return True
        time.sleep(0.1)
    T.s("Page.setInterceptFileChooserDialog", {"enabled": False})
    return False


def run_LB_p113(cdp, M, fx):
    import shutil
    CV.unit(M, "wipeAll")
    fd = os.path.join(WORK, "fx")
    f1, f2, f3 = (os.path.join(fd, n) for n in ("canary-statement-2099.png", "canary-other-2098.png", "canary-third-2097.png"))
    shutil.copyfile(fx["qrt"], f1); shutil.copyfile(fx["sms"], f2); shutil.copyfile(fx["sms"], f3)
    N1 = ["canary-statement-2099.png", "confirm your parcel delivery", "example.test/parcel"]
    NH1 = N1[1:]      # strings that live in the JS heap (a File name lives in Blink memory and cannot be found there)
    N2 = ["canary-other-2098.png", "Example Bank is locked"]
    N3 = ["canary-third-2097.png"]
    T = new_tab(cdp, extra=(CANVAS_REC, CV.URL_REC))
    r = CV.scan(T, "file", f1)
    CV.open_layers(T)
    T.ev("(()=>{const b=document.querySelector('button.btn-tertiary');return 1})()")
    saved = CV.save_current(T)
    before_recs = count_recs(M)
    s1 = snap_state(T, N1)
    T.ev("window.__keep=[...document.querySelectorAll('.evidence-block')].map(e=>e.textContent).join('|')")
    kept_len = T.ev("window.__keep.length")
    # --- transition A: New scan
    T.ev("document.getElementById('new-scan-btn').click()", gesture=True)
    CV.wait(T, "!document.getElementById('stage-upload').hidden", 10)
    s2 = snap_state(T, N1)
    T.ev("delete window.__keep")
    time.sleep(0.3)
    s3 = snap_state(T, N1)
    retain_note = []
    left = [n for n in NH1 if s3["heap"].get(n)]
    if left:
        heap_find(T, [])
        for n in left[:2]:
            try:
                retain_note.append(f"retainer path for {n!r}: " + json.dumps(retainer_paths(T.last_snapshot, needle=n)))
            except Exception as ex:  # noqa
                retain_note.append(f"retainer analysis failed: {ex!r}")
    after_recs = count_recs(M)
    cv3 = s3["state"]["canvases"]
    okA = (r == "results" and saved and all(s1["dom"].values()) and all(s1["heap"][n] for n in NH1)           # positive controls: needles ARE found while the results are shown
           and all(s2["heap"][n] for n in NH1)                                                           # planted retention IS found (detector can fail)
           and not any(s3["dom"].values()) and not any(s3["heap"][n] for n in NH1)                       # cleared: not in the DOM (hidden or not) and not in the page heap
           and s3["state"]["resultsChildren"] == 0 and s3["state"]["facts"] == 0 and all(c == "collected" or (c[0] == 0 and c[1] == 0) for c in cv3) and s3["state"]["urls"]["live"] == 0
           and before_recs == after_recs and len(after_recs) == 1)
    rec("P11-3-A", "New scan from a result: image preview URL revoked, canvases released (0x0), extracted text / QR address / file name absent from the whole DOM (hidden or not) and from the page JS heap after GC, results and file facts emptied, saved summary unchanged. Positive controls: the same strings ARE found while results are shown, and a planted retained copy IS found by the same heap search",
        "PASS" if okA else "FAIL",
        [f"scan={r} saved={saved}; needles={N1}", f"S1 results shown: dom={s1['dom']} heap={s1['heap']} heap_bytes={s1['heap_bytes']}", f"S2 after New scan WITH a planted retained copy ({kept_len} chars): heap={s2['heap']} (detector control)",
         f"S3 after New scan, plant removed: dom={s3['dom']} heap={s3['heap']}", f"S3 state: {s3['state']}", f"object counts after GC (File, Blob, HTMLCanvasElement, ImageData): before={s1['objs']} after={s3['objs']}", f"live worker targets after New scan: {s3['workers']} (before: {s1['workers']})",
         f"saved records before/after: {len(before_recs)}/{len(after_recs)}, equal={before_recs == after_recs}"] + retain_note + ["limits: page JS heap only (the OpenCV/OCR workers' heaps are not inspected; they are terminated, see worker list); no claim of secure erasure or about browser-level traces", "The file name is NOT searched in the heap: it lives in Blink memory, not the JS heap, so the heap search cannot find it even while the results are shown (positive control fails); the DOM search covers it."])
    # --- transition B: choose a different image (replace from the preview)
    chooser_ok1 = chooser_pick(T, "document.getElementById('file-input').click()", f2)
    CV.wait(T, "!document.getElementById('stage-preview').hidden", 10)
    sB1 = snap_state(T, N2 + N1)
    ok_pick = chooser_pick(T, "document.getElementById('replace-btn').click()", f3)
    time.sleep(0.8)
    sB2 = snap_state(T, N3 + N2 + N1)
    facts = T.ev("document.getElementById('file-facts').textContent")
    okB = (chooser_ok1 and ok_pick and sB1["dom"][N2[0]] and sB2["dom"][N3[0]] and not any(sB2["dom"][n] for n in N2 + N1) and not any(sB2["heap"][n] for n in NH1 + ["Example Bank is locked"]) and sB2["state"]["urls"]["live"] <= 1)
    fileB = ""
    if sB2["objs"]["File"] > 0:
        heap_find(T, [])
        fileB = "retainer paths of File objects alive after replace: " + json.dumps(retainer_paths(T.last_snapshot, node_name="File", limit=3))
    verdB = "PASS" if (okB and sB2["objs"]["File"] <= 1) else ("REVIEW" if okB else "FAIL")
    rec("P11-3-B", "Choose a different image (Replace in the preview): the previous image's file name and any previous text no longer appear in the DOM, no previous text in the page heap, the new name does appear, previous blob URL revoked (at most the current preview URL is live); live File objects counted (a File for the CURRENT image is expected, more is reported with retainer paths)",
        verdB, [f"first pick via the file chooser: {chooser_ok1}; replace pick: {ok_pick}", f"before replace: dom for {N2[0]}: {sB1['dom'][N2[0]]}; File objects alive: {sB1['objs']['File']}", f"after replace: dom={sB2['dom']} heap(strings)={ {n: sB2['heap'][n] for n in NH1 + ['Example Bank is locked']} }",
                f"file facts now: {facts!r}", f"urls: {sB2['state']['urls']}; objs={sB2['objs']}", fileB, "REVIEW (if shown as the verdict) = DOM, text and URL checks passed but more File objects are alive than the one for the current image; see the retainer paths"])
    # --- transition C: Remove image
    T.ev("document.getElementById('remove-btn').click()", gesture=True)
    CV.wait(T, "!document.getElementById('stage-upload').hidden", 10)
    sC = snap_state(T, N3 + N2 + N1)
    okC = (not any(sC["dom"].values()) and not any(sC["heap"][n] for n in NH1 + ["Example Bank is locked"]) and sC["state"]["urls"]["live"] == 0 and sC["state"]["facts"] == 0 and all(not (x or "").startswith("blob:") for x in sC["state"]["previewSrc"]))
    fileC = ""
    if sC["objs"]["File"] > 0:
        heap_find(T, [])
        fileC = "retainer paths of File objects alive after Remove: " + json.dumps(retainer_paths(T.last_snapshot, node_name="File", limit=3))
    verdC = "PASS" if (okC and sC["objs"]["File"] == 0) else ("REVIEW" if okC else "FAIL")
    rec("P11-3-C", "Remove image: file names and previous text absent from the DOM and (strings) the page heap, preview URL revoked (none live), file facts emptied, preview image sources not a blob URL; no File object should remain alive", verdC,
        [f"dom={sC['dom']} heap(strings)={ {n: sC['heap'][n] for n in NH1 + ['Example Bank is locked']} }", f"state: {sC['state']}", f"objs={sC['objs']} workers={sC['workers']}", fileC, "REVIEW (if shown as the verdict) = the DOM, text and URL checks passed but File objects are still alive; see the retainer paths"])
    v = viol(T)
    rec("P11-3-SUMMARY", "P11-3 overall (conditional wording): New scan, replace and remove all cleared the previous image data, text and assessment from the active page state (checks A, B, C above); saved summaries unaffected (A). Not PASS unless A, B and C are all PASS", "PASS" if (okA and verdB == "PASS" and verdC == "PASS") else ("REVIEW" if (okA and okB and okC) else "FAIL"),
        [f"A={okA} B={verdB} C={verdC}", f"violations: {v}", "scope: the page's DOM and JS heap and its URLs/canvases; not worker heaps, not browser caches, not memory below the JS heap; the wording itself claims no secure erasure"])
    T.close()
    CV.unit(M, "wipeAll")


# ================================================================== LB-8: Res-intro (extracted addresses are text; curated links are new-tab links)
def run_LB_res(cdp, M, fx):
    CV.unit(M, "wipeAll")
    rows = []
    results = {}
    for name, path, needles in (("sms_main (OCR URL)", fx["sms"], ["https://example.test/login", "example.test/login"]), ("qr_text (OCR text + QR address)", fx["qrt"], ["https://example.test/parcel", "example.test/parcel"]),
                                ("qr_benign (QR address)", fx["qrb"], ["https://example.test/verify", "example.test/verify"]), ("qr_hostile (non-address QR content)", fx["qrh"], ["xss-probe"])):
        T = new_tab(cdp, extra=(OPEN_REC,))
        r = CV.scan(T, "file", path)
        CV.open_layers(T)
        # reveal hidden QR text when the page offers it (non-address QR content)
        T.ev("(()=>{const b=[...document.querySelectorAll('#results-root button')].find(x=>x.textContent==='Show the text inside the QR code');if(b)b.click();return !!b})()", gesture=True)
        time.sleep(0.4)
        info = T.ev("(" + r"""(needles)=>{const root=document.getElementById('results-root');const anchors=[...root.querySelectorAll('a')].map(a=>({href:a.getAttribute('href'),text:a.textContent.trim().slice(0,40),target:a.target}));
          const hits=[];for(const e of root.querySelectorAll('.evidence-block')){const t=e.textContent;if(needles.some(n=>t.includes(n)))hits.push({tag:e.tagName.toLowerCase(),insideA:!!e.closest('a'),role:e.closest('[role=link]')?'role=link':null,onclick:!!e.getAttribute('onclick'),tabindex:e.getAttribute('tabindex'),cursor:getComputedStyle(e).cursor,
            textHead:t.slice(0,60),parent:e.parentElement.tagName.toLowerCase()})}
          const withAddr=[...root.querySelectorAll('*')].filter(e=>needles.some(n=>(e.getAttribute('href')||'').includes(n)||(e.getAttribute('src')||'').includes(n)||(e.getAttribute('onclick')||'').includes(n))).length;
          return {anchors,hits,withAddrAttr:withAddr,anyHrefWithAddress:anchors.filter(a=>needles.some(n=>(a.href||'').includes(n))).length}}""" + ")(" + json.dumps(needles) + ")")
        # a real click on each displayed address: nothing may navigate or open
        loc0 = T.ev("location.href")
        targets0 = len(cdp.send("Target.getTargets")["targetInfos"])
        for _ in info["hits"]:
            T.ev("(()=>{const e=[...document.querySelectorAll('#results-root .evidence-block')].find(x=>" + json.dumps(needles) + ".some(n=>x.textContent.includes(n)));if(e){e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}));}})()", gesture=True)
        time.sleep(0.6)
        loc1 = T.ev("location.href")
        targets1 = len(cdp.send("Target.getTargets")["targetInfos"])
        opened = T.ev("window.__open")
        shown = bool(info["hits"]) or name.startswith("qr_hostile")
        ok = (r == "results" and shown and all(not h["insideA"] and not h["role"] and not h["onclick"] and h["tag"] == "p" for h in info["hits"]) and info["withAddrAttr"] == 0 and info["anyHrefWithAddress"] == 0
              and loc0 == loc1 and targets0 == targets1 and not opened)
        # anchors other than known internal ones are a problem
        ok = ok and all((a["href"] in ("assessments.html",)) for a in info["anchors"])
        results[name] = ok
        rows.append(f"{'ok  ' if ok else 'FAIL'} {name}: results={r}; address-bearing blocks={info['hits']}; anchors in results={info['anchors']}; attrs carrying the address={info['withAddrAttr']}; click -> location unchanged={loc0 == loc1}, new targets={targets1 - targets0}, window.open calls={opened}")
        T.close()
    # curated links on the Resources page: new tab, noopener noreferrer; NOT clicked
    T = new_tab(cdp)
    T.goto(BASE + "/resources.html", 0.5)
    links = T.ev("[...document.querySelectorAll('main a[href]')].map(a=>({href:a.getAttribute('href'),target:a.target,rel:a.rel,text:a.textContent.trim().slice(0,50)}))")
    ext = [l for l in links if l["href"].startswith(("http://", "https://"))]
    ok_ext = bool(ext) and all(l["target"] == "_blank" and "noopener" in l["rel"] and "noreferrer" in l["rel"] for l in ext)
    hosts = sorted({urllib.parse.urlsplit(l["href"]).netloc for l in ext})
    ok_nonext = all(not l["href"].startswith(("http://", "https://")) for l in links if l not in ext)
    T.close()
    check("Res-intro", "Res-intro runtime verification: OCR-extracted and QR-decoded web addresses (synthetic example.test names) are shown as plain text blocks, never links (no <a>, no role=link, no onclick, no address in any attribute); clicking the text navigates nowhere and opens nothing; the curated Resources links are the only external links and open in a new tab with rel noopener noreferrer (attributes checked, NOT clicked, no external navigation)",
          {**{k: v for k, v in results.items()}, "curated external links: target _blank + noopener noreferrer": ok_ext, "other links on Resources are not external": ok_nonext},
          rows + [f"curated links ({len(ext)} external): {ext}", f"hosts (never contacted): {hosts}", "scope: four synthetic fixtures; layer 3 opened; the hidden 'Show the text inside the QR code' button was pressed where offered. Re-run whenever link-rendering code changes."])


# ================================================================== LB-9: targeted regressions
def focus_loop(cdp, fx, which):
    T = new_tab(cdp)
    if which == "save":
        CV.scan(T, "file", fx["sms"])
        opener, dlg, js_open = "save-btn", "save-dialog", "document.getElementById('save-btn').click()"
    else:
        CV.unit(T if False else MS[0], "seedRecords", "valid-1")
        T.goto(BASE + "/assessments.html", 0.5)
        CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
        opener, dlg, js_open = "reset-btn", "reset-dialog", "document.getElementById('reset-btn').click()"
    T.ev(js_open, gesture=True)
    CV.wait(T, f"document.getElementById('{dlg}').open", 10)
    first = T.ev(CV.FOCUS_JS)
    fwd, back = [], []
    for _ in range(8):
        T.key("Tab")
        fwd.append(T.ev(CV.FOCUS_JS))
    for _ in range(8):
        T.key("Tab", shift=True)
        back.append(T.ev(CV.FOCUS_JS))
    def lbl(s):
        return f"{s['tag']}#{s['id']}[{s['text'][:14]}]"
    only_buttons = all(s["inDialog"] and s["tag"] in ("button", "a") and s["id"] != dlg for s in fwd + back)
    visible_ring = all(s["vis"] for s in fwd + back)
    ids = [s["id"] for s in fwd + back]
    T.key("Escape")
    time.sleep(0.4)
    closed = not T.ev(f"document.getElementById('{dlg}').open")
    after = T.ev(CV.FOCUS_JS)
    # Cancel button path
    T.ev(js_open, gesture=True)
    CV.wait(T, f"document.getElementById('{dlg}').open", 10)
    T.ev(f"document.getElementById('{'save-cancel' if which == 'save' else 'reset-cancel'}').click()", gesture=True)
    time.sleep(0.4)
    after_cancel = T.ev(CV.FOCUS_JS)
    v = viol(T)
    T.close()
    ok = only_buttons and closed and after["id"] == opener and after_cancel["id"] == opener
    check(f"R-FOCUS-{which.upper()}", f"{which.title()} dialog focus loop (strict assertion unchanged from the earlier FAIL: EVERY Tab and Shift+Tab stop must be a button inside the dialog, never body or the dialog element): 8 x Tab, 8 x Shift+Tab, Escape closes and focus returns to the opener, Cancel returns focus to the opener",
          {"every stop is a button/link inside the dialog (never body, never the dialog element)": only_buttons, "focus ring visible on every stop": visible_ring, "Escape closed the dialog": closed, "focus after Escape is the opener": after["id"] == opener, "focus after Cancel is the opener": after_cancel["id"] == opener, "no violations": not v},
          [f"initial focus: {lbl(first)}", "Tab stops: " + " > ".join(lbl(s) for s in fwd), "Shift+Tab stops: " + " > ".join(lbl(s) for s in back), f"after Escape: {lbl(after)}; after Cancel: {lbl(after_cancel)}", f"distinct ids visited: {sorted(set(ids))}"])
    return ok


def run_LB_regress(cdp, M, fx):
    global MS
    MS = [M]
    CV.unit(M, "wipeAll")
    focus_loop(cdp, fx, "save")
    focus_loop(cdp, fx, "reset")
    CV.unit(M, "wipeAll")
    # ---- target sizes (all pages incl. 404; scamshield results and the open Save dialog), 1280 and 320 px
    small, home, rows = [], [], []
    docs = ["/index.html", "/scamshield.html", "/assessments.html", "/resources.html", "/about.html", "/how-it-works.html", "/404.html"]
    for w in (1280, 320):
        for u in docs:
            T = new_tab(cdp)
            T.emulate(w, 900, w < 500)
            T.goto(BASE + u, 0.5)
            tg = T.ev(CV.TARGETS_JS)
            bad_ = [t for t in tg if (t[2] < 44 or t[3] < 44) and not t[4]]
            hm = T.ev("(()=>{const a=document.querySelector('nav[aria-label=\"Breadcrumb\"] a');if(!a)return null;const r=a.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),a.textContent.trim()]})()")
            if hm:
                home.append((w, u, hm))
                if hm[0] < 44 or hm[1] < 44:
                    small.append((w, u, "Home breadcrumb", hm))
            small += [(w, u) + tuple(t) for t in bad_]
            rows.append(f"{w}px {u:20} targets={len(tg)} below 44x44 (excluding inline text links)={bad_} breadcrumb Home={hm}")
            T.close()
        T = new_tab(cdp)
        T.emulate(w, 900, w < 500)
        CV.scan(T, "file", fx["sms"])
        CV.open_layers(T)
        tg = T.ev(CV.TARGETS_JS)
        bad_ = [t for t in tg if (t[2] < 44 or t[3] < 44) and not t[4]]
        small += [(w, "results") + tuple(t) for t in bad_]
        rows.append(f"{w}px scamshield results: targets={len(tg)} below 44x44={bad_}")
        open_save_dialog(T)
        tg = T.ev(CV.TARGETS_JS)
        bad_ = [t for t in tg if (t[2] < 44 or t[3] < 44) and not t[4]]
        small += [(w, "save dialog") + tuple(t) for t in bad_]
        rows.append(f"{w}px Save dialog open: targets={len(tg)} below 44x44={bad_}")
        T.close()
    check("R-TARGETS", "Target size >= 44 x 44 CSS px for every control on all 7 pages at 1280 and 320 px, on the ScamShield results and in the open Save dialog (inline text links exempt, reported); the Home breadcrumb is >= 44 px (earlier FAIL: 41 x 44)",
          {"no control below 44 x 44": not small, "every Home breadcrumb link >= 44 x 44": all(h[2][0] >= 44 and h[2][1] >= 44 for h in home)}, [f"below 44: {small}", f"Home breadcrumbs: {home}"] + rows)
    # ---- QR note and caption (exact text), three QR fixtures
    for nm, path in (("qr_text", fx["qrt"]), ("qr_benign", fx["qrb"]), ("qr_hostile", fx["qrh"])):
        T = new_tab(cdp)
        r = CV.scan(T, "file", path)
        CV.open_layers(T)
        qv = CV.qr_view_probe(T)
        th = theme_both(T, lambda t: contrast_of(T, W["QR-note"]))
        check(f"R-QRNOTE-{nm}", f"QR visualization with {nm}.png: note equals the approved QR-note text exactly (not the older 'QR line above' wording); caption, aria-label equal the approved QR-caption/QR-alt; one view; canvas drawn; contrast of the note",
              {"results": r == "results", "exactly one .qr-view": qv["qrviewCount"] == 1, "note equals approved QR-note": qv["note"] == W["QR-note"], "figcaption equals QR-caption": qv["cap"] == W["QR-caption"], "canvas aria-label equals QR-alt": qv["cvLabel"] == W["QR-caption"],
               "canvas role=img": qv["cvRole"] == "img", "canvas drawn": bool(qv["nonuniform"]), "note contrast >= 4.5 (light, dark)": all(c is not None and c >= 4.5 for c in th), "'QR line above' not in the note": "QR line above" not in (qv["note"] or "")},
              [f"note: {qv['note']!r}", f"caption: {qv['cap']!r}", f"aria-label: {qv['cvLabel']!r}", f"contrast light/dark: {th}", f"violations: {viol(T)}"])
        T.close()
    # ---- 404 page
    rows, bad = [], []
    T = new_tab(cdp)
    i0 = len(cdp.events)
    T.goto(BASE + "/404.html", 0.5)
    hdr, st = doc_headers(T, i0, "/404.html")
    ok_direct_hdr = (hdr or {}).get("content-security-policy") == POL["P-STATIC"] and st == 200
    rows.append(f"direct /404.html: status={st} CSP==P-STATIC: {ok_direct_hdr}")
    T.close()
    T = new_tab(cdp, extra=(CV.THEME_REC,))
    i0 = len(cdp.events)
    weird = "/definitely-missing/%3Cscript%3Ealert(1)%3C%2Fscript%3E?q=secret-token-123"
    T.goto(BASE + weird, 0.5)
    hdr2, st2 = doc_headers(T, i0, urllib.parse.urlsplit(weird).path)
    body = T.ev("document.body.textContent")
    title = T.ev("document.title")
    heads = T.ev(CV.HEADINGS_JS)
    echo = [n for n in ("definitely-missing", "secret-token-123", "<script>", "alert(1)") if n in body or n in T.ev("document.documentElement.outerHTML")]
    links = T.ev("[...document.querySelectorAll('main a')].map(a=>({text:a.textContent.trim(),href:a.getAttribute('href')}))")
    errs_all404 = T.errors(i0)
    # Chrome itself logs "Failed to load resource ... 404" for the main document of any 404 response; that entry (and only that one, matched by its own URL) is not an app error.
    errs = [e for e in errs_all404 if not ('"source": "network"' in e and "Failed to load resource: the server responded with a status of 404" in e and "/definitely-missing/" in e)]
    v = viol(T)
    texts = ["We couldn't find that page.", "The page you're looking for may have moved or may no longer be available."]
    cons = {}
    for th in ("light", "dark"):
        T.ev(f"document.documentElement.setAttribute('data-theme','{th}')")
        cons[th] = {t[:24]: contrast_of(T, t) for t in texts + ["Return to home", "About Guardian Suite", "Page not found"]}
        cons[th]["404 (decorative, aria-hidden)"] = contrast_of(T, "404")
    T.ev("document.documentElement.removeAttribute('data-theme')")
    low = [(th, k, c) for th, d in cons.items() for k, c in d.items() if c is not None and c < (3.0 if "decorative" in k else 4.5)]
    # link behaviour
    T.ev("[...document.querySelectorAll('main a')].find(a=>a.textContent.trim()==='Return to home').click()", gesture=True)
    time.sleep(0.8)
    home_loc = T.ev("location.pathname")
    T.goto(BASE + "/404.html", 0.4)
    T.ev("[...document.querySelectorAll('main a')].find(a=>a.textContent.trim()==='About Guardian Suite').click()", gesture=True)
    time.sleep(0.8)
    about_loc = T.ev("location.pathname")
    T.close()
    check("R-404", "404 page: served for a missing path with status 404 (our local model sends NO headers on it: Netlify's real behaviour is F2, unconfirmed), renders, title and one h1, links work, does not echo the URL (path, query, script text), no console errors or violations, contrast >= 4.5 in light and dark",
          {"status 404 for the missing path": st2 == 404, "direct /404.html has the P-STATIC header and status 200": ok_direct_hdr, "title": title == "Page not found - Guardian Suite", "heading outline: single h1, no skip": not CV.outline_problems(heads), "no echo of the requested URL": not echo,
           "Return to home -> /": home_loc == "/", "About link -> /about.html": about_loc == "/about.html", "no console errors": not errs, "no violations": not v, "contrast": not low},
          [f"missing path status={st2}, headers on it: {sorted((hdr2 or {}).keys()) if hdr2 else 'n/a'}", f"title={title!r} headings={heads}", f"links={links}", f"echo found: {echo}", f"contrast: {cons}", f"below threshold: {low}", f"console errors (after removing Chrome's own 'Failed to load resource 404' entry for the document itself): {errs}", f"all console entries: {[e[:160] for e in errs_all404]}", "Test-assertion correction (test defect): the first dev run counted Chrome's own network-log line for the 404 main document as a console error. Old: no console entries at all. New: no console entries except that single line, matched by source=network, the 404 text and the requested URL; every other entry still fails the check."] + rows)
    # ---- heading outline and console errors, all pages
    bad, rows = [], []
    for u in docs:
        T = new_tab(cdp)
        i0 = len(cdp.events)
        T.goto(BASE + u, 0.6)
        heads = T.ev(CV.HEADINGS_JS)
        pr = CV.outline_problems(heads)
        errs = T.errors(i0)
        v = viol(T)
        if pr or errs or v:
            bad.append(u)
        rows.append(f"{u:20} headings={[(l, t[:24]) for l, t in heads]} outline problems={pr} console errors={errs} violations={v}")
        T.close()
    for nm, path in (("sms_main", fx["sms"]), ("qr_text", fx["qrt"])):
        T = new_tab(cdp)
        i0 = len(cdp.events)
        CV.scan(T, "file", path)
        CV.open_layers(T)
        heads = T.ev(CV.HEADINGS_JS)
        pr = CV.outline_problems(heads)
        errs = T.errors(i0, ignore=EXPECTED_B)
        if pr or errs:
            bad.append("results " + nm)
        rows.append(f"results {nm}: outline problems={pr} console errors={errs} violations={viol(T)}")
        T.close()
    check("R-OUTLINE-CONSOLE", "Heading outline (one h1, no skipped level) and no console errors / violations on all 6 pages, the 404 page and two ScamShield result states", {"pages with a problem": not bad}, [f"problems: {bad}"] + rows)
    CV.unit(M, "wipeAll")
    # (run 1 called groupF8 here by mistake: MSG1 and MSG2 are in groupC, so no UNIT-MSG row was produced; see run_unit and the evidence file)


MS = [None]


# ================================================================== LC: same-profile access (P3-where2), three Chrome sessions
def run_LC(fx):
    print("\n##### LC: same profile, new session")
    profA = os.path.join(WORK, "profiles", "LC-A")
    profC = os.path.join(WORK, "profiles", "LC-C")
    os.makedirs(profA, exist_ok=True); os.makedirs(profC, exist_ok=True)
    out = {}
    for step, prof in (("LC1", profA), ("LC2", profA), ("LC3", profC)):
        netlog = os.path.join(WORK, f"netlog-{step}.json")
        s0 = len(SERVER_LOG)
        cdp = CV.CDP(CHROME, prof, netlog)
        ver = cdp.send("Browser.getVersion")
        print(f"\n=== LAUNCH {step}: {ver['product']} | profile {prof}")
        try:
            T = new_tab(cdp)
            if step == "LC1":
                r = CV.scan(T, "file", fx["sms"])
                saved = CV.save_current(T)
                T.goto(BASE + "/assessments.html", 0.6)
                n = CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
                row = T.ev("(document.querySelector('.history-row')||{}).textContent")
                ids = T.ev("[...document.querySelectorAll('.history-row')].map(x=>x.dataset.id)")
                out[step] = {"scan": r, "saved": saved, "rows": n, "ids": ids, "row": row}
            else:
                T.goto(BASE + "/assessments.html", 0.6)
                n = CV.wait(T, "document.querySelectorAll('.history-row').length||(document.getElementById('empty-h')?0:null)", 15)
                row = T.ev("(document.querySelector('.history-row')||{}).textContent")
                ids = T.ev("[...document.querySelectorAll('.history-row')].map(x=>x.dataset.id)")
                empty = T.ev("(document.getElementById('empty-h')||{}).textContent")
                detail = None
                if n:
                    T.ev("document.querySelector('.row-toggle').click()", gesture=True)
                    CV.wait(T, "document.querySelector('.row-detail:not([hidden]) .meta')", 10)
                    detail = T.ev("document.querySelector('.row-detail:not([hidden])').textContent.slice(0,200)")
                out[step] = {"rows": n, "ids": ids, "row": row, "empty": empty, "detail": detail}
            out[step]["violations"] = viol(T)
        finally:
            how = cdp.close()
        time.sleep(0.5)
        nl = CV.analyze_netlog(netlog)
        out[step]["netlog"] = {"verdict": nl.get("verdict"), "non_local": [x["dest"] for x in nl.get("non_local_requests", [])][:6], "tcp": nl.get("nonloopback_tcp_or_send"), "closed_by": how}
        CV.NETRES[step] = nl
    a, b, c = out["LC1"], out["LC2"], out["LC3"]
    ok = bool(a["saved"]) and a["rows"] == 1 and b["rows"] == 1 and a["ids"] == b["ids"] and b["detail"] and c["rows"] in (0, None) and c.get("empty") == "No saved assessments yet"
    rec("P3-where2", "Same browser profile, new browser session (another person using the same profile): a saved assessment made in session 1 is listed and openable through Guardian Suite in session 2 with no credential; a different (fresh) profile shows none. Supports only the wording 'If you share this browser profile with someone else, they may be able to view your saved assessments'. It establishes nothing about other profiles, other browsers, other OS accounts or profile security boundaries.",
        "PASS" if ok else "FAIL", [f"session 1 (profile A): {json.dumps({k: v for k, v in a.items() if k != 'netlog'})[:500]}", f"session 2 (same profile A, new Chrome process): {json.dumps({k: v for k, v in b.items() if k != 'netlog'})[:600]}",
                                    f"session 3 (new profile C, information only, no cross-profile claim): rows={c['rows']} heading={c.get('empty')!r}", f"netlog verdicts (simple classifier, not the C2 harness): LC1={a['netlog']['verdict']} LC2={b['netlog']['verdict']} LC3={c['netlog']['verdict']}"])
    return out


# ================================================================== main
def hash_files(label):
    out = {f: CV.sha(os.path.join(REPO, f)) for f in CV.FROZEN}
    ok = all(out[f] == CV.FROZEN_EXPECTED[f] for f in CV.FROZEN)
    rec(f"FROZEN-{label}", f"SHA-256 of the 8 frozen files at {label} equals the milestone record values", "PASS" if ok else "FAIL", [f"{out[f]}  {f}  {'match' if out[f] == CV.FROZEN_EXPECTED[f] else 'MISMATCH'}" for f in CV.FROZEN])
    return ok


def run_unit(fx):
    """Run 2 (harness defect fix): the storage unit group that holds MSG1 and MSG2 (groupC of tests/storage_v2/unit_tests.mjs), against the real app modules."""
    print("\n##### UNIT: storage unit group C (contains MSG1, MSG2)")
    with CV.Launch("UNIT") as cdp:
        M = CV.probe_tab(cdp)
        CV.unit(M, "wipeAll")
        res = CV.unit(M, "groupC", timeout=300)
        for x in res:
            rec(f"UNIT-{x['id']}", x["name"][:230], x["result"], x["detail"])
        CV.unit(M, "wipeAll")
        M.close()


def run_LB(fx):
    print("\n##### LB: D4 conditional checks, P9/F8, regressions")
    with CV.Launch("LB") as cdp:
        M = CV.probe_tab(cdp)
        CV.unit(M, "wipeAll")
        lbonly = sys.argv[sys.argv.index("--lb-only") + 1].split(",") if "--lb-only" in sys.argv else None
        for name, fn in (("LB-wording-static", lb_wording_static), ("LB-save-flow", lb_save_flow), ("LB-p9", run_LB_p9), ("LB-p4c", run_LB_p4c), ("LB-p9b", run_LB_p9b), ("LB-p14", run_LB_p14),
                         ("LB-p113", run_LB_p113), ("LB-res", run_LB_res), ("LB-regress", run_LB_regress)):
            if lbonly and name not in lbonly:
                continue
            print(f"\n----- {name}")
            guarded(name, fn, cdp, M, fx)
            try:
                CV.unit(M, "wipeAll")
            except Exception:
                pass
        M.close()


def main():
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    CV.SERVER_LOG = SERVER_LOG
    print("ENV: python", sys.version.split()[0], "| os", os.uname().sysname, os.uname().release, "| repo", REPO, "| port", PORT, "| only", ONLY)
    print("ENV: harness sha256", CV.sha(os.path.abspath(__file__)))
    print("ENV: netlify.toml sha256", CV.sha(os.path.join(REPO, "netlify.toml")), "| rules:", len(RULES))
    hash_files("start")
    build_allow()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    srvb = http.server.ThreadingHTTPServer(("127.0.0.1", B_PORT), HB)
    threading.Thread(target=srvb.serve_forever, daemon=True).start()
    print(f"SERVER B (controlled destination {EXT}, loopback only): {srvb.server_address}")
    fx = CV.fixtures()
    try:
        if not ONLY or "PURE" in ONLY:
            guarded("PURE", run_pure, fx)
        if not ONLY or "LA" in ONLY:
            guarded("LA", run_LA, fx)
        if not ONLY or "LAW" in ONLY:
            guarded("LAW", run_LAW, fx)
        if not ONLY or "LB" in ONLY:
            guarded("LB", run_LB, fx)
        if not ONLY or "LC" in ONLY:
            guarded("LC", run_LC, fx)
        if ONLY and "UNIT" in ONLY:
            guarded("UNIT", run_unit, fx)
    finally:
        srv.shutdown()
        srvb.shutdown()
        hash_files("end")
        with open(os.path.join(RAW, "combined2-server-b-log.json"), "w") as f:
            json.dump(B_LOG, f)
        print("\nSERVER LOG SUMMARY: total", len(SERVER_LOG), "non-200:", json.dumps([f'{r["method"]} {r["path"][:60]} -> {r["status"]}' for r in SERVER_LOG if r["status"] != 200][:80]))
        print("requests with a Host other than 127.0.0.1:%d: %s" % (PORT, [r for r in SERVER_LOG if r["host"] != f"127.0.0.1:{PORT}"][:5]))
        with open(os.path.join(RAW, "combined2-server-log.json"), "w") as f:
            json.dump(SERVER_LOG, f)
        with open(os.path.join(RAW, "combined2-results.json"), "w") as f:
            json.dump({"results": CV.RESULTS, "net": CV.NETRES}, f, indent=1)
        print("\n==== SUMMARY ====")
        for r in CV.RESULTS:
            print(f'{r["result"]:13} {r["id"]:34} {r["name"][:110]}')
        cnt = {}
        for r in CV.RESULTS:
            cnt[r["result"]] = cnt.get(r["result"], 0) + 1
        print("COUNTS:", json.dumps(cnt))


if __name__ == "__main__":
    main()
