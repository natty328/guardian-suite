#!/usr/bin/env python3
"""Forge: ONE local Chrome OCR smoke run (NO CSP, loopback only). Standard library only, headless Chrome over a CDP pipe.

Usage:  python3 -I tests/ocr_local_smoke.py <chrome-path> <workdir> [port]               (the run, ONCE)
        python3 -I tests/ocr_local_smoke.py <chrome-path> <workdir> [port] --preflight   (no OCR: starts server+Chrome, loads the page,
                                                                                          loads tesseract.min.js only, checks the instrumentation)

Fixtures: tests/fixtures/ocr/*.png + manifest.json, made by `swift tests/gen_ocr_fixtures.swift tests/fixtures/ocr`
(macOS CoreGraphics/CoreText/CIQRCodeGenerator; synthetic, fictional, .test domains only).
This is NOT a CSP test and NOT the privacy verification: scripts/dev-server.py sends no security headers.
Does not modify public/ or scripts/. Starts scripts/dev-server.py itself on 127.0.0.1.

Criteria decided BEFORE the run:
- R (recognition of the clean fixtures sms_main, paragraph, qr_text): compare whitespace-normalised, case-sensitive text.
  PASS = exact match; REVIEW = not exact but word accuracy >= 0.90; FAIL = word accuracy < 0.90 or no text.
  Word/char accuracy = 1 - Levenshtein(expected, got) / len(expected), clamped at 0 (words for words, characters for chars).
  Degraded fixtures (lowcontrast, noisy, tiny): accuracy only recorded; judged only by the S (status rule) checks.
- S (status rules), computed independently by the harness from the raw result for every fixture:
  complete  <=>  errors empty AND ocr.text.strip() != '' AND ocr.confidence >= 0.60 AND no OCR_TEXT_TRUNCATED warning AND qr.status != 'failed'.
  Empty text must carry NO_TEXT; non-empty text under 0.60 must carry LOW_CONFIDENCE; neither may appear otherwise.
  blank image: must be partial with NO_TEXT and ocr.text == '' (any text read from a blank image = FAIL).
  LOW_CONFIDENCE end to end: INCONCLUSIVE if no fixture produced non-empty text under 0.60.
  Truncation: unit-level check of cleanOcrText (imported in the page); the end-to-end truncation path is INCONCLUSIVE (no fixture can make >20000 characters).
- E (errors): block/hold/abort through CDP; expected codes: missing assets ASSET_LOAD_FAILED (status partial, ocr null);
  timeout TIMEOUT (partial, ocr null); cancel/Clear CANCELLED (status failed, ocr null / UI empty).
  Every Tesseract Worker object created by the page must have terminate() called (counted by a window.Worker Proxy in the page). Any other
  outcome is FAIL (INCONCLUSIVE only if the condition under test was not established, e.g. the hold never engaged).
- N (network): every request must go to 127.0.0.1:<port> (data:/blob:/about: noted). Any other host (jsdelivr included) = FAIL.
  Positive controls: a deliberate request from the page and from a blob worker to .test hosts must show up in the log (else INCONCLUSIVE).
- ST (storage): after OCR runs no new IndexedDB database, Cache Storage entry, localStorage/sessionStorage key or OPFS entry vs the page-load snapshot
  (a name containing tesseract/keyval is a FAIL on its own).
- P (performance): MEASURED only, no verdict.
- U (UI honesty): REVIEW if the visible text of a complete result says "all parts finished", "finished running", or "Warning signs ... Ran".
"""
import base64, fcntl, hashlib, json, os, re, signal, subprocess, sys, threading, time, urllib.parse
from collections import Counter

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
PREFLIGHT = "--preflight" in sys.argv
# Case selector: --cases=E02,E03,E06,NORMAL runs only those error cases plus the normal scan (cold UI scan + sms_main direct scan);
# unselected error cases are not run. Without the flag every case runs (as in the first smoke run).
CASES = None
for _a in sys.argv[1:]:
    if _a.startswith("--cases="):
        CASES = set(x.strip().upper() for x in _a.split("=", 1)[1].split(",") if x.strip())


def want(case):
    return CASES is None or case.upper() in CASES
CHROME, WORK = ARGS[0], ARGS[1]
PORT = int(ARGS[2]) if len(ARGS) > 2 else 8771
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = f"http://127.0.0.1:{PORT}"
LOCAL = f"127.0.0.1:{PORT}"
FIXDIR = os.path.join(REPO, "tests", "fixtures", "ocr")
VENDOR = os.path.join(REPO, "public", "vendor")
EXPECT_SHA = {
    "tesseract/tesseract.min.js": "000c27d9cd0def655f77b36c72a389c0ab13793aa31cb4d7aab56d09c0afbc7e",
    "tesseract/worker.min.js": "576b7df7e3393e137e51849357c9adb53fe7ac1bb69bfa06cf3d61520f182c6d",
    "tesseract/core/tesseract-core-lstm.wasm.js": "eef5f8b2f8e20e150680b20adaec4a60babafee3adbe8a94583c81fee46e8680",
    "tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js": "861a536cf9ef8e63cb644d57bab39c388f37f7d6b6f60024b741c5f6b39a59b3",
    "tesseract/core/tesseract-core-simd-lstm.wasm.js": "c58b46a4c796c0b8afccf77591d5b875b6896b45d402bbce8caa6f5362447b38",
    "tesseract/lang/eng.traineddata.gz": "45b4cb346724ac1774f1c36f42f182b887bcdb28ebe63e6fff90ac41f3fcff91",
    "opencv/opencv.js": "efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64",
}
RES = {}
ORDER = []


def rec(tid, name, result, detail):
    if tid not in RES:
        ORDER.append(tid)
    RES[tid] = (result, name)
    print(f"\n[{tid}] {result}: {name}")
    for line in (detail if isinstance(detail, list) else [detail]):
        for sub in str(line).split("\n"):
            print("    " + (sub if len(sub) <= 1800 else sub[:1800] + f" ...[truncated {len(sub) - 1800} chars]"))
    sys.stdout.flush()


def safe(tid, name, fn):
    """A harness exception is INCONCLUSIVE (harness error), never a pass."""
    try:
        fn()
    except Exception as ex:  # noqa
        import traceback
        rec(tid, name, "INCONCLUSIVE", ["HARNESS ERROR (not an app result): " + repr(ex), traceback.format_exc()[-1500:]])


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ---------------- text metrics ----------------
def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def norm(s):
    return " ".join((s or "").split())


def accuracy(expected, got):
    e, g = norm(expected), norm(got)
    if not e:
        return None
    ew, gw = e.split(" "), g.split(" ") if g else []
    wa = max(0.0, 1 - lev(ew, gw) / len(ew))
    ca = max(0.0, 1 - lev(e, g) / len(e))
    return {"exact": e == g, "word_acc": round(wa, 4), "char_acc": round(ca, 4), "word_dist": lev(ew, gw), "char_dist": lev(e, g)}


