#!/usr/bin/env python3
"""Forge: Tier 1 verification batch (NO CSP, loopback only). Standard library only, headless Chrome over a CDP pipe.

Usage:  python3 -I tests/tier1_verification.py <chrome-path> <workdir> [port]            (the batch, run ONCE)
        python3 -I tests/tier1_verification.py <chrome-path> <workdir> [port] --preflight (no tests: JS syntax + worker-substitution handshake only)

Plan: docs/status/2026-11-22-verification-plan-consolidated.md (Tier 1). Starts scripts/dev-server.py itself on 127.0.0.1.
This is NOT a CSP test and NOT the privacy verification: the dev server sends no security headers.
Synthetic fixtures only. tests/opencv_local_smoke.py and tests/mvp_ui_storage_check.py are NOT modified;
T1-B01 runs tests/mvp_ui_storage_check.py unchanged as a subprocess.

Criteria decided BEFORE the run (interpretations the plan left open are marked "decided before run"):
- T1-C14 warnings cap: counted on worker-supplied warnings (code SUBWARN); the page adds its own NOT_IMPLEMENTED/IMAGE_DOWNSCALED. Total also recorded.
- T1-C15 stall = largest gap between 50 ms interval ticks during the whole call (raw, not baseline-corrected) must be < 2000 ms.
- T1-A08 process trigger: click 'Clear current scan' synchronously in the first worker 'progress' message that carries a run id.
- T1-C05 overall: INCONCLUSIVE unless at least one mismatched file was accepted by the browser decoder (guard actually exercised).
- T1-C20: recovery is done in the SAME page (no reload) after the hostile case.
- T1-NEW5 (addition to the plan): PASS if the three step-id lists are equal; REVIEW if only render.js has extra labels;
  FAIL if a step id of index.js/opencv-worker.js has no render.js label or index.js and opencv-worker.js differ.
"""
import base64, fcntl, hashlib, json, os, platform, queue, random, re, signal, struct, subprocess, sys, threading, time, zlib, shutil

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
PREFLIGHT = "--preflight" in sys.argv
# 2026-11-22 (targeted follow-up): --only=T1-C10[,T1-xxx] runs just the named safe()-wrapped tests; absent = unchanged full batch.
ONLY = [x for a in sys.argv[1:] if a.startswith("--only=") for x in a[len("--only="):].split(",") if x]
CHROME, WORK = ARGS[0], ARGS[1]
PORT = int(ARGS[2]) if len(ARGS) > 2 else 8767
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
RES = {}      # test id -> (result, name)
ORDER = []


def clipl(s, n=1400):
    s = str(s)
    return s if len(s) <= n else s[:n] + f" ...[truncated {len(s) - n} chars]"


def rec(tid, name, result, detail):
    if tid not in RES:
        ORDER.append(tid)
    RES[tid] = (result, name)
    print(f"\n[{tid}] {result}: {name}")
    lines = []
    for line in (detail if isinstance(detail, list) else [detail]):
        for sub in str(line).split("\n"):
            lines.append(clipl(sub))
    for l in lines[:90]:
        print("    " + l)
    if len(lines) > 90:
        print(f"    ...[{len(lines) - 90} more output lines truncated by the harness]")
    sys.stdout.flush()


def safe(tid, name, fn):
    """A harness exception is INCONCLUSIVE (harness error), never a pass."""
    if ONLY and tid not in ONLY:
        return
    try:
        fn()
    except Exception as ex:  # noqa
        import traceback
        rec(tid, name, "INCONCLUSIVE", ["HARNESS ERROR (not an app result): " + repr(ex), traceback.format_exc()[-1200:]])


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def agg(results):
    """Combine sub-results: FAIL > INCONCLUSIVE > REVIEW > PASS."""
    for r in ("FAIL", "INCONCLUSIVE", "REVIEW"):
        if r in results:
            return r
    return "PASS"


# ---------------- PNG / JPEG / WebP helpers (stdlib) ----------------
def chunk(t, d):
    c = struct.pack(">I", len(d)) + t + d
    return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)


def png_gray(w, h, rows):
    raw = b"".join(b"\x00" + r for r in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def png_header_only(w, h):
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + chunk(b"IEND", b"")


def u16(n):
    return struct.pack(">H", n)


def jpeg_sk(w, h, sof=0xC0, pad_segments=0, pad_payload=60000):
    """SOI, APP0, optional APP2 padding, SOF, EOI. NOT a decodable image (no tables or scan)."""
    out = b"\xff\xd8" + b"\xff\xe0" + u16(16) + b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    for _ in range(pad_segments):
        out += b"\xff\xe2" + u16(pad_payload + 2) + b"\x00" * pad_payload
    out += b"\xff" + bytes([sof]) + u16(11) + b"\x08" + u16(h) + u16(w) + b"\x01\x01\x11\x00"
    return out + b"\xff\xd9"


def riff(chunks):
    body = b"WEBP" + chunks
    return b"RIFF" + struct.pack("<I", len(body)) + body


def webp_vp8(w, h):
    p = b"\x00\x00\x00" + b"\x9d\x01\x2a" + struct.pack("<HH", w, h) + b"\x00" * 4
    return riff(b"VP8 " + struct.pack("<I", len(p)) + p)


def webp_vp8l(w, h):
    p = b"\x2f" + struct.pack("<I", (w - 1) | ((h - 1) << 14)) + b"\x00" * 8
    return riff(b"VP8L" + struct.pack("<I", len(p)) + p)


def webp_vp8x(w, h):
    p = b"\x00\x00\x00\x00" + (w - 1).to_bytes(3, "little") + (h - 1).to_bytes(3, "little")
    return riff(b"VP8X" + struct.pack("<I", len(p)) + p)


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


FIXROWS = {}
FIXMETA = {}   # name -> note


def make_fixtures():
    os.makedirs(FIX, exist_ok=True)
    out = {}

    def put(name, data, rows=None, w=None, h=None, note=""):
        p = os.path.join(FIX, name)
        open(p, "wb").write(data)
        out[name] = p
        FIXMETA[name] = note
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
    put("tiny_1x1.png", png_gray(1, 1, [b"\x80"]))
    put("tiny_8x8.png", png_gray(8, 8, [bytes((x * 30 + y * 3) % 256 for x in range(8)) for y in range(8)]))
    cw, ch = 4000, 3000
    put("huge_4000x3000.png", png_gray(cw, ch, checker(cw, ch)))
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
    # ---- header-level fixtures (hand-assembled bytes; NOT decodable images unless stated) ----
    put("overcap_png_20000x20000.png", png_header_only(20000, 20000), note="IHDR claims 20000x20000, empty body")
    put("overcap_jpeg_20000x20000.jpg", jpeg_sk(20000, 20000), note="SOF0 claims 20000x20000, skeleton")
    put("overcap_webp_vp8x_20000x20000.webp", webp_vp8x(20000, 20000), note="VP8X canvas 20000x20000, no bitstream")
    put("overcap_webp_vp8l_16384x16384.webp", webp_vp8l(16384, 16384), note="VP8L claims 16384x16384, no bitstream")
    put("jpeg_apppad_600KB_beyond_limit.jpg", jpeg_sk(640, 480, pad_segments=10), note="10 x 60000 B APP2 before SOF (SOF at ~600 KB, past the 512 KB read)")
    put("jpeg_apppad_300KB_inside_limit.jpg", jpeg_sk(640, 480, pad_segments=5), note="5 x 60000 B APP2 before SOF (SOF at ~300 KB)")
    # mismatch attempts (N1)
    raw600 = b"".join(b"\x00" + r for r in checker(600, 400))
    put("mismatch_png_ihdr8x8_idat600x400.png",
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw600, 6)) + chunk(b"IEND", b""),
        note="IHDR says 8x8, IDAT holds a 600x400 stream")
    vp8l_big = b"\x2f" + struct.pack("<I", (4000 - 1) | ((3000 - 1) << 14)) + b"\x00" * 32
    vp8x_small = b"\x00\x00\x00\x00" + (16 - 1).to_bytes(3, "little") + (16 - 1).to_bytes(3, "little")
    put("mismatch_webp_vp8x16x16_vp8l4000x3000.webp",
        riff(b"VP8X" + struct.pack("<I", len(vp8x_small)) + vp8x_small + b"VP8L" + struct.pack("<I", len(vp8l_big)) + vp8l_big),
        note="VP8X canvas 16x16, then a VP8L chunk whose own header claims 4000x3000 (garbage body)")
    put("mismatch_jpeg_sof8x8_skeleton.jpg", jpeg_sk(8, 8, pad_segments=0), note="SOF 8x8 skeleton (no real body)")
    # truncations
    sk = jpeg_sk(640, 480)
    vp8 = webp_vp8(640, 480)
    for cut in (4, 12, 20, 33):
        put(f"trunc_png_{cut}.png", good[:cut], note=f"valid 600x400 PNG cut at {cut} bytes")
    put("trunc_png_half.png", good[: len(good) // 2], note="valid 600x400 PNG cut in half")
    for cut in (1, 10, 24, 30):
        put(f"trunc_jpeg_{cut}.jpg", sk[:cut], note=f"JPEG skeleton ({len(sk)} B) cut at {cut}")
    for cut in (6, 14, 22, 28):
        put(f"trunc_webp_{cut}.webp", vp8[:cut], note=f"WebP VP8 skeleton ({len(vp8)} B) cut at {cut}")
    return out, {
        "png": (png_gray(1, 1, [b"\x00"]),),
    }


def parser_fixtures():
    """Hand-built header byte arrays with KNOWN sizes: name -> (bytes, (w, h, format))."""
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 123, 456, 8, 0, 0, 0, 0)) + chunk(b"IEND", b"")
    return {
        "png 123x456": (png, (123, 456, "png")),
        "jpeg SOF0 321x654": (jpeg_sk(321, 654, sof=0xC0), (321, 654, "jpeg")),
        "jpeg SOF2 111x222": (jpeg_sk(111, 222, sof=0xC2), (111, 222, "jpeg")),
        "webp VP8 333x444": (webp_vp8(333, 444), (333, 444, "webp")),
        "webp VP8L 555x666": (webp_vp8l(555, 666), (555, 666, "webp")),
        "webp VP8X 1000x2000": (webp_vp8x(1000, 2000), (1000, 2000, "webp")),
    }


# ---------------- JavaScript used by the harness (all module-level so --preflight can syntax-check each) ----------------
class Raw(str):
    pass


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace(f"__{k}__", v if isinstance(v, Raw) else json.dumps(v))
    return tpl


