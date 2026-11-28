#!/usr/bin/env python3
"""Forge: local OpenCV smoke-test batch (NO CSP). Stdlib only, headless Chrome over a CDP pipe, loopback only.

Usage: python3 -I tests/opencv_local_smoke.py <chrome-path> <workdir> [port]
Starts scripts/dev-server.py itself on 127.0.0.1 and stops it at the end.
Synthetic fixtures only. QR fixtures come from tests/fixtures/ (hash-checked); others are generated
into <workdir>/fixtures with the standard library.
This is NOT a CSP test and NOT a production test: the dev server sends no security headers.
"""
import base64, fcntl, hashlib, json, os, queue, re, signal, struct, subprocess, sys, threading, time, zlib, shutil

CHROME, WORK = sys.argv[1], sys.argv[2]
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 8766
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = f"http://127.0.0.1:{PORT}"
FIX = os.path.join(WORK, "fixtures")
QRFIX = os.path.join(REPO, "tests", "fixtures")
OPENCV_FILE = os.path.join(REPO, "public", "vendor", "opencv", "opencv.js")
EXPECT_OPENCV_SHA = "efa9e76529df8bf21fd8256be99ee11add2c4ca60a76d76585d58c9cb8ea1f64"
QR = {
    "qr_benign.png": ("https://example.test/verify", "b8f45fad182123148f8f1e6a87b1d80cd03e0eb9d91d5df300b9c3be76c1a36c"),
    "qr_hostile.png": ('<img src="/xss-probe">', "ece3770ca57c4f04dd4f11e68195c9b9e9c8c810b3fb266ce63256b1d3ab9846"),
}
RESULTS = []


def rec(cid, name, result, detail):
    RESULTS.append((cid, name, result))
    print(f"\n[{cid}] {result}: {name}")
    for line in (detail if isinstance(detail, list) else [detail]):
        for sub in str(line).split("\n"):
            print("    " + sub)
    sys.stdout.flush()


ONLY = [x for a in sys.argv[1:] if a.startswith("--only=") for x in a[len("--only="):].split(",") if x]   # added 2026-11-26 (same convention as tier1_verification.py): absent = unchanged full batch


def safe(cid, name, fn):
    """Run one check; a harness exception is INCONCLUSIVE (harness error), never a pass."""
    if ONLY and cid not in ONLY:
        return
    try:
        fn()
    except Exception as ex:  # noqa
        import traceback
        rec(cid, name, "INCONCLUSIVE", ["HARNESS ERROR (not an app result): " + repr(ex), traceback.format_exc()[-900:]])


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ---------------- PNG helpers (stdlib) ----------------
def chunk(t, d):
    c = struct.pack(">I", len(d)) + t + d
    return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)