# ---------------- CDP over a pipe ----------------
class CDP:
    def __init__(self, chrome, profile):
        a, b = os.pipe(); c, d = os.pipe()
        hi = [fcntl.fcntl(x, fcntl.F_DUPFD, 20) for x in (a, b, c, d)]
        p1r, p1w, p2r, p2w = hi
        for x in (a, b, c, d):
            os.close(x)
        flags = [
            "--headless=new", "--no-first-run", "--no-default-browser-check", "--no-proxy-server",
            "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1",
            "--disable-background-networking", "--disable-component-update", "--disable-sync",
            "--disable-default-apps", "--disable-extensions", "--disable-domain-reliability",
            "--disable-breakpad", "--enable-precise-memory-info", f"--user-data-dir={profile}", "--remote-debugging-pipe", "about:blank",
        ]
        cmd = ["sh", "-c", 'exec "$0" "$@" 3<&%d 4>&%d' % (p1r, p2w), chrome] + flags
        self.proc = subprocess.Popen(cmd, pass_fds=(p1r, p2w), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        os.close(p1r); os.close(p2w)
        self.w, self.r = p1w, p2r
        self.lock = threading.Lock(); self.cv = threading.Condition()
        self.nid = 0; self.replies = {}; self.events = []; self.sessions = {}
        self.blocked = []        # URL patterns blocked on page and (at attach) on every worker session
        self.hold = None         # URL pattern: requests from worker sessions are paused and never continued
        self.held = []           # (sid, url) paused requests
        self.log = []
        self.q = queue_mod.Queue()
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
                        msg["_t"] = time.time()
                        self.events.append(msg)
                    self.cv.notify_all()
                if "id" not in msg and msg.get("method") in ("Target.attachedToTarget", "Target.detachedFromTarget", "Fetch.requestPaused"):
                    self.q.put(msg)

    def _try(self, method, params, sid, timeout=5):
        try:
            return self.send(method, params, sid, timeout)
        except Exception as ex:  # noqa
            self.log.append(f"handler send failed {method} sid={str(sid)[:8]}: {str(ex)[:140]}")
            return None

    def set_blocked(self, sid, patterns):
        try:
            self.send("Network.setBlockedURLs", {"urls": patterns}, sid, 5)
        except Exception as ex:  # noqa
            self.log.append(f"setBlockedURLs(urls) failed: {ex}; trying urlPatterns")
            self.send("Network.setBlockedURLs", {"urlPatterns": [{"urlPattern": p, "block": True} for p in patterns]}, sid, 5)

    def _dispatch(self):
        while True:
            msg = self.q.get()
            m, p = msg["method"], msg["params"]
            if m == "Target.attachedToTarget":
                ti, sid = p["targetInfo"], p["sessionId"]
                if ti["type"] == "worker":
                    self.sessions[sid] = {"type": "worker", "url": ti["url"], "alive": True, "t": msg["_t"]}
                    for meth in ("Network.enable", "Runtime.enable", "Log.enable", "Performance.enable"):
                        self._try(meth, {}, sid)
                    if self.blocked:
                        try: self.set_blocked(sid, self.blocked)
                        except Exception as ex: self.log.append(f"worker block failed {ex}")
                    if self.hold:
                        self._try("Fetch.enable", {"patterns": [{"urlPattern": self.hold, "requestStage": "Request"}]}, sid)
                if p.get("waitingForDebugger"):
                    self._try("Runtime.runIfWaitingForDebugger", {}, sid)
            elif m == "Target.detachedFromTarget":
                sid = p.get("sessionId")
                if sid in self.sessions:
                    self.sessions[sid]["alive"] = False
                    self.sessions[sid]["detached_t"] = msg["_t"]
            elif m == "Fetch.requestPaused":
                sid = msg.get("sessionId"); url = p["request"]["url"]
                if self.hold and self.hold.strip("*") in url:
                    self.held.append((sid, url)); self.log.append(f"HELD (never continued): {url}")
                else:
                    self._try("Fetch.continueRequest", {"requestId": p["requestId"]}, sid)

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
        try: self.send("Browser.close", timeout=5)
        except Exception: pass
        try: self.proc.wait(timeout=8)
        except Exception:
            try:
                os.killpg(self.proc.pid, signal.SIGTERM); self.proc.wait(timeout=5)
            except Exception:
                try: os.killpg(self.proc.pid, signal.SIGKILL)
                except Exception: pass
        for fd in (self.w, self.r):
            try: os.close(fd)
            except OSError: pass


import queue as queue_mod  # noqa  (after class body use; resolved at call time)

INSTRUMENT = r"""
(() => {
  const L = window.__t = {};
  L.reset = () => { L.workers = []; L.tess = {createStart:null, createEnd:null, createErr:null, createArgs:null, recognize:[]}; L.onTessWorker = null; L.onRecognize = null; L.uiStart = null; L.uiEnd = null; L.sawBusy = false; };
  L.reset();
  const OW = window.Worker;
  window.Worker = new Proxy(OW, { construct(t, args, nt) {
    const w = Reflect.construct(t, args, nt);
    const rec = { url: String(args[0]), t: performance.now(), terminates: [], msgs: [], evts: [] };
    L.workers.push(rec);
    const sm = (d) => { try { return JSON.stringify(d, (k, v) => (typeof v === 'string' && v.length > 120) ? v.slice(0, 120) + '...' : ((v instanceof ArrayBuffer) || ArrayBuffer.isView(v)) ? '[binary]' : v).slice(0, 300); } catch (e) { return String(d); } };
    try {
      w.addEventListener('message', (e) => { if (rec.msgs.length < 40) rec.msgs.push({ t: Math.round(performance.now()), d: sm(e.data) }); });
      w.addEventListener('error', (e) => { if (rec.evts.length < 20) rec.evts.push({ t: Math.round(performance.now()), type: 'error', msg: String(e.message || '').slice(0, 200) }); });
      w.addEventListener('messageerror', () => { if (rec.evts.length < 20) rec.evts.push({ t: Math.round(performance.now()), type: 'messageerror' }); });
    } catch (e) {}
    const ot = w.terminate.bind(w);
    w.terminate = function () { rec.terminates.push(performance.now()); return ot(); };
    if (/worker\.min\.js/.test(rec.url) && L.onTessWorker) { const f = L.onTessWorker; queueMicrotask(() => { try { f(); } catch (e) {} }); }
    return w;
  }});
  let _T;
  const wrap = (v) => {
    if (!v || typeof v.createWorker !== 'function') return v;
    const w = Object.assign(Object.create(Object.getPrototypeOf(v)), v);
    w.createWorker = async (...a) => {
      L.tess.createStart = performance.now();
      L.tess.createArgs = { lang: a[0], oem: a[1], optionKeys: Object.keys(a[2] || {}), opts: Object.fromEntries(Object.entries(a[2] || {}).filter(([k, x]) => typeof x !== 'function')) };
      try {
        const wk = await v.createWorker(...a);
        L.tess.createEnd = performance.now();
        const orig = wk.recognize.bind(wk);
        wk.recognize = async (...b) => {
          const r = { start: performance.now() }; L.tess.recognize.push(r);
          if (L.onRecognize) { try { L.onRecognize(); } catch (e) {} }
          try { const out = await orig(...b); r.end = performance.now(); r.rawConfidence = out && out.data && out.data.confidence; r.textLength = out && out.data && typeof out.data.text === 'string' ? out.data.text.length : null; return out; }
          catch (e) { r.err = String(e); throw e; }
        };
        return wk;
      } catch (e) { L.tess.createErr = String(e); L.tess.createEnd = performance.now(); throw e; }
    };
    return w;
  };
  Object.defineProperty(window, 'Tesseract', { configurable: true, enumerable: true, get() { return _T; }, set(v) { _T = wrap(v); } });
  document.addEventListener('change', (e) => { if (e.target && e.target.id === 'file-input') { L.uiStart = performance.now(); L.uiEnd = null; L.sawBusy = false; } }, true);
  new MutationObserver(() => {
    const r = document.getElementById('results'); if (!r) return;
    const b = r.getAttribute('aria-busy');
    if (b === 'true') L.sawBusy = true;
    else if (b === 'false' && L.sawBusy && L.uiStart && L.uiEnd == null) L.uiEnd = performance.now();
  }).observe(document, { subtree: true, attributes: true, attributeFilter: ['aria-busy'] });
})();
"""

SCAN_JS = r"""
(async (b64, opts) => {
  const m = await import('/js/extraction/index.js');
  const bin = atob(b64); const u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  const file = new File([u8], 'fixture.png', { type: 'image/png' });
  const ac = new AbortController(); window.__ac = ac;
  const L = window.__t; L.reset();
  if (opts.abortOn === 'tessWorker') L.onTessWorker = () => ac.abort();
  if (opts.abortOn === 'recognize') L.onRecognize = () => ac.abort();
  const progress = [];
  const t0 = performance.now();
  const r = await m.extractFromImage(file, { signal: ac.signal, timeoutMs: opts.timeoutMs, onProgress: (p) => { if (progress.length < 60) progress.push(p); } });
  const t1 = performance.now();
  return { wallMs: t1 - t0, progress, result: {
    status: r.status, ocr: r.ocr, qr: r.qr, errors: r.errors, warnings: r.warnings, timings: r.timings,
    previews: (r.previews || []).map((p) => ({ kind: p.kind, width: p.width, height: p.height })),
    applied: r.preprocess && r.preprocess.applied ? r.preprocess.applied.map((a) => a.id + ':' + a.run) : null } };
})
"""

STORAGE_JS = r"""
(async () => {
  const out = {};
  try { out.idb = (await indexedDB.databases()).map((d) => d.name).sort(); } catch (e) { out.idb = 'ERR ' + e; }
  try { out.caches = (await caches.keys()).sort(); } catch (e) { out.caches = 'ERR ' + e; }
  try { out.localStorage = Object.keys(localStorage).sort(); } catch (e) { out.localStorage = 'ERR ' + e; }
  try { out.sessionStorage = Object.keys(sessionStorage).sort(); } catch (e) { out.sessionStorage = 'ERR ' + e; }
  try {
    const walk = async (dir, prefix) => { const names = []; for await (const [n, h] of dir.entries()) { names.push(prefix + n + (h.kind === 'directory' ? '/' : '')); if (h.kind === 'directory') names.push(...await walk(h, prefix + n + '/')); } return names; };
    out.opfs = (await walk(await navigator.storage.getDirectory(), '')).sort();
  } catch (e) { out.opfs = 'ERR ' + e; }
  try { const e = await navigator.storage.estimate(); out.estimateUsage = e.usage; out.estimateDetails = e.usageDetails || null; } catch (e) {}
  return out;
})()
"""


class Tab:
    def __init__(self, cdp):
        self.cdp = cdp
        self.tid = cdp.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "Network.enable", "Performance.enable"):
            self.s(m)
        self.s("Network.setCacheDisabled", {"cacheDisabled": True})
        self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.s("Page.addScriptToEvaluateOnNewDocument", {"source": INSTRUMENT})
        self.s("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True})

    def s(self, method, params=None, timeout=20):
        return self.cdp.send(method, params, self.sid, timeout)

    def goto(self, url="/"):
        self.s("Page.navigate", {"url": BASE + url})
        end = time.time() + 25
        while time.time() < end:
            try:
                if self.ev("document.readyState") == "complete":
                    time.sleep(1.0)
                    return
            except Exception:
                pass
            time.sleep(0.1)
        raise TimeoutError("load")

    def ev(self, expr, timeout=30):
        r = self.s("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, timeout)
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:700])
        return r["result"].get("value")

    def call(self, fn_src, args, timeout=30):
        expr = f"({fn_src})(...{json.dumps(args)})"
        return self.ev(expr, timeout)

    def set_files(self, selector, paths):
        oid = self.s("Runtime.evaluate", {"expression": f"document.querySelector({json.dumps(selector)})"})["result"]["objectId"]
        self.s("DOM.setFileInputFiles", {"files": paths, "objectId": oid})

    def block(self, patterns):
        self.cdp.blocked = list(patterns)
        self.cdp.set_blocked(self.sid, patterns)
        for sid, v in list(self.cdp.sessions.items()):
            if v["alive"]:
                try: self.cdp.set_blocked(sid, patterns)
                except Exception: pass


