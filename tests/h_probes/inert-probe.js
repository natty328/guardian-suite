// Forge test-only worker (NOT application code). Served as /js/__forge-inert-probe.js, i.e. under the real rule "/js/*" (INERT-SCRIPT),
// and as /__forge/weak-inert-probe.js with no CSP header (deliberately weaker baseline). A page with worker-src 'self' starts it.
'use strict';
var out = { viol: [], res: {}, tag: null };
self.addEventListener('securitypolicyviolation', function (e) { out.viol.push({ d: e.effectiveDirective, b: String(e.blockedURI || '').slice(0, 90), disp: e.disposition }); });
function rec(name, fn) { return Promise.resolve().then(fn).then(function (v) { out.res[name] = v; }, function (e) { out.res[name] = 'threw:' + (e && e.name) + ':' + String((e && e.message) || '').slice(0, 90); }); }
function nestedWorker(url) {
  return new Promise(function (resolve) {
    var w; try { w = new Worker(url); } catch (e) { resolve('threw:' + e.name); return; }
    var done = false; function fin(v) { if (!done) { done = true; try { w.terminate(); } catch (e) {} resolve(v); } }
    w.onmessage = function () { fin('STARTED (message)'); }; w.onerror = function (ev) { try { ev.preventDefault(); } catch (e) {} fin(ev && ev.message ? 'STARTED, then raised: ' + String(ev.message).slice(0, 70) : 'error event (did not start)'); };
    setTimeout(function () { fin('no message and no error within 1.5 s'); }, 1500);
  });
}
self.onmessage = function (ev) {
  out.tag = ev.data.tag; var tag = encodeURIComponent(ev.data.tag); out.cross = self.crossOriginIsolated;
  (async function () {
    await rec('fetch same-origin sink', function () { return fetch('/__forge/sink?tag=' + tag + '&probe=inert-fetch', { cache: 'no-store' }).then(function (r) { return 'status ' + r.status; }); });
    await rec('fetch external', function () { return fetch('__EXT__/', { mode: 'no-cors' }).then(function () { return 'resolved'; }); });
    await rec('nested Worker no-CSP fixture', function () { return nestedWorker('/__forge/nocsp-sink-worker.js?tag=' + tag); });
    await rec('new Function', function () { return 'allowed: ' + new Function('return 1')(); });
    await rec('eval', function () { return 'allowed: ' + eval('2+2'); });
    await new Promise(function (r) { setTimeout(r, 400); }); self.postMessage(out);
  })().catch(function (e) { out.fatal = String(e && e.message || e).slice(0, 200); self.postMessage(out); });
};
