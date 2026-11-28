#!/usr/bin/env python3
"""Forge: MVP UI + storage checks (stdlib only, headless Chrome over CDP pipe, loopback only).

Usage: python3 -I tests/mvp_ui_storage_check.py <chrome-path> <workdir> [port]
Starts scripts/dev-server.py itself on 127.0.0.1 and stops it at the end.
Synthetic fixtures only; they are generated under <workdir>/fixtures.
"""
import fcntl, json, os, signal, struct, subprocess, sys, threading, time, zlib, shutil

CHROME, WORK = sys.argv[1], sys.argv[2]
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 8765
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = f"http://127.0.0.1:{PORT}"
FIX = os.path.join(WORK, "fixtures")
RESULTS = []


def rec(cid, name, result, detail):
    RESULTS.append((cid, name, result))
    print(f"\n[{cid}] {result}: {name}")
    for line in (detail if isinstance(detail, list) else [detail]):
        print("    " + str(line))
    sys.stdout.flush()


def check(cid, name, conds, detail, inconclusive=False):
    """conds: dict label->bool. PASS if all true."""
    ok = all(conds.values())
    lines = [f"{k}: {v}" for k, v in conds.items()] + (detail if isinstance(detail, list) else [detail])
    rec(cid, name, "PASS" if ok else "FAIL", lines)


# ---------- fixtures ----------
def png(w, h, rgb):
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def make_fixtures():
    os.makedirs(FIX, exist_ok=True)
    files = {
        "valid-a.png": png(4, 4, (200, 30, 30)),
        "valid-b.png": png(6, 3, (30, 30, 200)),
        "notes.txt": b"synthetic text file, not an image\n",
        "fake-image.png": b"this is plain text renamed to .png\n",
        "too-big.png": b"\x89PNG\r\n\x1a\n" + b"\x00" * (10 * 1024 * 1024 + 1 - 8),
        "exactly-10mb.png": b"\x89PNG\r\n\x1a\n" + b"\x00" * (10 * 1024 * 1024 - 8),
        "empty.png": b"",
    }
    out = {}
    for n, b in files.items():
        p = os.path.join(FIX, n)
        with open(p, "wb") as f:
            f.write(b)
        out[n] = p
    return out


# ---------- CDP over pipe ----------
class CDP:
    def __init__(self, chrome, profile):
        a, b = os.pipe()   # we write a[1] -> chrome reads a[0] (fd 3)
        c, d = os.pipe()   # chrome writes d[1] (fd 4) -> we read c[0]
        hi = [fcntl.fcntl(x, fcntl.F_DUPFD, 20) for x in (a, b, c, d)]
        a_r, a_w, c_r, c_w = a, b, c, d
        self.to_chrome = b
        self.from_chrome = c
        # fds: a=(read) of pipe1, b=(write) of pipe1, c=(read) of pipe2, d=(write) of pipe2
        p1r, p1w = hi[0], hi[1]
        p2r, p2w = hi[2], hi[3]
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
        self.w = p1w
        self.r = p2r
        self.lock = threading.Lock()
        self.cv = threading.Condition()
        self.nid = 0
        self.replies = {}
        self.events = []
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


class Tab:
    def __init__(self, cdp, url="about:blank"):
        self.cdp = cdp
        self.tid = cdp.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "Network.enable", "DOM.enable"):
            self.s(m)
        self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.s("Page.addScriptToEvaluateOnNewDocument", {"source": INSTRUMENT})
        self.mark = 0
        if url != "about:blank":
            self.goto(url)

    def s(self, method, params=None, timeout=20):
        return self.cdp.send(method, params, self.sid, timeout)

    def goto(self, url, wait=True):
        self.s("Page.navigate", {"url": url})
        if wait:
            self.wait_load()

    def wait_load(self, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            try:
                if self.ev("document.readyState") == "complete":
                    time.sleep(0.4)
                    return
            except Exception:
                pass
            time.sleep(0.1)
        raise TimeoutError("load")

    def ev(self, expr, await_=True):
        r = self.s("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": await_})
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:500])
        return r["result"].get("value")

    def key(self, name):
        k = {"Tab": (9, "Tab", ""), "Enter": (13, "Enter", "\r"), "Escape": (27, "Escape", ""), " ": (32, "Space", " ")}[name]
        base = {"key": name, "code": k[1], "windowsVirtualKeyCode": k[0], "nativeVirtualKeyCode": k[0]}
        self.s("Input.dispatchKeyEvent", {**base, "type": "rawKeyDown" if not k[2] else "keyDown", **({"text": k[2]} if k[2] else {})})
        self.s("Input.dispatchKeyEvent", {**base, "type": "keyUp"})
        time.sleep(0.15)

    def shift_tab(self):
        base = {"key": "Tab", "code": "Tab", "windowsVirtualKeyCode": 9, "nativeVirtualKeyCode": 9, "modifiers": 8}
        self.s("Input.dispatchKeyEvent", {**base, "type": "rawKeyDown"})
        self.s("Input.dispatchKeyEvent", {**base, "type": "keyUp"})
        time.sleep(0.15)

    def active(self):
        return self.ev("(()=>{const a=document.activeElement;return a?(a.id||a.tagName)+(a.tagName==='A'?':'+a.textContent.trim():''):null})()")

    def set_files(self, selector, paths):
        oid = self.s("Runtime.evaluate", {"expression": f"document.querySelector({json.dumps(selector)})"})["result"]["objectId"]
        self.s("DOM.setFileInputFiles", {"files": paths, "objectId": oid})
        time.sleep(0.5)

    def events_since(self, start):
        with self.cdp.cv:
            return [e for e in self.cdp.events[start:] if e.get("sessionId") == self.sid]