INSTRUMENT = r"""
(() => {
  // Test-side instrumentation only (injected by the harness; no app file is modified).
  const L = (window.__wlog = []);
  window.__errs = [];
  window.addEventListener('error', (e) => window.__errs.push('error: ' + String(e.message)));
  window.addEventListener('unhandledrejection', (e) => window.__errs.push('unhandledrejection: ' + String((e.reason && e.reason.message) || e.reason)));
  const Orig = window.Worker; let n = 0; let prog = 0;
  const base = (w, ev) => ({ t: Math.round(performance.now() * 10) / 10, w, ev });
  class W extends Orig {
    constructor(u, o) {
      super(u, o);
      this.__n = ++n;
      L.push({ ...base(this.__n, 'create'), url: String(u) });
      this.addEventListener('message', (e) => {
        try {
          const d = e.data || {};
          if (d.type === 'progress') {
            prog += 1;
            if (window.__clickOnProgress && d.id !== undefined) { window.__clickOnProgress = false; window.__clickedAt = performance.now(); document.getElementById('clear-btn').click(); }
            if (prog > 200) return;
          }
          const r = { ...base(this.__n, 'msg'), type: d.type };
          if (d.type === 'ready') r.capabilities = d.capabilities;
          if (d.type === 'error') { r.code = String(d.code).slice(0, 60); r.message = String(d.message).slice(0, 200); r.id = d.id; }
          if (d.type === 'progress') { r.stage = String(d.stage).slice(0, 30); r.id = d.id; }
          if (d.type === 'result') { r.id = d.id; r.previews = Array.isArray(d.previews) ? d.previews.slice(0, 6).map((p) => (p && p.kind) + ':' + (p && p.width) + 'x' + (p && p.height)) : typeof d.previews; }
          L.push(r);
        } catch (err) { L.push({ ...base(this.__n, 'logerr'), message: String(err) }); }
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
  window.__mk = (n) => { const b = Uint8Array.from(atob(window.__fx[n]), (c) => c.charCodeAt(0));
    const ext = n.split('.').pop(); const type = ext === 'png' ? 'image/png' : (ext === 'webp' ? 'image/webp' : 'image/jpeg');
    return new File([b], n, { type }); };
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

JS_DISPOSE = "import('/js/extraction/index.js').then(m=>m.disposeExtraction())"

JS_API = r"""(async()=>{const ex=await import('/js/extraction/index.js'); const t0=performance.now();
  const r=await ex.extractFromImage(__mk(__NAME__), __OPTS__); return {s:__summ(r), ms:Math.round(performance.now()-t0)};})()"""

JS_ABORT = r"""(async()=>{const ex=await import('/js/extraction/index.js'); const ac=new AbortController(); let at=null; const stages=[]; const t0=performance.now();
  const r=await ex.extractFromImage(__mk(__NAME__),{signal:ac.signal,onProgress:(p)=>{stages.push(p.stage); if(at===null && __STAGES__.includes(p.stage)){at=performance.now(); ac.abort();}}});
  return {summ:__summ(r), stages, abortToSettleMs: at===null?null:Math.round(performance.now()-at), totalMs: Math.round(performance.now()-t0)};})()"""

JS_C1_PROBE = r"""(async () => {
  const src = `self.Module = {}; var flag = {rtInit:false}; self.Module.onRuntimeInitialized = function(){flag.rtInit=true};
    importScripts(${JSON.stringify(location.origin + '/vendor/opencv/opencv.js')});
    var c = self.cv; var info = {typeofCv: typeof c, hasThen: !!(c && typeof c.then === 'function'), hasMatAtLoad: !!(c && typeof c.Mat === 'function'),
      isFunction: typeof c === 'function'};
    var t0 = performance.now();
    function done(m){ postMessage({info: info, thenResolvedMs: Math.round(performance.now()-t0), resolvedHasMat: typeof m.Mat, sameObject: m===self.cv, onRuntimeInitializedFired: flag.rtInit,
        qr: typeof m.QRCodeDetector, clahe: typeof m.CLAHE, createCLAHE: typeof m.createCLAHE, equalizeHist: typeof m.equalizeHist}); }
    if (info.hasThen) { c.then(function(m){ done(m); }); } else if (info.hasMatAtLoad) { done(c); } else { postMessage({info: info, note: 'neither thenable nor Mat at load'}); }`;
  const url = URL.createObjectURL(new Blob([src], {type: 'text/javascript'}));
  const w = new Worker(url);
  const r = await new Promise((res) => { w.onmessage = (e) => res(e.data); w.onerror = (e) => res({workerError: String(e.message)}); setTimeout(() => res({timeout: true}), 25000); });
  w.terminate(); URL.revokeObjectURL(url); return r; })()"""

JS_C4B1 = r"""(async()=>{const ex=await import('/js/extraction/index.js'); ex.disposeExtraction(); const n0=window.__wlog.length;
  const ac=new AbortController(); ac.abort(); const r=await ex.extractFromImage(__mk('qr_benign.png'),{signal:ac.signal});
  return {summ:__summ(r), creates: window.__wlog.slice(n0).filter(e=>e.ev==='create').length};})()"""
JS_C4B2 = r"""(async()=>{const ex=await import('/js/extraction/index.js'); ex.disposeExtraction(); const ac=new AbortController();
  setTimeout(()=>ac.abort(), 30); const r=await ex.extractFromImage(__mk('big_lowc_uneven_2400x1600.png'),{signal:ac.signal}); return __summ(r);})()"""
JS_C4D = r"""(async()=>{const ex=await import('/js/extraction/index.js'); ex.disposeExtraction(); let d=false;
  const r=await ex.extractFromImage(__mk('big_lowc_uneven_2400x1600.png'),{onProgress:(p)=>{ if(!d && ['preprocess','qr','previews'].includes(p.stage)){d=true; ex.disposeExtraction();}}});
  return {summ:__summ(r), disposed:d};})()"""

SNAP_JS = r"""(() => { const R = document.getElementById('results'), S = document.getElementById('processing-steps');
  const parts = {}; R.querySelectorAll('dl.parts dt').forEach((dt) => { parts[dt.textContent] = dt.nextElementSibling && dt.nextElementSibling.textContent; });
  const mag = (c) => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] === 220 && d[i+1] === 0 && d[i+2] === 120) n++; return n; };
  return { status: document.getElementById('status').textContent,
    outcomeP: [...R.querySelectorAll('.outcome')].map((p) => p.className + ' | ' + p.textContent),
    parts, qrItems: [...R.querySelectorAll('ul.plain-list li')].map((li) => li.textContent),
    resultsText: R.innerText.slice(0, 20000), stepsText: S.innerText.slice(0, 20000),
    classes: [...document.querySelectorAll('#results *, #processing-steps *')].map((e) => e.className).filter((c) => typeof c === 'string' && c).join(' ').slice(0, 20000),
    imgs: [...document.querySelectorAll('img')].map((i) => (i.id || '(no id)') + ' src=' + String(i.getAttribute('src')).slice(0, 12)),
    srcXss: document.querySelectorAll('[src*="xss-probe"]').length,
    escapedInHtml: R.innerHTML.includes('&lt;img'), rawImgInResults: R.querySelectorAll('img').length, rawImgInSteps: S.querySelectorAll('img').length,
    canvases: [...S.querySelectorAll('canvas')].map((c) => ({ label: c.getAttribute('aria-label'), w: c.width, h: c.height, magenta: /outline/.test(c.getAttribute('aria-label')||'') ? mag(c) : null })),
    saveDisabled: document.getElementById('save-btn').disabled, qrLinks: R.querySelectorAll('a').length,
    busyResults: R.getAttribute('aria-busy'), busySteps: S.getAttribute('aria-busy') }; })()"""

JS_FINISHED = r"""(() => { const st = document.getElementById('status').textContent; const busy = document.getElementById('results').getAttribute('aria-busy');
  return busy === 'false' && st !== 'HARNESS-MARKER' && !st.startsWith('Processing') && !st.startsWith('Waiting'); })()"""

JS_C4F_STATE = r"""({status: document.getElementById('status').textContent, results: document.getElementById('results').innerText, steps: document.getElementById('processing-steps').innerText,
  canv: document.querySelectorAll('#processing-steps canvas').length, save: document.getElementById('save-btn').disabled, busy: document.getElementById('results').getAttribute('aria-busy'),
  previewHidden: document.getElementById('preview').hidden})"""

JS_A9_SETUP = r"""(async () => {
  const ex = await import('/js/extraction/index.js');
  const W = 2400, H = 1600; const data = new Uint8ClampedArray(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const g = 100 + Math.floor(35 * x / (W - 1) + 35 * y / (H - 1)); const i = (y * W + x) * 4; data[i] = g; data[i + 1] = g; data[i + 2] = g; data[i + 3] = 255; }
  const m = ex.measureImage(data, W, H); const plan = ex.planPreprocessing({ width: W, height: H, ...m });
  window.__a9 = { data, plan, W, H };
  const w = new Worker('/workers/opencv/opencv-worker.js'); window.__a9w = w; window.__a9q = []; w.onmessage = (e) => window.__a9q.push(e.data);
  w.postMessage({ type: 'init', timeoutMs: 30000 });
  return { measure: m, planSteps: plan.steps.map((s) => s.id + ':' + s.run) };
})()"""
JS_A9_RUN = r"""(async () => { const { data, plan, W, H } = window.__a9; const q = window.__a9q; const id = 'a9-' + __I__;
  const buf = data.slice().buffer; window.__a9w.postMessage({ type: 'process', id, width: W, height: H, rgba: buf, plan }, [buf]);
  const t0 = performance.now(); while (performance.now() - t0 < 60000) { const m = q.find((x) => x.id === id && (x.type === 'result' || x.type === 'error')); if (m) return { type: m.type, code: m.code, qr: m.qr && m.qr.status }; await new Promise((r) => setTimeout(r, 25)); }
  return { timeout: true }; })()"""
JS_A9_END = "(() => { try { window.__a9w.terminate(); } catch (e) {} return 1; })()"

JS_C6C = r"""(async()=>{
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
    ['N2 step id constructor run=true', {width:6,height:6,rgba:px(36,9),plan:steps([S.g,{id:'constructor',run:true}])}],
    ['N2 step id __proto__ run=true', {width:6,height:6,rgba:px(36,9),plan:steps([S.g,{id:'__proto__',run:true}])}],
    ['N2 step id toString run=true', {width:6,height:6,rgba:px(36,9),plan:steps([S.g,{id:'toString',run:true}])}],
  ];
  let k = 0;
  for (const [label, body] of cases) {
    const id = 'direct-' + (++k);
    w.postMessage({type:'process', id, ...body}, body.rgba ? [body.rgba] : []);
    const m = await wait(x=>(x.type==='result'||x.type==='error') && x.id===id, 20000);
    out.cases.push({label, type: m && m.type, code: m && m.code, message: m && m.message, qr: m && m.qr && m.qr.status, warnings: m && m.warnings && m.warnings.map(x=>x.code+': '+x.message),
      applied: m && m.preprocess && m.preprocess.applied.map(a=>a.id), steps: m && m.preprocess && m.preprocess.plan.steps.map(s=>s.id+':'+s.run+':'+s.reason),
      alts: m && m.previews && m.previews.map(p=>p.altText) });
  }
  const a = 'direct-A', b = 'direct-B';
  w.postMessage({type:'process', id:a, width:600, height:600, rgba:px(360000,5), plan:steps([S.g,S.c])});
  w.postMessage({type:'process', id:b, width:4, height:4, rgba:px(16,5), plan:steps([S.g])});
  const mb = await wait(x=>x.id===b&&(x.type==='result'||x.type==='error'), 20000);
  const ma = await wait(x=>x.id===a&&(x.type==='result'||x.type==='error'), 20000);
  out.cases.push({label:'second process while first is running', type: mb && mb.type, code: mb && mb.code, message: mb && mb.message});
  out.cases.push({label:'first of the two (should still finish)', type: ma && ma.type, code: ma && ma.code});
  w.terminate(); return out; })()"""

JS_PARSE = r"""(async()=>{const ex=await import('/js/extraction/index.js'); const out=[];
  for (const arr of __ARRS__) { try { const r=ex.parseImageSize(Uint8Array.from(arr)); out.push(r); } catch(e){ out.push({threw:String(e)}); } }
  return out;})()"""

JS_C10 = r"""(async()=>{const m=await import('/js/ui/messages.js'); const out={describe:[], own:[], storage:[]};
  const codes=['UNKNOWN','PROCESSING_FAILED','DECODE_FAILED','constructor','__proto__','toString','hasOwnProperty','valueOf'];
  const items=codes.map((c)=>({code:c,message:'m'})).concat([{code:undefined,message:'m'},{code:null,message:'m'},{code:5,message:'m'},{code:{a:1},message:'m'},null,undefined]);
  for (const it of items) { let r; let threw=null; try { r=m.describeIssue(it,'error'); } catch(e){ threw=String(e); }
    out.describe.push({input: it===null?'null-issue':(it===undefined?'undefined-issue':'code='+String(it.code)), threw, isPlain: !!r && Object.getPrototypeOf(r)===Object.prototype,
      types: r?{kind:typeof r.kind,title:typeof r.title,hint:typeof r.hint,code:typeof r.code,detail:typeof r.detail}:null, kind:r&&r.kind, title:r&&r.title, code:r&&r.code, hint:r&&String(r.hint).slice(0,60)}); }
  const tbl={a:1,b:undefined};
  for (const k of ['a','b','constructor','__proto__','toString','hasOwnProperty',5,null,undefined]) { let v; let threw=null; try { v=m.own(tbl,k); } catch(e){ threw=String(e); }
    out.own.push({key:String(k), threw, type: typeof v, value: typeof v==='function'?'FUNCTION':v}); }
  for (const [c,a] of [['QUOTA','save'],['constructor','save'],['QUOTA','constructor'],['__proto__','__proto__'],[undefined,'reset'],['toString','list'],['BLOCKED','reset']]) { let v; let threw=null; try { v=m.storageMessage(c,a); } catch(e){ threw=String(e); }
    out.storage.push({code:String(c), action:a, threw, type: typeof v, value: typeof v==='string'?v.slice(0,70):String(v)}); }
  return out;})()"""

JS_FLOOD = r"""(async()=>{const ex=await import('/js/extraction/index.js');
  window.__flood=0; window.__allprog=0; window.__stall={max:0,last:performance.now()};
  const timer=setInterval(()=>{const n=performance.now(); window.__stall.max=Math.max(window.__stall.max,n-window.__stall.last); window.__stall.last=n;},50);
  const t0=performance.now();
  const r=await ex.extractFromImage(__mk(__NAME__),{onProgress:(p)=>{window.__allprog++; if(p.stage==='flood') window.__flood++;}});
  clearInterval(timer); window.__stall.max=Math.max(window.__stall.max, performance.now()-window.__stall.last);
  return {s:__summ(r), flood:window.__flood, allProgress:window.__allprog, maxGapMs:Math.round(window.__stall.max), totalMs:Math.round(performance.now()-t0)};})()"""

JS_C16 = r"""(async()=>{const ex=await import('/js/extraction/index.js'); const ac=new AbortController(); let abortAt=null; const t0=performance.now();
  const r=await ex.extractFromImage(__mk(__NAME__),{signal:ac.signal,onProgress:(p)=>{ if(p.stage==='preprocess' && abortAt===null){ abortAt=performance.now(); setTimeout(()=>ac.abort(),100);} }});
  return {s:__summ(r), abortScheduled: abortAt!==null, abortFired: ac.signal.aborted, totalMs: Math.round(performance.now()-t0)};})()"""

JS_C18 = r"""(async()=>{const ex=await import('/js/extraction/index.js'); const stages=[];
  const r=await ex.extractFromImage(__mk(__NAME__),{onProgress:(p)=>{stages.push(p.stage);}}); return {s:__summ(r), stages};})()"""

JS_STORAGE = r"""(async () => {
  const out = {};
  out.dbs = (await indexedDB.databases()).map((d) => d.name + '@' + d.version);
  out.ls = localStorage.length; out.ss = sessionStorage.length;
  out.caches = await caches.keys();
  out.sw = (await navigator.serviceWorker.getRegistrations()).length;
  out.cookie = document.cookie;
  try { const d = await navigator.storage.getDirectory(); const names = []; for await (const [n] of d.entries()) names.push(n); out.opfs = names; } catch (e) { out.opfs = 'ERR ' + e.name; }
  try {
    if (out.dbs.some((x) => x.startsWith('scamshield@'))) {
      out.records = await new Promise((res, rej) => { const r = indexedDB.open('scamshield'); r.onerror = () => rej(r.error);
        r.onsuccess = () => { const db = r.result; const stores = [...db.objectStoreNames]; if (!stores.length) { db.close(); res({ version: db.version, stores }); return; }
          const tx = db.transaction(stores, 'readonly'); const counts = {}; let left = stores.length;
          stores.forEach((s) => { const c = tx.objectStore(s).count(); c.onsuccess = () => { counts[s] = c.result; if (--left === 0) { db.close(); res({ version: db.version, stores, counts }); } }; }); }; });
    } else out.records = 'no scamshield database';
  } catch (e) { out.records = 'ERR ' + e.name; }
  return out; })()"""

SUB_JS = r"""'use strict';
// TEST-ONLY substitute for opencv-worker.js, served by the harness through CDP Fetch.fulfillRequest. Not part of the app.
const CFG = __CFG__;
let pendingId = null;
const send = (m, tr) => { if (tr && tr.length) self.postMessage(m, tr); else self.postMessage(m); };
const mkPrev = (kind, w, h) => ({ kind: kind, width: w, height: h, rgba: new Uint8ClampedArray(w * h * 4).fill(128).buffer, altText: 'substitute preview' });
const okResult = (id, over) => {
  const r = { type: 'result', id: id,
    preprocess: { plan: { steps: [{ id: 'grayscale', run: true, reason: 'substitute', params: {} }], chosenBy: 'auto' }, applied: [{ id: 'grayscale', reason: 'substitute', params: {}, durationMs: 1 }] },
    previews: [mkPrev('original', 4, 4)], qr: { status: 'none', items: [] }, warnings: [], timings: { preprocessMs: 1, qrMs: 1 } };
  return Object.assign(r, over || {});
};
const bufs = (r) => (Array.isArray(r.previews) ? r.previews.filter((p) => p && p.rgba instanceof ArrayBuffer).map((p) => p.rgba) : []);
const sendResult = (r) => send(r, bufs(r));
const prog = (id, stage) => send({ type: 'progress', id: id, stage: stage || 'preprocess', message: 'substitute progress', fraction: 0.1 });
function onProcess(m) {
  const id = m.id; const mode = CFG.mode;
  if (mode === 'benign') { prog(id); sendResult(okResult(id, CFG.qrValue ? { qr: { status: 'found', items: [{ value: CFG.qrValue }] } } : {})); return; }
  if (mode === 'error') { prog(id); const o = { type: 'error', id: id, message: 'substitute error' }; if (!CFG.omitCode) o.code = CFG.code; send(o); return; }
  if (mode === 'unprompted_cancelled') { prog(id); send({ type: 'error', id: id, code: 'CANCELLED', message: 'substitute unprompted cancel' }); return; }
  if (mode === 'hostile_ids') {
    prog(id);
    const steps = CFG.ids.map((x) => ({ id: x, run: true, reason: 'substitute', params: {} }));
    const applied = CFG.ids.map((x) => ({ id: x, reason: 'substitute', params: {}, durationMs: 1 }));
    sendResult(okResult(id, { preprocess: { plan: { steps: steps, chosenBy: 'auto' }, applied: applied } })); return;
  }
  if (mode === 'malformed') {
    prog(id); const v = CFG.variant; const r = okResult(id);
    if (v === 'steps_not_array') r.preprocess = { plan: { steps: 'abc', chosenBy: 'auto' }, applied: [] };
    else if (v === 'null_elements') r.preprocess = { plan: { steps: [null, 5, 'str', { id: 'grayscale', run: true, reason: 'x', params: {} }], chosenBy: 'auto' }, applied: [null, 7, { id: 'grayscale', reason: 'x', params: {}, durationMs: 1 }] };
    else if (v === 'plan_string') r.preprocess = { plan: 'garbage', applied: 'x' };
    else if (v === 'previews_not_array') r.previews = 'abc';
    else if (v === 'qr_missing') delete r.qr;
    sendResult(r); return;
  }
  if (mode === 'caps') {
    prog(id); const v = CFG.variant; const r = okResult(id);
    if (v === 'qr_items') r.qr = { status: 'found', items: Array.from({ length: 10000 }, (_, i) => ({ value: 'v' + i })) };
    else if (v === 'qr_value') r.qr = { status: 'found', items: [{ value: 'x'.repeat(1048576) }] };
    else if (v === 'previews') { const kinds = ['original', 'grayscale', 'ocrInput', 'qrOverlay', 'bogus']; r.previews = Array.from({ length: 50 }, (_, i) => mkPrev(kinds[i % 5], 4, 4)); }
    else if (v === 'preview_big') r.previews = [{ kind: 'original', width: 20000, height: 20000, rgba: new ArrayBuffer(16), altText: 'big' }, { kind: 'grayscale', width: 1281, height: 1, rgba: new ArrayBuffer(1281 * 4), altText: 'wide' }, mkPrev('ocrInput', 1280, 1280), mkPrev('qrOverlay', 1280, 1280)];
    else if (v === 'warnings') r.warnings = Array.from({ length: 1000 }, (_, i) => ({ code: 'SUBWARN', message: 'w' + i }));
    sendResult(r); return;
  }
  if (mode === 'flood') { for (let i = 0; i < CFG.count; i++) send({ type: 'progress', id: id, stage: 'flood', message: 'f', fraction: 0.5 }); sendResult(okResult(id)); return; }
  if (mode === 'slow') { prog(id); setTimeout(() => sendResult(okResult(id)), CFG.delay); return; }
  if (mode === 'coop_then_throw') { pendingId = id; prog(id); return; }
  if (mode === 'decoys') {
    const dec = (extra) => okResult('wrong-id', Object.assign({ qr: { status: 'found', items: [{ value: 'decoy' }] } }, extra || {}));
    sendResult(dec());
    const noid = dec(); delete noid.id; sendResult(noid);
    send({ type: 'error', code: 'DECODE_FAILED', message: 'decoy error without id' });
    send({ type: 'error', id: 'wrong-id', code: 'DECODE_FAILED', message: 'decoy error with wrong id' });
    send({ type: 'progress', stage: 'decoy', message: 'x' });
    send({ type: 'progress', id: 'wrong-id', stage: 'decoy', message: 'x' });
    prog(id);
    sendResult(okResult(id, { qr: { status: 'found', items: [{ value: 'sub-correct' }] } })); return;
  }
}
function onCancel(m) {
  if (CFG.mode === 'coop_then_throw' && pendingId !== null && m.id === pendingId) {
    const id = pendingId; pendingId = null;
    send({ type: 'error', id: id, code: 'CANCELLED', message: 'substitute cooperative cancel' });
    setTimeout(() => { throw new Error('substitute crash after cancel'); }, 50);
  }
}
self.onmessage = (e) => {
  const m = e.data;
  if (!m || typeof m !== 'object') return;
  if (m.type === 'init') { send({ type: 'progress', stage: 'init', message: 'substitute init', fraction: 0 }); send({ type: 'ready', capabilities: { qr: true, clahe: true } }); return; }
  if (m.type === 'cancel') { onCancel(m); return; }
  if (m.type === 'process') onProcess(m);
};
"""


def sub_source(cfg):
    return SUB_JS.replace("__CFG__", json.dumps(cfg))


JS_PREFLIGHT_HANDSHAKE = r"""(async()=>{ const w = new Worker('/workers/opencv/opencv-worker.js'); const got=[]; w.onmessage=(e)=>got.push(e.data.type);
  w.postMessage({type:'init', timeoutMs:30000}); const t0=performance.now(); while(performance.now()-t0<8000 && !got.includes('ready')) await new Promise(r=>setTimeout(r,25));
  w.terminate(); return got; })()"""

TEMPLATES = {k: v for k, v in dict(
    INSTRUMENT=INSTRUMENT, API_HELPERS=API_HELPERS, JS_API=JS_API, JS_ABORT=JS_ABORT, JS_C1_PROBE=JS_C1_PROBE, JS_C4B1=JS_C4B1, JS_C4B2=JS_C4B2, JS_C4D=JS_C4D,
    SNAP_JS=SNAP_JS, JS_FINISHED=JS_FINISHED, JS_C4F_STATE=JS_C4F_STATE, JS_A9_SETUP=JS_A9_SETUP, JS_A9_RUN=JS_A9_RUN, JS_C6C=JS_C6C, JS_PARSE=JS_PARSE,
    JS_C10=JS_C10, JS_FLOOD=JS_FLOOD, JS_C16=JS_C16, JS_C18=JS_C18, JS_STORAGE=JS_STORAGE, JS_PREFLIGHT_HANDSHAKE=JS_PREFLIGHT_HANDSHAKE).items()}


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
        self.sessions = {}
        self.fetch_mode = None   # None | 'fail' | 'hold'   (for /vendor/opencv/opencv.js)
        self.sub_cfg = None      # None = serve the real worker; dict = serve the test-only substitute worker
        self.sub_served = 0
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
                base = url.split("?")[0]
                if base.endswith("/workers/opencv/opencv-worker.js") and kind == "page":
                    if self.sub_cfg is not None:
                        body = base64.b64encode(sub_source(self.sub_cfg).encode()).decode()
                        self.sub_served += 1
                        self.fetch_log.append(f"Fetch.requestPaused page url={url} action=fulfill-substitute mode={self.sub_cfg.get('mode')}")
                        self._try("Fetch.fulfillRequest", {"requestId": p["requestId"], "responseCode": 200,
                                                          "responseHeaders": [{"name": "Content-Type", "value": "text/javascript"}, {"name": "Cache-Control", "value": "no-store"}],
                                                          "body": body}, sid)
                    else:
                        self.fetch_log.append(f"Fetch.requestPaused page url={url} action=continue (real worker)")
                        self._try("Fetch.continueRequest", {"requestId": p["requestId"]}, sid)
                    continue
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


class Tab:
    def __init__(self, cdp):
        self.cdp = cdp
        self.tid = cdp.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "Network.enable"):
            self.s(m)
        self.s("Network.setCacheDisabled", {"cacheDisabled": True})
        self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
        self.s("Page.addScriptToEvaluateOnNewDocument", {"source": INSTRUMENT})
        self.s("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True})
        self.apply_patterns()

    def s(self, method, params=None, timeout=20):
        return self.cdp.send(method, params, self.sid, timeout)

    def apply_patterns(self):
        pats = [{"urlPattern": "*/workers/opencv/opencv-worker.js*", "requestStage": "Request"}]
        if self.cdp.fetch_mode:
            pats.append({"urlPattern": "*vendor/opencv/opencv.js*", "requestStage": "Request"})
        self.s("Fetch.enable", {"patterns": pats})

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
        self.apply_patterns()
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


SWEEP = [("undefined", r"undefined"), ("NaN", r"NaN"), ("[object", r"\[object"), ("function ", r"function "),
         ("[native code]", r"\[native code\]"), ("Object (whole word)", r"\bObject\b"), ("class notice-undefined", r"notice-undefined")]


def sweep(snap):
    text = "\n".join([snap["status"], snap["resultsText"], snap["stepsText"], snap["classes"]])
    return [name for name, rx in SWEEP if re.search(rx, text)]


def static_new5():
    def keys(path, rx):
        txt = open(os.path.join(REPO, path)).read()
        m = re.search(rx, txt, re.S)
        if not m:
            return None
        return sorted(set(re.findall(r"(\w+)\s*:", m.group(1))))
    idx = keys("public/js/extraction/index.js", r"KNOWN_STEP_IDS = Object\.freeze\(Object\.assign\(Object\.create\(null\), \{([^}]*)\}\)\)")
    wrk = keys("public/workers/opencv/opencv-worker.js", r"var KNOWN_STEPS = Object\.assign\(Object\.create\(null\), \{([^}]*)\}\);")
    rnd = keys("public/js/ui/render.js", r"const STEP_LABEL = \{([^}]*)\};")
    lines = [f"index.js KNOWN_STEP_IDS          : {idx}", f"opencv-worker.js KNOWN_STEPS    : {wrk}", f"render.js STEP_LABEL (first)    : {rnd}"]
    if None in (idx, wrk, rnd):
        rec("T1-NEW5", "ADDITION: step-id lists agree across index.js, opencv-worker.js, render.js (static)", "INCONCLUSIVE", lines + ["could not parse one of the lists"])
        return
    if idx == wrk == rnd:
        res = "PASS"
    elif idx != wrk or not set(idx) <= set(rnd):
        res = "FAIL"
    else:
        res = "REVIEW"
    lines.append(f"index == worker: {idx == wrk}; every index/worker id has a render label: {set(idx) <= set(rnd)}; render-only labels: {sorted(set(rnd) - set(idx))}")
    rec("T1-NEW5", "ADDITION (not in the plan): step-id lists agree across index.js, opencv-worker.js, render.js (static)", res, lines)


def main():
    got = sha(OPENCV_FILE)
    print("ENV: opencv.js SHA-256 (start):", got)
    print("ENV: opencv.js matches expected hash:", got == EXPECT_OPENCV_SHA, "| size bytes:", os.path.getsize(OPENCV_FILE))
    for n, (payload, h) in QR.items():
        print(f"ENV: tests/fixtures/{n} sha256 {sha(os.path.join(QRFIX, n))} matches expected: {sha(os.path.join(QRFIX, n)) == h}")
    for rel in ("public/js/extraction/index.js", "public/workers/opencv/opencv-worker.js", "public/js/ui/messages.js", "public/js/ui/render.js", "public/js/app.js",
                "public/js/ui/upload.js", "docs/architecture/extraction-pipeline.md", "tests/tier1_verification.py", "tests/opencv_local_smoke.py", "tests/mvp_ui_storage_check.py", "scripts/dev-server.py"):
        print(f"ENV: sha256 {rel} = {sha(os.path.join(REPO, rel))}")
    git = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    print(f"ENV: git HEAD {git} (working tree uncommitted) | {platform.platform()} | python {sys.version.split()[0]} | mode={'PREFLIGHT' if PREFLIGHT else 'BATCH'}")
    fx, _ = make_fixtures()
    print("ENV: generated fixtures (name, bytes, sha256[:12], note):")
    for n, p in fx.items():
        if n not in QR:
            print(f"ENV:   {n} {os.path.getsize(p)} {sha(p)[:12]} {FIXMETA.get(n, '')}")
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
        print("ENV: server", BASE, "| fresh profile (empty cache; Network.setCacheDisabled=true on the test tab) | online state: loopback only, all other hosts map to NOTFOUND | CSP: NONE")
        A = Tab(cdp)

        def wlog(): return A.ev("window.__wlog || []")
        def wlen(): return A.ev("(window.__wlog||[]).length")
        def wslice(n): return wlog()[n:]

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

        def api_t(name, opts="{}", timeout=60):
            return A.ev(fill(JS_API, NAME=name, OPTS=Raw(opts)), timeout)

        def api(name, opts="{}", timeout=60):
            return api_t(name, opts, timeout)["s"]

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

        def workers():
            return [t for t in cdp.send("Target.getTargets")["targetInfos"] if t["type"] == "worker"]

        def exc_count(mark):
            return sum(1 for e in cdp.events[mark:] if e["method"] == "Runtime.exceptionThrown" and e.get("sessionId") == A.sid)

        def ui_scan(path, timeout=60, reload=True):
            if reload:
                A.goto(BASE + "/index.html")
            n0 = wlen()
            A.ev("document.getElementById('status').textContent='HARNESS-MARKER'")
            A.set_files("#file-input", [path])
            time.sleep(0.5)
            ok = until(lambda: A.ev(JS_FINISHED), timeout, 0.25)
            time.sleep(0.4)
            snap = A.ev(SNAP_JS)
            snap["finished"] = bool(ok)
            return snap, wslice(n0)

        # ---------------- PREFLIGHT (no tests) ----------------
        if PREFLIGHT:
            api_page()
            bad = 0
            for name, tpl in sorted(TEMPLATES.items()):
                src = re.sub(r"__[A-Z0-9_]+__", "null", tpl)
                r = cdp.send("Runtime.compileScript", {"expression": src, "sourceURL": name, "persistScript": True}, A.sid, 20)
                ok = "exceptionDetails" not in r
                bad += 0 if ok else 1
                print(f"PREFLIGHT compile {name:24} {'ok' if ok else 'SYNTAX ERROR ' + json.dumps(r['exceptionDetails'])[:300]}")
            modes = [{"mode": "benign"}, {"mode": "error", "code": 1}, {"mode": "unprompted_cancelled"}, {"mode": "hostile_ids", "ids": ["a"]}, {"mode": "malformed", "variant": "x"},
                     {"mode": "caps", "variant": "x"}, {"mode": "flood", "count": 1}, {"mode": "slow", "delay": 1}, {"mode": "coop_then_throw"}, {"mode": "decoys"}]
            r = cdp.send("Runtime.compileScript", {"expression": sub_source(modes[0]), "sourceURL": "SUB_JS", "persistScript": True}, A.sid, 20)
            print("PREFLIGHT compile SUB_JS (substitute worker source)", "ok" if "exceptionDetails" not in r else "SYNTAX ERROR " + json.dumps(r["exceptionDetails"])[:300])
            bad += 0 if "exceptionDetails" not in r else 1
            for cfg in (None, {"mode": "benign"}):
                cdp.sub_cfg = cfg
                got_ = A.ev(JS_PREFLIGHT_HANDSHAKE, 30)
                print(f"PREFLIGHT handshake with {'REAL worker' if cfg is None else 'SUBSTITUTE worker'}: worker->page message types {got_}; substitutes served so far: {cdp.sub_served}")
                print("PREFLIGHT fetch log:", json.dumps(cdp.fetch_log[-3:]))
            print("PREFLIGHT done; syntax errors:", bad)
            return

        marks = {}
        SUBFLAG = {"ok": False}

        # =============== static: NEW-5 ===============
        safe("T1-NEW5", "step ids", static_new5)

        # =============== T1-A01 (P1) ===============
        def a01():
            marks["load_start"] = len(cdp.events)
            A.goto(BASE + "/index.html")
            time.sleep(0.5)
            marks["load_end"] = len(cdp.events)
            wl = wlen()
            reqs = sorted({e['params']['request']['url'] for e in cdp.events[marks['load_start']:marks['load_end']] if e['method'] == 'Network.requestWillBeSent'})
            local = all(u.startswith(BASE + "/") or u == "about:blank" for u in reqs)
            rec("T1-A01", "Phase 1 (page load, before any scan): no worker, no OpenCV request, all requests loopback",
                "PASS" if (wl == 0 and local) else "FAIL", [f"worker log entries after load: {wl}", f"all requests local: {local}", "requests in phase 1: " + json.dumps(reqs)])
        safe("T1-A01", "phase 1", a01)

        # =============== T1-C01 / C02 parser ===============
        def c01():
            api_page()
            fxs = parser_fixtures()
            names = list(fxs)
            res = A.ev(fill(JS_PARSE, ARRS=[list(fxs[n][0]) for n in names]), 30)
            lines, ok = [], True
            for n, r in zip(names, res):
                w, h, f = fxs[n][1]
                good = isinstance(r, dict) and r.get("width") == w and r.get("height") == h and r.get("format") == f
                ok = ok and good
                lines.append(f"{n}: expected {{width:{w},height:{h},format:{f}}} got {json.dumps(r)} -> {'ok' if good else 'MISMATCH'}")
            rec("T1-C01", "parseImageSize returns exact sizes for hand-built PNG, JPEG (SOF0, SOF2), WebP (VP8, VP8L, VP8X)", "PASS" if ok else "FAIL", lines)
        safe("T1-C01", "parser exact", c01)

        def c02():
            api_page()
            fxs = parser_fixtures()
            rng = random.Random(20261122)
            arrays, desc = [], []
            for n, (b, _) in fxs.items():
                for k in range(len(b) + 1):
                    arrays.append(list(b[:k])); desc.append((n, f"prefix{k}"))
            base_arrays = [list(v[0]) for v in fxs.values()]
            for i in range(2000):
                a = list(rng.choice(base_arrays))
                for _ in range(rng.randint(1, 4)):
                    a[rng.randrange(len(a))] = rng.randrange(256)
                if rng.random() < 0.3:
                    a = a[: rng.randrange(len(a) + 1)]
                arrays.append(a); desc.append(("mutation", str(i)))
            res = A.ev(fill(JS_PARSE, ARRS=arrays), 60)
            bad, nulls, objs = [], 0, 0
            for d, r in zip(desc, res):
                if r is None:
                    nulls += 1
                elif isinstance(r, dict) and "threw" in r:
                    bad.append((d, r))
                elif isinstance(r, dict) and all(isinstance(r.get(k), (int, float)) and r[k] > 0 and r[k] == r[k] and r[k] != float("inf") for k in ("width", "height")):
                    objs += 1
                else:
                    bad.append((d, r))
            rec("T1-C02", "Parser robustness: every prefix of each header fixture + 2000 seeded mutations (seed 20261122)", "PASS" if not bad else "FAIL",
                [f"inputs: {len(arrays)}; returned null: {nulls}; returned a positive finite size: {objs}; throws or invalid shapes: {len(bad)}"] + [f"BAD {d}: {json.dumps(r)}" for d, r in bad[:15]])
        safe("T1-C02", "parser robust", c02)

        # =============== T1-C10 ===============
        def c10():
            api_page()
            r = A.ev(JS_C10, 30)
            probs = []
            for d in r["describe"]:
                if d["threw"] or not d["isPlain"] or d["types"] != {"kind": "string", "title": "string", "hint": "string", "code": "string", "detail": "string"}:
                    probs.append(("describe", d))
                elif "undefined" in (d["title"] + d["hint"] + d["code"]):
                    probs.append(("describe has 'undefined'", d))
            for d in r["own"]:
                if d["threw"] or d["type"] == "function":
                    probs.append(("own", d))
                if d["key"] == "a" and d["value"] != 1:
                    probs.append(("own 'a' should be 1", d))
                if d["key"] not in ("a",) and d["type"] != "undefined":
                    probs.append(("own non-own key should be undefined", d))
            for d in r["storage"]:
                if d["threw"] or d["type"] != "string" or d["value"] == "undefined":
                    probs.append(("storageMessage", d))
            hostile = [d for d in r["describe"] if d["input"] in ("code=constructor", "code=__proto__", "code=toString", "code=hasOwnProperty", "code=valueOf")]
            lines = [f"describeIssue {d['input']}: kind={d['kind']} title={d['title']!r} code={d['code']!r}" for d in r["describe"]]
            # 2026-11-22: JSON drops undefined, so 'value' may be absent for own(); use .get
            lines += [f"own key={d['key']}: type={d['type']} value={d.get('value')!r}" for d in r["own"]] + [f"storageMessage({d['code']},{d['action']}): {d['value']!r}" for d in r["storage"]]
            lines.append(f"hostile keys giving the generic fallback title: {sum(1 for d in hostile if d['title'] == 'Something did not work as expected')} of {len(hostile)}")
            rec("T1-C10", "messages.js lookups: describeIssue, own(), storageMessage with hostile and odd keys", "PASS" if not probs else "FAIL", [f"problems: {json.dumps(probs)[:800]}"] + lines)
        safe("T1-C10", "messages", c10)

        # =============== T1-A02 (C1) ===============
        def a02():
            api_page()
            A.ev(JS_DISPOSE)
            n0 = wlen()
            t0 = time.time()
            r = api("qr_benign.png")
            wall = round((time.time() - t0) * 1000)
            time.sleep(1.0)
            evs = wslice(n0)
            post_init = next((e for e in evs if e["ev"] == "post" and e["type"] == "init"), None)
            ready = next((e for e in evs if e["ev"] == "msg" and e["type"] == "ready"), None)
            res_i = next((i for i, e in enumerate(evs) if e["ev"] == "msg" and e["type"] == "result"), None)
            terms_after = sum(1 for e in (evs[res_i:] if res_i is not None else []) if e["ev"] == "terminate")
            caps = ready.get("capabilities") if ready else None
            probe = A.ev(JS_C1_PROBE, 40)
            conds = {"status partial": r["status"] == "partial", "ready seen": bool(ready), "capabilities qr true": bool(caps and caps.get("qr") is True),
                     "capabilities clahe true": bool(caps and caps.get("clahe") is True), "exactly one terminate after the first result": terms_after == 1}
            rec("T1-A02", "OpenCV init and readiness, first scan, benign QR; one terminate after the result (REWRITTEN C1)", "PASS" if all(conds.values()) else "FAIL",
                [f"{k}: {v}" for k, v in conds.items()] + [f"scan wall time {wall} ms; init time {round(ready['t'] - post_init['t'], 1) if ready and post_init else None} ms; capabilities {json.dumps(caps)}", "worker log:"] + ["  " + x for x in fmt_w(evs)] +
                ["Readiness-path probe (separate test-created worker; informational): " + json.dumps(probe)])
        safe("T1-A02", "init", a02)

        # =============== T1-A03 (C2) ===============
        ui = {}

        def a03():
            allres, lines = [], []
            for n, (payload, h) in QR.items():
                n_ev = len(cdp.events)
                snap, wl_ = ui_scan(fx[n])
                items = snap["qrItems"]
                conds = {
                    "scan finished within 60 s": snap["finished"], "exactly one QR value displayed": len(items) == 1, "displayed value == payload exactly": items == [payload],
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
                    conds["no CDP request to /xss-probe during this scan"] = not any("xss-probe" in u for u in reqs)
                allres.append(all(conds.values()))
                lines += [f"--- {n} (payload {payload!r})"] + [f"{k}: {v}" for k, v in conds.items()] + ["displayed QR values: " + json.dumps(items), "status line: " + snap["status"]]
            log = open(srv_log).read()
            hit = [l for l in log.splitlines() if "xss-probe" in l]
            lines.append("dev-server log lines containing xss-probe: " + json.dumps(hit))
            rec("T1-A03", "Real QR decode via the UI (benign + hostile payload) and dev-server log check", "PASS" if (all(allres) and not hit) else "FAIL", lines)
        safe("T1-A03", "qr", a03)

        # =============== T1-A04 (C3) ===============
        def a04():
            api_page()
            A.ev(JS_DISPOSE)
            order = ["qr_benign.png", "qr_hostile.png", "lowc_uneven_300x200.png", "lowc_even_300x200.png", "hic_even_600x400.png",
                     "hic_large_1000x700.png", "uneven_hic_1000x600.png", "lowc_uneven_1000x700.png", "huge_4000x3000.png"]
            n0 = wlen()
            allok = True
            lines = []
            for name in order:
                r = api(name, timeout=90)
                steps = {s["id"]: s for s in (r["plan"] or {"steps": []})["steps"]}
                applied_ids = [a["id"] for a in r["applied"]]
                if name in FIXROWS:
                    w, h, rows = FIXROWS[name]
                    rng, spr = measure(rows, w, h)
                    exp = expected(w, h, rng, spr)
                    exp_note = f"python-measured range={rng} spread={spr} -> expected upscale={exp['upscale']} contrast={exp['contrast']} threshold={exp['threshold']} block={exp['block']}"
                else:
                    w, h = 3000, 2250
                    exp = {"upscale": None, "contrast": False, "threshold": False, "block": None}
                    exp_note = "no python measure (page downsizes 4000x3000 -> 3000x2250); expected grayscale only + IMAGE_DOWNSCALED warning"
                issues = []
                if [s["id"] for s in (r["plan"] or {"steps": []})["steps"]] != ["grayscale", "upscale", "contrast", "threshold"]:
                    issues.append("plan step order/ids unexpected: " + json.dumps([s["id"] for s in (r["plan"] or {"steps": []})["steps"]]))
                if steps.get("grayscale", {}).get("run") is not True: issues.append("grayscale not run")
                up = steps.get("upscale", {})
                if bool(up.get("run")) != (exp["upscale"] is not None): issues.append(f"upscale.run={up.get('run')} expected {exp['upscale'] is not None}")
                elif exp["upscale"] and (up.get("params") or {}).get("factor") != exp["upscale"]: issues.append(f"upscale factor {up.get('params')} expected {exp['upscale']}")
                if bool(steps.get("contrast", {}).get("run")) != exp["contrast"]: issues.append(f"contrast.run={steps.get('contrast', {}).get('run')} expected {exp['contrast']}")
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
                for i in issues: lines.append("  ISSUE: " + i)
            time.sleep(0.5)
            wl_ = wslice(n0)
            creates = sum(1 for e in wl_ if e["ev"] == "create")
            terms = sum(1 for e in wl_ if e["ev"] == "terminate")
            lines.append(f"worker creates during these {len(order)} sequential scans: {creates}; terminates: {terms} (expected {len(order)} each)")
            rec("T1-A04", "Conditional preprocessing on 9 images vs documented rules; creates = terminates = number of scans (REWRITTEN C3)",
                "PASS" if (allok and creates == len(order) and terms == len(order)) else "FAIL", lines)
        safe("T1-A04", "preproc", a04)

        # =============== T1-A05 (C4a) ===============
        def a05():
            api_page()
            A.ev(JS_DISPOSE)
            n0 = wlen()
            res = A.ev(fill(JS_ABORT, NAME="big_lowc_uneven_2400x1600.png", STAGES=["preprocess", "qr", "previews"]), 60)
            time.sleep(2.2)
            evs = wslice(n0)
            term = [e for e in evs if e["ev"] == "terminate"]
            s = res["summ"]
            coop = any(e["ev"] == "msg" and e["type"] == "error" and e.get("code") == "CANCELLED" for e in evs)
            rr = api("qr_benign.png")
            creates = sum(1 for e in wslice(n0) if e["ev"] == "create")
            if res["abortToSettleMs"] is None or s["status"] == "partial":
                result = "INCONCLUSIVE"
            else:
                result = "PASS" if (s["status"] == "failed" and s["errors"] and s["errors"][0]["code"] == "CANCELLED" and rr["status"] == "partial") else "FAIL"
            rec("T1-A05", "Cancel via AbortSignal mid-processing; follow-up scan works; record whether the worker was reused", result,
                [f"result status={s['status']} errors={json.dumps(s['errors'])} previews returned={len(s['previews'])}", f"abort->settled {res['abortToSettleMs']} ms; stages {res['stages']}",
                 f"cooperative CANCELLED from worker: {coop}; terminate() calls within 2.2 s after the abort: {len(term)} (0 means the worker was reused)", "worker log:"] + ["  " + x for x in fmt_w(evs)] +
                [f"follow-up scan: status={rr['status']} qr={json.dumps(rr['qr'])}; worker creates since test start: {creates}"])
        safe("T1-A05", "abort", a05)

        # =============== T1-A06 (C4b/c/d) ===============
        def a06():
            api_page()
            sub = []
            r1 = A.ev(JS_C4B1)
            ok1 = r1["summ"]["status"] == "failed" and r1["summ"]["errors"][0]["code"] == "CANCELLED" and r1["creates"] == 0
            sub.append("PASS" if ok1 else "FAIL")
            lines = [f"C4b pre-aborted signal: status={r1['summ']['status']} errors={json.dumps(r1['summ']['errors'])} workers created={r1['creates']} -> {sub[-1]}"]
            n0 = wlen()
            r2 = A.ev(JS_C4B2, 60)
            time.sleep(0.5)
            s2 = "PASS" if (r2["status"] == "failed" and r2["errors"][0]["code"] == "CANCELLED") else ("INCONCLUSIVE" if r2["status"] == "partial" else "FAIL")
            sub.append(s2)
            lines += [f"C4c abort 30 ms in: status={r2['status']} errors={json.dumps(r2['errors'])} -> {s2}", "worker log:"] + ["  " + x for x in fmt_w(wslice(n0))]
            n0 = wlen()
            r3 = A.ev(JS_C4D, 60)
            evs = wslice(n0)
            s3 = "PASS" if (r3["disposed"] and r3["summ"]["status"] == "failed" and r3["summ"]["errors"][0]["code"] == "CANCELLED" and any(e["ev"] == "terminate" for e in evs)) else ("INCONCLUSIVE" if (not r3["disposed"] or r3["summ"]["status"] == "partial") else "FAIL")
            sub.append(s3)
            lines += [f"C4d dispose mid-run: status={r3['summ']['status']} errors={json.dumps(r3['summ']['errors'])} disposed={r3['disposed']} -> {s3}", "worker log:"] + ["  " + x for x in fmt_w(evs)]
            rec("T1-A06", "Abort before call; abort 30 ms in; disposeExtraction() mid-run", agg(sub), lines)
        safe("T1-A06", "abort variants", a06)

        # =============== T1-A07 (C4e) ===============
        def a07():
            api_page()
            n0 = wlen()
            r = A.ev(fill(JS_API, NAME="big_lowc_uneven_2400x1600.png", OPTS=Raw("{timeoutMs:10}")), 60)
            time.sleep(0.5)
            evs = wslice(n0)
            s = r["s"]
            ok = s["status"] == "failed" and s["errors"] and s["errors"][0]["code"] == "TIMEOUT" and any(e["ev"] == "terminate" for e in evs)
            rr = api("qr_benign.png")
            res = "PASS" if (ok and rr["status"] == "partial") else ("INCONCLUSIVE" if s["status"] == "partial" else "FAIL")
            rec("T1-A07", "Processing timeout via public option timeoutMs=10, then a fresh-worker follow-up scan", res,
                [f"status={s['status']} errors={json.dumps(s['errors'])} call time {r['ms']} ms", "worker log:"] + ["  " + x for x in fmt_w(evs)] + [f"follow-up: status={rr['status']} qr={json.dumps(rr['qr'])}"])
        safe("T1-A07", "timeout", a07)

        # =============== T1-A08 (C4f) ===============
        def a08():
            subs, lines = [], []
            for label, trigger in (("during init (page has posted 'init')", "init"), ("during processing (clicked inside the first worker progress message that carries a run id)", "process")):
                A.goto(BASE + "/index.html")
                n0 = wlen()
                if trigger == "process":
                    A.ev("window.__clickOnProgress = true")
                A.set_files("#file-input", [fx["big_lowc_uneven_2400x1600.png"]])
                if trigger == "init":
                    got_ = until(lambda: any(e["ev"] == "post" and e["type"] == "init" for e in wslice(n0)), 30, 0.01)
                    A.ev("document.getElementById('clear-btn').click()")
                else:
                    got_ = until(lambda: A.ev("window.__clickedAt !== undefined"), 30, 0.01)
                time.sleep(4.0)
                evs = wslice(n0)
                st = A.ev(JS_C4F_STATE)
                got_result = any(e["ev"] == "msg" and e["type"] == "result" for e in evs)
                conds = {"trigger point reached": bool(got_), "status says scan cleared": st["status"] == "Scan cleared. Waiting for a screenshot.",
                         "results area back to empty text": st["results"].startswith("Results will appear here"), "no canvases left in steps": st["canv"] == 0,
                         "Save disabled": st["save"] is True, "aria-busy false": st["busy"] == "false", "preview hidden": st["previewHidden"] is True,
                         "worker terminated": any(e["ev"] == "terminate" for e in evs)}
                rr = "PASS" if all(conds.values()) else "FAIL"
                if got_result and not all(conds.values()):
                    rr = "INCONCLUSIVE"
                if got_result and trigger == "process":
                    rr = "INCONCLUSIVE"
                subs.append(rr)
                lines += [f"--- Clear {label}: {rr}"] + [f"{k}: {v}" for k, v in conds.items()] + [f"worker produced a result before the click took effect: {got_result}", "UI after 4 s: " + json.dumps(st), "worker log:"] + ["  " + x for x in fmt_w(evs)]
            rec("T1-A08", "UI 'Clear current scan' during init and during processing (process trigger REWRITTEN)", agg(subs), lines)
        safe("T1-A08", "ui clear", a08)

        # =============== T1-A09 (C5a) ===============
        def a09():
            api_page()
            setup = A.ev(JS_A9_SETUP, 120)
            series = []
            for i in range(1, 9):
                r = A.ev(fill(JS_A9_RUN, I=i), 90)
                series.append((i, r, heap()))
            A.ev(JS_A9_END)
            lines = [f"setup: {json.dumps(setup)}"] + [f"scan {i}: reply={json.dumps(r)} worker heap = {json.dumps(h)}" for i, r, h in series]
            vals = [h[0].get("heapBytes") if h and isinstance(h[0], dict) else None for _, _, h in series]
            if any(v is None for v in vals) or any(r.get("type") != "result" for _, r, _ in series):
                res = "INCONCLUSIVE"
                lines.append("heap not readable via CDP, or a scan did not return a result")
            else:
                plateau = len(set(vals[2:])) == 1
                growing = all(vals[i] < vals[i + 1] for i in range(2, len(vals) - 1))
                res = "PASS" if plateau else ("FAIL" if growing else "REVIEW")
                lines.append(f"heap values: {vals}; plateau from scan 3 on: {plateau}; strictly growing from scan 3 on: {growing}")
            lines.append("Method: one test-created long-lived REAL worker, 8 process messages (2400x1600, plan from the app's own planPreprocessing). A plateau means no net growth; Wasm heap never shrinks.")
            rec("T1-A09", "Heap trend over 8 scans on one test-created real worker (REWRITTEN C5a)", res, lines)
        safe("T1-A09", "heap", a09)

        # =============== T1-A10 (C5b) ===============
        def a10():
            api_page()
            A.ev(JS_DISPOSE)
            n1 = wlen()
            hs = []
            for i in range(1, 5):
                rr = A.ev(fill(JS_ABORT, NAME="big_lowc_uneven_2400x1600.png", STAGES=["preprocess", "qr", "previews"]), 60)
                time.sleep(0.2)
                hs.append((i, rr["summ"]["status"], (rr["summ"]["errors"] or [{}])[0].get("code"), heap()))
            evs = wslice(n1)
            rec("T1-A10", "Heap trend across 4 cancelled scans (observation; always REVIEW)", "REVIEW",
                [f"cancel {i}: status={s} code={c} heap={json.dumps(h)}" for i, s, c, h in hs] +
                [f"worker creates={sum(1 for e in evs if e['ev'] == 'create')} terminates={sum(1 for e in evs if e['ev'] == 'terminate')} (if terminates < creates the worker was reused across cancels, so heap carry-over is visible)"])
        safe("T1-A10", "heap cancel", a10)

        # =============== T1-A11 (C6a) ===============
        def a11():
            api_page()
            subs, lines = [], []
            for n in ("corrupt_idat.png", "truncated.png", "not_an_image.png"):
                n0 = wlen()
                r = api(n)
                evs = wslice(n0)
                ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "DECODE_FAILED"
                subs.append("PASS" if ok else "FAIL")
                lines.append(f"API {n}: status={r['status']} errors={json.dumps(r['errors'])} workers created={sum(1 for e in evs if e['ev'] == 'create')} -> {subs[-1]}")
            snap, _ = ui_scan(fx["corrupt_idat.png"], 30)
            ok = snap["saveDisabled"] and "could not be opened as an image" in snap["resultsText"] and "size information" in snap["resultsText"]
            subs.append("PASS" if ok else "FAIL")
            lines += [f"UI corrupt_idat.png: saveDisabled={snap['saveDisabled']} title present={'could not be opened as an image' in snap['resultsText']} updated hint ('size information') present={'size information' in snap['resultsText']} -> {subs[-1]}", "results text: " + snap["resultsText"][:700]]
            rec("T1-A11", "Corrupt, truncated, not-an-image via API and UI (DECODE_FAILED, Save disabled, updated hint)", agg(subs), lines)
        safe("T1-A11", "corrupt", a11)

        # =============== T1-A12 (C6b) ===============
        def a12():
            api_page()
            A.ev(JS_DISPOSE)
            A.set_fetch("fail")
            cdp.fetch_log.clear()
            n0 = wlen(); e0 = len(cdp.events)
            r = api("qr_benign.png")
            time.sleep(0.5)
            evs = wslice(n0)
            failed_loads = [(e["params"].get("errorText"), e["params"].get("blockedReason"), e.get("sessionId") in cdp.sessions) for e in cdp.events[e0:] if e["method"] == "Network.loadingFailed"]
            intercepted = bool(cdp.fetch_log) or bool(failed_loads)
            ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "ASSET_LOAD_FAILED"
            res1 = "PASS" if ok else ("INCONCLUSIVE" if (r["status"] == "partial" and not intercepted) else "FAIL")
            lines = [f"asset blocked: status={r['status']} errors={json.dumps(r['errors'])} -> {res1}", "interception log: " + json.dumps(cdp.fetch_log), "Network.loadingFailed: " + json.dumps(failed_loads),
                     "worker log:"] + ["  " + x for x in fmt_w(evs)] + [f"worker terminated after failed init: {any(e['ev'] == 'terminate' for e in evs)}"]
            snap, _ = ui_scan(fx["qr_benign.png"], 40)
            lines += ["UI wording (REVIEW, Sage's): status=" + snap["status"], "results text: " + snap["resultsText"][:900], f"saveDisabled={snap['saveDisabled']} qrItems={snap['qrItems']}"]
            A.set_fetch(None)
            api_page()
            rr = api("qr_benign.png")
            res3 = "PASS" if (rr["status"] == "partial" and rr["qr"]["status"] == "found") else "FAIL"
            lines.append(f"recovery after the block is removed: status={rr['status']} qr={json.dumps(rr['qr'])} -> {res3}")
            rec("T1-A12", "Missing opencv.js (CDP block) -> ASSET_LOAD_FAILED; recovery after unblock (UI wording left as REVIEW)", agg([res1, res3]), lines)
        safe("T1-A12", "asset", a12)
        cdp.fetch_mode = None

        # =============== T1-A13 (C6c) + T1-C08 ===============
        A13 = {"n2": None}

        def a13():
            api_page()
            r = A.ev(JS_C6C, 150)
            cs = {c["label"]: c for c in r["cases"]}
            val = [c for c in r["cases"] if c["label"] in ("width 0", "buffer length mismatch")]
            v_ok = all(c.get("code") == "PROCESSING_FAILED" for c in val)
            conc_ok = any(c["label"].startswith("second") and c.get("code") == "PROCESSING_FAILED" for c in r["cases"]) and any(c["label"].startswith("first of") and c.get("type") == "result" for c in r["cases"])
            n2 = [cs[k] for k in cs if k.startswith("N2 ")]

            def leaks(c):
                blob = json.dumps([c.get("warnings"), c.get("steps"), c.get("alts"), c.get("message")])
                return [t for t in ("function", "undefined", "[native code]", "[object") if t in blob]
            n2_ok = len(n2) == 3 and all(c.get("type") == "result" and not leaks(c) and not any(a in ("constructor", "__proto__", "toString") for a in (c.get("applied") or [])) for c in n2)
            A13["n2"] = n2_ok
            exc = [c for c in r["cases"] if c.get("type") == "error" and (c.get("message") or "").startswith("Image processing failed")]
            qrf = [c for c in r["cases"] if c.get("warnings") and any(x.startswith("QR_FAILED") for x in c["warnings"])]
            lines = [f"ready={r['ready']}", f"validation (width 0, length mismatch) -> PROCESSING_FAILED: {v_ok}", f"concurrent process rejected, first still finishes: {conc_ok}", f"N2 step ids (constructor, __proto__, toString) return results without leak text or inherited ids in applied: {n2_ok}"]
            lines += ["N2 cases: " + json.dumps(c) for c in n2] + ["all cases:"] + [json.dumps(c) for c in r["cases"]]
            lines.append(f"SUB-CHECK 'provoke an OpenCV exception' (cases giving generic exception error: {len(exc)}, QR_FAILED warnings: {len(qrf)}): {'PASS' if (exc or qrf) else 'INCONCLUSIVE (could not be provoked from outside, as in the earlier run)'}")
            rec("T1-A13", "Crafted messages to the REAL worker incl. step ids constructor/__proto__/toString (main criteria; exception sub-check stays INCONCLUSIVE)", "PASS" if (r["ready"] == "ready" and v_ok and conc_ok and n2_ok) else "FAIL", lines)
        safe("T1-A13", "direct worker", a13)

        def c08():
            n2 = A13["n2"]
            rec("T1-C08", "Cross-reference to T1-A13: hostile step ids in the REAL worker (N2, worker side)", "INCONCLUSIVE" if n2 is None else ("PASS" if n2 else "FAIL"),
                [f"Result of the three N2 step-id cases inside T1-A13: {n2} (None = T1-A13 did not complete)"])
        safe("T1-C08", "xref", c08)

        # =============== T1-A14 (C6d) ===============
        def a14():
            subs, lines = [], []
            for n in ("tiny_1x1.png", "tiny_8x8.png"):
                api_page()
                r = api(n)
                subs.append("PASS" if r["status"] in ("partial", "failed") else "FAIL")
                lines.append(f"{n}: status={r['status']} errors={json.dumps(r['errors'])} qr={json.dumps(r['qr'])} warnings={json.dumps(r['warnings'])} applied={json.dumps(r['applied'])} -> {subs[-1]}")
            rec("T1-A14", "1x1 and 8x8 images through the public API (no crash)", agg(subs), lines)
        safe("T1-A14", "tiny", a14)

        # =============== T1-C03 ===============
        def c03():
            api_page()
            subs, lines = [], []
            lines.append("Mapping read from index.js before the run: header over 50e6 pixels -> FILE_TOO_LARGE (index.js line 446); unreadable header -> DECODE_FAILED.")
            for n in ("overcap_png_20000x20000.png", "overcap_jpeg_20000x20000.jpg", "overcap_webp_vp8x_20000x20000.webp", "overcap_webp_vp8l_16384x16384.webp"):
                A.ev(JS_DISPOSE)
                n0 = wlen()
                r = api(n)
                creates = sum(1 for e in wslice(n0) if e["ev"] == "create")
                t0 = time.time()
                alive = A.ev("1+1", 5)
                dt = time.time() - t0
                ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "FILE_TOO_LARGE" and creates == 0 and alive == 2 and dt < 2
                subs.append("PASS" if ok else "FAIL")
                lines.append(f"{n}: status={r['status']} errors={json.dumps(r['errors'])} worker creates={creates} responsive(1+1={alive}, {round(dt, 2)} s) -> {subs[-1]}")
            rec("T1-C03", "Over-cap header rejected before decode (FILE_TOO_LARGE), no worker, tab alive", agg(subs), lines)
        safe("T1-C03", "overcap", c03)

        # =============== T1-C04 ===============
        def c04():
            api_page()
            fb = open(fx["jpeg_apppad_600KB_beyond_limit.jpg"], "rb").read()
            fi = open(fx["jpeg_apppad_300KB_inside_limit.jpg"], "rb").read()
            pb = A.ev(fill(JS_PARSE, ARRS=[list(fb[:512 * 1024])]), 30)[0]
            pi = A.ev(fill(JS_PARSE, ARRS=[list(fi[:512 * 1024])]), 30)[0]
            parser_ok = pb is None and isinstance(pi, dict) and (pi.get("width"), pi.get("height")) == (640, 480)
            A.ev(JS_DISPOSE)
            rb = api("jpeg_apppad_600KB_beyond_limit.jpg")
            ri = api("jpeg_apppad_300KB_inside_limit.jpg")
            api_ok = rb["status"] == "failed" and rb["errors"][0]["code"] == "DECODE_FAILED" and "size could not be read" in rb["errors"][0]["message"]
            inside_note = ri["errors"][0]["message"] if ri["errors"] else ri["status"]
            inside_ok = not (ri["errors"] and "size could not be read" in ri["errors"][0]["message"])
            snap, _ = ui_scan(fx["jpeg_apppad_600KB_beyond_limit.jpg"], 30)
            ui_ok = "size information" in snap["resultsText"] and snap["saveDisabled"]
            ok = parser_ok and api_ok and inside_ok and ui_ok
            rec("T1-C04", "JPEG with SOF beyond the 512 KB read limit rejected (updated hint); SOF at ~300 KB parsed", "PASS" if ok else "FAIL",
                [f"parser, beyond limit (first 512 KB only): {json.dumps(pb)} (expected null); parser, inside limit: {json.dumps(pi)} (expected 640x480)",
                 f"API beyond limit: status={rb['status']} errors={json.dumps(rb['errors'])} -> header-unreadable message: {api_ok}",
                 f"API inside limit: status={ri['status']} errors={json.dumps(ri['errors'])} (skeleton is not decodable, so the browser rejects it AFTER the header check; header check passed: {inside_ok})",
                 f"UI beyond limit: hint mentions size information: {'size information' in snap['resultsText']}; Save disabled: {snap['saveDisabled']}", "UI text: " + snap["resultsText"][:600]])
        safe("T1-C04", "jpeg limit", c04)

        # =============== T1-C05 ===============
        def c05():
            api_page()
            subs, lines, exercised = [], [], 0
            for n in ("mismatch_png_ihdr8x8_idat600x400.png", "mismatch_webp_vp8x16x16_vp8l4000x3000.webp", "mismatch_jpeg_sof8x8_skeleton.jpg"):
                A.ev(JS_DISPOSE)
                n0 = wlen()
                t0 = time.time()
                try:
                    r = api(n, timeout=70)
                    err = None
                except Exception as ex:  # noqa
                    r, err = None, repr(ex)
                dt = round(time.time() - t0, 2)
                time.sleep(0.5)
                try:
                    alive = A.ev("1+1", 5) == 2
                except Exception:
                    alive = False
                leaked = len(workers())
                if r is None or not alive or leaked or dt > 60:
                    sub = "FAIL"
                    lines.append(f"{n}: harness/app problem err={err} alive={alive} leaked workers={leaked} time={dt}s -> FAIL")
                else:
                    plan = r.get("plan") or {}
                    dims = None
                    if r["status"] == "partial":
                        exercised += 1
                        prev = [p for p in r["previews"] if p["kind"] == "original"]
                        dims = (prev[0]["w"], prev[0]["h"]) if prev else None
                    sub = "PASS" if r["status"] in ("failed", "partial") else "FAIL"
                    lines.append(f"{n}: status={r['status']} errors={json.dumps(r['errors'])} warnings={json.dumps(r['warnings'])} original preview size (if decoded)={dims} time={dt}s alive={alive} leaked workers={leaked}")
                subs.append(sub)
            if exercised == 0:
                res = "FAIL" if "FAIL" in subs else "INCONCLUSIVE"
                lines.append("The browser accepted NONE of the mismatched files for decode, so the N1 case (a decodable body larger than its header) was NOT exercised. Without an image encoder a valid mismatched JPEG or WebP body could not be built.")
            else:
                res = agg(subs)
                lines.append(f"{exercised} mismatched file(s) were accepted by the decoder (see 'original preview size' above: compare with the header size 8x8)")
            rec("T1-C05", "Header/body mismatch (N1), observational: defined status, tab alive, no leaked worker; memory not measured", res, lines)
        safe("T1-C05", "mismatch", c05)

        # =============== T1-C06 ===============
        def c06():
            api_page()
            names = [n for n in fx if n.startswith("trunc_") and n != "trunc_png_half.png"] + ["trunc_png_half.png"]
            subs, lines = [], []
            for n in names:
                A.ev(JS_DISPOSE)
                n0 = wlen()
                r = api(n)
                creates = sum(1 for e in wslice(n0) if e["ev"] == "create")
                ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "DECODE_FAILED" and creates == 0
                subs.append("PASS" if ok else "FAIL")
                lines.append(f"API {n}: status={r['status']} errors={json.dumps(r['errors'])} workers={creates} -> {subs[-1]}")
            for n in names:
                snap, _ = ui_scan(fx[n], 30)
                ok = snap["finished"] and snap["saveDisabled"] and "could not be opened as an image" in snap["resultsText"]
                subs.append("PASS" if ok else "FAIL")
                lines.append(f"UI {n}: finished={snap['finished']} saveDisabled={snap['saveDisabled']} message shown={'could not be opened as an image' in snap['resultsText']} -> {subs[-1]}")
            rec("T1-C06", "Truncated input at several cut points (PNG, JPEG skeleton, WebP skeleton): DECODE_FAILED, no worker, UI message, Save disabled", agg(subs), lines)
        safe("T1-C06", "truncated", c06)

        # =============== substituted worker section ===============
        def set_sub(cfg):
            cdp.sub_cfg = cfg

        def recover(tag):
            """Same page, no reload: real worker, benign scan, then Clear."""
            cdp.sub_cfg = None
            snap, _ = ui_scan(fx["qr_benign.png"], 60, reload=False)
            c1 = {"scan finished": snap["finished"], "QR value shown": snap["qrItems"] == [QR["qr_benign.png"][0]], "status partial wording": snap["status"].startswith("The analysis is incomplete"),
                  "aria-busy false": snap["busyResults"] == "false" and snap["busySteps"] == "false"}
            A.ev("document.getElementById('clear-btn').click()")
            time.sleep(0.6)
            st = A.ev(JS_C4F_STATE)
            c2 = {"cleared status": st["status"] == "Scan cleared. Waiting for a screenshot.", "results empty text": st["results"].startswith("Results will appear here"),
                  "Save disabled": st["save"] is True, "aria-busy false after clear": st["busy"] == "false"}
            ok = all(c1.values()) and all(c2.values())
            RECOV[tag] = (ok, {**c1, **c2})

        RECOV = {}

        def precond():
            api_page()
            set_sub({"mode": "benign", "qrValue": "sub-benign"})
            n0 = wlen()
            cdp.sub_served = 0
            r = api("qr_benign.png")
            evs = wslice(n0)
            ready = any(e["ev"] == "msg" and e["type"] == "ready" for e in evs)
            SUBFLAG["ok"] = bool(r["status"] == "partial" and ready and cdp.sub_served >= 1 and r["qr"]["items"] == [{"value": "sub-benign"}])
            print(f"\n[PRECONDITION substituted worker] ok={SUBFLAG['ok']} status={r['status']} ready seen={ready} substitutes served={cdp.sub_served} qr={json.dumps(r['qr'])}")
            print("    fetch log: " + json.dumps(cdp.fetch_log[-4:]))
            cdp.sub_cfg = None
        safe("PRECOND", "sub handshake", precond)

        def need_sub(tid, name):
            if not SUBFLAG["ok"]:
                rec(tid, name, "INCONCLUSIVE", ["Precondition failed: the benign substitute worker could not complete a scan, so every substituted-worker test is INCONCLUSIVE."])
                return False
            return True

        # ---- T1-C07 ----
        def c07():
            if not need_sub("T1-C07", "hostile worker error codes"):
                return
            api_page()
            cases = [("constructor", {"code": "constructor"}), ("__proto__", {"code": "__proto__"}), ("toString", {"code": "toString"}), ("hasOwnProperty", {"code": "hasOwnProperty"}),
                     ("lower-case decode_failed", {"code": "decode_failed"}), ("10,000-character code", {"code": "X" * 10000}), ("number 42", {"code": 42}), ("object {a:1}", {"code": {"a": 1}}),
                     ("missing code", {"omitCode": True}), ("CONTROL well-formed DECODE_FAILED", {"code": "DECODE_FAILED"})]
            mark = len(cdp.events)
            subs, lines = [], []
            for label, spec in cases:
                control = label.startswith("CONTROL")
                set_sub({"mode": "error", **spec})
                A.ev(JS_DISPOSE)
                r = api("qr_benign.png")
                code = r["errors"][0]["code"] if r["errors"] else None
                snap, _ = ui_scan(fx["qr_benign.png"], 40, reload=False)
                hits = sweep(snap)
                if control:
                    lines.append(f"{label}: API status={r['status']} code={code} (informational: a well-formed code passes through) | UI sweep hits {hits}")
                    continue
                ok = (r["status"] == "failed" and code == "PROCESSING_FAILED" and len(code) <= 60 and "Processing did not finish" in snap["resultsText"] and not hits and snap["busyResults"] == "false" and snap["finished"])
                subs.append("PASS" if ok else "FAIL")
                lines.append(f"{label}: API status={r['status']} code={code!r} (page fallback is PROCESSING_FAILED) | UI notice 'Processing did not finish' shown={'Processing did not finish' in snap['resultsText']} sweep hits={hits} aria-busy={snap['busyResults']} -> {subs[-1]}")
            errs = A.ev("window.__errs"); exc = exc_count(mark)
            lines.append(f"uncaught page errors during test: window errors={json.dumps(errs)} Runtime.exceptionThrown(page)={exc}")
            if errs or exc:
                subs.append("FAIL")
            recover("C07")
            lines.append(f"recovery after this case (same page): {json.dumps(RECOV['C07'])}")
            rec("T1-C07", "Hostile worker error codes (substituted worker): known fallback, defined UI message, no leak text, no unclipped code", agg(subs), lines)
        safe("T1-C07", "codes", c07)

        # ---- T1-C09 ----
        def c09():
            if not need_sub("T1-C09", "hostile step ids in result"):
                return
            api_page()
            mark = len(cdp.events)
            ids = ["constructor", "__proto__", "toString", "hasOwnProperty", "grayscale", "valueOf", "X" * 100, 123, None, {"a": 1}]
            set_sub({"mode": "hostile_ids", "ids": ids})
            A.ev(JS_DISPOSE)
            r = api("qr_benign.png")
            known = {"grayscale", "upscale", "contrast", "threshold"}
            got_ids = [s["id"] for s in (r["plan"] or {"steps": []})["steps"]] + [a["id"] for a in r["applied"]]
            snap, _ = ui_scan(fx["qr_benign.png"], 40, reload=False)
            hits = sweep(snap)
            errs = A.ev("window.__errs"); exc = exc_count(mark)
            ok = r["status"] == "partial" and set(got_ids) <= known and not hits and snap["finished"] and snap["busyResults"] == "false" and not errs and not exc
            recover("C09")
            rec("T1-C09", "Hostile step ids in a result (plan and applied): unknown ids dropped, rendered text clean", "PASS" if ok else "FAIL",
                [f"API status={r['status']} step ids kept={got_ids} (all known: {set(got_ids) <= known})", f"UI sweep hits={hits}; finished={snap['finished']} aria-busy={snap['busyResults']}", f"page errors: {json.dumps(errs)} exceptions={exc}",
                 "UI steps text: " + snap["stepsText"][:600], f"recovery: {json.dumps(RECOV['C09'])}"])
        safe("T1-C09", "ids", c09)

        # ---- T1-C11 ----
        def c11():
            if not need_sub("T1-C11", "unprompted CANCELLED"):
                return
            api_page()
            set_sub({"mode": "unprompted_cancelled"})
            A.ev(JS_DISPOSE)
            n0 = wlen()
            r1 = api("qr_benign.png")
            time.sleep(0.5)
            ev1 = wslice(n0)
            terms1 = sum(1 for e in ev1 if e["ev"] == "terminate")
            set_sub({"mode": "benign"})
            n1 = wlen()
            r2 = api("qr_benign.png")
            creates2 = sum(1 for e in wslice(n1) if e["ev"] == "create")
            ok = terms1 == 1 and creates2 == 1 and r2["status"] == "partial"
            rec("T1-C11", "Worker-sent CANCELLED with no abort terminates the worker (N3); next scan creates a new worker", "PASS" if ok else "FAIL",
                [f"first scan: status={r1['status']} errors={json.dumps(r1['errors'])}; terminate count={terms1} (expected 1)", "worker log (first scan):"] + ["  " + x for x in fmt_w(ev1)] +
                [f"second scan: status={r2['status']} worker creates={creates2} (expected 1)"])
        safe("T1-C11", "n3", c11)

        # ---- T1-C13 ----
        def c13():
            if not need_sub("T1-C13", "malformed results"):
                return
            api_page()
            mark = len(cdp.events)
            subs, lines = [], []
            for v in ("steps_not_array", "null_elements", "plan_string", "previews_not_array", "qr_missing"):
                set_sub({"mode": "malformed", "variant": v})
                snap, _ = ui_scan(fx["qr_benign.png"], 40, reload=False)
                hits = sweep(snap)
                ok = snap["finished"] and snap["busyResults"] == "false" and snap["busySteps"] == "false" and not snap["status"].startswith("Processing") and snap["saveDisabled"] and not hits
                subs.append("PASS" if ok else "FAIL")
                lines.append(f"{v}: finished={snap['finished']} aria-busy={snap['busyResults']}/{snap['busySteps']} status={snap['status'][:90]!r} saveDisabled={snap['saveDisabled']} sweep={hits} -> {subs[-1]}")
            errs = A.ev("window.__errs"); exc = exc_count(mark)
            lines.append(f"uncaught page errors: {json.dumps(errs)} exceptions={exc}")
            if errs or exc:
                subs.append("FAIL")
            recover("C13")
            lines.append(f"recovery: {json.dumps(RECOV['C13'])}")
            rec("T1-C13", "Malformed results through the UI: UI ends in a defined state (not stuck busy), no uncaught app exception", agg(subs), lines)
        safe("T1-C13", "malformed", c13)

        # ---- T1-C14 ----
        def c14():
            if not need_sub("T1-C14", "caps"):
                return
            api_page()
            mark = len(cdp.events)
            subs, lines = [], []
            for v in ("qr_items", "qr_value", "previews", "preview_big", "warnings"):
                set_sub({"mode": "caps", "variant": v})
                A.ev(JS_DISPOSE)
                r = api("qr_benign.png", timeout=90)
                snap, _ = ui_scan(fx["qr_benign.png"], 60, reload=False)
                hits = sweep(snap)
                items = r["qr"]["items"]
                prev = r["previews"]
                subw = [w for w in r["warnings"] if w.startswith("SUBWARN")]
                api_checks = {"qr items <= 1": len(items) <= 1, "qr value <= 4096 chars": all(len(i["value"]) <= 4096 for i in items), "previews <= 4": len(prev) <= 4,
                              "each preview side <= 1280": all(p["w"] <= 1280 and p["h"] <= 1280 for p in prev), "total preview pixels <= 4*1280*1280": sum(p["w"] * p["h"] for p in prev) <= 4 * 1280 * 1280,
                              "worker-supplied warnings (SUBWARN) <= 20": len(subw) <= 20, "no 'undefined' in warnings/errors": "undefined" not in json.dumps([r["warnings"], r["errors"]])}
                dom_checks = {"DOM QR list items <= 1": len(snap["qrItems"]) <= 1, "DOM canvases <= 4": len(snap["canvases"]) <= 4, "DOM canvas sides <= 1280": all(c["w"] <= 1280 and c["h"] <= 1280 for c in snap["canvases"]),
                              "sweep clean": not hits, "UI finished": snap["finished"]}
                ok = all(api_checks.values()) and all(dom_checks.values())
                subs.append("PASS" if ok else "FAIL")
                lines.append(f"--- {v}: status={r['status']} qr items={len(items)} previews={[(p['kind'], p['w'], p['h']) for p in prev]} SUBWARN count={len(subw)} total warnings={len(r['warnings'])} (page adds NOT_IMPLEMENTED) -> {subs[-1]}")
                lines += [f"  {k}: {x}" for k, x in {**api_checks, **dom_checks}.items() if not x] + [f"  sweep hits: {hits}"]
            errs = A.ev("window.__errs"); exc = exc_count(mark)
            lines.append(f"uncaught page errors: {json.dumps(errs)} exceptions={exc}")
            if errs or exc:
                subs.append("FAIL")
            recover("C14")
            lines.append(f"recovery: {json.dumps(RECOV['C14'])}")
            rec("T1-C14", "Caps on QR items/value, previews, preview size, warnings (API object and DOM)", agg(subs), lines)
        safe("T1-C14", "caps", c14)

        # ---- T1-C15 ----
        def c15():
            if not need_sub("T1-C15", "progress flood"):
                return
            api_page()
            set_sub({"mode": "benign"})
            ctl = A.ev(fill(JS_FLOOD, NAME="qr_benign.png"), 60)
            set_sub({"mode": "flood", "count": 100000})
            A.ev(JS_DISPOSE)
            r = A.ev(fill(JS_FLOOD, NAME="qr_benign.png"), 120)
            ok_cnt = r["flood"] <= 50
            ok_stall = r["maxGapMs"] < 2000
            accepted = r["s"]["status"] == "partial"
            res = "FAIL" if (not ok_cnt or not ok_stall) else ("PASS" if accepted else "REVIEW")
            recover("C15")
            rec("T1-C15", "Progress flooding (100,000 messages with the right id): count cap, main-thread stall, result still accepted", res,
                [f"control (benign worker): longest timer gap {ctl['maxGapMs']} ms, total {ctl['totalMs']} ms", f"flood: onProgress calls with stage 'flood' = {r['flood']} (limit 50); all onProgress calls = {r['allProgress']}; longest timer gap = {r['maxGapMs']} ms (limit < 2000); total call {r['totalMs']} ms",
                 f"result accepted: {accepted} (status={r['s']['status']} errors={json.dumps(r['s']['errors'])})", f"recovery: {json.dumps(RECOV['C15'])}"])
        safe("T1-C15", "flood", c15)

        # ---- T1-C16 ----
        def c16():
            if not need_sub("T1-C16", "abort inside grace"):
                return
            api_page()
            set_sub({"mode": "slow", "delay": 300})
            A.ev(JS_DISPOSE)
            r = A.ev(fill(JS_C16, NAME="qr_benign.png"), 60)
            s = r["s"]
            if not r["abortScheduled"] or not r["abortFired"]:
                res = "INCONCLUSIVE"
            else:
                res = "PASS" if (s["status"] == "failed" and s["errors"] and s["errors"][0]["code"] == "CANCELLED" and len(s["previews"]) == 0) else "FAIL"
            recover("C16")
            rec("T1-C16", "Abort at +100 ms after first progress; substitute replies at +300 ms (inside the 1.5 s grace): no partial data returned", res,
                [f"abort scheduled={r['abortScheduled']} fired={r['abortFired']}; status={s['status']} errors={json.dumps(s['errors'])} previews returned={len(s['previews'])} qr={json.dumps(s['qr'])}; call {r['totalMs']} ms", f"recovery: {json.dumps(RECOV['C16'])}"])
        safe("T1-C16", "grace", c16)

        # ---- T1-C17 ----
        def c17():
            if not need_sub("T1-C17", "idle crash"):
                return
            api_page()
            set_sub({"mode": "coop_then_throw"})
            A.ev(JS_DISPOSE)
            n0 = wlen()
            res1 = A.ev(fill(JS_ABORT, NAME="qr_benign.png", STAGES=["preprocess"]), 60)
            time.sleep(1.0)
            ev1 = wslice(n0)
            coop = any(e["ev"] == "msg" and e["type"] == "error" and e.get("code") == "CANCELLED" for e in ev1)
            crashed = any(e["ev"] == "onerror" for e in ev1)
            first_ok = res1["summ"]["status"] == "failed" and res1["summ"]["errors"][0]["code"] == "CANCELLED"
            set_sub({"mode": "benign"})
            n1 = wlen()
            t0 = time.time()
            r2 = api("qr_benign.png", "{timeoutMs:15000}", 60)
            dt = round(time.time() - t0, 2)
            creates2 = sum(1 for e in wslice(n1) if e["ev"] == "create")
            if not (coop and crashed and first_ok):
                res = "INCONCLUSIVE"
            else:
                res = "PASS" if (creates2 == 1 and dt < 10 and r2["status"] == "partial") else "FAIL"
            rec("T1-C17", "Idle crashed session is evicted: cooperative cancel (worker kept idle), then uncaught worker error; next scan gets a NEW worker in < 10 s", res,
                [f"first scan: status={res1['summ']['status']} errors={json.dumps(res1['summ']['errors'])}; cooperative CANCELLED seen={coop}; worker 'error' event seen={crashed}", "worker log (first scan + crash):"] + ["  " + x for x in fmt_w(ev1)] +
                [f"second scan: status={r2['status']} errors={json.dumps(r2['errors'])} worker creates={creates2} time={dt} s (limit 10 s; options.timeoutMs=15000 bounds a stuck run)"])
        safe("T1-C17", "idle crash", c17)

        # ---- T1-C18 ----
        def c18():
            if not need_sub("T1-C18", "id gating"):
                return
            api_page()
            set_sub({"mode": "decoys"})
            A.ev(JS_DISPOSE)
            r = A.ev(fill(JS_C18, NAME="qr_benign.png"), 60)
            s = r["s"]
            ok = s["status"] == "partial" and s["qr"]["items"] == [{"value": "sub-correct"}] and not s["errors"] and "decoy" not in r["stages"]
            rec("T1-C18", "Reply id gating: wrong-id and id-less result/error/progress decoys ignored; the correct reply completes the scan", "PASS" if ok else "FAIL",
                [f"status={s['status']} qr={json.dumps(s['qr'])} errors={json.dumps(s['errors'])} progress stages seen by onProgress={r['stages']} ('decoy' must be absent)"])
        safe("T1-C18", "decoys", c18)
        cdp.sub_cfg = None

        # =============== T1-C12 ===============
        def c12():
            api_page()
            A.ev(JS_DISPOSE)
            n0 = wlen()
            res = A.ev(fill(JS_ABORT, NAME="big_lowc_uneven_2400x1600.png", STAGES=["preprocess", "qr", "previews"]), 60)
            s = res["summ"]
            time.sleep(2.2)
            ev1 = wslice(n0)
            terms_between = sum(1 for e in ev1 if e["ev"] == "terminate")
            n1 = wlen()
            rr = api("qr_benign.png")
            ev2 = wslice(n1)
            creates2 = sum(1 for e in ev2 if e["ev"] == "create")
            if res["abortToSettleMs"] is None or s["status"] == "partial":
                result = "INCONCLUSIVE"
            else:
                result = "PASS" if (s["status"] == "failed" and s["errors"][0]["code"] == "CANCELLED" and terms_between == 0 and creates2 == 0 and rr["status"] == "partial") else "FAIL"
            rec("T1-C12", "Real cooperative abort: worker REUSED (no terminate between abort and second scan, second scan creates no worker)", result,
                [f"abort result: status={s['status']} errors={json.dumps(s['errors'])}", f"terminates between abort and second scan: {terms_between} (expected 0)", f"second scan creates: {creates2} (expected 0); status={rr['status']}", "worker log (abort):"] + ["  " + x for x in fmt_w(ev1)] + ["worker log (second scan):"] + ["  " + x for x in fmt_w(ev2)])
        safe("T1-C12", "reuse", c12)

        # =============== T1-C19 ===============
        def c19():
            api_page()
            A.ev(JS_DISPOSE)
            n0 = wlen()
            lines, ok = [], True
            for i in range(1, 6):
                r = api("qr_benign.png")
                time.sleep(0.3)
                w1 = len(workers())
                if w1:
                    time.sleep(1.0)
                    w2 = len(workers())
                else:
                    w2 = 0
                ok = ok and w2 == 0 and r["status"] == "partial"
                lines.append(f"scan {i}: status={r['status']} worker targets 0.3 s after result={w1}; re-read after 1 s={w2}")
            evs = wslice(n0)
            creates = sum(1 for e in evs if e["ev"] == "create")
            terms = sum(1 for e in evs if e["ev"] == "terminate")
            ok = ok and creates == 5 and terms == 5
            lines.append(f"creates={creates} terminates={terms} (expected 5 each)")
            rec("T1-C19", "Terminate after result: no live worker target after each of 5 sequential scans; 5 creates and 5 terminates", "PASS" if ok else "FAIL", lines)
        safe("T1-C19", "terminate after", c19)

        # =============== T1-C20 ===============
        def c20():
            tags = ["C07", "C09", "C13", "C14", "C15", "C16"]
            lines, bad, miss = [], [], []
            for t in tags:
                if t not in RECOV:
                    miss.append(t); lines.append(f"{t}: recovery not run (the hostile test did not reach it)")
                else:
                    ok, d = RECOV[t]
                    lines.append(f"{t}: {'ok' if ok else 'FAILED'} {json.dumps(d)}")
                    if not ok: bad.append(t)
            res = "FAIL" if bad else ("INCONCLUSIVE" if miss else "PASS")
            rec("T1-C20", "Stuck-state recovery: after each hostile case, in the SAME page, a real benign scan completes and Clear returns the UI to empty", res, lines)
        safe("T1-C20", "recovery", c20)

        # =============== T1-B02 ===============
        def b02():
            api_page()
            lines, subs = [], []
            for label, name in (("after a benign QR scan", "qr_benign.png"), ("after a failed scan", "corrupt_idat.png")):
                snap, _ = ui_scan(fx[name], 40, reload=False)
                time.sleep(1.0)
                st = A.ev(JS_STORAGE, 30)
                ck = cdp.send("Network.getAllCookies", {}, A.sid)["cookies"]
                rec_ok = isinstance(st["records"], dict) and st["records"].get("stores") in (["savedResults"], []) and all(v == 0 for v in (st["records"].get("counts") or {}).values())
                ok = (set(st["dbs"]) <= {"scamshield@1"} and rec_ok and st["ls"] == 0 and st["ss"] == 0 and st["caches"] == [] and st["sw"] == 0 and st["cookie"] == "" and not ck and st["opfs"] == [])
                inc = isinstance(st["opfs"], str)
                subs.append("INCONCLUSIVE" if (inc and not ok) else ("PASS" if ok else "FAIL"))
                lines.append(f"{label}: scan finished={snap['finished']} {json.dumps(st)} CDP cookies={json.dumps(ck)} workers alive={len(workers())} -> {subs[-1]}")
            lines.append("Inventory (docs/storage/inventory.md): the only store is IndexedDB scamshield v1 / savedResults, written only on explicit Save; an empty database created at page load is expected.")
            rec("T1-B02", "Persistence after real scans: IndexedDB, localStorage, sessionStorage, Cache Storage, service workers, cookies, OPFS", agg(subs), lines)
        safe("T1-B02", "storage", b02)

        # =============== T1-A17 (C8) ===============
        def a17():
            cases = [("qr_benign.png", "benign QR scan"), ("qr_hostile.png", "hostile QR scan"), ("hic_large_1000x700.png", "no-QR image"), ("corrupt_idat.png", "corrupt file")]
            subs, lines = [], []
            claim_rx = re.compile(r"(?<!not )(?<!did not )\bcomplete[d]?\b", re.I)
            for n, label in cases:
                snap, _ = ui_scan(fx[n], 60)
                api_page()
                r = api(n)
                text = snap["status"] + " " + snap["resultsText"]
                hit_a = r["status"] == "complete"
                hit_b = any("outcome-complete" in o for o in snap["outcomeP"])
                hit_c = "All parts finished running" in text
                hit_d = bool(claim_rx.search(text))
                ocr_row = snap["parts"].get("Text reading (OCR)")
                other = {"API ocr is null": r["ocr"] is None, "UI Save button disabled": snap["saveDisabled"] is True}
                if n != "corrupt_idat.png":
                    other["OCR row does not say Read"] = ocr_row is not None and not ocr_row.startswith("Read")
                    other["partial status shows an 'incomplete' notice"] = "incomplete" in snap["resultsText"].lower()
                ok = not (hit_a or hit_b or hit_c or hit_d) and all(other.values())
                subs.append("PASS" if ok else "FAIL")
                lines += [f"--- {label} ({n}) -> {subs[-1]}", f"(a) API status complete: {hit_a}; (b) outcome-complete element: {hit_b}; (c) 'All parts finished running': {hit_c}; (d) positive 'complete' claim not preceded by 'not '/'did not ': {hit_d}"] + [f"{k}: {v}" for k, v in other.items()] + [f"API: status={r['status']} errors={json.dumps(r['errors'])}", "UI status: " + snap["status"], "UI outcome: " + json.dumps(snap["outcomeP"]), "UI parts: " + json.dumps(snap["parts"])]
            rec("T1-A17", "Status integrity on four inputs: no completion claim (REWRITTEN C8 rule; the earlier non-claim checks are kept)", agg(subs), lines)
        safe("T1-A17", "status", a17)

        # =============== T1-A16 (C7a) ===============
        def a16():
            api_page()
            A.ev(JS_DISPOSE)
            time.sleep(0.5)
            r = api("qr_benign.png")
            n0 = wlen()
            A.ev("window.__keep = 1")
            # a scan that is still running when dispose is called gives a live worker to dispose
            A.ev("""(async()=>{const ex=await import('/js/extraction/index.js'); window.__p = ex.extractFromImage(__mk('big_lowc_uneven_2400x1600.png'),{}); return 1;})()""")
            until(lambda: len(workers()) >= 1, 15, 0.05)
            before = workers()
            alive_before = [s for s, v in cdp.sessions.items() if v["alive"]]
            A.ev(JS_DISPOSE)
            time.sleep(1.0)
            after = workers()
            evs = wslice(n0)
            alive_after = [s for s, v in cdp.sessions.items() if v["alive"]]
            rec("T1-A16", "Worker target gone after disposeExtraction() (a scan is started so a live worker exists to dispose)", "PASS" if (len(before) >= 1 and len(after) == 0 and any(e["ev"] == "terminate" for e in evs) and not alive_after) else "FAIL",
                [f"earlier scan status={r['status']}", f"worker targets before dispose: {[t['url'] for t in before]}", f"worker targets after dispose (1 s later): {[t['url'] for t in after]}", f"worker sessions alive before/after: {len(alive_before)}/{len(alive_after)}", "log:"] + ["  " + x for x in fmt_w(evs)])
        safe("T1-A16", "dispose", a16)

        # =============== T1-D01 ===============
        def d01():
            api_page()
            C = A.ev("import('/js/extraction/index.js').then(m=>m.PIPELINE_CONSTANTS)")
            doc = open(os.path.join(REPO, "docs/architecture/extraction-pipeline.md")).read()
            wtxt = open(os.path.join(REPO, "public/workers/opencv/opencv-worker.js")).read()
            utxt = open(os.path.join(REPO, "public/js/ui/upload.js")).read()
            checks = []

            def doc_num(rx, group=1):
                m = re.search(rx, doc)
                return float(m.group(group)) if m else None

            def cmp(label, docv, codev):
                if docv is None:
                    checks.append((label, "not documented in extraction-pipeline.md", codev, None)); return
                checks.append((label, docv, codev, docv == codev))
            cmp("source pixel cap (50e6)", (doc_num(r"more than (\d+)e6 pixels") or 0) * 1e6 if doc_num(r"more than (\d+)e6 pixels") else None, C["MAX_SOURCE_PIXELS"])
            cmp("header read KB (512)", doc_num(r"first (\d+) KB of the file"), C["HEADER_READ_BYTES"] / 1024)
            cmp("long side px (3000)", doc_num(r"long side is over (\d+) px"), C["MAX_LONG_SIDE"])
            wp = doc_num(r"Worker input cap\*\*: (\d+)e6 pixels")
            cmp("worker input cap, doc vs page MAX_PROCESS_PIXELS (12e6)", wp * 1e6 if wp else None, C["MAX_PROCESS_PIXELS"])
            m = re.search(r"var MAX_INPUT_PIXELS = ([\d.e]+);", wtxt)
            wcode = float(m.group(1)) if m else None
            checks.append(("worker file MAX_INPUT_PIXELS equals page MAX_PROCESS_PIXELS", wcode, C["MAX_PROCESS_PIXELS"], wcode == C["MAX_PROCESS_PIXELS"]))
            cmp("plan steps cap (12)", doc_num(r"at most (\d+) plan steps"), C["MAX_PLAN_STEPS"])
            cmp("params cap (20)", doc_num(r"at most (\d+) params"), C["MAX_PARAMS"])
            cmp("QR items cap (1)", doc_num(r"at most (\d+) QR item"), C["MAX_QR_ITEMS"])
            cmp("QR value characters (4096)", doc_num(r"at most (\d+) characters"), C["MAX_QR_VALUE_LENGTH"])
            cmp("previews cap (4)", doc_num(r"at most (\d+) previews"), C["MAX_PREVIEWS"])
            cmp("preview side (1280)", doc_num(r"each side at most (\d+)"), C["MAX_PREVIEW_SIDE"])
            m = re.search(r"total at most (\d+) x (\d+) x (\d+)", doc)
            cmp("preview total pixels (4 x 1280 x 1280)", float(int(m.group(1)) * int(m.group(2)) * int(m.group(3))) if m else None, C["MAX_PREVIEW_TOTAL_PIXELS"])
            cmp("warnings cap (20)", doc_num(r"at most (\d+) warnings"), C["MAX_WARNINGS"])
            cmp("progress messages cap (50)", doc_num(r"at most (\d+) `progress` messages"), C["MAX_PROGRESS_MESSAGES"])
            mb = re.search(r"maxBytes:\s*(\d+)\s*\*\s*1024\s*\*\s*1024", utxt)
            checks.append(("file size limit (upload.js maxBytes, MB)", "documented elsewhere? " + ("yes" if re.search(r"10 MB", doc) else "not documented in extraction-pipeline.md"), int(mb.group(1)) if mb else None, None))
            mism = [c for c in checks if c[3] is False]
            sentence = "not a bound on decode memory" in doc and "NOT guaranteed" in doc
            bad_claim = re.search(r"(bounds|limits|caps) (the )?decode memory|protects against decompression|prevents (a )?decompression", doc, re.I)
            lines = [f"{lbl}: doc={dv} code={cv} -> {'equal' if ok else ('NOT DOCUMENTED / info' if ok is None else 'MISMATCH')}" for lbl, dv, cv, ok in checks]
            lines.append(f"doc contains 'not a bound on decode memory' and 'NOT guaranteed': {sentence}; doc contains a memory-bound claim: {bool(bad_claim)}")
            for l in doc.splitlines():
                if "best-effort early rejection" in l or "a full-size decode of up to about 200 MB" in l:
                    lines.append("WORDING FOR HUMAN JUDGMENT (verbatim): " + l)
            rec("T1-D01", "Size-limit documentation matches PIPELINE_CONSTANTS and the worker constant; doc does not claim a decode-memory bound", "PASS" if (not mism and sentence and not bad_claim) else "FAIL", lines)
        safe("T1-D01", "docs", d01)

        # =============== T1-A15 (C4g) ===============
        def a15():
            api_page()
            A.ev(JS_DISPOSE)
            A.set_fetch("hold")
            cdp.fetch_log.clear(); cdp.held.clear()
            n0 = wlen()
            t0 = time.time()
            r = api("qr_benign.png", timeout=90)
            took = round(time.time() - t0, 1)
            time.sleep(0.5)
            evs = wslice(n0)
            held = len(cdp.held)
            for sid, rid in list(cdp.held):
                try: cdp.send("Fetch.failRequest", {"requestId": rid, "errorReason": "Failed"}, sid, 3)
                except Exception: pass
            A.set_fetch(None)
            ok = r["status"] == "failed" and r["errors"] and r["errors"][0]["code"] == "TIMEOUT" and 34 <= took <= 40 and any(e["ev"] == "terminate" for e in evs)
            rec("T1-A15", "Init watchdog: opencv.js request held; TIMEOUT between 34 and 40 s and the worker terminated", "PASS" if (ok and held) else ("INCONCLUSIVE" if not held else "FAIL"),
                [f"status={r['status']} errors={json.dumps(r['errors'])}; call took {took} s; held requests={held}", "interception log: " + json.dumps(cdp.fetch_log), "worker log:"] + ["  " + x for x in fmt_w(evs)])
        safe("T1-A15", "watchdog", a15)

        # =============== T1-A18 (C7-net, console) ===============
        def a18():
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
            ws = [e["method"] for e in cdp.events if e["method"].startswith("Network.webSocket") or e["method"] == "Network.eventSourceMessageReceived"]
            ph1 = sorted({u for i, _, u in allr if marks["load_start"] <= i < marks["load_end"]})
            log = open(srv_log).read().splitlines()
            gets = [l.split('"')[1] for l in log if '"' in l]
            rec("T1-A18", "Network observation across the whole Tier 1 browser batch (page + worker sessions); NOT the privacy verification",
                "PASS" if (not nonloop and not ws) else "FAIL",
                [f"total requestWillBeSent events: {len(allr)}", f"NON-LOOPBACK requests: {nonloop}", f"data: URLs: {len(data)}", f"websocket/eventsource events: {ws}", f"substituted worker scripts served by CDP: {cdp.sub_served}",
                 "Phase 1 (page load) request URLs: " + json.dumps(ph1), "distinct (session, path) -> count:"] + [f"  {k[0]:6} {k[1]} x{v}" for k, v in sorted(by.items())] +
                ["server-side request lines (distinct counts):"] + [f"  {l} x{gets.count(l)}" for l in sorted(set(gets))] +
                ["Limits: CDP page/worker-level only (no NetLog); Chrome browser-background traffic not visible; resolver rule maps non-loopback names to NOTFOUND (IP literals would not be blocked but would be listed); no CSP; T1-B01 runs in its own Chrome and is NOT included here."])
            errs = []
            for e in cdp.events:
                p = e["params"]
                if e["method"] == "Runtime.exceptionThrown":
                    errs.append("exception: " + json.dumps(p["exceptionDetails"])[:240])
                elif e["method"] == "Runtime.consoleAPICalled" and p["type"] in ("error", "assert"):
                    errs.append("console." + p["type"] + ": " + json.dumps(p["args"])[:240])
                elif e["method"] == "Log.entryAdded" and p["entry"]["level"] == "error":
                    errs.append("log error: " + json.dumps({k: p["entry"].get(k) for k in ("source", "text", "url")})[:240])
            print(f"\n[T1-A18 console] REVIEW (observation): {len(errs)} console errors/exceptions (many are expected from the failure tests)")
            for e in errs[:40]:
                print("    " + e)
        safe("T1-A18", "network", a18)
    finally:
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
        print("\nPROCESS CLEANUP (main phase): processes still matching this run's profile dir or dev-server port:", left if left else "none")
    if PREFLIGHT:
        return

    # =============== T1-B01 (unchanged script, own Chrome, own port) ===============
    BASELINE = {"C1": "PASS", "C1-fav": "REVIEW", "C1b": "PASS", "C4": "PASS", "C8a": "PASS", "C2a": "PASS", "C2b": "PASS", "C2c": "PASS", "C2d": "PASS", "C2e": "PASS", "C2f": "PASS", "C3": "PASS", "C9": "PASS",
                "C5-UI": "REVIEW", "C5a": "PASS", "C5b": "PASS", "C5c": "PASS", "C5d": "PASS", "C5e": "PASS", "C8b": "PASS", "C8b-tab": "REVIEW", "C8c": "REVIEW", "C6a": "REVIEW", "C6b": "PASS", "C6c": "PASS",
                "C7a": "PASS", "C7b": "PASS", "C7c": "PASS", "C7d": "PASS", "C7e": "PASS", "NET": "PASS"}

    def b01():
        wd = os.path.join(WORK, "b01")
        shutil.rmtree(wd, ignore_errors=True)
        os.makedirs(wd)
        cmd = [sys.executable, "-I", os.path.join(REPO, "tests", "mvp_ui_storage_check.py"), CHROME, wd, "8765"]
        print("\n[T1-B01] running: " + " ".join(cmd))
        t0 = time.time()
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
            out, rc, to = p.stdout + (("\nSTDERR:\n" + p.stderr) if p.stderr.strip() else ""), p.returncode, False
        except subprocess.TimeoutExpired as ex:
            out, rc, to = (ex.stdout or b"").decode() if isinstance(ex.stdout, bytes) else (ex.stdout or ""), None, True
        print(f"[T1-B01] finished in {round(time.time() - t0)} s, exit code {rc}, timed out: {to}. FULL OUTPUT OF tests/mvp_ui_storage_check.py FOLLOWS (unchanged script):")
        print("-----8<----- B01 output -----8<-----")
        print(out)
        print("-----8<----- end B01 output -----8<-----")
        new = {}
        if "SUMMARY" in out:
            for l in out.split("SUMMARY", 1)[1].strip().splitlines():
                parts = l.split(None, 2)
                if len(parts) >= 2:
                    new[parts[0]] = parts[1]
        diffs = [(k, BASELINE.get(k), new.get(k)) for k in sorted(set(BASELINE) | set(new)) if BASELINE.get(k) != new.get(k)]
        regress = [d for d in diffs if d[1] == "PASS" and d[2] == "FAIL" or d[2] == "FAIL"]
        if to or not new:
            res = "INCONCLUSIVE"
        elif regress:
            res = "FAIL"
        elif diffs:
            res = "REVIEW"
        else:
            res = "PASS"
        rec("T1-B01", "tests/mvp_ui_storage_check.py unchanged against current code vs the 2026-11-21 results", res,
            [f"exit code {rc}; timed out {to}; check IDs now: {len(new)}; baseline IDs: {len(BASELINE)}", "differences (id, 2026-11-21, now): " + json.dumps(diffs), "regressions (FAIL now): " + json.dumps(regress), "full output printed above"])
    safe("T1-B01", "b01", b01)

    time.sleep(0.5)
    ps = subprocess.run(["ps", "-axo", "pid,command"], capture_output=True, text=True).stdout.splitlines()
    left = [l for l in ps if (WORK in l or "dev-server.py" in l or "remote-debugging-pipe" in l) and "ps -axo" not in l]
    print("\nPROCESS CLEANUP (final): processes matching the work dir, dev-server.py or remote-debugging-pipe:", left if left else "none")
    got2 = sha(OPENCV_FILE)
    print("ENV: opencv.js SHA-256 (end):", got2, "| unchanged:", got2 == got)

    print("\nSUMMARY")
    for tid in sorted(set(ORDER) | set(RES), key=lambda t: (t.split("-")[1][0] if "-" in t else "", t)):
        r, n = RES[tid]
        print(f"{tid:9} {r:13} {n[:120]}")
    from collections import Counter
    print("COUNTS:", dict(Counter(r for r, _ in RES.values())), "| tests recorded:", len(RES))


if __name__ == "__main__":
    main()
