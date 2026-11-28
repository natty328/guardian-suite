// Guardian Suite early theme (owner: Sage). A tiny classic script, loaded synchronously in <head> before the stylesheets,
// so the saved appearance is applied before the first paint. External file only: no inline script, no eval; works under script-src 'self'.
// READ-ONLY: it reads localStorage "guardian-suite.appearance" and never writes, removes or repairs anything.
// shell.js and js/storage/appearance.js still own all writes and the full behavior. Values must match appearance.js:
// only "light" or "dark" set the attribute; anything else (absent, invalid, storage blocked) leaves it off = "Match my device".
(function () {
  try {
    var v = window.localStorage.getItem('guardian-suite.appearance');
    if (v === 'light' || v === 'dark') document.documentElement.setAttribute('data-theme', v);
  } catch (e) { /* storage blocked: follow the device */ }
})();
