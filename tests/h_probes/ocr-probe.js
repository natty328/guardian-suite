// Forge test-only worker (NOT application code). Served by tests/combined_verification_2.py as
//   /__forge/ocr-probe.js       -> response headers copied from the rule "/workers/tesseract/worker.min.js" (the exact W-OCR strings; a DIFFERENT path)
//   /__forge/weak-ocr-probe.js  -> no CSP header (deliberately weaker baseline, shows the test can fail)
// (the real rule is an exact path, so only a header-copy can probe inside that policy; this is NOT the real worker file).
'use strict';
var out = { viol: [], res: {}, tag: null };
self.addEventListener('securitypolicyviolation', function (e) { out.viol.push({ d: e.effectiveDirective, b: String(e.blockedURI || '').slice(0, 90), disp: e.disposition }); });
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
function rec(name, fn) { return Promise.resolve().then(fn).then(function (v) { out.res[name] = v; }, function (e) { out.res[name] = 'threw:' + (e && e.name) + ':' + String((e && e.message) || '').slice(0, 90); }); }
function nestedWorker(url) {
  return new Promise(function (resolve) {
    var w; try { w = new Worker(url); } catch (e) { resolve('threw:' + e.name); return; }
    var done = false; function fin(v) { if (!done) { done = true; try { w.terminate(); } catch (e) {} resolve(v); } }
    w.onmessage = function (ev) { fin('STARTED (message)'); }; w.onerror = function (ev) { try { ev.preventDefault(); } catch (e) {} fin(ev && ev.message ? 'STARTED, then raised: ' + String(ev.message).slice(0, 70) : 'error event (did not start)'); };
    setTimeout(function () { fin('no message and no error within 1.5 s'); }, 1500);
  });
}
self.onmessage = function (ev) {
  out.tag = ev.data.tag; var tag = encodeURIComponent(ev.data.tag); out.cross = self.crossOriginIsolated;
  (async function () {
    await rec('fetch external __EXT__/', function () { return fetch('__EXT__/', { mode: 'no-cors' }).then(function () { return 'resolved'; }); });
    await rec('importScripts external', function () { importScripts('__EXT__/x.js'); return 'ran'; });
    await rec('nested Worker /workers/tesseract/worker.min.js', function () { return nestedWorker('/workers/tesseract/worker.min.js'); });
    await rec('new Function', function () { return 'allowed: ' + new Function('return 1')(); });
    await rec('eval', function () { return 'allowed: ' + eval('2+2'); });
    await rec('fetch same-origin /x?probe=synthetic (known residual)', function () { return fetch('/x?probe=synthetic&tag=' + tag, { cache: 'no-store' }).then(function (r) { return 'status ' + r.status; }); });
    await rec('fetch same-origin sink', function () { return fetch('/__forge/sink?tag=' + tag + '&probe=ocr-same-origin', { cache: 'no-store' }).then(function (r) { return 'status ' + r.status; }); });
    await rec('WebAssembly.compile (8-byte empty module)', function () { return WebAssembly.compile(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0])).then(function () { return 'allowed'; }); });
    await sleep(400); self.postMessage(out);
  })().catch(function (e) { out.fatal = String(e && e.message || e).slice(0, 200); self.postMessage(out); });
};
