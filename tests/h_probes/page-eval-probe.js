// Forge test-only classic script (NOT application code), served as /js/__forge-eval-probe.js and loaded by a <script src> that the harness adds.
(function () {
  var r = {};
  try { r.newFunction = 'allowed: ' + new Function('return 1')(); } catch (e) { r.newFunction = 'blocked: ' + e.name; }
  try { r.eval = 'allowed: ' + eval('1+1'); } catch (e) { r.eval = 'blocked: ' + e.name; }
  try { r.setTimeoutString = 'scheduled'; setTimeout('window.__stRan=1', 0); } catch (e) { r.setTimeoutString = 'blocked: ' + e.name; }
  r.crossOriginIsolated = self.crossOriginIsolated;
  window.__evalProbe = r;
})();