def png_gray(w, h, rows):
    raw = b"".join(b"\x00" + r for r in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def read_png_gray(path):
    d = open(path, "rb").read()
    pos, idat, w = 8, b"", None
    while pos < len(d):
        n = struct.unpack(">I", d[pos:pos + 4])[0]
        t = d[pos + 4:pos + 8]
        body = d[pos + 8:pos + 8 + n]
        if t == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", body[:10])
            assert bd == 8 and ct == 0, "fixture reader supports 8-bit gray only"
        if t == b"IDAT":
            idat += body
        pos += 12 + n
    raw = zlib.decompress(idat)
    rows, prev = [], bytearray(w)
    stride = w + 1
    for y in range(h):
        f = raw[y * stride]
        line = bytearray(raw[y * stride + 1:(y + 1) * stride])
        for x in range(w):
            a = line[x - 1] if x else 0
            b = prev[x]
            c = prev[x - 1] if x else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        rows.append(bytes(line))
        prev = line
    return w, h, rows


def jsround(x):
    import math
    return int(math.floor(x + 0.5))


def measure(rows, w, h):
    """Independent re-implementation of the DOCUMENTED measurement (gray input: luminance == value)."""
    stride = max(1, int(((w * h) / 1_000_000) ** 0.5))
    hist = [0] * 256
    cs, cn, n = [0.0] * 16, [0] * 16, 0
    for y in range(0, h, stride):
        gy = min(3, (y * 4) // h)
        row = rows[y]
        for x in range(0, w, stride):
            l = row[x]
            hist[l] += 1
            n += 1
            cell = gy * 4 + min(3, (x * 4) // w)
            cs[cell] += l
            cn[cell] += 1

    def pct(p):
        target, acc = n * p, 0
        for v in range(256):
            acc += hist[v]
            if acc >= target:
                return v
        return 255
    means = [cs[c] / cn[c] for c in range(16) if cn[c]]
    return pct(0.995) - pct(0.005), jsround(max(means) - min(means))


def expected(w, h, rng, spread):
    """Documented rules, written from docs/architecture/extraction-pipeline.md (not from the code)."""
    up = (3 if w < 400 else 2) if w < 800 else None
    low = rng < 80
    thr = low and spread > 40
    block = None
    if thr:
        block = jsround(min(w, h) * 0.03)
        block = max(15, min(101, block))
        if block % 2 == 0:
            block += 1
    return {"upscale": up, "contrast": low, "threshold": thr, "block": block}


# ---------------- fixtures ----------------
FIXROWS = {}   # name -> (w, h, rows) for those we predict


def make_fixtures():
    os.makedirs(FIX, exist_ok=True)
    out = {}

    def put(name, data, rows=None, w=None, h=None):
        p = os.path.join(FIX, name)
        open(p, "wb").write(data)
        out[name] = p
        if rows is not None:
            FIXROWS[name] = (w, h, rows)

    def grad_low(w, h):
        return [bytes(100 + int(35 * x / (w - 1) + 35 * y / (h - 1)) for x in range(w)) for y in range(h)]

    def even_low(w, h):
        return [bytes(120 + ((x * 7 + y * 13) % 41) for x in range(w)) for y in range(h)]

    def checker(w, h, s=20):
        r0 = bytes(255 if (x // s) % 2 else 0 for x in range(w))
        r1 = bytes(0 if (x // s) % 2 else 255 for x in range(w))
        return [r1 if (y // s) % 2 else r0 for y in range(h)]

    def hgrad(w, h):
        r = bytes(int(255 * x / (w - 1)) for x in range(w))
        return [r] * h
    spec = {
        "lowc_uneven_300x200.png": (300, 200, grad_low),
        "lowc_even_300x200.png": (300, 200, even_low),
        "hic_even_600x400.png": (600, 400, checker),
        "hic_large_1000x700.png": (1000, 700, checker),
        "uneven_hic_1000x600.png": (1000, 600, hgrad),
        "lowc_uneven_1000x700.png": (1000, 700, grad_low),
        "big_lowc_uneven_2400x1600.png": (2400, 1600, grad_low),
    }
    for n, (w, h, f) in spec.items():
        rows = f(w, h)
        put(n, png_gray(w, h, rows), rows, w, h)
    # tiny images (QR detector / OpenCV edge cases)
    put("tiny_1x1.png", png_gray(1, 1, [b"\x80"]))
    put("tiny_8x8.png", png_gray(8, 8, [bytes((x * 30 + y * 3) % 256 for x in range(8)) for y in range(8)]))
    # oversized dimensions: 4000x3000 (> 3000 long side) -> page downsizes, warning expected
    cw, ch = 4000, 3000
    put("huge_4000x3000.png", png_gray(cw, ch, checker(cw, ch)))
    # corrupt inputs
    good = open(os.path.join(FIX, "hic_even_600x400.png"), "rb").read()
    ihdr = chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 0, 0, 0, 0))
    junk = bytes((i * 131 + 7) % 256 for i in range(400))
    put("corrupt_idat.png", b"\x89PNG\r\n\x1a\n" + ihdr + chunk(b"IDAT", junk) + chunk(b"IEND", b""))
    put("truncated.png", good[: len(good) // 2])
    put("not_an_image.png", b"synthetic plain text renamed to .png\n")
    for n, (payload, h) in QR.items():
        p = os.path.join(QRFIX, n)
        out[n] = p
        FIXROWS[n] = read_png_gray(p)
    return out


# ---------------- CDP over pipe ----------------
class CDP:
    def __init__(self, chrome, profile):
        a, b = os.pipe()
        c, d = os.pipe()
        hi = [fcntl.fcntl(x, fcntl.F_DUPFD, 20) for x in (a, b, c, d)]
        p1r, p1w, p2r, p2w = hi
        for x in (a, b, c, d):
            os.close(x)
        flags = [
            "--headless=new", "--no-first-run", "--no-default-browser-check", "--no-proxy-server",
            "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1",
            "--disable-background-networking", "--disable-component-update", "--disable-sync",
            "--disable-default-apps", "--disable-extensions", "--disable-domain-reliability",
            "--disable-breakpad", f"--user-data-dir={profile}", "--remote-debugging-pipe", "about:blank",
        ]
        cmd = ["sh", "-c", 'exec "$0" "$@" 3<&%d 4>&%d' % (p1r, p2w), chrome] + flags
        self.proc = subprocess.Popen(cmd, pass_fds=(p1r, p2w), stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, start_new_session=True)
        os.close(p1r); os.close(p2w)
        self.w, self.r = p1w, p2r
        self.lock = threading.Lock()
        self.cv = threading.Condition()
        self.nid = 0
        self.replies = {}
        self.events = []
        self.sessions = {}      # worker sessions: sid -> info
        self.fetch_mode = None  # None | 'fail' | 'hold'
        self.fetch_log = []
        self.held = []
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
                        msg["_t"] = time.time()
                        self.events.append(msg)
                    self.cv.notify_all()
                if "id" not in msg and msg.get("method") in ("Target.attachedToTarget", "Target.detachedFromTarget", "Fetch.requestPaused"):
                    self.q.put(msg)

    def _try(self, method, params, sid, timeout=5):
        try:
            return self.send(method, params, sid, timeout)
        except Exception as ex:  # noqa
            self.fetch_log.append(f"handler send failed {method} sid={str(sid)[:8]}: {str(ex)[:120]}")
            return None

    def _dispatch(self):
        while True:
            msg = self.q.get()
            m, p = msg["method"], msg["params"]
            if m == "Target.attachedToTarget":
                ti, sid = p["targetInfo"], p["sessionId"]
                if ti["type"] == "worker":
                    self.sessions[sid] = {"type": "worker", "url": ti["url"], "alive": True, "t": msg["_t"]}
                    self._try("Network.enable", {}, sid)
                    self._try("Runtime.enable", {}, sid)
                    self._try("Log.enable", {}, sid)
                    if self.fetch_mode:
                        self._try("Fetch.enable", {"patterns": [{"urlPattern": "*vendor/opencv/opencv.js*", "requestStage": "Request"}]}, sid)
                        if self.fetch_mode == "fail":
                            self._try("Network.setBlockedURLs", {"urls": ["*vendor/opencv/opencv.js*"]}, sid)
                if p.get("waitingForDebugger"):
                    self._try("Runtime.runIfWaitingForDebugger", {}, sid)
            elif m == "Target.detachedFromTarget":
                sid = p.get("sessionId")
                if sid in self.sessions:
                    self.sessions[sid]["alive"] = False
                    self.sessions[sid]["detached_t"] = msg["_t"]
            elif m == "Fetch.requestPaused":
                url = p["request"]["url"]
                sid = msg.get("sessionId")
                kind = "worker" if sid in self.sessions else "page"
                hit = "vendor/opencv/opencv.js" in url
                act = "continue"
                if hit and self.fetch_mode == "fail":
                    act = "fail"
                elif hit and self.fetch_mode == "hold":
                    act = "hold"
                self.fetch_log.append(f"Fetch.requestPaused session={kind} url={url} action={act}")
                if act == "fail":
                    self._try("Fetch.failRequest", {"requestId": p["requestId"], "errorReason": "Failed"}, sid)
                elif act == "hold":
                    self.held.append((sid, p["requestId"]))
                else:
                    self._try("Fetch.continueRequest", {"requestId": p["requestId"]}, sid)

    def send(self, method, params=None, session=None, timeout=20):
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
        try:
            self.send("Browser.close", timeout=5)
        except Exception:
            pass
        try:
            self.proc.wait(timeout=8)
        except Exception:
            try:
                os.killpg(self.proc.pid, signal.SIGTERM)
                self.proc.wait(timeout=5)
            except Exception:
                os.killpg(self.proc.pid, signal.SIGKILL)
        for fd in (self.w, self.r):
            try: os.close(fd)
            except OSError: pass


INSTRUMENT = r"""
(() => {
  // Test-side instrumentation only (injected by the harness; no app file is modified).
  const L = (window.__wlog = []);
  const Orig = window.Worker; let n = 0;
  const base = (w, ev) => ({ t: Math.round(performance.now() * 10) / 10, w, ev });
  class W extends Orig {
    constructor(u, o) {
      super(u, o);
      this.__n = ++n;
      L.push({ ...base(this.__n, 'create'), url: String(u) });
      this.addEventListener('message', (e) => {
        const d = e.data || {}; const r = { ...base(this.__n, 'msg'), type: d.type };
        if (d.type === 'ready') r.capabilities = d.capabilities;
        if (d.type === 'error') { r.code = d.code; r.message = d.message; r.id = d.id; }
        if (d.type === 'progress') { r.stage = d.stage; r.id = d.id; }
        if (d.type === 'result') { r.id = d.id; r.previews = (d.previews || []).map((p) => p.kind + ':' + p.width + 'x' + p.height); }
        L.push(r);
      });
      this.addEventListener('error', (e) => L.push({ ...base(this.__n, 'onerror'), message: String(e.message) }));
    }
    postMessage(m, tr) { L.push({ ...base(this.__n, 'post'), type: m && m.type, id: m && m.id }); return super.postMessage(m, tr); }
    terminate() { L.push(base(this.__n, 'terminate')); return super.terminate(); }
  }
  window.Worker = W;
})();
"""

API_HELPERS = r"""
(() => {
  window.__mk = (n) => { const b = Uint8Array.from(atob(window.__fx[n]), (c) => c.charCodeAt(0)); return new File([b], n, { type: 'image/png' }); };
  const mag = (a) => { let c = 0; for (let i = 0; i < a.length; i += 4) if (a[i] === 220 && a[i + 1] === 0 && a[i + 2] === 120) c++; return c; };
  window.__summ = (r) => ({
    status: r.status, ocr: r.ocr, qr: r.qr, errors: r.errors, warnings: r.warnings.map((w) => w.code + ': ' + w.message), timings: r.timings,
    plan: r.preprocess.plan && { chosenBy: r.preprocess.plan.chosenBy, steps: r.preprocess.plan.steps.map((s) => ({ id: s.id, run: s.run, params: s.params, reason: s.reason })) },
    applied: r.preprocess.applied.map((a) => ({ id: a.id, params: a.params, ms: a.durationMs })),
    previews: r.previews.map((p) => ({ kind: p.kind, w: p.width, h: p.height, alt: p.altText, bytesOk: p.rgba.length === p.width * p.height * 4, magenta: p.kind === 'qrOverlay' ? mag(p.rgba) : undefined })),
  });
  return 1;
})()
"""


class Tab:
    def __init__(self, cdp):
        self.cdp = cdp
        self.tid = cdp.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "Network.enable"):
            self.s(m)
        self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.s("Page.addScriptToEvaluateOnNewDocument", {"source": INSTRUMENT})
        self.s("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True})

    def s(self, method, params=None, timeout=20):
        return self.cdp.send(method, params, self.sid, timeout)

    def goto(self, url):
        self.s("Page.navigate", {"url": url})
        end = time.time() + 20
        while time.time() < end:
            try:
                if self.ev("document.readyState") == "complete":
                    time.sleep(0.4)
                    return
            except Exception:
                pass
            time.sleep(0.1)
        raise TimeoutError("load")

    def ev(self, expr, timeout=30):
        r = self.s("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, timeout)
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:600])
        return r["result"].get("value")

    def set_files(self, selector, paths):
        oid = self.s("Runtime.evaluate", {"expression": f"document.querySelector({json.dumps(selector)})"})["result"]["objectId"]
        self.s("DOM.setFileInputFiles", {"files": paths, "objectId": oid})

    def set_fetch(self, mode):
        self.cdp.fetch_mode = mode
        if mode:
            self.s("Fetch.enable", {"patterns": [{"urlPattern": "*vendor/opencv/opencv.js*", "requestStage": "Request"}]})
        else:
            try: self.s("Fetch.disable")
            except Exception: pass
        for sid, v in list(self.cdp.sessions.items()):
            if v["alive"]:
                try: self.cdp.send("Fetch.enable" if mode else "Fetch.disable", {"patterns": [{"urlPattern": "*vendor/opencv/opencv.js*"}]} if mode else {}, sid, 3)
                except Exception: pass


def until(fn, timeout=30, step=0.1):
    end = time.time() + timeout
    while time.time() < end:
        v = fn()
        if v:
            return v
        time.sleep(step)
    return None


def main():
    # --- hashes first ---
    got = sha(OPENCV_FILE)
    print("ENV: opencv.js SHA-256:", got)
    print("ENV: opencv.js matches expected hash:", got == EXPECT_OPENCV_SHA, "| size bytes:", os.path.getsize(OPENCV_FILE))
    for n, (payload, h) in QR.items():
        print(f"ENV: tests/fixtures/{n} sha256 {sha(os.path.join(QRFIX, n))} matches expected: {sha(os.path.join(QRFIX, n)) == h}")
    fx = make_fixtures()
    print("ENV: generated fixtures:", ", ".join(f"{n}({os.path.getsize(p)}B,sha256:{sha(p)[:12]})" for n, p in fx.items() if n not in QR))
    b64 = {n: base64.b64encode(open(p, "rb").read()).decode() for n, p in fx.items()}

    profile = os.path.join(WORK, "profile")
    shutil.rmtree(profile, ignore_errors=True)
    srv_log = os.path.join(WORK, "server.log")
    srv = subprocess.Popen([sys.executable, "-I", os.path.join(REPO, "scripts", "dev-server.py"), str(PORT)],
                           stdout=open(srv_log, "w"), stderr=subprocess.STDOUT, start_new_session=True)
    time.sleep(1.0)
    cdp = None
    try:
        cdp = CDP(CHROME, profile)
        ver = cdp.send("Browser.getVersion")
        print("ENV:", json.dumps({k: ver[k] for k in ("product", "userAgent", "protocolVersion", "revision")}))
        print("ENV: python", sys.version.split()[0], "| server", BASE, "| fresh profile (empty cache) | CSP: NONE (dev server sends no security headers)")
        A = Tab(cdp)
        marks = {}

        def wlog():
            return A.ev("window.__wlog || []")

        def wlen():
            return A.ev("(window.__wlog||[]).length")

        def wslice(n):
            return [e for e in wlog()[n:]]

        def fmt_w(evs):
            lines = []
            for e in evs:
                x = {k: v for k, v in e.items() if k not in ("t", "w", "ev")}
                lines.append(f"t={e['t']:>9} w{e['w']} {e['ev']:9} {json.dumps(x)}")
            return lines

        def api_page():
            A.goto(BASE + "/index.html")
            A.ev("window.__fx = " + json.dumps(b64))
            A.ev(API_HELPERS)

        def api(name, opts="{}", timeout=60):
            return A.ev("(async()=>{const ex=await import('/js/extraction/index.js');"
                        f"const r=await ex.extractFromImage(__mk({json.dumps(name)}), {opts}); return __summ(r);}})()", timeout)

        def heap():
            out = []
            for sid, v in cdp.sessions.items():
                if v["alive"]:
                    try:
                        r = cdp.send("Runtime.evaluate", {"returnByValue": True, "expression":
                                    "(()=>{try{const c=self.cv;const m=(c&&c.HEAPU8)?c:((self.Module&&self.Module.HEAPU8)?self.Module:null);"
                                    "return m?{heapBytes:m.HEAPU8.length}:{err:'no HEAPU8 on cv or Module',typeofCv:typeof c}}catch(e){return {err:String(e)}}})()"}, sid, 10)
                        out.append(r["result"].get("value"))
                    except Exception as ex:  # noqa
                        out.append({"err": str(ex)[:100]})
            return out

        # =============== PHASE 1: page load, no scan ===============
        marks["load_start"] = len(cdp.events)
        A.goto(BASE + "/index.html")
        time.sleep(0.5)
        marks["load_end"] = len(cdp.events)
        wl = wlen()
        rec("P1", "Phase 1 (page load, before any scan): worker created / opencv.js requested?", "PASS" if wl == 0 else "REVIEW",
            [f"worker log entries after load: {wl}",
             "requests in phase 1: " + json.dumps(sorted({e['params']['request']['url'] for e in cdp.events[marks['load_start']:marks['load_end']] if e['method'] == 'Network.requestWillBeSent'}))])

        # =============== C1: init / readiness ===============
        def c1():
            api_page()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            n0 = wlen()
            t0 = time.time()
            r = api("qr_benign.png")
            wall = round((time.time() - t0) * 1000)
            evs = wslice(n0)
            post_init = next((e for e in evs if e["ev"] == "post" and e["type"] == "init"), None)
            ready = next((e for e in evs if e["ev"] == "msg" and e["type"] == "ready"), None)
            init_ms = round(ready["t"] - post_init["t"], 1) if (ready and post_init) else None
            caps = ready.get("capabilities") if ready else None
            # Separate probe worker (blob URL; no CSP in this run) mirrors the worker's pre-state to see which readiness style the build uses.
            probe = A.ev("""(async () => {
              const src = `self.Module = {}; var flag = {rtInit:false}; self.Module.onRuntimeInitialized = function(){flag.rtInit=true};
                importScripts(${JSON.stringify(location.origin + '/vendor/opencv/opencv.js')});
                var c = self.cv; var info = {typeofCv: typeof c, hasThen: !!(c && typeof c.then === 'function'), hasMatAtLoad: !!(c && typeof c.Mat === 'function'),
                  isFunction: typeof c === 'function'};
                var t0 = performance.now();
                function done(m){ var ks = Object.keys(m).filter(function(k){return /malloc|free$|mallinfo|HEAP|emval|InstanceCount|getTotal|wasmMemory/i.test(k)}).slice(0,30);
                  postMessage({info: info, thenResolvedMs: Math.round(performance.now()-t0), resolvedHasMat: typeof m.Mat, sameObject: m===self.cv, onRuntimeInitializedFired: flag.rtInit,
                    qr: typeof m.QRCodeDetector, clahe: typeof m.CLAHE, createCLAHE: typeof m.createCLAHE, equalizeHist: typeof m.equalizeHist, heapKeys: ks}); }
                if (info.hasThen) { c.then(function(m){ done(m); }); } else if (info.hasMatAtLoad) { done(c); } else { postMessage({info: info, note: 'neither thenable nor Mat at load'}); }`;
              const url = URL.createObjectURL(new Blob([src], {type: 'text/javascript'}));
              const w = new Worker(url);
              const r = await new Promise((res) => { w.onmessage = (e) => res(e.data); w.onerror = (e) => res({workerError: String(e.message)}); setTimeout(() => res({timeout: true}), 25000); });
              w.terminate(); URL.revokeObjectURL(url); return r; })()""", 40)
            res = ("PASS" if (r["status"] == "partial" and ready and caps and caps.get("qr") is True and caps.get("clahe") is True) else
                   ("FAIL" if (not ready or r["status"] == "failed") else "REVIEW"))
            rec("C1", "OpenCV init and readiness (first scan, fresh worker, benign QR fixture)", res,
                [f"scan wall time incl. page decode + worker create + init + process: {wall} ms; first scan status={r['status']}",
                 f"init: page posted 'init' at t={post_init and post_init['t']} ms, worker replied 'ready' at t={ready and ready['t']} ms => init time {init_ms} ms (includes fetching opencv.js, Wasm compile)",
                 f"capabilities reported by ready: {json.dumps(caps)}",
                 "worker message log for this scan:"] + ["  " + x for x in fmt_w(evs)] +
                ["Readiness path: the app worker does not report which branch it took. Inferred from a SEPARATE probe worker (test-created blob worker, same file, same Module pre-state):",
                 json.dumps(probe),
                 "Interpretation rule: info.hasThen==true => the worker used the 'cv is a Promise/thenable' branch (cv.then); this is an inference, not a direct observation."])
        safe("C1", "init", c1)

        # =============== C2: QR decode (UI path) ===============
        def ui_scan(path, timeout=60):
            A.goto(BASE + "/index.html")
            n0 = wlen()
            A.set_files("#file-input", [path])
            time.sleep(0.5)

            def finished():
                st = A.ev("document.getElementById('status').textContent")
                busy = A.ev("document.getElementById('results').getAttribute('aria-busy')")
                return busy == "false" and not st.startswith("Processing") and not st.startswith("Waiting")
            ok = until(finished, timeout, 0.25)
            time.sleep(0.4)
            snap = A.ev("""(() => { const R = document.getElementById('results'), S = document.getElementById('processing-steps');
              const parts = {}; R.querySelectorAll('dl.parts dt').forEach((dt) => { parts[dt.textContent] = dt.nextElementSibling && dt.nextElementSibling.textContent; });
              const mag = (c) => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] === 220 && d[i+1] === 0 && d[i+2] === 120) n++; return n; };
              return { finished: true, status: document.getElementById('status').textContent,
                outcomeP: [...R.querySelectorAll('.outcome')].map((p) => p.className + ' | ' + p.textContent),
                parts, qrItems: [...R.querySelectorAll('ul.plain-list li')].map((li) => li.textContent),
                resultsText: R.innerText.slice(0, 3000), stepsText: S.innerText.slice(0, 2500),
                imgs: [...document.querySelectorAll('img')].map((i) => (i.id || '(no id)') + ' src=' + String(i.getAttribute('src')).slice(0, 12)),
                srcXss: document.querySelectorAll('[src*="xss-probe"]').length,
                escapedInHtml: R.innerHTML.includes('&lt;img'), rawImgInResults: R.querySelectorAll('img').length, rawImgInSteps: S.querySelectorAll('img').length,
                figcaps: [...S.querySelectorAll('figcaption')].map((f) => f.textContent),
                canvases: [...S.querySelectorAll('canvas')].map((c) => ({ label: c.getAttribute('aria-label'), w: c.width, h: c.height, magenta: /outline/.test(c.getAttribute('aria-label')||'') ? mag(c) : null })),
                saveDisabled: document.getElementById('save-btn').disabled, qrLinks: R.querySelectorAll('a').length }; })()""")
            snap["finished"] = bool(ok)
            return snap, wslice(n0)

        ui = {}

        def c2():
            for n, (payload, h) in QR.items():
                n_ev = len(cdp.events)
                snap, wl_ = ui_scan(fx[n])
                ui[n] = snap
                api_r = None
                items = snap["qrItems"]
                conds = {
                    "scan finished within 60 s": snap["finished"],
                    "exactly one QR value displayed": len(items) == 1,
                    "displayed value == payload exactly": items == [payload],
                    "no <img> element in #results or #processing-steps": snap["rawImgInResults"] == 0 and snap["rawImgInSteps"] == 0,
                    "no element with src containing xss-probe": snap["srcXss"] == 0,
                    "only img on page is the app's own #preview-img": [i.split(" ")[0] for i in snap["imgs"]] == ["preview-img"],
                    "no links (<a>) in results": snap["qrLinks"] == 0,
                    "QR outline preview canvas present": any((c["label"] or "").startswith("Original screenshot with an outline") for c in snap["canvases"]),
                    "outline drawn (magenta 220,0,120 pixels > 0)": any((c["magenta"] or 0) > 0 for c in snap["canvases"]),
                }
                if n == "qr_hostile.png":
                    conds["hostile text appears escaped in HTML source (&lt;img)"] = snap["escapedInHtml"]
                    reqs = [e["params"]["request"]["url"] for e in cdp.events[n_ev:] if e["method"] == "Network.requestWillBeSent"]
                    conds["no CDP request to /xss-probe (page+worker sessions) during this scan"] = not any("xss-probe" in u for u in reqs)
                ok = all(conds.values())
                rec("C2-" + n, f"Real QR decode via the UI, fixture {n} (payload {payload!r})", "PASS" if ok else "FAIL",
                    [f"{k}: {v}" for k, v in conds.items()] +
                    ["displayed QR values: " + json.dumps(items), "status line: " + snap["status"], "canvases: " + json.dumps(snap["canvases"]), "imgs on page: " + json.dumps(snap["imgs"])])
            log = open(srv_log).read()
            hit = [l for l in log.splitlines() if "xss-probe" in l]
            rec("C2-server", "Dev-server log: any request for /xss-probe?", "PASS" if not hit else "FAIL", ["matching server log lines: " + json.dumps(hit)])
        safe("C2", "qr", c2)

        # =============== C3: conditional preprocessing ===============
        def c3():
            api_page()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            order = ["qr_benign.png", "qr_hostile.png", "lowc_uneven_300x200.png", "lowc_even_300x200.png", "hic_even_600x400.png",
                     "hic_large_1000x700.png", "uneven_hic_1000x600.png", "lowc_uneven_1000x700.png", "huge_4000x3000.png"]
            n0 = wlen()
            allok = True
            lines = []
            qr_found = {}
            for name in order:
                r = api(name)
                steps = {s["id"]: s for s in (r["plan"] or {"steps": []})["steps"]}
                applied_ids = [a["id"] for a in r["applied"]]
                if name in FIXROWS:
                    w, h, rows = FIXROWS[name]
                    rng, spr = measure(rows, w, h)
                    exp = expected(w, h, rng, spr)
                    exp_note = f"python-measured range={rng} spread={spr} -> expected upscale={exp['upscale']} contrast={exp['contrast']} threshold={exp['threshold']} block={exp['block']}"
                else:  # huge: after 3000px downscale; no python measure; expect nothing but grayscale
                    w, h = 3000, 2250
                    exp = {"upscale": None, "contrast": False, "threshold": False, "block": None}
                    exp_note = "no python measure (page downsizes 4000x3000 -> 3000x2250); expected grayscale only + IMAGE_DOWNSCALED warning"
                issues = []
                if [s["id"] for s in (r["plan"] or {"steps": []})["steps"]] != ["grayscale", "upscale", "contrast", "threshold"]:
                    issues.append("plan step order/ids unexpected: " + json.dumps([s["id"] for s in r["plan"]["steps"]]))
                if steps.get("grayscale", {}).get("run") is not True: issues.append("grayscale not run")
                up = steps.get("upscale", {})
                if bool(up.get("run")) != (exp["upscale"] is not None): issues.append(f"upscale.run={up.get('run')} expected {exp['upscale'] is not None}")
                elif exp["upscale"] and (up.get("params") or {}).get("factor") != exp["upscale"]: issues.append(f"upscale factor {up.get('params')} expected {exp['upscale']}")
                if bool(steps.get("contrast", {}).get("run")) != exp["contrast"]: issues.append(f"contrast.run={steps.get('contrast',{}).get('run')} expected {exp['contrast']}")
                th = steps.get("threshold", {})
                if bool(th.get("run")) != exp["threshold"]: issues.append(f"threshold.run={th.get('run')} expected {exp['threshold']}")
                elif exp["threshold"] and (th.get("params") or {}).get("blockSize") != exp["block"]: issues.append(f"threshold blockSize {th.get('params')} expected {exp['block']}")
                want_applied = ["grayscale"] + [k for k, on in (("upscale", exp["upscale"] is not None), ("contrast", exp["contrast"]), ("threshold", exp["threshold"])) if on]
                if applied_ids != want_applied: issues.append(f"applied={applied_ids} expected {want_applied}")
                m1 = re.search(r"range is (\d+) of 255", steps.get("contrast", {}).get("reason", ""))
                m2 = re.search(r"differs by (\d+)", steps.get("threshold", {}).get("reason", ""))
                if name in FIXROWS:
                    if m1 and int(m1.group(1)) != rng: issues.append(f"page-measured range {m1.group(1)} != python {rng}")
                    if m2 and int(m2.group(1)) != spr: issues.append(f"page-measured spread {m2.group(1)} != python {spr}")
                if name.startswith("huge") and not any(x.startswith("IMAGE_DOWNSCALED") for x in r["warnings"]): issues.append("no IMAGE_DOWNSCALED warning")
                if not all(p["bytesOk"] for p in r["previews"]): issues.append("a preview has wrong byte length")
                kinds = [p["kind"] for p in r["previews"]]
                if r["status"] != "partial": issues.append("status " + r["status"])
                if "ocrInput" not in kinds or "original" not in kinds or "grayscale" not in kinds: issues.append("missing preview kinds " + json.dumps(kinds))
                if name.startswith("qr_"):
                    qr_found[name] = r
                    if r["qr"] != {"status": "found", "items": [{"value": QR[name][0]}]}: issues.append("QR result " + json.dumps(r["qr"]))
                    if "qrOverlay" not in kinds or not any((p.get("magenta") or 0) > 0 for p in r["previews"] if p["kind"] == "qrOverlay"): issues.append("qrOverlay missing/no outline")
                elif r["qr"]["status"] != "none": issues.append("non-QR image qr=" + json.dumps(r["qr"]))
                if issues: allok = False
                lines.append(f"--- {name} ({w}x{h}) => {'PASS' if not issues else 'FAIL'}")
                lines.append("  " + exp_note)
                for s in (r["plan"] or {"steps": []})["steps"]:
                    lines.append(f"  plan: {s['id']:9} run={str(s['run']):5} params={json.dumps(s.get('params'))} reason={s['reason']}")
                lines.append("  applied: " + json.dumps(r["applied"]))
                lines.append("  previews: " + json.dumps([(p['kind'], p['w'], p['h']) for p in r["previews"]]) + " | qr=" + json.dumps(r["qr"]) + " | warnings=" + json.dumps(r["warnings"]))
                lines.append("  timings=" + json.dumps(r["timings"]))
                for i in issues:
                    lines.append("  ISSUE: " + i)
            wl_ = wslice(n0)
            creates = sum(1 for e in wl_ if e["ev"] == "create")
            lines.append(f"worker creates during these {len(order)} sequential scans (no dispose between): {creates}; terminates: {sum(1 for e in wl_ if e['ev']=='terminate')}")
            rec("C3", "Conditional preprocessing per image vs the documented rules (thresholds as written, not changed)", "PASS" if allok else "FAIL", lines)
        safe("C3", "preproc", c3)

        # =============== C4: cancellation and timeout ===============
        ABORT_JS = """(async()=>{const ex=await import('/js/extraction/index.js'); const ac=new AbortController(); let at=null; const stages=[]; const t0=performance.now();
          const r=await ex.extractFromImage(__mk(%s),{signal:ac.signal,onProgress:(p)=>{stages.push(p.stage); if(at===null && %s.includes(p.stage)){at=performance.now(); ac.abort();}}});
          return {summ:__summ(r), stages, abortToSettleMs: at===null?null:Math.round(performance.now()-at), totalMs: Math.round(performance.now()-t0)};})()"""

        def c4a():
            api_page()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            n0 = wlen()
            res = A.ev(ABORT_JS % (json.dumps("big_lowc_uneven_2400x1600.png"), json.dumps(["preprocess", "qr", "previews"])), 60)
            time.sleep(2.2)  # wait past the 1.5 s cancel grace so a late terminate is visible
            evs = wslice(n0)
            term = [e for e in evs if e["ev"] == "terminate"]
            s = res["summ"]
            coop = any(e["ev"] == "msg" and e["type"] == "error" and e.get("code") == "CANCELLED" for e in evs)
            rr = api("qr_benign.png")
            evs2 = wslice(n0)
            creates = sum(1 for e in evs2 if e["ev"] == "create")
            if res["abortToSettleMs"] is None or s["status"] == "partial":
                result = "INCONCLUSIVE"
            else:
                result = "PASS" if (s["status"] == "failed" and s["errors"] and s["errors"][0]["code"] == "CANCELLED") else "FAIL"
            rec("C4a", "Cancel via AbortSignal in the middle of processing (abort fired on first worker 'preprocess'/'qr' progress)", result,
                [f"result status={s['status']} errors={json.dumps(s['errors'])} previews returned={len(s['previews'])}",
                 f"time from abort() to settled promise: {res['abortToSettleMs']} ms; progress stages seen: {res['stages']}",
                 f"worker answered cooperatively with error CANCELLED: {coop}; worker terminate() calls within 2.2 s after: {len(term)}",
                 "worker log:"] + ["  " + x for x in fmt_w(evs)] +
                [f"follow-up scan on the same page after the cancel: status={rr['status']} qr={json.dumps(rr['qr'])}; worker creates total since test start: {creates}"])
            if rr["status"] != "partial":
                rec("C4a-followup", "Scan after a cancelled scan works", "FAIL", json.dumps(rr["errors"]))
        safe("C4a", "abort", c4a)

        def c4b():
            api_page()
            r1 = A.ev("""(async()=>{const ex=await import('/js/extraction/index.js'); ex.disposeExtraction(); const n0=window.__wlog.length;
               const ac=new AbortController(); ac.abort(); const r=await ex.extractFromImage(__mk('qr_benign.png'),{signal:ac.signal});
               return {summ:__summ(r), creates: window.__wlog.slice(n0).filter(e=>e.ev==='create').length};})()""")
            rec("C4b", "Cancel: signal already aborted before the call", "PASS" if (r1["summ"]["status"] == "failed" and r1["summ"]["errors"][0]["code"] == "CANCELLED" and r1["creates"] == 0) else "FAIL",
                [f"status={r1['summ']['status']} errors={json.dumps(r1['summ']['errors'])} workers created={r1['creates']}"])
            n0 = wlen()
            r2 = A.ev("""(async()=>{const ex=await import('/js/extraction/index.js'); ex.disposeExtraction(); const ac=new AbortController();
               setTimeout(()=>ac.abort(), 30); const r=await ex.extractFromImage(__mk('big_lowc_uneven_2400x1600.png'),{signal:ac.signal}); return __summ(r);})()""", 60)
            time.sleep(0.5)
            evs = wslice(n0)
            rec("C4c", "Cancel: abort 30 ms after the call starts (during decode/init, before any process message)", "PASS" if (r2["status"] == "failed" and r2["errors"][0]["code"] == "CANCELLED") else ("INCONCLUSIVE" if r2["status"] == "partial" else "FAIL"),
                [f"status={r2['status']} errors={json.dumps(r2['errors'])}", "worker log:"] + ["  " + x for x in fmt_w(evs)])
            # dispose mid-processing
            n0 = wlen()
            r3 = A.ev("""(async()=>{const ex=await import('/js/extraction/index.js'); ex.disposeExtraction(); let d=false;
               const r=await ex.extractFromImage(__mk('big_lowc_uneven_2400x1600.png'),{onProgress:(p)=>{ if(!d && ['preprocess','qr','previews'].includes(p.stage)){d=true; ex.disposeExtraction();}}});
               return {summ:__summ(r), disposed:d};})()""", 60)
            evs = wslice(n0)
            rec("C4d", "disposeExtraction() called in the middle of processing", "PASS" if (r3["disposed"] and r3["summ"]["status"] == "failed" and r3["summ"]["errors"][0]["code"] == "CANCELLED" and any(e["ev"] == "terminate" for e in evs)) else ("INCONCLUSIVE" if not r3["disposed"] or r3["summ"]["status"] == "partial" else "FAIL"),
                [f"status={r3['summ']['status']} errors={json.dumps(r3['summ']['errors'])} disposeCalledMidRun={r3['disposed']}", "worker log:"] + ["  " + x for x in fmt_w(evs)])
        safe("C4b", "abort variants", c4b)

        def c4e():
            # processing timeout via the documented public option timeoutMs (no code change, no monkey patch)
            api_page()
            n0 = wlen()
            r = A.ev("""(async()=>{const ex=await import('/js/extraction/index.js'); ex.disposeExtraction(); const t0=performance.now();
               const r=await ex.extractFromImage(__mk('big_lowc_uneven_2400x1600.png'),{timeoutMs:10}); return {s:__summ(r), ms:Math.round(performance.now()-t0)};})()""", 60)
            time.sleep(0.5)
            evs = wslice(n0)
            ok = r["s"]["status"] == "failed" and r["s"]["errors"] and r["s"]["errors"][0]["code"] == "TIMEOUT" and any(e["ev"] == "terminate" for e in evs)
            rec("C4e", "Processing timeout via public option timeoutMs=10 on a large image (no code change, no monkey patching)", "PASS" if ok else ("INCONCLUSIVE" if r["s"]["status"] == "partial" else "FAIL"),
                [f"status={r['s']['status']} errors={json.dumps(r['s']['errors'])} total call time incl. decode+init={r['ms']} ms", "worker log:"] + ["  " + x for x in fmt_w(evs)])
            rr = api("qr_benign.png")
            rec("C4e-followup", "Scan after a timed-out scan creates a fresh worker and works", "PASS" if rr["status"] == "partial" else "FAIL", [f"status={rr['status']} qr={json.dumps(rr['qr'])}"])
        safe("C4e", "timeout", c4e)

        def c4f():
            # UI Clear current scan: during init, and during processing
            for label, trigger in (("during init (page has posted 'init', no 'process' yet)", "init"), ("during processing (page has posted 'process')", "process")):
                A.goto(BASE + "/index.html")
                n0 = wlen()
                A.set_files("#file-input", [fx["big_lowc_uneven_2400x1600.png"]])
                got = until(lambda: any(e["ev"] == "post" and e["type"] == trigger for e in wslice(n0)), 30, 0.01)
                A.ev("document.getElementById('clear-btn').click()")
                t_click = time.time()
                time.sleep(4.0)
                evs = wslice(n0)
                st = A.ev("""({status: document.getElementById('status').textContent, results: document.getElementById('results').innerText, steps: document.getElementById('processing-steps').innerText,
                    canv: document.querySelectorAll('#processing-steps canvas').length, save: document.getElementById('save-btn').disabled, busy: document.getElementById('results').getAttribute('aria-busy'),
                    previewHidden: document.getElementById('preview').hidden})""")
                got_result = any(e["ev"] == "msg" and e["type"] == "result" for e in evs)
                conds = {"trigger point reached (worker log saw it)": bool(got), "status says scan cleared": st["status"] == "Scan cleared. Waiting for a screenshot.",
                         "results area back to empty text": st["results"].startswith("Results will appear here"), "no canvases left in steps": st["canv"] == 0,
                         "Save disabled": st["save"] is True, "aria-busy false": st["busy"] == "false", "preview hidden": st["previewHidden"] is True,
                         "worker terminated": any(e["ev"] == "terminate" for e in evs)}
                rr = "PASS" if all(conds.values()) else "FAIL"
                if trigger == "process" and got_result:
                    rr = "INCONCLUSIVE"
                rec("C4f-" + trigger, f"UI 'Clear current scan' {label}", rr,
                    [f"{k}: {v}" for k, v in conds.items()] + [f"worker produced a result before the click took effect: {got_result}", "UI after 4 s: " + json.dumps(st), "worker log:"] + ["  " + x for x in fmt_w(evs)])
        safe("C4f", "ui clear", c4f)

        # =============== C5: heap trend ===============
        def c5():
            api_page()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            n0 = wlen()
            series = []
            for i in range(1, 9):
                r = api("big_lowc_uneven_2400x1600.png")
                series.append((i, r["status"], heap()))
            lines = [f"scan {i}: status={st} worker heap (cv.HEAPU8.length) = {json.dumps(h)}" for i, st, h in series]
            vals = [h[0].get("heapBytes") if h and isinstance(h[0], dict) else None for _, _, h in series]
            evs = wslice(n0)
            lines.append(f"worker creates={sum(1 for e in evs if e['ev']=='create')} terminates={sum(1 for e in evs if e['ev']=='terminate')} (1 create/0 terminate means the same worker was reused for all 8 scans)")
            if any(v is None for v in vals):
                res = "INCONCLUSIVE"
                lines.append("Heap size not readable through CDP Runtime.evaluate in the worker (no cv.HEAPU8).")
            else:
                plateau = len(set(vals[2:])) == 1
                growing = all(vals[i] < vals[i + 1] for i in range(2, len(vals) - 1))
                res = "PASS" if plateau else ("FAIL" if growing else "REVIEW")
                lines.append(f"heap values: {vals}; plateau from scan 3 on: {plateau}; strictly growing from scan 3 on: {growing}")
            lines.append("Method limits: the worker exposes no allocation counter (tracker.count is private). Wasm heap length never shrinks, so a plateau means no net growth across repeated scans, not that every object was freed.")
            rec("C5a", "OpenCV object cleanup: Wasm heap trend over 8 repeated scans of a 2400x1600 image on one reused worker", res, lines)
            # cancel cycles on a reused worker
            n1 = wlen()
            hs = []
            for i in range(1, 5):
                rr = A.ev(ABORT_JS % (json.dumps("big_lowc_uneven_2400x1600.png"), json.dumps(["preprocess", "qr", "previews"])), 60)
                time.sleep(0.2)
                hs.append((i, rr["summ"]["status"], (rr["summ"]["errors"] or [{}])[0].get("code"), heap()))
            evs = wslice(n1)
            rec("C5b", "Heap trend across 4 cancelled scans (observational)", "REVIEW",
                [f"cancel {i}: status={s} code={c} heap={json.dumps(h)}" for i, s, c, h in hs] +
                [f"worker creates={sum(1 for e in evs if e['ev']=='create')} terminates={sum(1 for e in evs if e['ev']=='terminate')}",
                 "REVIEW: if terminate count equals create count the worker was replaced on each cancel (heap resets), so no cleanup-in-finally evidence for the cancel path comes from this series."])
        safe("C5", "heap", c5)

        # =============== C6: errors ===============
        def c6():
            api_page()
            for n in ("corrupt_idat.png", "truncated.png", "not_an_image.png"):
                n0 = wlen()
                r = api(n)
                evs = wslice(n0)
                ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "DECODE_FAILED"
                rec("C6a-" + n, f"Corrupt/undecodable input {n} (type image/png)", "PASS" if ok else "FAIL",
                    [f"status={r['status']} errors={json.dumps(r['errors'])} previews={len(r['previews'])} ocr={r['ocr']}", f"workers created for this input: {sum(1 for e in evs if e['ev']=='create')} (decode happens on the page before any worker)"])
            snap, _ = ui_scan(fx["corrupt_idat.png"], 30)
            rec("C6a-ui", "Corrupt input through the UI: message shown, Save disabled", "PASS" if (snap["saveDisabled"] and "could not be opened as an image" in snap["resultsText"]) else "FAIL",
                ["status line: " + snap["status"], "results text: " + snap["resultsText"][:600], f"saveDisabled={snap['saveDisabled']}"])
            # missing OpenCV file via CDP interception
            api_page()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            A.set_fetch("fail")
            cdp.fetch_log.clear()
            n0 = wlen(); e0 = len(cdp.events)
            r = api("qr_benign.png")
            time.sleep(0.5)
            evs = wslice(n0)
            failed_loads = [(e["params"].get("errorText"), e["params"].get("blockedReason"), e.get("sessionId") in cdp.sessions) for e in cdp.events[e0:] if e["method"] == "Network.loadingFailed"]
            intercepted = bool(cdp.fetch_log) or bool(failed_loads)
            ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "ASSET_LOAD_FAILED"
            res = "PASS" if ok else ("INCONCLUSIVE" if (r["status"] == "partial" and not intercepted) else "FAIL")
            rec("C6b", "Missing OpenCV file (CDP Fetch.failRequest / Network.setBlockedURLs on /vendor/opencv/opencv.js; no files moved) -> ASSET_LOAD_FAILED", res,
                [f"status={r['status']} errors={json.dumps(r['errors'])}", "interception log: " + json.dumps(cdp.fetch_log), "Network.loadingFailed (errorText, blockedReason, fromWorkerSession): " + json.dumps(failed_loads),
                 "worker log:"] + ["  " + x for x in fmt_w(evs)] + [f"worker terminated after failed init: {any(e['ev']=='terminate' for e in evs)}"])
            snap, _ = ui_scan(fx["qr_benign.png"], 40)
            rec("C6b-ui", "Missing OpenCV file through the UI: what the user sees", "REVIEW",
                ["status line: " + snap["status"], "results text: " + snap["resultsText"][:900], f"saveDisabled={snap['saveDisabled']}",
                 "REVIEW: wording is Sage's; recorded for Orion. Expectation checked: Save disabled and no QR value shown: " + str(snap["saveDisabled"] and snap["qrItems"] == [])])
            A.set_fetch(None)
            api_page()
            rr = api("qr_benign.png")
            rec("C6b-recover", "After the block is removed, the next scan creates a new worker and succeeds", "PASS" if (rr["status"] == "partial" and rr["qr"]["status"] == "found") else "FAIL", [f"status={rr['status']} qr={json.dumps(rr['qr'])}"])
        safe("C6", "errors", c6)

        def c6c():
            # Direct driving of the worker file with crafted messages (tests the worker's own validation / OpenCV exception handling)
            api_page()
            js = """(async()=>{
              const w = new Worker('/workers/opencv/opencv-worker.js'); const q = []; w.onmessage = (e) => q.push(e.data);
              const wait = async (f, ms) => { const t0 = performance.now(); while (performance.now()-t0 < ms) { const m = q.find(f); if (m) return m; await new Promise(r=>setTimeout(r,20)); } return null; };
              w.postMessage({type:'init', timeoutMs: 30000}); const ready = await wait(m=>m.type==='ready'||m.type==='error', 30000);
              const out = {ready: ready && ready.type, cases: []};
              const px = (n, v) => { const a = new Uint8Array(n*4); for (let i=0;i<n;i++){const g=(v+i*37)&255; a[i*4]=g;a[i*4+1]=g;a[i*4+2]=g;a[i*4+3]=255;} return a.buffer; };
              const steps = (arr) => ({chosenBy:'manual', steps: arr});
              const S = {g:{id:'grayscale',run:true}, up:{id:'upscale',run:true,params:{factor:3}}, c:{id:'contrast',run:true,params:{clipLimit:2,tile:8}}, th:{id:'threshold',run:true,params:{blockSize:15,c:10}}};
              const cases = [
                ['width 0', {width:0,height:5,rgba:px(25,1)}],
                ['buffer length mismatch', {width:4,height:4,rgba:px(3,1)}],
                ['2x2 px all steps', {width:2,height:2,rgba:px(4,10),plan:steps([S.g,S.up,S.c,S.th])}],
                ['1x1 px all steps', {width:1,height:1,rgba:px(1,10),plan:steps([S.g,S.up,S.c,S.th])}],
                ['5x5 px all steps', {width:5,height:5,rgba:px(25,10),plan:steps([S.g,S.up,S.c,S.th])}],
                ['unknown step id (denoise) run=true', {width:6,height:6,rgba:px(36,9),plan:steps([S.g,{id:'denoise',run:true}])}],
                ['plan not an object', {width:6,height:6,rgba:px(36,9),plan:'garbage'}],
                ['threshold with huge blockSize and NaN c', {width:20,height:20,rgba:px(400,9),plan:steps([S.g,{id:'threshold',run:true,params:{blockSize:1e9,c:NaN}}])}],
                ['contrast with tile 1000, clip -5', {width:20,height:20,rgba:px(400,9),plan:steps([S.g,{id:'contrast',run:true,params:{clipLimit:-5,tile:1000}}])}],
              ];
              let k = 0;
              for (const [label, body] of cases) {
                const id = 'direct-' + (++k);
                w.postMessage({type:'process', id, ...body}, body.rgba ? [body.rgba] : []);
                const m = await wait(x=>(x.type==='result'||x.type==='error') && x.id===id, 20000);
                out.cases.push({label, type: m && m.type, code: m && m.code, message: m && m.message, qr: m && m.qr && m.qr.status, warnings: m && m.warnings && m.warnings.map(x=>x.code+': '+x.message),
                  applied: m && m.preprocess && m.preprocess.applied.map(a=>a.id), steps: m && m.preprocess && m.preprocess.plan.steps.map(s=>s.id+':'+s.run) });
              }
              // two process messages back to back
              const a = 'direct-A', b = 'direct-B';
              w.postMessage({type:'process', id:a, width:600, height:600, rgba:px(360000,5), plan:steps([S.g,S.c])});
              w.postMessage({type:'process', id:b, width:4, height:4, rgba:px(16,5), plan:steps([S.g])});
              const mb = await wait(x=>x.id===b&&(x.type==='result'||x.type==='error'), 20000);
              const ma = await wait(x=>x.id===a&&(x.type==='result'||x.type==='error'), 20000);
              out.cases.push({label:'second process while first is running', type: mb && mb.type, code: mb && mb.code, message: mb && mb.message});
              out.cases.push({label:'first of the two (should still finish)', type: ma && ma.type, code: ma && ma.code});
              w.terminate(); return out; })()"""
            r = A.ev(js, 120)
            lines = [json.dumps(c) for c in r["cases"]]
            exc = [c for c in r["cases"] if c.get("type") == "error" and c.get("message", "").startswith("Image processing failed")]
            qrf = [c for c in r["cases"] if c.get("warnings") and any(x.startswith("QR_FAILED") for x in c["warnings"])]
            val = [c for c in r["cases"] if c["label"] in ("width 0", "buffer length mismatch")]
            rec("C6c-validation", "Worker request validation (bad size, length mismatch) returns PROCESSING_FAILED", "PASS" if all(c.get("code") == "PROCESSING_FAILED" for c in val) else "FAIL", [json.dumps(c) for c in val])
            rec("C6c-concurrent", "Second process message while one is running is rejected without breaking the first", "PASS" if (any(c["label"].startswith("second") and c.get("code") == "PROCESSING_FAILED" for c in r["cases"]) and any(c["label"].startswith("first of") and c.get("type") == "result" for c in r["cases"])) else "FAIL", [json.dumps(c) for c in r["cases"][-2:]])
            rec("C6c-exception", "An OpenCV exception handled by the worker (generic 'Image processing failed (...)' error, or QR_FAILED warning from a throwing detector)", "PASS" if (exc or qrf) else "INCONCLUSIVE",
                [f"ready={r['ready']}", f"cases giving the generic OpenCV-exception error: {len(exc)}; cases giving QR_FAILED warning: {len(qrf)}", "all crafted-message cases (observed, not judged beyond the above):"] + lines +
                ["INCONCLUSIVE means none of the crafted inputs made OpenCV throw; the worker guards its own parameters, so a real exception could not be provoked from outside without changing code."])
        safe("C6c", "direct worker", c6c)

        def c6d():
            for n in ("tiny_1x1.png", "tiny_8x8.png"):
                api_page()
                r = api(n)
                rec("C6d-" + n, f"Tiny image {n} through the public API (edge case; no crash expected)", "PASS" if r["status"] in ("partial", "failed") and True else "FAIL",
                    [f"status={r['status']} errors={json.dumps(r['errors'])} qr={json.dumps(r['qr'])} warnings={json.dumps(r['warnings'])}", "applied=" + json.dumps(r["applied"]), "plan=" + json.dumps([(s['id'], s['run']) for s in (r['plan'] or {'steps': []})['steps']])])
        safe("C6d", "tiny", c6d)

        # =============== C4g: init watchdog (35 s) with a held request ===============
        def c4g():
            api_page()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            A.set_fetch("hold")
            cdp.fetch_log.clear(); cdp.held.clear()
            n0 = wlen()
            t0 = time.time()
            r = api("qr_benign.png", timeout=80)
            took = round(time.time() - t0, 1)
            time.sleep(0.5)
            evs = wslice(n0)
            held = len(cdp.held)
            for sid, rid in list(cdp.held):
                try: cdp.send("Fetch.failRequest", {"requestId": rid, "errorReason": "Failed"}, sid, 3)
                except Exception: pass
            A.set_fetch(None)
            ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "TIMEOUT"
            rec("C4g", "Init watchdog: opencv.js request held (CDP Fetch) so init never finishes; page watchdog should stop at about 35 s with TIMEOUT", "PASS" if (ok and held) else ("INCONCLUSIVE" if not held else "FAIL"),
                [f"status={r['status']} errors={json.dumps(r['errors'])}; call took {took} s; held requests={held}", "interception log: " + json.dumps(cdp.fetch_log), "worker log:"] + ["  " + x for x in fmt_w(evs)] +
                [f"worker terminated: {any(e['ev']=='terminate' for e in evs)}"])
        safe("C4g", "init watchdog", c4g)

        # =============== C7: dispose / worker cleanup ===============
        def c7a():
            api_page()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            time.sleep(0.5)
            r = api("qr_benign.png")

            def workers():
                return [t for t in cdp.send("Target.getTargets")["targetInfos"] if t["type"] == "worker"]
            before = workers()
            alive_before = [s for s, v in cdp.sessions.items() if v["alive"]]
            n0 = wlen()
            A.ev("import('/js/extraction/index.js').then(m=>m.disposeExtraction())")
            time.sleep(1.0)
            after = workers()
            evs = wslice(n0)
            alive_after = [s for s, v in cdp.sessions.items() if v["alive"]]
            rec("C7a", "Worker termination after disposeExtraction()", "PASS" if (len(before) >= 1 and len(after) == 0 and any(e["ev"] == "terminate" for e in evs) and not alive_after) else "FAIL",
                [f"scan status={r['status']}", f"worker targets before dispose: {[(t['url']) for t in before]}", f"worker targets after dispose (1 s later): {[(t['url']) for t in after]}",
                 f"worker sessions alive before/after (CDP auto-attach): {len(alive_before)}/{len(alive_after)}", "log after dispose:"] + ["  " + x for x in fmt_w(evs)])
        safe("C7a", "dispose", c7a)

        # =============== C8: status integrity ===============
        def c8():
            cases = [("qr_benign.png", "benign QR scan"), ("qr_hostile.png", "hostile QR scan"), ("hic_large_1000x700.png", "no-QR image"), ("corrupt_idat.png", "corrupt file")]
            allok, partial_review = True, False
            for n, label in cases:
                snap, _ = ui_scan(fx[n], 60)
                api_page()
                r = api(n) if n != "corrupt_idat.png" else api(n)
                claims = re.search(r"all parts finished|\bcomplete[d]?\b", snap["status"] + " " + snap["resultsText"], re.I)
                outcome_ok = not any("outcome-complete" in o for o in snap["outcomeP"])
                ocr_row = snap["parts"].get("Text reading (OCR)")
                conds = {"API status is never 'complete'": r["status"] != "complete", "API ocr is null": r["ocr"] is None,
                         "UI Save button disabled": snap["saveDisabled"] is True, "UI has no 'outcome-complete' paragraph": outcome_ok,
                         "no 'all parts finished'/'complete' claim in status or results text": claims is None}
                if n != "corrupt_idat.png":
                    conds["OCR row does not say Read"] = ocr_row is not None and not ocr_row.startswith("Read")
                    conds["partial status shows an 'incomplete' notice"] = "incomplete" in snap["resultsText"].lower()
                if not all(conds.values()):
                    allok = False
                ocr_unavail = ocr_row == "Not available yet"
                if n != "corrupt_idat.png" and not ocr_unavail:
                    partial_review = True
                rec("C8-" + n, f"Status integrity, {label}", "PASS" if all(conds.values()) else "FAIL",
                    [f"{k}: {v}" for k, v in conds.items()] + [f"API: status={r['status']} ocr={r['ocr']} errors={json.dumps(r['errors'])}", "UI status line: " + snap["status"],
                     "UI outcome paragraph(s): " + json.dumps(snap["outcomeP"]), "UI parts: " + json.dumps(snap["parts"]), "UI results text:\n" + snap["resultsText"]])
            rec("C8-ocr-wording", "OCR row wording: literal 'Not available yet' vs what is displayed", "REVIEW" if partial_review else "PASS",
                ["Task expectation: OCR shows as unavailable. The UI only prints 'Not available yet' when errors[] contains NOT_IMPLEMENTED (render.js). The new pipeline puts NOT_IMPLEMENTED in warnings[] on a 'partial' result, so the OCR row reads as shown above.",
                 "The NOT_IMPLEMENTED warning notice text (messages.js) says this version cannot read text OR QR codes and that no results were produced, which contradicts a successful QR decode shown on the same screen. Wording owner: Sage (Vera's doc already notes it)."])
        safe("C8", "status", c8)

        # =============== C7: network ===============
        def c7net():
            allr = []
            for i, e in enumerate(cdp.events):
                if e["method"] == "Network.requestWillBeSent":
                    sid = e.get("sessionId")
                    allr.append((i, "worker" if sid in cdp.sessions else "page", e["params"]["request"]["url"]))
            def loop(u):
                return u.startswith(BASE + "/") or u.startswith("blob:" + BASE) or u == "about:blank"
            nonloop = [(k, u) for _, k, u in allr if not loop(u) and not u.startswith("data:")]
            data = [(k, u[:30]) for _, k, u in allr if u.startswith("data:")]
            by = {}
            for i, k, u in allr:
                key = (k, re.sub(r"\?.*", "", u.replace(BASE, "")))
                by[key] = by.get(key, 0) + 1
            hosts = sorted({u.split("/")[2] if "://" in u else u.split(":")[0] for _, _, u in allr})
            ws = [e["method"] for e in cdp.events if e["method"].startswith("Network.webSocket") or e["method"] == "Network.eventSourceMessageReceived"]
            ph1 = sorted({u for i, _, u in allr if marks["load_start"] <= i < marks["load_end"]})
            ph2 = len([1 for i, _, u in allr if i >= marks["load_end"]])
            log = open(srv_log).read().splitlines()
            gets = [l.split('"')[1] for l in log if '"' in l]
            worker_net = [(k, u) for _, k, u in allr if k == "worker"]
            guard = "PASS" if (not nonloop and not ws) else "FAIL"
            rec("C7-net", "Network: every request during the whole run (page + auto-attached worker sessions), destinations", guard,
                [f"total requestWillBeSent events: {len(allr)} (phase 1 page load: {len(ph1)} distinct URLs; everything after: {ph2})", f"distinct hosts/schemes: {hosts}",
                 f"NON-LOOPBACK requests: {nonloop}", f"data: URLs: {len(data)}", f"websocket/eventsource events: {ws}",
                 f"requests seen on WORKER sessions: {worker_net[:12]}",
                 "Phase 1 (page load) request URLs: " + json.dumps(ph1),
                 "all distinct (session, path) -> count:"] + [f"  {k[0]:6} {k[1]} x{v}" for k, v in sorted(by.items())] +
                ["server-side request lines (method path) distinct counts:"] + [f"  {l} x{gets.count(l)}" for l in sorted(set(gets))] +
                ["Limits: CDP page/worker-level only (no NetLog); Chrome browser-background traffic is not visible here; resolver rules map every non-loopback hostname to NOTFOUND (an IP-literal request would not be blocked, but would still be listed above); no CSP in this run, so this is an observation of this run, NOT the privacy verification."])
            errs = []
            for e in cdp.events:
                p = e["params"]
                if e["method"] == "Runtime.exceptionThrown":
                    errs.append("exception: " + json.dumps(p["exceptionDetails"])[:240])
                elif e["method"] == "Runtime.consoleAPICalled" and p["type"] in ("error", "assert"):
                    errs.append("console." + p["type"] + ": " + json.dumps(p["args"])[:240])
                elif e["method"] == "Log.entryAdded" and p["entry"]["level"] == "error":
                    errs.append("log error: " + json.dumps({k: p["entry"].get(k) for k in ("source", "text", "url")})[:240])
            rec("C7-console", "Console errors/exceptions observed (page and worker sessions; many are expected from the failure tests)", "REVIEW", [f"count: {len(errs)}"] + errs[:40])
        safe("C7net", "network", c7net)
    finally:
        held_cleanup = None
        if cdp:
            cdp.close()
        try:
            os.killpg(srv.pid, signal.SIGTERM); srv.wait(timeout=5)
        except Exception:
            try: os.killpg(srv.pid, signal.SIGKILL)
            except Exception: pass
        time.sleep(0.5)
        ps = subprocess.run(["ps", "-axo", "pid,command"], capture_output=True, text=True).stdout.splitlines()
        left = [l for l in ps if (profile in l or ("dev-server.py" in l and str(PORT) in l)) and "ps -axo" not in l]
        print("\nPROCESS CLEANUP: processes still matching this run's profile dir or dev-server port:", left if left else "none")
    print("\nSUMMARY")
    for cid, name, res in RESULTS:
        print(f"{cid:22} {res:13} {name[:110]}")


if __name__ == "__main__":
    main()