# ---------------- network / memory helpers ----------------
def classify(url):
    u = urllib.parse.urlparse(url)
    if u.scheme in ("http", "https", "ws", "wss"):
        return "local" if u.netloc == LOCAL else "EXTERNAL"
    if u.scheme in ("data", "blob", "about"):
        return "noted-" + u.scheme
    return "OTHER-" + u.scheme


def kind_of(cdp, tab, sid):
    if sid == tab.sid or sid is None:
        return "page"
    v = cdp.sessions.get(sid)
    return "worker:" + (v["url"].split("/")[-1].split("?")[0] if v else str(sid)[:6])


def net_rows(cdp, tab, i0, i1):
    reqs = {}
    for ev in cdp.events[i0:i1]:
        m, p, sid = ev["method"], ev["params"], ev.get("sessionId")
        if m == "Network.requestWillBeSent":
            reqs[(sid, p["requestId"])] = {"kind": kind_of(cdp, tab, sid), "type": p.get("type"), "url": p["request"]["url"], "status": None, "failed": None}
        elif m == "Network.responseReceived" and (sid, p["requestId"]) in reqs:
            reqs[(sid, p["requestId"])]["status"] = p["response"].get("status")
        elif m == "Network.loadingFailed" and (sid, p["requestId"]) in reqs:
            reqs[(sid, p["requestId"])]["failed"] = (p.get("errorText"), p.get("blockedReason"))
    return list(reqs.values())


def fmt_rows(rows):
    c = Counter((r["kind"], r["type"], r["url"], r["status"], str(r["failed"]) if r["failed"] else "", classify(r["url"])) for r in rows)
    out = []
    for (kind, typ, url, st, fl, cl), n in sorted(c.items(), key=lambda x: (x[0][0], x[0][2])):
        out.append(f"{n}x [{cl}] {kind} {typ} {url}  status={st}" + (f" FAILED={fl}" if fl else ""))
    return out


def external(rows):
    return [r for r in rows if classify(r["url"]) in ("EXTERNAL",) or classify(r["url"]).startswith("OTHER") or "jsdelivr" in r["url"]]


def group_rss(pgid):
    out = subprocess.run(["ps", "-axo", "pid=,pgid=,rss="], capture_output=True, text=True).stdout.splitlines()
    tot, n = 0, 0
    for l in out:
        parts = l.split()
        if len(parts) == 3 and int(parts[1]) == pgid:
            tot += int(parts[2]); n += 1
    return tot, n


class Sampler(threading.Thread):
    """Polls heap sizes (CDP) and the Chrome process-group RSS (ps) every ~150 ms while a scan runs. Measurement only."""
    def __init__(self, cdp, tab):
        super().__init__(daemon=True)
        self.cdp, self.tab, self.stop_ev = cdp, tab, threading.Event()
        self.peak = {}; self.errors = 0; self.samples = 0; self.rss_n = 0

    def pk(self, k, v):
        if v is not None and v > self.peak.get(k, -1):
            self.peak[k] = v

    def run(self):
        while not self.stop_ev.wait(0.15):
            self.samples += 1
            try:
                h = self.cdp.send("Runtime.getHeapUsage", {}, self.tab.sid, 2)
                self.pk("page_heap_used", h["usedSize"]); self.pk("page_heap_total", h["totalSize"])
            except Exception: self.errors += 1
            for sid, v in list(self.cdp.sessions.items()):
                if not v["alive"]:
                    continue
                tag = v["url"].split("/")[-1].split("?")[0]
                try:
                    h = self.cdp.send("Runtime.getHeapUsage", {}, sid, 1)
                    self.pk(f"worker[{tag}]_heap_used", h["usedSize"]); self.pk(f"worker[{tag}]_heap_total", h["totalSize"])
                except Exception: self.errors += 1
                try:
                    mm = {x["name"]: x["value"] for x in self.cdp.send("Performance.getMetrics", {}, sid, 1)["metrics"]}
                    self.pk(f"worker[{tag}]_metrics_JSHeapUsedSize", mm.get("JSHeapUsedSize"))
                except Exception: self.errors += 1
            if self.samples % 2 == 0:
                try:
                    rss, n = group_rss(self.cdp.proc.pid)
                    self.pk("chrome_group_rss_kb", rss); self.rss_n = max(self.rss_n, n)
                except Exception: self.errors += 1

    def finish(self):
        self.stop_ev.set(); self.join(3)
        return dict(self.peak, samples=self.samples, sample_errors=self.errors, rss_process_count_max=self.rss_n)