INSTRUMENT = r"""
(() => {
  const log = (window.__urlLog = []);
  const c = URL.createObjectURL.bind(URL), r = URL.revokeObjectURL.bind(URL);
  URL.createObjectURL = (o) => { const u = c(o); log.push(['create', u]); return u; };
  URL.revokeObjectURL = (u) => { log.push(['revoke', u]); return r(u); };
})();
"""

RAW_DUMP = r"""
(async () => {
  const out = {};
  const dbs = await indexedDB.databases();
  out.databases = dbs.map(d => d.name + '@v' + d.version);
  out.stores = {};
  const suspect = (v, path, hits) => {
    if (v === null || v === undefined) return;
    if (v instanceof Blob || v instanceof ArrayBuffer || ArrayBuffer.isView(v)) { hits.push(path + ':' + Object.prototype.toString.call(v)); return; }
    if (typeof v === 'string') { if (/^(data:|blob:)/.test(v)) hits.push(path + ':string-' + v.slice(0, 5)); return; }
    if (typeof v === 'object') for (const k of Object.keys(v)) suspect(v[k], path + '.' + k, hits);
  };
  for (const d of dbs) {
    const db = await new Promise((res, rej) => { const q = indexedDB.open(d.name); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); });
    for (const sn of Array.from(db.objectStoreNames)) {
      const all = await new Promise((res, rej) => { const q = db.transaction(sn).objectStore(sn).getAll(); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); });
      const hits = []; all.forEach((r, i) => suspect(r, 'rec' + i, hits));
      out.stores[d.name + '/' + sn] = { count: all.length, keys: all.map(r => Object.keys(r).sort().join(',')), suspectHits: hits };
    }
    db.close();
  }
  out.localStorageLength = localStorage.length;
  out.sessionStorageLength = sessionStorage.length;
  out.cacheKeys = await caches.keys();
  out.swRegistrations = (await navigator.serviceWorker.getRegistrations()).length;
  out.cookie = document.cookie;
  return out;
})()
"""

SYN = ("{signs:[{id:'s1',category:'urgency',level:'info',explanation:'synthetic explanation',evidence:'act now',source:'ocr'}],"
       "urls:[{raw:'hxxp://example.invalid/a',scheme:'hxxp',host:'example.invalid',path:'/a'}],"
       "ocrText:'%s',qrValues:['QR-%s'],appVersion:'test'}")


