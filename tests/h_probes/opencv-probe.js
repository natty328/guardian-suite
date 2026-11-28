// Forge test-only worker (NOT application code). Served by tests/combined_verification_2.py under three URLs:
//   /workers/opencv/h5-probe.js    -> matches the real rule "/workers/opencv/*": the exact W-OPENCV header (proposed)
//   /__forge/weak-opencv-probe.js  -> no CSP header at all (deliberately weaker baseline, shows the test can fail)
// It starts OpenCV.js the way the real worker does (importScripts of /vendor/opencv/opencv.js), decodes a synthetic QR PNG with
// cv.QRCodeDetector, then tries things the policy should forbid, and reports every securitypolicyviolation event it received.
// Synthetic data only; every external name is a .test name and cannot resolve (the harness maps all non-loopback names to NOTFOUND).
'use strict';
var out = { viol: [], res: {}, init: null, qr: null, tag: null };
self.addEventListener('securitypolicyviolation', function (e) { out.viol.push({ d: e.effectiveDirective, b: String(e.blockedURI || '').slice(0, 90), disp: e.disposition }); });
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
function rec(name, fn) {
  return Promise.resolve().then(fn).then(function (v) { out.res[name] = v; }, function (e) { out.res[name] = 'threw:' + (e && e.name) + ':' + String((e && e.message) || '').slice(0, 90); });
}
function initCv() {
  return new Promise(function (resolve, reject) {
    var timer = setTimeout(function () { reject(new Error('init timeout 60 s')); }, 60000);
    var mod = (self.Module && typeof self.Module === 'object') ? self.Module : {};
    var ready = false, onReady = null;
    mod.onRuntimeInitialized = function () { ready = true; if (onReady) onReady(); };
    self.Module = mod;
    importScripts('/vendor/opencv/opencv.js');
    var lib = self.cv;
    if (lib && typeof lib.then === 'function') { lib.then(function (m) { clearTimeout(timer); resolve({ cv: (m && typeof m.Mat === 'function') ? m : self.cv }); }, function (e) { clearTimeout(timer); reject(e); }); }
    else if (lib && typeof lib.Mat === 'function') { clearTimeout(timer); resolve({ cv: lib }); }
    else { onReady = function () { clearTimeout(timer); resolve({ cv: lib }); }; if (ready) onReady(); }
  });
}
function nestedWorker(url) {
  return new Promise(function (resolve) {
    var w;
    try { w = new Worker(url); } catch (e) { resolve('threw:' + e.name); return; }
    var done = false;
    function fin(v) { if (!done) { done = true; try { w.terminate(); } catch (e) {} resolve(v); } }
    w.onmessage = function (ev) { fin('STARTED (message: ' + String(ev.data).slice(0, 40) + ')'); };
    w.onerror = function (ev) { try { ev.preventDefault(); } catch (e) {} fin(ev && ev.message ? 'STARTED, then raised: ' + String(ev.message).slice(0, 70) : 'error event (did not start)'); };
    setTimeout(function () { fin('no message and no error within 1.5 s'); }, 1500);
  });
}
self.onmessage = function (ev) {
  var m = ev.data; out.tag = m.tag;
  (async function () {
    var t0 = performance.now();
    var cv = null;
    // noinit (baseline run only): a worker whose own response has NO CSP header adopts the CSP header of the first script it importScripts()
    // (observed: the INERT header of /vendor/opencv/opencv.js), which would stop the baseline from being "no policy". So the baseline skips OpenCV.
    if (!m.noinit) cv = (await initCv()).cv;
    out.init = cv ? { ms: Math.round(performance.now() - t0), hasMat: typeof cv.Mat, hasQr: typeof cv.QRCodeDetector } : { skipped: true };
    var src, gray, det, pts;
    try {
      if (!cv) throw new Error('skipped');
      src = cv.matFromImageData({ data: new Uint8ClampedArray(m.buf), width: m.w, height: m.h });
      gray = new cv.Mat(); cv.cvtColor(src, gray, cv.COLOR_RGBA2GRAY);
      det = new cv.QRCodeDetector(); pts = new cv.Mat();
      out.qr = det.detectAndDecode(gray, pts);
    } catch (e) { out.qr = 'threw:' + (e && e.name) + ':' + String(typeof e === 'number' ? 'ptr' : (e && e.message)).slice(0, 80); }
    finally { try { if (pts) pts.delete(); if (det) det.delete(); if (gray) gray.delete(); if (src) src.delete(); } catch (e) {} }
    out.cross = self.crossOriginIsolated;
    var tag = encodeURIComponent(m.tag);
    await rec('fetch external __EXT__/', function () { return fetch('__EXT__/x?probe=synthetic', { mode: 'no-cors' }).then(function () { return 'resolved'; }); });
    await rec('fetch same-origin sink', function () { return fetch('/__forge/sink?tag=' + tag + '&probe=fetch-same-origin', { cache: 'no-store' }).then(function (r) { return 'status ' + r.status; }); });
    await rec('XHR external', function () { return new Promise(function (res) { var x = new XMLHttpRequest(); x.open('GET', '__EXT__/x'); x.onload = function () { res('load'); }; x.onerror = function () { res('error event'); }; x.send(); }); });
    await rec('importScripts external', function () { importScripts('__EXT__/x.js'); return 'ran'; });
    await rec('WebSocket external', function () { return new Promise(function (res) { var s = new WebSocket('__EXTWS__/'); s.onopen = function () { res('open'); }; s.onerror = function () { res('error event'); }; setTimeout(function () { res('no event in 1.5 s'); }, 1500); }); });
    await rec('sendBeacon', function () { return (typeof navigator.sendBeacon === 'function') ? ('exists, returned ' + navigator.sendBeacon('__EXT__/b', 'x')) : 'not exposed in workers (N/A)'; });
    await rec('eval', function () { return 'allowed: ' + eval('1+1'); });
    await rec('new Function', function () { return 'allowed: ' + new Function('return 3')(); });
    await rec('WebAssembly.compile (8-byte empty module)', function () { return WebAssembly.compile(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0])).then(function () { return 'allowed'; }); });
    await rec('nested Worker /workers/opencv/opencv-worker.js', function () { return nestedWorker('/workers/opencv/opencv-worker.js'); });
    await rec('nested Worker /vendor/opencv/opencv.js', function () { return nestedWorker('/vendor/opencv/opencv.js'); });
    await rec('nested Worker no-CSP fixture that fetches the sink', function () { return nestedWorker('/__forge/nocsp-sink-worker.js?tag=' + tag); });
    await rec('SharedWorker', function () { return typeof SharedWorker === 'undefined' ? 'not exposed in dedicated workers (N/A)' : 'exists'; });
    await rec('serviceWorker.register', function () { return (self.navigator && navigator.serviceWorker) ? navigator.serviceWorker.register('/workers/opencv/opencv-worker.js').then(function () { return 'REGISTERED'; }) : 'navigator.serviceWorker not exposed (N/A)'; });
    await sleep(400);
    self.postMessage(out);
  })().catch(function (e) { out.fatal = String(e && e.message || e).slice(0, 200); self.postMessage(out); });
};