def page_mem(tab):
    d = {}
    try: d["performance.memory.usedJSHeapSize"] = tab.ev("performance.memory ? performance.memory.usedJSHeapSize : null")
    except Exception as ex: d["performance.memory"] = "ERR " + str(ex)[:80]
    try: d["CDP Runtime.getHeapUsage.usedSize"] = tab.s("Runtime.getHeapUsage")["usedSize"]
    except Exception as ex: d["getHeapUsage"] = "ERR " + str(ex)[:80]
    try: d["CDP Performance.getMetrics.JSHeapUsedSize"] = {x["name"]: x["value"] for x in tab.s("Performance.getMetrics")["metrics"]}.get("JSHeapUsedSize")
    except Exception as ex: d["getMetrics"] = "ERR " + str(ex)[:80]
    try: d["chrome_group_rss_kb,procs"] = group_rss(tab.cdp.proc.pid)
    except Exception: pass
    return d


def storage_snapshot(tab):
    snap = tab.ev(STORAGE_JS, 30)
    try:
        u = tab.s("Storage.getUsageAndQuota", {"origin": BASE})
        snap["cdp_usage_bytes"] = u.get("usage")
        snap["cdp_usage_breakdown"] = {x["storageType"]: x["usage"] for x in u.get("usageBreakdown", []) if x["usage"]}
    except Exception as ex:
        snap["cdp_usage"] = "ERR " + str(ex)[:100]
    return snap


def console_since(cdp, i0, tab):
    out = []
    for ev in cdp.events[i0:]:
        m, p = ev["method"], ev["params"]
        k = kind_of(cdp, tab, ev.get("sessionId"))
        if m == "Runtime.exceptionThrown":
            d = p["exceptionDetails"]; out.append(f"{k} EXCEPTION: {(d.get('exception') or {}).get('description', d.get('text'))}"[:300])
        elif m == "Runtime.consoleAPICalled" and p.get("type") in ("error", "warning", "assert"):
            out.append(f"{k} console.{p['type']}: " + " ".join(str(a.get('value', a.get('description', ''))) for a in p.get("args", []))[:300])
        elif m == "Log.entryAdded" and p["entry"].get("level") in ("error", "warning"):
            out.append(f"{k} log.{p['entry']['level']}: {p['entry'].get('text', '')[:200]} {p['entry'].get('url', '')[:150]}")
    return out