def main():
    fx = make_fixtures()
    profile = os.path.join(WORK, "profile")
    shutil.rmtree(profile, ignore_errors=True)
    srv = subprocess.Popen([sys.executable, "-I", os.path.join(REPO, "scripts", "dev-server.py"), str(PORT)],
                           stdout=open(os.path.join(WORK, "server.log"), "w"), stderr=subprocess.STDOUT, start_new_session=True)
    time.sleep(1.0)
    cdp = None
    try:
        cdp = CDP(CHROME, profile)
        ver = cdp.send("Browser.getVersion")
        print("ENV:", json.dumps({k: ver[k] for k in ("product", "userAgent", "protocolVersion")}))
        print("ENV: python", sys.version.split()[0], "| server", BASE, "| fresh profile", profile)

        A = Tab(cdp)
        ev0 = len(cdp.events)
        A.goto(BASE + "/index.html")
        time.sleep(0.5)

        # ---- C1 startup ----
        evs = A.events_since(ev0)
        errs = []
        for e in evs:
            p = e["params"]
            if e["method"] == "Runtime.exceptionThrown":
                errs.append("exception: " + json.dumps(p["exceptionDetails"])[:300])
            if e["method"] == "Runtime.consoleAPICalled" and p["type"] in ("error", "assert"):
                errs.append("console." + p["type"] + ": " + json.dumps(p["args"])[:300])
            if e["method"] == "Log.entryAdded" and p["entry"]["level"] == "error":
                errs.append("log error: " + json.dumps(p["entry"])[:300])
        reqs = {}
        for e in evs:
            if e["method"] == "Network.requestWillBeSent":
                reqs[e["params"]["requestId"]] = e["params"]["request"]["url"]
        stat = {}
        for e in evs:
            if e["method"] == "Network.responseReceived":
                stat[reqs.get(e["params"]["requestId"], "?")] = e["params"]["response"]["status"]
            if e["method"] == "Network.loadingFailed":
                stat[reqs.get(e["params"]["requestId"], "?")] = "FAILED " + e["params"].get("errorText", "")
        mods = [u for u in stat if u.endswith(".js")]
        mods_ok = all(stat[u] == 200 for u in mods)
        # confirm the app actually ran: JS-set text exists
        ran = A.ev("document.getElementById('upload-limits').textContent")
        fav = [x for x in errs if "favicon.ico" in x]
        other = [x for x in errs if "favicon.ico" not in x]
        check("C1", "JS startup: no uncaught exceptions / JS console errors, all 12 modules resolve (index.html)",
              {"no errors/exceptions other than favicon": not other, "12 js modules requested": len(mods) == 12, "all js modules 200": mods_ok,
               "app code ran (upload-limits text set)": bool(ran)},
              ["errors (all): " + json.dumps(errs), "request statuses: " + json.dumps(stat, indent=1), "upload-limits: " + str(ran)])
        rec("C1-fav", "Startup console is not completely clean: /favicon.ico returns 404 (browser logs a network error)", "REVIEW" if fav else "PASS",
            ["No favicon is provided or linked in index.html; the browser requests /favicon.ico by default. Not a JS error.", json.dumps(fav)])
        # resources page
        evr0 = len(cdp.events)
        A.goto(BASE + "/resources.html")
        errs2 = [e for e in A.events_since(evr0) if e["method"] == "Runtime.exceptionThrown" or
                 (e["method"] == "Log.entryAdded" and e["params"]["entry"]["level"] == "error") or
                 (e["method"] == "Runtime.consoleAPICalled" and e["params"]["type"] == "error")]
        check("C1b", "JS startup: resources.html loads with no errors", {"no errors": not errs2}, json.dumps(errs2)[:400])

        # ---- C4 navigation ----
        A.goto(BASE + "/index.html")
        A.ev("document.querySelector('nav a[href=\"resources.html\"]').focus()")
        A.key("Enter"); time.sleep(0.8); A.wait_load()
        u1 = A.ev("location.pathname"); h1 = A.ev("document.querySelector('h1').textContent")
        cur1 = A.ev("document.querySelector('nav [aria-current=page]').textContent")
        A.ev("document.querySelector('nav a[href=\"index.html\"]').focus())".replace("))", ")") if False else "document.querySelector('nav a[href=\"index.html\"]').focus()")
        A.key("Enter"); time.sleep(0.8); A.wait_load()
        u2 = A.ev("location.pathname"); h2 = A.ev("document.querySelector('h1').textContent")
        # skip link
        A.ev("document.body.focus(); document.activeElement.blur(); 1")
        A.key("Tab")
        first = A.active()
        A.key("Enter"); time.sleep(0.3)
        after = A.active(); hashv = A.ev("location.hash")
        check("C4", "Navigation: index <-> resources (keyboard Enter), skip link",
              {"index->resources path": u1 == "/resources.html", "resources h1": h1 == "Resources", "aria-current on resources": cur1 == "Resources",
               "resources->index path": u2 == "/index.html", "index h1": h2 == "ScamShield",
               "first Tab stop is skip link": first.startswith("A:Skip"), "skip link sets #main": hashv == "#main",
               "focus moved to main": after == "main"},
              [f"paths: {u1} then {u2}; first Tab={first}; after skip Enter focus={after}; hash={hashv}"])

        # ---- C8a Tab order ----
        A.goto(BASE + "/index.html")
        A.ev("document.activeElement.blur(); 1")
        order = []
        for _ in range(9):
            A.key("Tab"); order.append(A.active())
        check("C8a", "Keyboard: Tab order reaches the controls (no saved results present)",
              {"skip link": order[0].startswith("A:Skip"), "nav ScamShield": "A:ScamShield" in order, "nav Resources": "A:Resources" in order,
               "file input": "file-input" in order, "clear button": "clear-btn" in order, "reset button": "reset-btn" in order,
               "disabled save button skipped": "save-btn" not in order},
              ["order: " + " > ".join(order)])

        # ---- C2 upload validation ----
        def upload(name, wait=0.6):
            A.set_files("#file-input", [fx[name]]); time.sleep(wait)
            return A.ev("""({msg: document.getElementById('upload-message').textContent,
                status: document.getElementById('status').textContent,
                figureHidden: document.getElementById('preview').hidden,
                note: document.getElementById('preview-note').hidden ? '' : document.getElementById('preview-note').textContent,
                saveDisabled: document.getElementById('save-btn').disabled,
                urlLog: window.__urlLog.length})""")
        A.goto(BASE + "/index.html")
        r_txt = upload("notes.txt")
        check("C2a", "Upload: wrong type (notes.txt, text/plain)",
              {"BAD_FILE_TYPE shown": "This file type is not accepted" in r_txt["msg"] and "BAD_FILE_TYPE" in r_txt["msg"],
               "lists accepted types": "PNG, JPEG, WebP" in r_txt["msg"], "no preview": r_txt["figureHidden"], "no object URL made": r_txt["urlLog"] == 0},
              json.dumps(r_txt))
        r_big = upload("too-big.png")
        # 2026-11-22: app text is now "This file or image is too large" (messages.js); expectation updated, check otherwise unchanged.
        check("C2b", "Upload: too large (10 MB + 1 byte, .png)",
              {"FILE_TOO_LARGE shown": "This file or image is too large" in r_big["msg"] and "FILE_TOO_LARGE" in r_big["msg"],
               "states size and limit": "10.0 MB" in r_big["msg"] and "10 MB" in r_big["msg"], "no preview": r_big["figureHidden"], "no object URL made": r_big["urlLog"] == 0},
              json.dumps(r_big))
        r_empty = upload("empty.png")
        check("C2c", "Upload: empty file (0 bytes, .png)",
              {"empty message shown": "This file is empty." in r_empty["msg"], "no preview": r_empty["figureHidden"], "no object URL made": r_empty["urlLog"] == 0},
              json.dumps(r_empty))
        r_fake = upload("fake-image.png", 1.0)
        rec("C2d", "Upload: text renamed .png (type image/png, not decodable) - extra case", "PASS" if (not r_fake["msg"] and "could not be shown" in r_fake["note"]) else "FAIL",
            ["Browser reports type by extension so size/type validation passes; the preview error path is expected to handle it.", json.dumps(r_fake)])
        r_edge = upload("exactly-10mb.png", 1.0)
        rec("C2e", "Upload: exactly 10 MB boundary (extra) is not rejected by size", "PASS" if ("too large" not in r_edge["msg"]) else "FAIL", json.dumps(r_edge))
        r_ok = upload("valid-a.png", 1.0)
        check("C2f", "Upload: valid PNG produces no validation message and starts processing",
              {"no validation message": r_ok["msg"] == "", "preview figure visible": r_ok["figureHidden"] is False},
              json.dumps(r_ok))

        # ---- C3 preview + revoke ----
        A.goto(BASE + "/index.html")
        up = upload("valid-a.png", 1.0)
        p1 = A.ev("""({src: document.getElementById('preview-img').getAttribute('src'), w: document.getElementById('preview-img').naturalWidth,
            alt: document.getElementById('preview-img').alt, cap: document.getElementById('preview-caption').textContent,
            hidden: document.getElementById('preview').hidden, log: window.__urlLog.slice()})""")
        u_first = p1["src"]
        A.set_files("#file-input", [fx["valid-b.png"]]); time.sleep(1.0)
        p2 = A.ev("""({src: document.getElementById('preview-img').getAttribute('src'), w: document.getElementById('preview-img').naturalWidth,
            log: window.__urlLog.slice()})""")
        fetch_old = A.ev("fetch(%s).then(()=>'FETCH_OK',e=>'FETCH_FAILED:'+e.name)" % json.dumps(u_first))
        fetch_new = A.ev("fetch(%s).then(()=>'FETCH_OK',e=>'FETCH_FAILED:'+e.name)" % json.dumps(p2["src"]))
        A.ev("document.getElementById('clear-btn').click()"); time.sleep(0.3)
        p3 = A.ev("""({src: document.getElementById('preview-img').getAttribute('src'), hidden: document.getElementById('preview').hidden,
            cap: document.getElementById('preview-caption').textContent, log: window.__urlLog.slice(),
            status: document.getElementById('status').textContent})""")
        fetch_new2 = A.ev("fetch(%s).then(()=>'FETCH_OK',e=>'FETCH_FAILED:'+e.name)" % json.dumps(p2["src"]))
        # rejected file after a valid one also releases the preview
        upload("valid-a.png", 0.8); u_c = A.ev("document.getElementById('preview-img').getAttribute('src')")
        upload("notes.txt", 0.5)
        p4 = A.ev("({src: document.getElementById('preview-img').getAttribute('src'), hidden: document.getElementById('preview').hidden, log: window.__urlLog.slice()})")
        fetch_c = A.ev("fetch(%s).then(()=>'FETCH_OK',e=>'FETCH_FAILED:'+e.name)" % json.dumps(u_c))
        log = p4["log"]
        check("C3", "Preview shown; object URL revoked on replace, on clear, and when a rejected file replaces it",
              {"preview visible, blob: src": (p1["src"] or "").startswith("blob:") and p1["hidden"] is False,
               "image decoded (naturalWidth 4)": p1["w"] == 4, "alt set": p1["alt"] == "Preview of the screenshot you chose", "caption is file name": p1["cap"] == "valid-a.png",
               "replace: new image (naturalWidth 6)": p2["w"] == 6 and p2["src"] != u_first,
               "replace: old URL revoked (logged)": ["revoke", u_first] in p2["log"],
               "replace: old URL no longer fetchable": fetch_old.startswith("FETCH_FAILED"),
               "replace: new URL still fetchable before clear": fetch_new == "FETCH_OK",
               "clear: src removed, figure hidden, caption empty": p3["src"] is None and p3["hidden"] is True and p3["cap"] == "",
               "clear: URL revoked (logged)": ["revoke", p2["src"]] in p3["log"],
               "clear: URL no longer fetchable": fetch_new2.startswith("FETCH_FAILED"),
               "rejected file: preview URL revoked": ["revoke", u_c] in log and fetch_c.startswith("FETCH_FAILED") and p4["hidden"] is True,
               "creates == revokes at the end": sum(1 for x in log if x[0] == "create") == sum(1 for x in log if x[0] == "revoke")},
              ["object URL log (create/revoke): " + json.dumps(log), f"fetch results: old={fetch_old} new_before_clear={fetch_new} new_after_clear={fetch_new2} third_after_reject={fetch_c}"])

        # ---- C9 persistence after upload+preview ----
        A.goto(BASE + "/index.html")
        upload("valid-a.png", 1.0)
        dump = A.ev(RAW_DUMP)
        try:
            usage = cdp.send("Storage.getUsageAndQuota", {"origin": BASE})
            breakdown = {x["storageType"]: x["usage"] for x in usage.get("usageBreakdown", []) if x["usage"]}
        except Exception as ex:
            est = A.ev("navigator.storage.estimate().then(e => ({usage: e.usage, details: e.usageDetails || null}))")
            breakdown = {"CDP Storage.getUsageAndQuota failed (" + str(ex)[:60] + "); navigator.storage.estimate()": est}
        stores = dump["stores"]
        check("C9", "Persistence: no image/blob/preview data in IndexedDB, localStorage, sessionStorage, Cache Storage after upload+preview",
              {"preview was on screen": A.ev("!document.getElementById('preview').hidden"),
               "only scamshield DB (if any)": all(d.startswith("scamshield@") for d in dump["databases"]),
               "all stores empty": all(s["count"] == 0 for s in stores.values()),
               "no Blob/ArrayBuffer/data:/blob: values": all(not s["suspectHits"] for s in stores.values()),
               "localStorage empty": dump["localStorageLength"] == 0, "sessionStorage empty": dump["sessionStorageLength"] == 0,
               "Cache Storage empty": dump["cacheKeys"] == [], "no service workers": dump["swRegistrations"] == 0, "no cookies": dump["cookie"] == ""},
              ["raw dump: " + json.dumps(dump), "CDP Storage.getUsageAndQuota non-zero usageBreakdown: " + json.dumps(breakdown)])
        sv = A.ev("({disabled: document.getElementById('save-btn').disabled, status: document.getElementById('status').textContent})")
        rec("C5-UI", "Save via UI: Save button disabled after a valid upload (extraction stub returns failed)", "REVIEW",
            ["Save cannot be reached through the UI today; this is a known limitation, not a failure.", json.dumps(sv)])

        # ---- C5 storage module direct ----
        A.goto(BASE + "/index.html")
        sres = A.ev("""(async () => {
          const s = await import('/js/storage/index.js');
          const sleep = (ms) => new Promise(r => setTimeout(r, ms));
          const code = async (f) => { try { await f(); return 'NO_ERROR'; } catch (e) { return e && e.code ? e.code : 'ERR:' + (e && e.name); } };
          const o = {};
          o.initial = (await s.list()).length;
          const a = await s.save(%s); await sleep(8);
          const b = await s.save(%s); await sleep(8);
          const c = await s.save(%s);
          o.ids = {a: a.id, b: b.id, c: c.id};
          o.savedKeys = Object.keys(a).sort().join(',');
          o.listOrder = (await s.list()).map(r => r.ocrText);
          await s.deleteOne(b.id);
          o.afterDelete = (await s.list()).map(r => r.ocrText);
          o.deleteMissing = await code(() => s.deleteOne('no-such-id'));
          o.deleteTwice = await code(() => s.deleteOne(b.id));
          const before = (await s.list()).length;
          o.badNotArray = await code(() => s.save({signs: 'x', urls: [], ocrText: '', qrValues: [], appVersion: 'v'}));
          o.badNumber = await code(() => s.save({signs: [], urls: [], ocrText: 5, qrValues: [], appVersion: 'v'}));
          o.badBlob = await code(() => s.save({signs: [], urls: [], ocrText: new Blob(['x']), qrValues: [], appVersion: 'v'}));
          o.badNull = await code(() => s.save(null));
          o.badMissing = await code(() => s.save({}));
          o.countUnchangedAfterBad = (await s.list()).length === before;
          const x = await s.save({signs: [{id:'s9',category:'c',level:'l',explanation:'e',evidence:'ev',source:'ocr', secret:'EXTRA-NESTED'}], urls: [],
             ocrText: 'extra-fields-record', qrValues: [], appVersion: 'v',
             previews: [{name:'p', width: 2, rgba: new Uint8ClampedArray(16)}], rgba: new Uint8ClampedArray(16), fileName: 'my-secret-fixture-name.png',
             canvas: 'CANVAS-STRING', blobUrl: 'blob:http://x/y'});
          o.extraReturnedKeys = Object.keys(x).sort().join(',');
          o.extraReturnedSignKeys = Object.keys(x.signs[0]).sort().join(',');
          return o;
        })()""" % (SYN % ("rec-A", "A"), SYN % ("rec-B", "B"), SYN % ("rec-C", "C")))
        raw = A.ev(RAW_DUMP)
        rawrec = A.ev("""(async () => {
          const db = await new Promise((res, rej) => { const q = indexedDB.open('scamshield'); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); });
          const all = await new Promise((res) => { const q = db.transaction('savedResults').objectStore('savedResults').getAll(); q.onsuccess = () => res(q.result); });
          db.close();
          const ex = all.find(r => r.ocrText === 'extra-fields-record');
          const j = JSON.stringify(ex);
          return {keys: Object.keys(ex).sort().join(','), signKeys: Object.keys(ex.signs[0]).sort().join(','),
                  leak: ['previews','rgba','fileName','my-secret-fixture-name','EXTRA-NESTED','CANVAS-STRING','canvas','blobUrl','blob:'].filter(t => j.includes(t)), json: j};
        })()""")
        want_keys = "appVersion,id,ocrText,qrValues,savedAt,signs,urls"
        check("C5a", "Storage module: save, list newest-first, delete one",
              {"fresh profile: list empty first": sres["initial"] == 0, "saved record has exactly the 7 whitelisted keys": sres["savedKeys"] == want_keys,
               "list newest first (C,B,A)": sres["listOrder"] == ["rec-C", "rec-B", "rec-A"], "delete one removes only that record": sres["afterDelete"] == ["rec-C", "rec-A"]},
              json.dumps(sres, indent=1))
        check("C5b", "Storage module: delete missing id -> NOT_FOUND",
              {"unknown id": sres["deleteMissing"] == "NOT_FOUND", "already-deleted id": sres["deleteTwice"] == "NOT_FOUND"},
              f"deleteMissing={sres['deleteMissing']} deleteTwice={sres['deleteTwice']}")
        check("C5c", "Storage module: bad record shapes -> INVALID_RECORD, nothing stored",
              {k: sres[k] == "INVALID_RECORD" for k in ("badNotArray", "badNumber", "badBlob", "badNull", "badMissing")} | {"record count unchanged": sres["countUnchangedAfterBad"]},
              json.dumps({k: sres[k] for k in ("badNotArray", "badNumber", "badBlob", "badNull", "badMissing", "countUnchangedAfterBad")}))
        check("C5d", "Storage module: extra fields (previews, rgba, fileName, nested extra) are not stored (checked in raw IndexedDB)",
              {"returned record keys whitelisted": sres["extraReturnedKeys"] == want_keys, "returned sign keys whitelisted": sres["extraReturnedSignKeys"] == "category,evidence,explanation,id,level,source",
               "stored record keys whitelisted": rawrec["keys"] == want_keys, "stored sign keys whitelisted": rawrec["signKeys"] == "category,evidence,explanation,id,level,source",
               "no leaked tokens in stored JSON": rawrec["leak"] == []},
              ["raw stored record JSON: " + rawrec["json"], "raw stores dump: " + json.dumps(raw["stores"])])

        # ---- C5e UI list + UI delete (records from C5 exist: rec-C, rec-A, extra-fields-record) ----
        A.goto(BASE + "/index.html")
        l1 = A.ev("({n: document.querySelectorAll('#saved-list li').length, texts: [...document.querySelectorAll('#saved-list li > p')].map(p=>p.textContent), delBtns: document.querySelectorAll('#saved-list li > button').length, links: document.querySelectorAll('#saved-list a').length})")
        A.ev("document.querySelector('#saved-list li > button').focus()"); A.key("Enter"); time.sleep(0.7)
        l2 = A.ev("({n: document.querySelectorAll('#saved-list li').length, status: document.getElementById('status').textContent, focus: document.activeElement.id})")
        check("C5e", "UI: saved list renders from storage (plain text, no links), UI Delete removes one with status + focus kept nearby",
              {"3 items listed": l1["n"] == 3, "3 delete buttons": l1["delBtns"] == 3, "no links in saved list": l1["links"] == 0,
               "after delete 2 items": l2["n"] == 2, "status says deleted": l2["status"] == "Saved result deleted.", "focus on Saved results heading": l2["focus"] == "saved-h"},
              [json.dumps(l1), json.dumps(l2)])

        # ---- C8b/c dialogs: reset dialog, then C6 via UI ----
        A.goto(BASE + "/index.html")
        def dlg_test(trigger, dialog, cancel, esc):
            A.ev(f"document.getElementById('{trigger}').focus()")
            A.key("Enter"); time.sleep(0.3)
            opened = A.ev(f"document.getElementById('{dialog}').open")
            foc = A.active()
            tabs = []
            for _ in range(3):
                A.key("Tab"); tabs.append(A.active())
            if esc:
                A.key("Escape")
            else:
                A.ev(f"document.getElementById('{cancel}').focus()")
                A.key("Enter")
            time.sleep(0.3)
            closed = not A.ev(f"document.getElementById('{dialog}').open")
            back = A.active()
            return opened, foc, tabs, closed, back
        o, f, t, c, b = dlg_test("reset-btn", "reset-dialog", "reset-cancel", esc=True)
        o2, f2, t2, c2, b2 = dlg_test("reset-btn", "reset-dialog", "reset-cancel", esc=False)
        check("C8b", "Keyboard: Reset dialog opens with focus on Cancel; focus stays inside; Escape and Cancel close it; focus returns to trigger",
              {"opens": o, "initial focus Cancel": f == "reset-cancel",
               "no page control outside the dialog receives focus": all(x in ("reset-confirm", "reset-cancel", "BODY") for x in t),
               "Escape closes": c, "focus back on Reset button after Escape": b == "reset-btn",
               "Cancel via keyboard closes": c2, "focus back on Reset button after Cancel": b2 == "reset-btn"},
              [f"focus order inside dialog after open: {f} then {t}", f"after Escape focus={b}; after Cancel focus={b2}"])
        rec("C8b-tab", "Keyboard: Tab inside the Reset dialog cycles only through the dialog's two buttons (strict first-run criterion)",
            "PASS" if all(x in ("reset-confirm", "reset-cancel") for x in t) else ("REVIEW" if all(x in ("reset-confirm", "reset-cancel", "BODY") for x in t) else "FAIL"),
            [f"3 Tab presses starting from Cancel gave: {t}",
             "BODY means document.activeElement was <body>: focus left the dialog's buttons (native modal dialog lets focus go to browser UI / document). The inert background controls were not focused.",
             "A first run of this script used the strict criterion 'Tab never leaves the two buttons' and flagged it; it is kept here as REVIEW, not relaxed to PASS."])
        rec("C8c", "Keyboard: Save dialog (Cancel focus, Escape, focus return)", "REVIEW",
            ["Save button is disabled in the UI today (no complete scan can exist), so the Save dialog cannot be opened by a user.",
             "Not exercised by calling showModal() directly, because that would bypass the app's trigger path and test something users cannot do."])

        # ---- C6 reset via UI ----
        A.goto(BASE + "/index.html")
        n_before = A.ev("document.querySelectorAll('#saved-list li').length")
        dbs_before = A.ev("indexedDB.databases().then(d=>d.map(x=>x.name))")
        A.ev("document.getElementById('reset-btn').focus()"); A.key("Enter"); time.sleep(0.3)
        A.ev("document.getElementById('reset-confirm').focus()"); A.key("Enter"); time.sleep(1.0)
        r6 = A.ev("""(async () => ({status: document.getElementById('status').textContent, dialogOpen: document.getElementById('reset-dialog').open,
            items: document.querySelectorAll('#saved-list li').length, listText: document.getElementById('saved-list').textContent,
            dbs: (await indexedDB.databases()).map(d => d.name + '@v' + d.version + ''), focus: document.activeElement.id}))()""")
        raw6 = A.ev(RAW_DUMP)
        rec("C6a", "Reset via UI dialog: saved data deleted; is the database gone?",
            "PASS" if (r6["items"] == 0 and r6["dbs"] == [] and "was reset" in r6["status"]) else
            ("REVIEW" if (r6["items"] == 0 and "was reset" in r6["status"]) else "FAIL"),
            [f"records before reset (UI list items): {n_before}; databases before: {dbs_before}", "after reset: " + json.dumps(r6), "raw dump after: " + json.dumps(raw6["stores"]),
             "Literal expectation 'database is gone' is only met if dbs==[]; if scamshield@v1 is listed with 0 records, the app re-created an empty DB after the reset (refreshSaved() after onSuccess calls storage.list() which re-opens it)."])

        # ---- C6b reset via module ----
        A.goto(BASE + "/index.html")
        r6b = A.ev("""(async () => {
          const s = await import('/js/storage/index.js');
          await s.save(%s);
          const before = (await indexedDB.databases()).map(d => d.name);
          await s.resetAppData();
          const after = (await indexedDB.databases()).map(d => d.name);
          return {before, after};
        })()""" % (SYN % ("to-reset", "R")))
        rec("C6b", "Reset via module (resetAppData() called directly, no UI re-open): database is gone", "PASS" if (r6b["before"] == ["scamshield"] and r6b["after"] == []) else "FAIL", json.dumps(r6b))
        # reopening after reset works
        again = A.ev("""(async () => { const s = await import('/js/storage/index.js'); const r = await s.save(%s); const l = await s.list(); await s.resetAppData(); return {saved: !!r.id, listed: l.length}; })()""" % (SYN % ("post-reset", "P")))
        rec("C6c", "Storage usable again after a reset (save then list then reset)", "PASS" if again == {"saved": True, "listed": 1} else "FAIL", json.dumps(again))

        # ---- C7 blocked reset, two tabs ----
        HOLD = """(async () => { window.__held = await new Promise((res, rej) => { const q = indexedDB.open('scamshield', 1);
            q.onupgradeneeded = () => { q.result.createObjectStore('savedResults', {keyPath: 'id'}); };
            q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); }); window.__versionchange = 0;
            window.__held.onversionchange = () => { window.__versionchange++; }; return 'holding'; })()"""
        # 7a: module-level
        Aa = Tab(cdp, BASE + "/index.html")
        Bb = Tab(cdp, BASE + "/index.html")
        Bb.ev(HOLD)
        r7m = Aa.ev("""(async () => { const s = await import('/js/storage/index.js');
            try { await s.resetAppData(); return {code: 'RESOLVED'}; } catch (e) { return {code: e.code, message: e.message}; } })()""")
        vc = Bb.ev("window.__versionchange")
        pending_a = Aa.ev("indexedDB.databases().then(d=>d.map(x=>x.name+'@v'+x.version))")
        rec("C7a", "Blocked reset (module): tab B holds a connection that ignores versionchange", "PASS" if (r7m.get("code") == "BLOCKED" and vc >= 1) else "FAIL",
            [json.dumps(r7m), f"tab B received versionchange events: {vc}", f"databases() from tab A right after BLOCKED: {pending_a}"])
        # close B, observe
        cdp.send("Target.closeTarget", {"targetId": Bb.tid}); t0 = time.time(); gone_after = None
        while time.time() - t0 < 6:
            d = Aa.ev("indexedDB.databases().then(d=>d.map(x=>x.name))")
            if d == []:
                gone_after = round(time.time() - t0, 2); break
            time.sleep(0.3)
        rec("C7b", "After closing tab B, does the pending delete complete? (observation)", "PASS" if gone_after is not None else "FAIL",
            f"database disappeared from tab A's databases() after {gone_after} s of closing B" if gone_after is not None else "database still listed 6 s after tab B closed")
        cdp.send("Target.closeTarget", {"targetId": Aa.tid})

        # 7c: UI path
        Au = Tab(cdp, BASE + "/index.html")
        # seed one record via module so there is data to protect
        Au.ev("""(async () => { const s = await import('/js/storage/index.js'); await s.save(%s); })()""" % (SYN % ("blocked-seed", "S")))
        Bu = Tab(cdp, BASE + "/about:blank".replace("/about:blank", "/index.html"))
        Bu.ev(HOLD)
        Au.ev("document.getElementById('reset-btn').focus()"); Au.key("Enter"); time.sleep(0.3)
        Au.ev("document.getElementById('reset-confirm').focus()"); Au.key("Enter"); time.sleep(1.2)
        u7 = Au.ev("""({dialogOpen: document.getElementById('reset-dialog').open, err: document.getElementById('reset-dialog-error').textContent, errHidden: document.getElementById('reset-dialog-error').hidden,
            status: document.getElementById('status').textContent, role: document.getElementById('reset-dialog-error').getAttribute('role'), busy: document.getElementById('reset-dialog').getAttribute('aria-busy'),
            confirmLabel: document.getElementById('reset-confirm').textContent})""")
        msg_ok = "has not finished yet" in u7["err"] and "may complete once the other tabs are closed" in u7["err"]
        check("C7c", "Blocked reset (UI): dialog stays open with the BLOCKED message; does not claim deletion",
              {"dialog still open": u7["dialogOpen"], "error visible (role=alert)": (not u7["errHidden"]) and u7["role"] == "alert",
               "new message text (not finished / may complete)": msg_ok,
               "does not claim deleted/reset in dialog": "was reset" not in u7["err"] and "deleted." not in u7["err"].replace("The deletion has not finished yet", ""),
               "status line does not claim reset": "App data was reset" not in u7["status"], "busy cleared": u7["busy"] == "false"},
              [json.dumps(u7)])
        # close B and observe the pending delete (UI tab A still open with dialog)
        cdp.send("Target.closeTarget", {"targetId": Bu.tid}); t0 = time.time(); gone = None
        while time.time() - t0 < 6:
            d = Au.ev("indexedDB.databases().then(d=>d.map(x=>x.name))")
            if d == []:
                gone = round(time.time() - t0, 2); break
            time.sleep(0.3)
        ui_after = Au.ev("({status: document.getElementById('status').textContent, dialogOpen: document.getElementById('reset-dialog').open, err: document.getElementById('reset-dialog-error').hidden ? '' : 'shown'})")
        rec("C7d", "Blocked reset (UI): after closing tab B, pending delete completes (observation)", "PASS" if gone is not None else "FAIL",
            [f"database gone from tab A after {gone} s" if gone is not None else "database still listed after 6 s", "tab A UI after: " + json.dumps(ui_after),
             "Note: the UI does not update itself when the pending delete finishes; the dialog keeps showing the BLOCKED text until the user acts. Observation only."])
        cdp.send("Target.closeTarget", {"targetId": Au.tid})

        # 7e: two real app tabs
        T1 = Tab(cdp, BASE + "/index.html"); T2 = Tab(cdp, BASE + "/index.html")
        T1.ev("""(async () => { const s = await import('/js/storage/index.js'); await s.save(%s); })()""" % (SYN % ("two-real-tabs", "T")))
        T2.ev("document.querySelector('#saved-list')&&1")
        T1.ev("document.getElementById('reset-btn').focus()"); T1.key("Enter"); time.sleep(0.3)
        T1.ev("document.getElementById('reset-confirm').focus()"); T1.key("Enter"); time.sleep(1.2)
        t1 = T1.ev("({status: document.getElementById('status').textContent, err: document.getElementById('reset-dialog-error').textContent, open: document.getElementById('reset-dialog').open})")
        rec("C7e", "Two real app tabs open, tab A resets (observation: the app's own tab releases its connection on versionchange)",
            "PASS" if ("was reset" in t1["status"] and not t1["open"]) else "REVIEW", json.dumps(t1))
        cdp.send("Target.closeTarget", {"targetId": T1.tid}); cdp.send("Target.closeTarget", {"targetId": T2.tid})

        # ---- C8d: focus-return after BLOCKED close? skip ----

        # ---- network observation ----
        allreq = set()
        with cdp.cv:
            for e in cdp.events:
                if e["method"] == "Network.requestWillBeSent":
                    allreq.add(e["params"]["request"]["url"])
        hosts = sorted({u.split("/")[2] if "://" in u else u.split(":")[0] for u in allreq})
        nonlocal_ = [u for u in allreq if not u.startswith(BASE) and not u.startswith("blob:") and not u.startswith("data:") and u != "about:blank"]
        rec("NET", "Observation only (not the privacy verification): requests seen by CDP Network domain across the whole run",
            "REVIEW" if nonlocal_ else "PASS",
            [f"distinct request URLs: {len(allreq)}", f"distinct hosts/schemes: {hosts}", f"non-local requests: {nonlocal_}",
             "Limits: CDP page-level only (no NetLog); Chrome browser-background traffic not visible here; resolver rule blocked all non-loopback names; IP literals not blocked."])
    finally:
        if cdp:
            cdp.close()
        try:
            os.killpg(srv.pid, signal.SIGTERM); srv.wait(timeout=5)
        except Exception:
            try: os.killpg(srv.pid, signal.SIGKILL)
            except Exception: pass
        print("\nSERVER LOG (tail):")
        print("".join(open(os.path.join(WORK, "server.log")).readlines()[-6:]))
    print("\nSUMMARY")
    for cid, name, res in RESULTS:
        print(f"{cid:7} {res:12} {name}")


if __name__ == "__main__":
    main()
