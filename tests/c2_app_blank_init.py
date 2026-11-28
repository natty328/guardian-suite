#!/usr/bin/env python3
"""Forge: launcher for the approved C2 application reruns, with the approved blank-page correction (v2, 2026-11-26: also the page-close step).

It loads tests/privacy_network_check.py (rev4) UNEDITED after checking its SHA-256 (6dacf7fb...), then changes exactly one thing at run time:
the harness's first Tab() normally calls Target.createTarget (a second page); here the FIRST Tab adopts the about:blank page that Chrome was
started on (the harness already passes about:blank on the command line) so no extra page/window is created in the 'pre' phase. If no
about:blank page target exists it falls back to the original behaviour and says so. NOTHING is filtered, exempted or reclassified: no event,
URL scheme or phase rule of the harness is touched, and every later Tab() is the unmodified harness code.

v2 (2026-11-26, Natty-authorized): in the harness's page-close step (phase p5-pageclose) the app page was the LAST page, so closing it closed Chrome's window and
the following Tab() -> Target.createTarget opened a NEW window with a chrome://omnibox-popup UI page (rows classified browser_ui). Measured (scratch experiment,
see the evidence file): createTarget while another page is open adds a page but NO new chrome:// UI target. v2 therefore intercepts the harness's
Target.closeTarget of the adopted app page and first creates one spare about:blank page (window stays open); the harness then closes the app page
exactly as before (unchanged) and its next Tab() adopts the spare blank page instead of creating one. Nothing is filtered, exempted or reclassified; the
'pre' phase is exactly as in v1. If no blank page is found the launcher falls back to the harness's own createTarget and says so.

v3 (2026-11-26, Natty-authorized Option A, ONE attempt): after Chrome has started on about:blank with the NetLog (command line) and CDP monitoring active, and
right after the harness's browser-level Target.setAutoAttach, the launcher waits for browser internal initialisation to settle BEFORE the harness begins phase p1-load
(the app page is never loaded earlier). Settled = for QUIET s no new target (any type, incl. browser_ui), no new CDP Network.requestWillBeSent event and no new
'chrome://' string in the live NetLog file; polled every 0.5 s; timeout TIMEOUT s (then it continues and says so). The wait happens inside the harness's own 'pre'
phase: everything observed there stays in 'pre' (monitored, reported, counted under Strict). The launcher prints a timeline of what it saw; it filters,
exempts and reclassifies nothing. A selector-free addition: v2 behaviour is otherwise unchanged.

Usage (same arguments as the harness):  python3 -I tests/c2_app_blank_init.py <chrome> <workdir> --mode app ...
Forge cannot verify its own test code; this launcher is test code.
"""
import hashlib, importlib.util, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "privacy_network_check.py")
WANT = "6dacf7fbfb0bf11d67a21bed23b3b4df34664ee740b477aa1904c08984f92262"
got = hashlib.sha256(open(PATH, "rb").read()).hexdigest()
print(f"[launcher] harness sha256 {got}  expected {WANT}  match={got == WANT}")
if got != WANT:
    sys.exit("harness hash differs: refusing to run")
spec = importlib.util.spec_from_file_location("privacy_network_check", PATH)
mod = importlib.util.module_from_spec(spec)
sys.modules["privacy_network_check"] = mod
spec.loader.exec_module(mod)

_orig_init = mod.Tab.__init__
_orig_send = mod.CDP.send
_state = {"calls": 0, "app_tid": None, "spare": None}


QUIET, TIMEOUT, POLL = 5.0, 45.0, 0.5
_settled = {"done": False}


def _snapshot(self, netlog):
    tg = sorted((t["type"], t["url"][:70]) for t in _orig_send(self, "Target.getTargets")["targetInfos"])
    with self.cv:
        nreq = sum(1 for e in self.events if e.get("method") == "Network.requestWillBeSent")
    try:
        data = open(netlog, "rb").read()
    except OSError:
        data = b""
    return tg, nreq, data.count(b"chrome://"), len(data)


def _settle(self):
    """Monitored settle wait (inside the harness's 'pre' phase). Nothing is filtered; only observations are printed."""
    _settled["done"] = True
    netlog = next((f.split("=", 1)[1] for f in self.flags if f.startswith("--log-net-log=")), None)
    print(f"[launcher] settle: monitoring active before app load: netlog={'present' if netlog and os.path.exists(netlog) else 'MISSING'} "
          f"cdp_phase={self.phase!r} quiet={QUIET}s timeout={TIMEOUT}s poll={POLL}s")
    t0 = time.time(); last = None; last_change = t0
    while True:
        now = time.time()
        tg, nreq, nchr, nbytes = _snapshot(self, netlog)
        key = (tg, nreq, nchr)
        if key != last:
            print(f"[launcher] settle t={now - t0:5.1f}s targets={len(tg)} {[t[0] for t in tg]} cdp_requests={nreq} netlog_chrome_url_strings={nchr} netlog_bytes={nbytes} CHANGED")
            for t in tg:
                print(f"[launcher]    target {t[0]:10} {t[1]}")
            last = key; last_change = now
        if now - last_change >= QUIET:
            print(f"[launcher] settle: quiet for {QUIET}s after t={last_change - t0:.1f}s; total wait {now - t0:.1f}s; continuing to phase p1-load (all of this stayed in 'pre')")
            return
        if now - t0 >= TIMEOUT:
            print(f"[launcher] settle: TIMEOUT after {TIMEOUT}s (still changing); continuing, nothing excluded")
            return
        time.sleep(POLL)


def _send(self, method, params=None, session=None, timeout=20):
    """Before the harness closes the adopted app page, create one spare about:blank page so the window (and its browser UI) stays alive."""
    if method == "Target.closeTarget" and params and params.get("targetId") == _state["app_tid"] and _state["spare"] is None:
        try:
            _state["spare"] = _orig_send(self, "Target.createTarget", {"url": "about:blank"}, None, 20)["targetId"]
            print(f"[launcher] page-close step: spare about:blank page {_state['spare'][:8]} created while the app page is still open (window stays alive)")
            time.sleep(1.0)
        except Exception as ex:  # noqa
            _state["spare"] = ""
            print("[launcher] spare page creation failed (%s): harness behaviour continues" % str(ex)[:80])
    r = _orig_send(self, method, params, session, timeout)
    if method == "Target.setAutoAttach" and session is None and not _settled["done"]:
        _settle(self)
    return r


def _init(self, cdp):
    _state["calls"] += 1
    n = _state["calls"]
    if n > 2:
        return _orig_init(self, cdp)
    pages = [t for t in cdp.send("Target.getTargets")["targetInfos"] if t["type"] == "page" and t["url"] == "about:blank"]
    print(f"[launcher] about:blank page targets at Tab() call {n}: {len(pages)}")
    if not pages:
        print("[launcher] none found: FALLBACK to the harness's own Target.createTarget")
        return _orig_init(self, cdp)
    self.cdp = cdp
    self.tid = pages[0]["targetId"]
    self.sid = cdp.send("Target.attachToTarget", {"targetId": self.tid, "flatten": True})["sessionId"]
    for m in ("Page.enable", "Runtime.enable", "Network.enable"):
        self.s(m)
    self.s("Emulation.setFocusEmulationEnabled", {"enabled": True})
    self.s("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True})
    if n == 1:
        _state["app_tid"] = self.tid
    print(f"[launcher] Tab() call {n} adopted an existing about:blank page {self.tid[:8]} (no Target.createTarget inside Tab())")


mod.Tab.__init__ = _init
mod.CDP.send = _send
sys.argv[0] = PATH
sys.exit(mod.main())