# ---------------- result checks ----------------
def derive_problems(r):
    errs, ocr, qrs = r["errors"], r["ocr"], r["qr"]["status"]
    warns = {w["code"] for w in r["warnings"]}
    pr = []
    exp_complete = (not errs and ocr is not None and ocr["text"].strip() != "" and ocr["confidence"] >= 0.60
                    and "OCR_TEXT_TRUNCATED" not in warns and qrs != "failed")
    if r["status"] not in ("complete", "partial"):
        pr.append(f"unexpected status {r['status']}")
    if (r["status"] == "complete") != exp_complete:
        pr.append(f"status={r['status']} but documented conditions give complete={exp_complete}")
    if ocr is not None:
        t = ocr["text"].strip()
        if t == "" and "NO_TEXT" not in warns: pr.append("empty text without NO_TEXT warning")
        if t != "" and "NO_TEXT" in warns: pr.append("NO_TEXT warning with non-empty text")
        if t != "" and ocr["confidence"] < 0.60 and "LOW_CONFIDENCE" not in warns: pr.append("confidence < 0.60 without LOW_CONFIDENCE")
        if t != "" and ocr["confidence"] >= 0.60 and "LOW_CONFIDENCE" in warns: pr.append("LOW_CONFIDENCE although confidence >= 0.60")
        if re.search(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", ocr["text"]): pr.append("control characters in ocr.text")
        if ocr.get("language") != "eng": pr.append("language not eng")
    else:
        if r["status"] == "complete": pr.append("complete with ocr null")
        if not errs and r["status"] != "failed": pr.append("ocr null without any error")
    return pr


def tess_workers(tab):
    ws = tab.ev("window.__t.workers.filter(w => /worker\\.min\\.js/.test(w.url))")
    return ws or []


def main():
    os.makedirs(WORK, exist_ok=True)
    profile = os.path.join(WORK, "profile")
    if os.path.exists(profile):
        raise SystemExit("profile dir already exists: a cold, fresh-profile run needs an empty WORK dir: " + profile)
    manifest = json.load(open(os.path.join(FIXDIR, "manifest.json")))
    fx = {i["file"].replace(".png", ""): i for i in manifest["items"]}
    fxb64 = {k: base64.b64encode(open(os.path.join(FIXDIR, v["file"]), "rb").read()).decode() for k, v in fx.items()}

    # ---- environment ----
    print("ENV: OS:", subprocess.run(["sw_vers", "-productVersion"], capture_output=True, text=True).stdout.strip(), "| uname:", " ".join(os.uname()[:1] + os.uname()[2:3] + os.uname()[4:]))
    print("ENV: Chrome:", subprocess.run([CHROME, "--version"], capture_output=True, text=True).stdout.strip(), "| python:", sys.version.split()[0])
    print("ENV: commit:", subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
          "| branch:", subprocess.run(["git", "-C", REPO, "branch", "--show-current"], capture_output=True, text=True).stdout.strip(), "(working tree has uncommitted changes)")
    print("ENV: git short status of public/ and scripts/:", subprocess.run(["git", "-C", REPO, "status", "--short", "public", "scripts"], capture_output=True, text=True).stdout.strip().replace("\n", " ; "))
    print("ENV: fixtures (sha256):")
    for k, v in fx.items():
        print(f"   {v['file']:18} {v['width']}x{v['height']} {sha(os.path.join(FIXDIR, v['file']))}")

    def check_env(label):
        bad = []
        for rel, want in EXPECT_SHA.items():
            got = sha(os.path.join(VENDOR, rel))
            if got != want: bad.append((rel, got))
        rec(label, "vendored files SHA-256 vs public/vendor/README.md (Tesseract x6) and the stated OpenCV.js value", "FAIL" if bad else "PASS",
            [f"{len(EXPECT_SHA)} files checked; mismatches: {bad if bad else 'none'}"])
    check_env("ENV-START")

    # ---- server ----
    srv_log = open(os.path.join(WORK, "dev-server.log"), "w")
    server = subprocess.Popen([sys.executable, "-I", os.path.join(REPO, "scripts", "dev-server.py"), str(PORT)], stdout=srv_log, stderr=srv_log, start_new_session=True)
    time.sleep(1.0)
    cdp = None
    try:
        cdp = CDP(CHROME, profile)
        tab = Tab(cdp)
        i0 = len(cdp.events)
        t_load0 = time.time()
        tab.goto("/")
        i_load = len(cdp.events)
        load_rows = net_rows(cdp, tab, i0, i_load)
        print("\nPHASE 1 (initial app load, fresh profile, cache disabled, offline-equivalent host resolution: only 127.0.0.1 resolves): requests =", len(load_rows))
        for l in fmt_rows(load_rows): print("   " + l)
        print("instrument present:", tab.ev("typeof window.__t + ' ' + typeof window.Worker + ' ' + (window.Worker.toString().includes('native code') ? 'native-or-proxy' : 'other')"))

        if PREFLIGHT:
            r = tab.ev("""new Promise((res) => { const s = document.createElement('script'); s.src = '/vendor/tesseract/tesseract.min.js';
                s.onload = () => res({ loaded: true, hasCreateWorker: typeof window.Tesseract === 'object' && typeof window.Tesseract.createWorker, keys: Object.keys(window.Tesseract||{}).slice(0, 12) });
                s.onerror = () => res({ loaded: false }); document.head.append(s); })""")
            print("PREFLIGHT tesseract.min.js load (no worker, no OCR):", r)
            print("PREFLIGHT storage:", storage_snapshot(tab))
            return

        # ---- storage before ----
        S0 = storage_snapshot(tab)
        print("\nSTORAGE S0 (after page load, before any scan):", json.dumps(S0))
        mem_idle = page_mem(tab)
        print("MEMORY idle (after load):", json.dumps(mem_idle))

        # ================= Cold UI scan of the main fixture =================
        ui = {}

        def cold_ui():
            tab.ev("window.__t.reset()")
            smp = Sampler(cdp, tab); smp.start()
            e0 = len(cdp.events)
            rss0 = group_rss(cdp.proc.pid)
            tab.set_files("#file-input", [os.path.join(FIXDIR, "sms_main.png")])
            t0 = time.time()
            done = None
            while time.time() - t0 < 150:
                done = tab.ev("window.__t.uiEnd")
                if done: break
                time.sleep(0.1)
            time.sleep(1.0)
            e1 = len(cdp.events)
            peaks = smp.finish()
            ui["rows"] = net_rows(cdp, tab, e0, e1)
            ui["e0"], ui["e1"] = e0, e1
            ui["t"] = tab.ev("""(() => { const L = window.__t; const res = performance.getEntriesByType('resource').filter(e => /tesseract\\.min\\.js$/.test(e.name))[0];
               return { uiStart: L.uiStart, uiEnd: L.uiEnd, scriptStart: res ? res.startTime : null, scriptResponseEnd: res ? res.responseEnd : null, tess: L.tess,
                        workers: L.workers.map(w => ({ url: w.url, t: w.t, terminates: w.terminates })) }; })()""")
            ui["snap"] = tab.ev("""(() => { const g = (id) => document.getElementById(id); return { status: g('status').innerText, results: g('results').innerText, steps: g('processing-steps').innerText,
               saveDisabled: g('save-btn').disabled, saveHint: g('save-hint').innerText, busy: g('results').getAttribute('aria-busy') }; })()""")
            ui["peaks"] = peaks; ui["rss0"] = rss0
            ui["mem_after"] = page_mem(tab)
            try: tab.s("HeapProfiler.collectGarbage", timeout=20)
            except Exception as ex: ui["gc_err"] = str(ex)[:100]
            time.sleep(0.5)
            ui["mem_after_gc"] = page_mem(tab)
            ui["console"] = console_since(cdp, e0, tab)
            ui["sessions"] = [(v["url"].split("/")[-1], v["alive"]) for v in cdp.sessions.values()]
        safe("COLD-UI", "cold UI scan", cold_ui)
        print("\nPHASE 2 (screenshot processing: cold UI scan of sms_main.png) requests =", len(ui.get("rows", [])))
        for l in fmt_rows(ui.get("rows", [])): print("   " + l)
        print("COLD UI raw:", json.dumps({k: v for k, v in ui.items() if k not in ("rows", "snap")}, default=str)[:3500])
        print("COLD UI visible text:\n  status:", repr(ui.get("snap", {}).get("status")), "\n  results:", repr(ui.get("snap", {}).get("results")), "\n  steps:", repr(ui.get("snap", {}).get("steps")),
              "\n  save button disabled:", ui.get("snap", {}).get("saveDisabled"), "| save hint:", repr(ui.get("snap", {}).get("saveHint")))

        # ================= Direct API scans of every fixture =================
        scans = {}
        order = ["sms_main", "paragraph", "qr_text", "lowcontrast", "noisy", "tiny", "blank"]
        if CASES is not None:
            order = ["sms_main"]

        def run_scan(name, opts=None, label=None, timeout=150):
            label = label or name
            opts = opts or {}
            tab.ev("window.__t.reset()")
            smp = Sampler(cdp, tab); smp.start()
            e0 = len(cdp.events)
            rss0 = group_rss(cdp.proc.pid)
            t0 = time.time()
            try:
                out = tab.call(SCAN_JS, [fxb64[name], opts], timeout=timeout)
            except Exception as ex:
                out = {"harness_error": repr(ex)[:500]}
            wall_h = time.time() - t0
            time.sleep(1.2)
            e1 = len(cdp.events)
            peaks = smp.finish()
            d = {"out": out, "harness_wall_s": round(wall_h, 2), "rows": net_rows(cdp, tab, e0, e1), "peaks": peaks, "rss0": rss0, "e0": e0, "e1": e1}
            try:
                d["t"] = tab.ev("""(() => { const L = window.__t; return { tess: L.tess, workers: L.workers.map(w => ({ url: w.url, t: w.t, terminates: w.terminates, msgs: w.msgs, evts: w.evts })) }; })()""")
            except Exception as ex:
                d["t"] = {"err": str(ex)[:200]}
            d["console"] = console_since(cdp, e0, tab)
            d["sessions"] = [(v["url"].split("/")[-1], v["alive"]) for v in cdp.sessions.values()][-6:]
            scans[label] = d
            return d

        def fixtures():
            for name in order:
                d = run_scan(name)
                o = d["out"]
                print(f"\n--- scan {name}: harness wall {d['harness_wall_s']} s; in-page wall {o.get('wallMs')}")
                print("    result:", json.dumps(o.get("result"), default=str)[:2500])
                print("    tess:", json.dumps(d["t"], default=str)[:900])
                print("    peaks:", json.dumps(d["peaks"]))
                if d["console"]: print("    console:", d["console"][:6])
        safe("FIXTURES", "fixture scans", fixtures)
        S2 = None

        def st_after():
            nonlocal S2
            S2 = storage_snapshot(tab)
            print("\nSTORAGE S2 (after cold UI scan + all fixture scans):", json.dumps(S2))
        safe("ST-SNAP", "storage after", st_after)

        # ---- truncation unit checks ----
        def trunc():
            r = tab.ev("""(async () => { const m = await import('/js/extraction/ocr.js');
              const a = m.cleanOcrText('a'.repeat(20001)); const b = m.cleanOcrText('a'.repeat(19999) + '\\uD83D\\uDE00'); const c = m.cleanOcrText('x\\u0000y\\u0007z\\n\\tw'); const d = m.cleanOcrText(null);
              return { MAX: m.OCR_CONSTANTS.MAX_TEXT_LENGTH, MIN_CONF: m.OCR_CONSTANTS.MIN_CONFIDENCE, a: { len: a.text.length, truncated: a.truncated }, b: { len: b.text.length, truncated: b.truncated, lastCode: b.text.charCodeAt(b.text.length - 1) },
                       c: { text: c.text, truncated: c.truncated }, d: { text: d.text, truncated: d.truncated } }; })()""")
            ok = r["a"] == {"len": 20000, "truncated": True} and r["b"]["truncated"] is True and r["b"]["len"] == 19999 and r["c"]["text"] == "xyz\n\tw" and r["d"] == {"text": "", "truncated": False}
            rec("S-TRUNC-unit", "cleanOcrText unit checks run in the page (truncation at 20000, surrogate, control chars, non-string)", "PASS" if ok else "FAIL", [json.dumps(r)])
        safe("S-TRUNC-unit", "trunc unit", trunc)
        rec("S-TRUNC-e2e", "end-to-end OCR_TEXT_TRUNCATED -> partial", "INCONCLUSIVE",
            ["Not run: no synthetic image can make Tesseract return more than 20000 characters within the pixel and time limits; only the unit-level check above exists."])

        # ================= Error handling =================
        def tess_term_report(label):
            ws = tess_workers(tab)
            time.sleep(0.8)
            sess = [(v["url"].split("/")[-1], v["alive"]) for v in cdp.sessions.values() if v["url"].endswith("worker.min.js")]
            return ws, sess

        def err_test(tid, name, setup, opts, expect_code, expect_status="partial", expect_tess_worker=None, teardown=None, timeout=150, no_exception=False):
            def run():
                tab.goto("/")
                setup()
                e0 = len(cdp.events)
                n_sess0 = len([1 for v in cdp.sessions.values() if v["url"].endswith("worker.min.js")])
                d = run_scan("sms_main", opts, label=tid, timeout=timeout)
                ws, sess = tess_term_report(tid)
                r = d["out"].get("result")
                problems = []
                if r is None:
                    problems.append("no result: " + json.dumps(d["out"])[:300])
                else:
                    if r["status"] != expect_status: problems.append(f"status {r['status']} != {expect_status}")
                    if r["ocr"] is not None: problems.append("ocr not null")
                    codes = [e["code"] for e in r["errors"]]
                    if expect_code not in codes: problems.append(f"error codes {codes}, expected {expect_code}")
                    if r["status"] == "failed" and r["warnings"]: problems.append(f"failed result carries warnings {r['warnings']}")
                unterminated = [w for w in ws if not w["terminates"]]
                if unterminated: problems.append(f"{len(unterminated)} of {len(ws)} Tesseract Worker object(s) NEVER had terminate() called by page code")
                alive = [s for s in sess[n_sess0:] if s[1]]
                ext = external(d["rows"])
                if ext: problems.append(f"{len(ext)} external request(s): {[r['url'] for r in ext][:4]}")
                if expect_tess_worker is not None and (len(ws) > 0) != expect_tess_worker: problems.append(f"Tesseract Worker created={len(ws)} (expected {'>0' if expect_tess_worker else '0'})")
                if no_exception and [c for c in d["console"] if "EXCEPTION" in c]: problems.append(f"page exception(s): {[c for c in d['console'] if 'EXCEPTION' in c]}")
                if alive: problems.append(f"CDP worker.min.js session(s) still attached 0.8 s after the scan: {alive}")
                detail = [f"options: {opts}; blocked={cdp.blocked}; hold={cdp.hold}; held requests={len(cdp.held)}",
                          f"result: {json.dumps(r)[:900]}", f"in-page wall {d['out'].get('wallMs')} ms; progress msgs: {[p.get('message') for p in d['out'].get('progress', [])][-6:]}",
                          f"Tesseract Worker objects (page Proxy log): {json.dumps(ws)[:500]}", f"CDP worker.min.js sessions (new this test): {sess[n_sess0:]}  [still attached: {alive}]",
                          f"tess hook log: {json.dumps(d['t'].get('tess'))[:600]}",
                          "Tesseract worker messages/events seen by the page (message data cut to 300 chars; first 40 messages):"] \
                    + ["   " + json.dumps({"worker": w["url"].split("/")[-1], "terminates": w["terminates"], "msgs": w.get("msgs"), "evts": w.get("evts")}) for w in d["t"].get("workers", []) if "worker.min.js" in w["url"]] \
                    + ["requests:"] + ["   " + l for l in fmt_rows(d["rows"])] + ["console:"] + d["console"][:8]
                res = "FAIL" if problems else "PASS"
                if tid == "E04-timeout" and not cdp.held:
                    res = "INCONCLUSIVE" if not problems else "FAIL"
                    detail.insert(0, "NOTE: the lang-data hold never engaged (no paused request), so the timeout condition was not established")
                rec(tid, name, res, ["problems: " + ("; ".join(problems) if problems else "none")] + detail)
                if teardown: teardown()
            safe(tid, name, run)

        def unblock():
            tab.block([]); cdp.blocked = []

        if want("E01"):
            err_test("E01-block-all", "block /vendor/tesseract/* (script cannot load): expect ASSET_LOAD_FAILED, partial, ocr null, no CDN",
                     lambda: tab.block(["*/vendor/tesseract/*"]), {}, "ASSET_LOAD_FAILED", expect_tess_worker=False)

        def e09():
            def run():
                unblock()
                d = run_scan("sms_main", {}, label="E09")
                r = d["out"].get("result")
                ok = r is not None and r["status"] == "complete" and r["ocr"] is not None
                rec("E09-recover-after-script-failure", "same page, assets unblocked after E01: a retry should complete", "PASS" if ok else "FAIL",
                    [f"result: {json.dumps(r)[:700]}", f"external requests: {[x['url'] for x in external(d['rows'])]}"])
            safe("E09-recover-after-script-failure", "e09", run)
        if want("E09"):
            e09()
        if want("E02"):
            err_test("E02-block-core", "block /vendor/tesseract/core/* only (worker loads, core fails): expect ASSET_LOAD_FAILED + worker terminated",
                     lambda: tab.block(["*/vendor/tesseract/core/*"]), {}, "ASSET_LOAD_FAILED", teardown=unblock)
        if want("E03"):
            err_test("E03-block-lang", "block /vendor/tesseract/lang/* only (language data fails): expect ASSET_LOAD_FAILED",
                     lambda: tab.block(["*/vendor/tesseract/lang/*"]), {}, "ASSET_LOAD_FAILED", teardown=unblock)

        def set_hold(): cdp.hold = "*eng.traineddata.gz*"; cdp.held.clear()
        def clear_hold(): cdp.hold = None
        if want("E04"):
            err_test("E04-timeout", "timeoutMs=8000 with language data request held (never answered): expect TIMEOUT, worker terminated",
                     set_hold, {"timeoutMs": 8000}, "TIMEOUT", teardown=clear_hold)
        if want("E05"):
            err_test("E05-cancel-at-worker-creation", "abort the signal when the Tesseract Worker is created: expect failed/CANCELLED, worker terminated",
                     lambda: None, {"abortOn": "tessWorker"}, "CANCELLED", expect_status="failed")
        if want("E06"):
            err_test("E06-cancel-during-recognize", "abort the signal when recognize() starts: expect failed/CANCELLED, worker terminated, NO page exception",
                     lambda: None, {"abortOn": "recognize"}, "CANCELLED", expect_status="failed", no_exception=True)

        def e07():
            def run():
                tab.goto("/")
                tab.ev("window.__t.reset(); window.__t.onRecognize = () => document.getElementById('clear-btn').click();")
                e0 = len(cdp.events)
                tab.set_files("#file-input", [os.path.join(FIXDIR, "sms_main.png")])
                t0 = time.time(); done = None
                while time.time() - t0 < 120:
                    done = tab.ev("window.__t.uiEnd")
                    if done: break
                    time.sleep(0.1)
                time.sleep(4.0)
                snap = tab.ev("""(() => { const g = (id) => document.getElementById(id); return { status: g('status').innerText, results: g('results').innerText, steps: g('processing-steps').innerText, saveDisabled: g('save-btn').disabled, busy: g('results').getAttribute('aria-busy'), recognize: window.__t.tess.recognize }; })()""")
                ws, sess = tess_term_report("E07")
                rows = net_rows(cdp, tab, e0, len(cdp.events))
                problems = []
                if not done: problems.append("scan never finished (aria-busy never returned to false)")
                if "Results will appear here" not in snap["results"]: problems.append("results area not empty after Clear")
                if not snap["saveDisabled"]: problems.append("Save enabled after Clear")
                if "Scan cleared" not in snap["status"]: problems.append("status not 'Scan cleared...'")
                if not snap["recognize"]: problems.append("recognize() never started, so Clear did not land during recognition")
                if not ws or any(not w["terminates"] for w in ws): problems.append(f"Tesseract Worker terminate() missing: {ws}")
                if external(rows): problems.append("external requests")
                rec("E07-clear-during-ocr", "UI: click 'Clear current scan' when recognize() starts; UI must be empty, no late result, worker terminated", "FAIL" if problems else "PASS",
                    ["problems: " + ("; ".join(problems) if problems else "none"), f"UI after 4 s: {json.dumps(snap)[:900]}", f"Tesseract Worker objects: {json.dumps(ws)[:400]}", f"CDP sessions: {sess[-2:]}", "requests:"] + ["   " + l for l in fmt_rows(rows)])
            safe("E07-clear-during-ocr", "e07", run)
        if want("E07"):
            e07()

        # ================= Network controls =================
        def controls():
            tab.goto("/")
            e0 = len(cdp.events)
            tab.ev("""fetch('https://page-control.example.test/probe').catch(() => 'blocked-as-expected')""")
            tab.ev("""(async () => { const src = "fetch('http://worker-control.example.test/probe').catch(()=>{}); setTimeout(()=>{}, 100);"; const url = URL.createObjectURL(new Blob([src], {type:'text/javascript'})); const w = new Worker(url); await new Promise(r => setTimeout(r, 1500)); w.terminate(); return 1; })()""")
            time.sleep(1.0)
            rows = net_rows(cdp, tab, e0, len(cdp.events))
            pc = [r for r in rows if "page-control" in r["url"] and r["kind"] == "page"]
            wc = [r for r in rows if "worker-control" in r["url"] and r["kind"].startswith("worker")]
            rec("N-CONTROL", "positive control: a deliberate external request from the page and from a blob worker must appear in the log", "PASS" if pc and wc else "INCONCLUSIVE",
                [f"page-control seen: {len(pc)}; worker-control seen (worker session): {len(wc)}", "all rows in this control window:"] + ["   " + l for l in fmt_rows(rows)])
        safe("N-CONTROL", "controls", controls)

        # ================= Evidence synthesis =================
        S3 = None
        def st_final():
            nonlocal S3
            S3 = storage_snapshot(tab)
            print("\nSTORAGE S3 (end of run):", json.dumps(S3))
        safe("ST-SNAP3", "storage final", st_final)

        # ---- R / S per fixture ----
        low_seen = False
        print("\n================ RECOGNITION vs EXPECTED ================")
        for name in order:
            d = scans.get(name)
            if not d or not d["out"].get("result"):
                rec(f"R-{name}", f"recognition of {name}", "INCONCLUSIVE", [f"no result: {json.dumps(d['out'])[:300] if d else 'not run'}"]); continue
            r = d["out"]["result"]; exp = fx[name]["expected_text"]
            got = r["ocr"]["text"] if r["ocr"] else None
            acc = accuracy(exp, got or "")
            conf = r["ocr"]["confidence"] if r["ocr"] else None
            line = [f"EXPECTED : {exp!r}", f"RECOGNIZED: {got!r}", f"status={r['status']} confidence={conf} warnings={[w['code'] for w in r['warnings']]} errors={[e['code'] for e in r['errors']]} qr={json.dumps(r['qr'])}",
                    f"accuracy: {acc}"]
            if name in ("sms_main", "paragraph", "qr_text"):
                if acc is None or got is None: res = "FAIL"
                elif acc["exact"]: res = "PASS"
                elif acc["word_acc"] >= 0.90: res = "REVIEW"
                else: res = "FAIL"
                rec(f"R-{name}", f"recognition of clean fixture {name} (exact=PASS, word acc>=0.90=REVIEW)", res, line)
            elif name == "blank":
                rec(f"R-{name}", "blank image recognition (recorded)", "PASS" if (got == "") else "FAIL", line + ["PASS only if recognized text is empty"])
            else:
                rec(f"R-{name}", f"degraded fixture {name}: accuracy recorded only; judged by the S checks", "MEASURED", line)
            pr = derive_problems(r)
            if name == "blank":
                if r["status"] != "partial" or "NO_TEXT" not in [w["code"] for w in r["warnings"]] or (r["ocr"] and r["ocr"]["text"] != ""): pr.append("blank must be partial + NO_TEXT + empty text")
            if r["ocr"] and r["ocr"]["text"].strip() and r["ocr"]["confidence"] < 0.60: low_seen = True
            rec(f"S-{name}", f"status rules for {name}: status={r['status']}", "FAIL" if pr else "PASS", ["problems: " + ("; ".join(pr) if pr else "none (status, warnings and confidence agree with the documented conditions)")])
        rec("S-LOWCONF-e2e", "LOW_CONFIDENCE end to end (non-empty text with confidence < 0.60 -> partial + LOW_CONFIDENCE)",
            "PASS" if low_seen and all(("LOW_CONFIDENCE" in [w["code"] for w in scans[n]["out"]["result"]["warnings"]]) for n in order if scans.get(n) and scans[n]["out"].get("result") and scans[n]["out"]["result"]["ocr"] and scans[n]["out"]["result"]["ocr"]["text"].strip() and scans[n]["out"]["result"]["ocr"]["confidence"] < 0.6) else ("INCONCLUSIVE" if not low_seen else "FAIL"),
            ["a fixture with non-empty text under 0.60 occurred: " + str(low_seen)])

        # ---- N ----
        allrows = list(load_rows) + ui.get("rows", [])
        for d in scans.values(): allrows += d["rows"]
        ctl = [r for r in allrows if "example.test" in r["url"] and "-control" in r["url"]]
        rec("N01-load", "PHASE 1 initial app/local-asset load: every request to 127.0.0.1", "FAIL" if external(load_rows) else "PASS",
            [f"{len(load_rows)} requests; external: {[r['url'] for r in external(load_rows)]}"] + ["   " + l for l in fmt_rows(load_rows)])
        rec("N02-process", "PHASE 2 screenshot processing (cold UI scan): every request to 127.0.0.1; none to jsdelivr or any other host", "FAIL" if external(ui.get('rows', [])) else ("INCONCLUSIVE" if not ui.get("rows") else "PASS"),
            [f"{len(ui.get('rows', []))} requests; external: {[r['url'] for r in external(ui.get('rows', []))]}", "noted data/blob: " + str([r['url'][:60] for r in ui.get('rows', []) if classify(r['url']).startswith('noted')])])
        non_ctl = [r for r in allrows if r not in ctl]
        sv = [l for l in open(os.path.join(WORK, "dev-server.log")).read().splitlines() if '"GET' in l or '"HEAD' in l or '"POST' in l]
        rec("N03-whole-run", "all requests of the whole run (loads, 7 fixtures + UI scan + error tests), excluding the deliberate controls: none external", "FAIL" if external(non_ctl) else "PASS",
            [f"{len(non_ctl)} requests logged by CDP; external: {[r['url'] for r in external(non_ctl)]}", f"dev-server access log lines: {len(sv)}"])
        core_loaded = sorted({r['url'].split('/')[-1] for r in allrows if '/vendor/tesseract/core/' in r['url']})
        print("\nTesseract core variant(s) requested over the whole run:", core_loaded, "| from CDP rows (worker sessions) and page rows")
        print("Distinct URLs requested over the whole run (CDP):")
        for l in sorted({f"[{classify(r['url'])}] {r['url']}" for r in allrows}): print("   " + l)
        print("dev-server log (distinct paths served):", sorted({l.split('"')[1].split()[1] for l in sv if len(l.split('"')) > 1}))
        rec("N04-core-variant", "which Tesseract core file was actually loaded", "MEASURED", [f"core files requested: {core_loaded}"])

        # ---- ST ----
        def st_check():
            probs = []
            for key in ("idb", "caches", "localStorage", "sessionStorage", "opfs"):
                a, b, c = S0.get(key), S2.get(key), S3.get(key)
                for label, x in (("after scans", b), ("end", c)):
                    if isinstance(a, list) and isinstance(x, list):
                        new = [i for i in x if i not in a]
                        if new: probs.append(f"{key} new {label}: {new}")
                    elif a != x: probs.append(f"{key} changed {label}: {a} -> {x}")
                if any(re.search("tesseract|keyval", str(i), re.I) for i in (c if isinstance(c, list) else [c])): probs.append(f"{key} has a tesseract/keyval name")
            rec("ST01", "storage unchanged by OCR: IndexedDB names, Cache Storage, localStorage, sessionStorage, OPFS (S0 vs S2 vs S3)", "FAIL" if probs else "PASS",
                [f"problems: {probs if probs else 'none'}", f"S0: {json.dumps(S0)}", f"S2: {json.dumps(S2)}", f"S3: {json.dumps(S3)}",
                 f"Note: estimateUsage/cdp usage are recorded for information; they can include non-OCR storage; judged only on the named stores above. opfs key is {'ERR' if isinstance(S0.get('opfs'), str) else 'readable'}."])
        safe("ST01", "st", st_check)

        # ---- P ----
        def perf():
            L = []
            t = ui["t"]; tess = t["tess"]
            L.append("COLD (fresh profile, cache disabled, first scan of the run, via the UI):")
            L.append(f"  tesseract.min.js request start -> createWorker resolved (worker ready): {None if (tess['createEnd'] is None or t['scriptStart'] is None) else round(tess['createEnd'] - t['scriptStart'])} ms  "
                     f"[script start={t['scriptStart']}, script responseEnd={t['scriptResponseEnd']}, createWorker start={tess['createStart']}, end={tess['createEnd']}]  (performance.now() clock; method: resource timing + page wrapper)")
            L.append(f"  createWorker duration: {None if tess['createEnd'] is None else round(tess['createEnd'] - tess['createStart'])} ms; recognize() entries: {json.dumps(tess['recognize'])}")
            L.append(f"  total UI scan (change event -> results aria-busy false): {None if not t['uiEnd'] else round(t['uiEnd'] - t['uiStart'])} ms")
            L.append(f"  cold peaks: {json.dumps(ui['peaks'])}")
            L.append(f"  memory idle before: {json.dumps(mem_idle)}")
            L.append(f"  memory right after: {json.dumps(ui['mem_after'])}")
            L.append(f"  memory after forced GC: {json.dumps(ui['mem_after_gc'])}")
            L.append("PER FIXTURE (direct extractFromImage call in the same page; script already loaded; worker created per scan):")
            L.append("  fixture      wall_ms  ocrMs(app)  preprocessMs  createWorker_ms  recognize_ms  rawConf  page_heap_peak_MB  worker_heap_peaks  chrome_group_rss_peak_MB")
            for name in order:
                d = scans.get(name)
                if not d or not d["out"].get("result"): L.append(f"  {name}: no data"); continue
                o, r, tt = d["out"], d["out"]["result"], d["t"].get("tess", {})
                rc = (tt.get("recognize") or [{}])[0]
                cw = None if tt.get("createEnd") is None else round(tt["createEnd"] - tt["createStart"])
                rms = None if rc.get("end") is None else round(rc["end"] - rc["start"])
                pk = d["peaks"]
                wk = {k: round(v / 1048576, 1) for k, v in pk.items() if k.startswith("worker[") and k.endswith("heap_used")}
                L.append(f"  {name:12} {round(o['wallMs']):7} {r['timings']['ocrMs']:11} {r['timings']['preprocessMs']:13} {str(cw):16} {str(rms):13} {rc.get('rawConfidence')}  {round(pk.get('page_heap_used', 0) / 1048576, 1):>8}  {wk}  {round(pk.get('chrome_group_rss_peak_kb', pk.get('chrome_group_rss_kb', 0)) / 1024)}")
            L.append("Caveats: worker JS heap via CDP Runtime.getHeapUsage on the worker session sampled every ~150 ms (can miss short peaks; WebAssembly memory is NOT part of the JS heap, so Tesseract's real memory is not captured by it); "
                     "RSS is the SUM over every Chrome process in the browser's process group (browser, GPU, renderer, utility), sampled with ps every ~300 ms, not per worker; performance.memory is precise only because of --enable-precise-memory-info; "
                     "CDP Debugger/Runtime/Network instrumentation adds overhead; headless Chrome on one machine, one run.")
            rec("P01", "performance numbers (measured, not judged)", "MEASURED", L)
        safe("P01", "perf", perf)

        # ---- U ----
        def uihon():
            sn = ui.get("snap")
            r = None
            sm = scans.get("sms_main", {}).get("out", {}).get("result")
            cold_complete = sn and ("complete" in json.dumps(sn).lower() or True)
            txt = "\n".join([sn["status"], sn["results"], sn["steps"]]) if sn else ""
            implies = [pat for pat in (r"all parts finished", r"finished running", r"warning signs[^\n]{0,40}\bran\b") if re.search(pat, txt, re.I)]
            # EXPECTATION CHANGE (after Sage's label update): a complete extraction must read
            # "Text and QR extraction finished. Scam analysis is not available yet.", warning signs "Not available yet", Save always disabled.
            want_status = "Text and QR extraction finished. Scam analysis is not available yet."
            exp_miss = []
            if sn:
                if want_status.lower() not in txt.lower(): exp_miss.append(f"missing {want_status!r}")
                if "not available yet" not in sn["results"].lower(): exp_miss.append("warning signs area lacks 'Not available yet'")
                if sn["saveDisabled"] is not True: exp_miss.append("Save button not disabled")
            res = "INCONCLUSIVE" if not sn else ("REVIEW" if implies else ("FAIL" if exp_miss else "PASS"))
            rec("U01", "UI wording on a result (EXPECTATION CHANGE: new Sage labels): finished-extraction line, 'Not available yet' warning signs, Save disabled, no implication analysis ran", res,
                [f"patterns matched: {implies}", f"new-expectation mismatches: {exp_miss if exp_miss else 'none'}", f"cold UI scan extraction status per direct API run of the same fixture: {sm['status'] if sm else 'n/a'}", f"status line: {sn['status']!r}", f"results text: {sn['results']!r}", f"steps text: {sn['steps']!r}", f"Save button disabled: {sn['saveDisabled']}"])
        safe("U01", "ui honesty", uihon)

    finally:
        if cdp: cdp.close()
        try:
            server.terminate(); server.wait(timeout=5)
        except Exception:
            try: os.killpg(server.pid, signal.SIGKILL)
            except Exception: pass
        srv_log.close()
        time.sleep(0.8)
        ps = subprocess.run(["ps", "-axo", "pid,command"], capture_output=True, text=True).stdout.splitlines()
        left = [l for l in ps if (WORK in l or ("dev-server.py" in l and str(PORT) in l) or "remote-debugging-pipe" in l) and "ps -axo" not in l]
        print("\nPROCESS CLEANUP: processes matching this run's work dir, dev-server.py on the port, or remote-debugging-pipe:", left if left else "none")
        if not PREFLIGHT:
            check_env("ENV-END")
            print("\nSUMMARY")
            for tid in ORDER:
                r, n = RES[tid]
                print(f"{tid:34} {r:13} {n[:110]}")
            print("COUNTS:", dict(Counter(r for r, _ in RES.values())), "| tests recorded:", len(RES))
        if cdp and cdp.log:
            print("CDP handler log:", cdp.log[:30])


if __name__ == "__main__":
    main()
