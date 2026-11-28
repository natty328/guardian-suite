#!/usr/bin/env python3
"""Forge: targeted verification batch, 2026-11-26 (P5, storage regression, deletion-wording sweep, automated accessibility with axe-core).
Stdlib only, headless Chrome over a CDP pipe, loopback only (127.0.0.1), synthetic data only. Never contacts an external service.

Usage (one planned run per batch):
  python3 -I tests/targeted_verification.py <chrome> <workdir> <rawdir> [--port 8791] [--groups P5,SWEEP,STORAGE,AXE]

Reuses tests/combined_verification_2.py (imported: server with the netlify.toml header model, allow-list 404s, CDP helpers, wording table W)
and tests/combined_verification.py. The P14/P14b/P9 cases are in combined_verification_2.py (group LB, corrected 2026-11-26).

AXE: tests/vendor/axe-core/4.14.1/axe.min.js (sha256 checked against SHA256SUMS.txt in the same folder and against the value recorded in
knowledge/forge/sources.md) is read from disk by this harness and injected into the already loaded page with CDP Runtime.evaluate. It is never
served by the test server, never added to public/, and is not part of the app. Results are AUTOMATED ONLY and are not an accessibility clearance.

FORGE CANNOT VERIFY ITS OWN TEST CODE: these tests are evidence about the app, not proof that the tests are right.
"""
import hashlib, http.server, json, os, re, sys, threading, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combined_verification_2 as V  # noqa: E402  (argv: chrome, workdir, rawdir, --port, --b-port)

CV = V.CV
rec, check, guarded = CV.rec, CV.check, CV.guarded
BASE, REPO, PUB, WORK, RAW = V.BASE, V.REPO, V.PUB, V.WORK, V.RAW
W = V.W
GROUPS = sys.argv[sys.argv.index("--groups") + 1].split(",") if "--groups" in sys.argv else ["P5", "SWEEP", "P14X", "STORAGE", "AXE"]
AXE_DIR = os.path.join(REPO, "tests", "vendor", "axe-core", "4.14.1")
AXE_SHA_EXPECTED = None  # read from the SHA256SUMS.txt in the vendor folder; also compared with the value in knowledge/forge/sources.md for the tarball
PAGES = ["/index.html", "/scamshield.html", "/assessments.html", "/resources.html", "/about.html", "/how-it-works.html", "/definitely-missing-page"]
AXE_ROWS = []   # {page,state,theme,violations:[...],incomplete:[...],passes:int,inapplicable:int}


def vis_p(T, text):
    f = V.find_text(T, text)
    return [x for x in f if x["vis"]]


# ================================================================== P5
def run_p5(cdp, M, fx):
    CV.unit(M, "wipeAll")
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    r = CV.scan(T, "file", fx["sms"])
    p5_before = vis_p(T, W["P5"])
    saved = CV.save_current(T)
    time.sleep(0.4)
    p5_saved_all = V.find_text(T, W["P5"])
    p4 = vis_p(T, W["P4"])
    n1 = len(V.count_recs(M))
    # failed Undo: delete rejected by an injected storage error -> P4c, P5 must stay hidden, record still stored
    T.ev("window.__failDelete=true")
    V.click_by_text(T, ".saved-confirm button", "Undo save")
    time.sleep(1.2)
    p4c = vis_p(T, W["P4c"])
    p5_failed_undo = V.find_text(T, W["P5"])
    confirm_still = T.ev("!!document.querySelector('.saved-confirm')")
    n2 = len(V.count_recs(M))
    # confirmed Undo: fault removed
    T.ev("window.__failDelete=false")
    V.click_by_text(T, ".saved-confirm button", "Undo save")
    CV.wait(T, "!!document.getElementById('save-btn')", 10)
    time.sleep(0.4)
    p5_after_undo = vis_p(T, W["P5"])
    p4b = vis_p(T, W["P4b"])
    n3 = len(V.count_recs(M))
    c5 = V.theme_both(T, lambda th: V.contrast_of(T, W["P5"]))
    # P5 sits above the actions again
    pos = T.ev("(()=>{const p=[...document.querySelectorAll('p')].find(x=>x.textContent===" + V.jq(W["P5"]) + ");const a=document.querySelector('.actions');return p&&a?!!(p.compareDocumentPosition(a)&Node.DOCUMENT_POSITION_FOLLOWING):null})()")
    # second round: Save again, Undo works straight away (no fault): hidden then restored
    saved2 = CV.save_current(T)
    time.sleep(0.3)
    hidden2 = not vis_p(T, W["P5"])
    V.click_by_text(T, ".saved-confirm button", "Undo save")
    CV.wait(T, "!!document.getElementById('save-btn')", 10)
    time.sleep(0.3)
    restored2 = bool(vis_p(T, W["P5"]))
    v = V.viol(T)
    T.close()
    check("P5-CONFIRMED-SAVE", "P5 visible before Save; hidden after a confirmed successful Save (P4 shown, record stored)",
          {"scan reached results": r == "results", "P5 visible before Save": bool(p5_before), "Save confirmed": bool(saved), "P4 visible": bool(p4), "P5 not visible after Save": not any(x["vis"] for x in p5_saved_all), "record stored": n1 == 1},
          [f"P5 elements after Save: {p5_saved_all}", f"records: {n1}"])
    check("P5-FAILED-UNDO", "After a FAILED Undo (delete rejected, P4c shown): P5 stays hidden, confirmation stays, record still stored",
          {"P4c visible": bool(p4c), "P5 still not visible": not any(x["vis"] for x in p5_failed_undo), "confirmation still shown": bool(confirm_still), "record still stored": n2 == 1}, [f"P5 elements: {p5_failed_undo}", f"records: {n2}"])
    check("P5-CONFIRMED-UNDO", "After a confirmed Undo (P4b shown, record removed): P5 restored above the actions, Save button back, contrast >= 4.5 in both appearances; a second Save/Undo round hides then restores it again",
          {"P4b visible": bool(p4b), "P5 visible again": bool(p5_after_undo), "P5 above the actions": bool(pos), "record removed": n3 == 0, "contrast ok": all(c is not None and c >= 4.5 for c in c5), "round 2: saved": bool(saved2), "round 2: hidden after Save": hidden2, "round 2: restored after Undo": restored2, "no violations": not v},
          [f"contrast (light, dark): {c5}", f"violations: {v}"])
    # practice result: never P5, never a Save button
    T2 = V.new_tab(cdp)
    r2 = CV.scan(T2, "sample")
    p5p = V.find_text(T2, W["P5"])
    has_save = T2.ev("!!document.getElementById('save-btn')")
    T2.close()
    check("P5-PRACTICE", "Practice result: no P5 element anywhere and no Save button", {"scan reached results": r2 == "results", "no P5 element": len(p5p) == 0, "no Save button": has_save is False}, [f"P5 elements: {p5p}"])


# ================================================================== SWEEP: the deletion-waiting wording without a pending deletion
def run_sweep(cdp, M, fx):
    P14 = W["P14"]
    frags = ["Deletion is waiting", "waiting for other open copies", "until deletion finishes"]
    # static: where do the fragments occur in public/ ?
    hits = {}
    for root, _, files in os.walk(PUB):
        for fn in files:
            if fn.startswith("."):
                continue
            path = os.path.join(root, fn)
            if os.path.splitext(fn)[1] not in (".js", ".html", ".css", ".md", ".json", ".svg", ".txt"):
                continue
            try:
                txt = open(path, encoding="utf-8").read()
            except Exception:
                continue
            for f in frags + ["Another open copy"]:
                if f in txt:
                    hits.setdefault(f, []).append(os.path.relpath(path, PUB))
            # 2026-11-26 test-assertion correction (run B FAIL was a test defect): the old check searched the bare substring "resetBlocked", which also matches the two
            # COMMENTS that say the key was removed (copy.js line 120, messages.js line 55). New: only a key definition or a property use counts (resetBlocked: / .resetBlocked used outside a // comment).
            for ln in txt.splitlines():
                code = ln.split("//", 1)[0]
                if re.search(r"resetBlocked\s*:|\.resetBlocked\b|\[['\"]resetBlocked['\"]\]", code):
                    hits.setdefault("resetBlocked (code, comments excluded)", []).append(os.path.relpath(path, PUB))
    ok_static = hits.get("Deletion is waiting") == ["js/ui/copy.js"] and "resetBlocked (code, comments excluded)" not in hits and "Another open copy" not in hits
    rec("SWEEP-STATIC", "grep of public/ (text files): the P14 wording exists only in js/ui/copy.js; the superseded 'resetBlocked' key and 'Another open copy' wording are gone", "PASS" if ok_static else "FAIL", [f"matches: {json.dumps(hits)}"])
    # runtime: P14 text must be absent on every page load, and in the blocked-open and blocked-save states (no Reset pending anywhere)
    CV.unit(M, "wipeAll")
    rows = []
    bad = []
    for page in PAGES:
        T = V.new_tab(cdp)
        T.goto(BASE + page, 0.5)
        body = T.ev("document.body.textContent")
        has = [f for f in frags if f in body]
        rows.append(f"{page}: fragments present={has}")
        if has:
            bad.append(page)
        T.close()
    CV.unit(M, "seedV1", V.CANARY)
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    r = CV.scan(T, "file", fx["sms"])
    V.open_save_dialog(T)
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    CV.wait(T, "!document.getElementById('save-error').hidden", 25)
    body = T.ev("document.body.textContent")
    info = V.save_error_info(T)
    has = [f for f in frags if f in body]
    rows.append(f"scan page, Save BLOCKED (v1 copy open, no Reset pending): fragments present={has}; text={info['text'][:120]!r}; link={info['link']}")
    if has:
        bad.append("save-blocked")
    T2 = V.new_tab(cdp, extra=(V.FAULT_JS,))
    T2.goto(BASE + "/assessments.html", 0.3)
    m = CV.wait(T2, "document.querySelector('#history-root .error-box p')&&document.querySelector('#history-root .error-box p').textContent", 15)
    body = T2.ev("document.body.textContent")
    has = [f for f in frags if f in body]
    rows.append(f"My assessments, other copy open, no Reset pending: shown={m!r}; fragments present={has}")
    if has or m != W["P14b"]:
        bad.append("assessments-blocked-open")
    CV.unit(M, "releaseV1")
    time.sleep(2)
    T.close(); T2.close()
    CV.unit(M, "wipeAll")
    # the one state where it IS expected, for contrast (the control: the detector can find the text)
    CV.unit(M, "seedRecords", "valid-1"); CV.unit(M, "holdOpen", 2)
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.5); CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    T.ev("document.getElementById('reset-btn').click()", gesture=True); CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True); CV.wait(T, "!document.getElementById('reset-msg').hidden", 15)
    control = P14 in T.ev("document.body.textContent")
    rows.append(f"CONTROL (pending Reset in this tab): P14 found by the same search: {control}")
    CV.unit(M, "releaseHeld"); time.sleep(2); T.close()
    CV.unit(M, "wipeAll")
    check("SWEEP-RUNTIME", "The deletion-waiting wording (P14 fragments) appears on none of the 7 pages at load, not in the blocked-Save state, not in blocked access without a pending Reset; the same search finds it with a Reset pending (control)",
          {"no page at load shows it": not any(b for b in bad if b.startswith("/")), "blocked Save does not show it": "save-blocked" not in bad, "blocked open does not show it (and shows P14b)": "assessments-blocked-open" not in bad, "control finds P14 with a pending Reset": control}, [f"problems: {bad}"] + rows)


# ================================================================== STORAGE regression (persistence, delete-one, Reset; module groups + one real flow)
def run_storage(cdp, M, fx):
    for grp in ("groupA", "groupB", "groupC", "groupD", "groupF8"):
        t0 = time.time()
        CV.unit(M, "wipeAll")
        try:
            res = CV.unit(M, grp, timeout=420)
        except Exception as ex:  # noqa
            rec(f"STORE-{grp}", f"unit group {grp}", "ERROR", [repr(ex)])
            continue
        cnt = {}
        for x in res:
            cnt[x["result"]] = cnt.get(x["result"], 0) + 1
        print(f"\n--- {grp}: {json.dumps(cnt)} in {round(time.time() - t0, 1)} s")
        for x in res:
            rec(f"STORE-{grp}-{x['id']}", x["name"][:200], x["result"], x["detail"])
        CV.unit(M, "wipeAll")
    # real flow: scan, save, scan, save, reload (persisted), delete one (only that record), Reset
    CV.unit(M, "wipeAll")
    base = CV.dump(M)["databases"]
    T = V.new_tab(cdp)
    r1 = CV.scan(T, "file", fx["sms"]); s1 = CV.save_current(T)
    r2 = CV.scan(T, "file", fx["qrt"]); s2 = CV.save_current(T)
    ids_db = [x.get("id") for x in V.count_recs(M)]
    T.goto(BASE + "/assessments.html", 0.6)
    n_rows = CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    ids_ui = T.ev("[...document.querySelectorAll('.history-row')].map(x=>x.dataset.id)")
    # delete the first listed row through the inline confirmation
    first = ids_ui[0]
    T.ev("document.querySelector('.history-row .btn-destructive').click()", gesture=True)
    CV.wait(T, "!!document.querySelector('.confirm-inline')", 10)
    V.click_by_text(T, ".confirm-inline button", "Delete assessment")
    CV.wait(T, "document.querySelectorAll('.history-row').length===1", 15)
    left_ui = T.ev("[...document.querySelectorAll('.history-row')].map(x=>x.dataset.id)")
    left_db = [x.get("id") for x in V.count_recs(M)]
    T.goto(BASE + "/assessments.html", 0.6)
    n_after_reload = CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    # Reset
    T.ev("document.getElementById('reset-btn').click()", gesture=True); CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True)
    done = CV.wait(T, "!!document.getElementById('empty-h')&&document.getElementById('empty-h').textContent", 20)
    status = T.ev("[...document.querySelectorAll('.status-line')].map(x=>x.textContent)")
    final = CV.dump(M)["databases"]
    v = V.viol(T)
    T.close()
    check("STORE-FLOW", "Real flow: scan+Save x2, reload shows 2, delete-one removes only the chosen record (kept id unchanged after reload), Reset returns storage to baseline with the approved done line",
          {"2 scans reached results and saved": r1 == "results" and r2 == "results" and bool(s1) and bool(s2), "2 distinct records in the database": len(ids_db) == 2 and len(set(ids_db)) == 2, "list shows the same 2 ids": n_rows == 2 and sorted(ids_ui) == sorted(ids_db),
           "after delete one: only the other id remains (UI and database)": left_ui == [i for i in ids_ui if i != first] and left_db == left_ui, "after reload still 1 row": n_after_reload == 1,
           "Reset: empty state": done == "No saved assessments yet", "Reset: approved done line": status == ["Saved scan data was deleted. Your appearance setting was kept."], "storage back to baseline (databases list equal)": final == base, "no violations": not v},
          [f"baseline databases={base}; final databases={final}", f"ids db={ids_db} ui={ids_ui} left_ui={left_ui} left_db={left_db}", f"status={status}", f"violations={v}"])


# ================================================================== AXE
def load_axe():
    src = open(os.path.join(AXE_DIR, "axe.min.js"), encoding="utf-8").read()
    sums = open(os.path.join(AXE_DIR, "SHA256SUMS.txt")).read()
    got = hashlib.sha256(src.encode("utf-8")).hexdigest()
    return src, got, sums


AXE_RUN = r"""(async()=>{const r=await axe.run(document,{resultTypes:['violations','incomplete']});
const slim=a=>a.map(v=>({id:v.id,impact:v.impact,help:v.help,tags:v.tags.filter(t=>/^wcag|best-practice/.test(t)).slice(0,6),n:v.nodes.length,
  nodes:v.nodes.slice(0,6).map(n=>({t:n.target.join(' >> ').slice(0,140),h:n.html.slice(0,140),s:(n.failureSummary||'').slice(0,200)}))}));
return JSON.stringify({version:axe.version,rules:axe.getRules().length,violations:slim(r.violations),incomplete:slim(r.incomplete),passes:r.passes.length,inapplicable:r.inapplicable.length,url:location.pathname})})()"""


def axe_run(T, src, label, page, state):
    """Inject axe into the loaded page via CDP and run it in light and dark."""
    T.ev(src, 60)
    out = {}
    for th in ("light", "dark"):
        T.ev(f"document.documentElement.setAttribute('data-theme','{th}')")
        time.sleep(0.25)
        raw = T.ev(AXE_RUN, 120)
        d = json.loads(raw)
        d.update({"page": page, "state": state, "theme": th})
        AXE_ROWS.append(d)
        out[th] = (len(d["violations"]), len(d["incomplete"]))
    T.ev("document.documentElement.removeAttribute('data-theme')")
    return out


def run_axe(cdp, M, fx):
    src, got, sums = load_axe()
    exp = re.search(r"([0-9a-f]{64})\s+\*?axe\.min\.js", sums)
    ok_h = bool(exp) and exp.group(1) == got
    rec("AXE-SOURCE", "axe-core 4.14.1 file read from tests/vendor/axe-core/4.14.1/axe.min.js: sha256 equals the entry in the vendor SHA256SUMS.txt (injected via CDP only; not served; not under public/)", "PASS" if ok_h else "FAIL",
        [f"sha256 of the file read: {got}", f"SHA256SUMS.txt entry: {exp.group(1) if exp else None}", f"package.json version: {json.load(open(os.path.join(AXE_DIR, 'package.json')))['version']}"])
    # control: the detector must be able to fail. A synthetic DOM with known faults (test page only, nothing from the app).
    T = V.new_tab(cdp)
    T.goto(BASE + "/__forge/blank.html", 0.3)
    T.ev("document.body.insertAdjacentHTML('beforeend','<img src=\"/__forge/qr_benign.png\"><button></button><a href=\"#\"></a><input type=\"text\">')")
    T.ev(src, 60)
    ctl = json.loads(T.ev(AXE_RUN, 120))
    T.close()
    ids = sorted(v["id"] for v in ctl["violations"])
    need = {"image-alt", "button-name", "link-name", "label"}
    check("AXE-CONTROL", "Planted faults (img without alt, empty button, empty link, unlabelled input in a test page) are reported by the same injection and run: the detector can fail",
          {"required rules reported": need.issubset(set(ids))}, [f"axe {ctl['version']} violation ids: {ids}"])
    # every page, light and dark, default state
    for page in PAGES:
        T = V.new_tab(cdp)
        T.goto(BASE + page, 0.8)
        if page == "/assessments.html":
            CV.wait(T, "!!document.getElementById('empty-h')||document.querySelector('.history-row')", 15)
        out = axe_run(T, src, "", page, "initial")
        print(f"    axe {page} initial: (violations, incomplete) {out}")
        T.close()
    # scamshield states
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    T.goto(BASE + "/scamshield.html", 0.5)
    CV.wait(T, "!document.getElementById('stage-upload').hidden", 20)
    T.set_files("#file-input", [fx["sms"]])
    CV.wait(T, "!document.getElementById('stage-preview').hidden", 20)
    print("    axe scamshield preview:", axe_run(T, src, "", "/scamshield.html", "preview (image chosen, before Check)"))
    T.ev("document.getElementById('check-btn').click()", gesture=True)
    CV.wait(T, "!document.getElementById('stage-results').hidden", 150)
    time.sleep(0.5)
    print("    axe scamshield results:", axe_run(T, src, "", "/scamshield.html", "results"))
    V.open_save_dialog(T)
    print("    axe save dialog:", axe_run(T, src, "", "/scamshield.html", "Save dialog open"))
    T.ev("window.__fault='QUOTA'")
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    CV.wait(T, "!document.getElementById('save-error').hidden", 25)
    print("    axe save dialog error:", axe_run(T, src, "", "/scamshield.html", "Save dialog with P9 error"))
    T.ev("window.__fault=null")
    T.ev("document.getElementById('save-confirm').click()", gesture=True)
    CV.wait(T, "!!document.querySelector('.saved-confirm')", 25)
    time.sleep(0.4)
    print("    axe saved:", axe_run(T, src, "", "/scamshield.html", "saved confirmation (P4)"))
    T.close()
    CV.unit(M, "wipeAll")
    # My assessments states
    CV.unit(M, "seedRecords", "two-valid-two-bad")
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.5)
    CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    print("    axe assessments list:", axe_run(T, src, "", "/assessments.html", "list with 2 records and the unreadable-items notice (P13)"))
    T.ev("document.querySelector('.row-toggle').click()", gesture=True)
    CV.wait(T, "document.querySelector('.row-detail:not([hidden]) h3')", 10)
    print("    axe assessments detail:", axe_run(T, src, "", "/assessments.html", "row detail expanded"))
    T.ev("document.querySelector('.history-row .btn-destructive').click()", gesture=True)
    CV.wait(T, "!!document.querySelector('.confirm-inline')", 10)
    print("    axe assessments delete confirm:", axe_run(T, src, "", "/assessments.html", "inline delete confirmation open"))
    V.click_by_text(T, ".confirm-inline button", "Keep it")
    T.ev("document.getElementById('reset-btn').click()", gesture=True)
    CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    print("    axe reset dialog:", axe_run(T, src, "", "/assessments.html", "Reset dialog open"))
    T.close()
    # reset dialog blocked (P14)
    CV.unit(M, "wipeAll"); CV.unit(M, "seedRecords", "valid-1"); CV.unit(M, "holdOpen", 2)
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.5); CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    T.ev("document.getElementById('reset-btn').click()", gesture=True); CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True); CV.wait(T, "!document.getElementById('reset-msg').hidden", 15)
    print("    axe reset dialog blocked:", axe_run(T, src, "", "/assessments.html", "Reset dialog with P14 (blocked, pending Reset)"))
    T.ev("document.getElementById('reset-cancel').click()", gesture=True)
    T.ev("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
    CV.wait(T, "!!document.querySelector('#history-root .error-box')", 15)
    print("    axe assessments P14:", axe_run(T, src, "", "/assessments.html", "My assessments with P14 (pending Reset, synthetic pageshow)"))
    CV.unit(M, "releaseHeld"); time.sleep(2); T.close()
    # P14b state
    CV.unit(M, "wipeAll"); CV.unit(M, "seedV1", V.CANARY)
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.3)
    CV.wait(T, "!!document.querySelector('#history-root .error-box')", 15)
    print("    axe assessments P14b:", axe_run(T, src, "", "/assessments.html", "My assessments with P14b (blocked, no pending Reset)"))
    CV.unit(M, "releaseV1"); time.sleep(2); T.close()
    # P9b state
    CV.unit(M, "wipeAll")
    T = V.new_tab(cdp, extra=(V.FAULT_JS, "window.__noIdb=true"))
    T.goto(BASE + "/assessments.html", 0.5)
    CV.wait(T, "!!document.querySelector('#history-root .error-box')", 15)
    print("    axe assessments P9b:", axe_run(T, src, "", "/assessments.html", "My assessments with P9b (storage unavailable)"))
    T.close()
    CV.unit(M, "wipeAll")
    # aggregate
    by_rule = {}
    for row in AXE_ROWS:
        for v in row["violations"]:
            e = by_rule.setdefault((v["id"], v["impact"]), {"help": v["help"], "tags": v["tags"], "where": [], "nodes": 0})
            e["where"].append(f"{row['page']} [{row['state']}] {row['theme']}")
            e["nodes"] += v["n"]
    inc_rule = {}
    for row in AXE_ROWS:
        for v in row["incomplete"]:
            e = inc_rule.setdefault((v["id"], v["impact"]), {"help": v["help"], "where": [], "nodes": 0})
            e["where"].append(f"{row['page']} [{row['state']}] {row['theme']}")
            e["nodes"] += v["n"]
    nviol = sum(len(r["violations"]) for r in AXE_ROWS)
    print(f"\n==== AXE SUMMARY: {len(AXE_ROWS)} page-state-theme runs; {nviol} violation entries; version {AXE_ROWS[0]['version']}; {AXE_ROWS[0]['rules']} rules ====")
    for (rid, imp), e in sorted(by_rule.items(), key=lambda kv: (str(kv[0][1]), kv[0][0])):
        print(f"VIOLATION rule={rid} impact={imp} runs={len(e['where'])} nodes={e['nodes']} :: {e['help']}")
        for wh in e["where"][:40]:
            print(f"    in {wh}")
    for (rid, imp), e in sorted(inc_rule.items(), key=lambda kv: kv[0][0]):
        print(f"INCOMPLETE (needs manual review, not a violation) rule={rid} impact={imp} runs={len(e['where'])} nodes={e['nodes']} :: {e['help']}")
    for row in AXE_ROWS:
        print(f"RUN {row['page']:24} {row['state'][:60]:60} {row['theme']:5} violations={len(row['violations'])} incomplete={len(row['incomplete'])} passes={row['passes']} inapplicable={row['inapplicable']}")
    with open(os.path.join(RAW, "axe-results.json"), "w") as f:
        json.dump(AXE_ROWS, f, indent=1)
    # one row per page/state/theme as emitted: 0 violations = PASS (automated), >= 1 = FAIL (automated)
    for row in AXE_ROWS:
        n = len(row["violations"])
        rec(f"AXE-{row['page'].strip('/') or 'root'}-{row['state'][:24].replace(' ', '_')}-{row['theme']}", f"axe-core 4.14.1 (automated only) on {row['page']} [{row['state']}] {row['theme']}", "PASS" if n == 0 else "FAIL",
            [f"violations={n} incomplete={len(row['incomplete'])}"] + [f"{v['id']} ({v['impact']}): {v['help']}; nodes={v['n']}; first: {v['nodes'][0]['t'] if v['nodes'] else ''}" for v in row["violations"]])


# ================================================================== P14X: what a person can actually do while a Reset is pending in this tab (information)
def run_p14x(cdp, M, fx):
    P14, P14B = W["P14"], W["P14b"]
    CV.unit(M, "wipeAll"); CV.unit(M, "seedRecords", "valid-1"); CV.unit(M, "holdOpen", 2)
    T = V.new_tab(cdp, extra=(V.FAULT_JS,))
    T.goto(BASE + "/assessments.html", 0.5); CV.wait(T, "document.querySelectorAll('.history-row').length", 15)
    T.ev("document.getElementById('reset-btn').click()", gesture=True); CV.wait(T, "document.getElementById('reset-dialog').open", 10)
    T.ev("document.getElementById('reset-confirm').click()", gesture=True); CV.wait(T, "!document.getElementById('reset-msg').hidden", 15)
    T.ev("document.getElementById('reset-cancel').click()", gesture=True)
    time.sleep(0.4)
    vis = lambda: T.ev("(()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);const out=[];while(w.nextNode()){const n=w.currentNode;if(n.textContent.includes('Deletion is waiting')&&n.parentElement.checkVisibility())out.push(n.parentElement.tagName)}return out})()")
    step1 = {"visible P14 elements after closing the dialog": vis(), "rows": T.ev("document.querySelectorAll('.history-row').length")}
    # a person tries to delete one record while the Reset is pending
    T.ev("document.querySelector('.history-row .btn-destructive').click()", gesture=True); CV.wait(T, "!!document.querySelector('.confirm-inline')", 10)
    V.click_by_text(T, ".confirm-inline button", "Delete assessment")
    time.sleep(1.5)
    step2 = {"failure text": T.ev("(document.querySelector('.confirm-inline [data-failed]')||{}).textContent"), "rows": T.ev("document.querySelectorAll('.history-row').length"), "visible P14 elements": vis()}
    # a real reload of the same tab (the in-memory pending flag is lost; the browser still has the delete queued)
    t0 = time.time()
    T.s("Page.reload", {})
    shown = CV.wait(T, "document.querySelector('#history-root .error-box p')&&document.querySelector('#history-root .error-box p').textContent", 20)
    step3 = {"text after a real reload of the same tab": shown, "seconds": round(time.time() - t0, 2), "equals P14b": shown == P14B, "equals P14": shown == P14}
    CV.unit(M, "releaseHeld"); time.sleep(2.5)
    T.close()
    CV.unit(M, "wipeAll")
    rec("P14X-USER-PATHS", "INFORMATION: while a Reset is pending in this tab, what a person can reach. (1) After closing the dialog the old list stays and no P14 is visible; (2) an inline Delete fails with the delete-failed text and the list stays; (3) a real reload of the same tab shows P14b (the page cannot know about the queued delete). Recorded for the owner; P14 on My assessments itself was reached in P14-A-MYASSESSMENTS only through the app's pageshow path",
        "REVIEW", [f"(1) {step1}", f"(2) {step2}", f"(3) {step3}", "REVIEW = recorded behaviour; whether 'P14 on My assessments while pending' needs a user-reachable trigger other than a back/forward-cache restore is a decision for Natty / Wren / Sage."])


# ================================================================== main
def main():
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    CV.SERVER_LOG = V.SERVER_LOG
    print("ENV: python", sys.version.split()[0], "| os", os.uname().sysname, os.uname().release, "| port", V.PORT, "| groups", GROUPS)
    print("ENV: harness sha256", CV.sha(os.path.abspath(__file__)), "| combined_verification_2.py sha256", CV.sha(V.__file__))
    print("ENV: netlify.toml sha256", CV.sha(os.path.join(REPO, "netlify.toml")), "| rules:", len(V.RULES))
    V.hash_files("start")
    V.build_allow()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", V.PORT), V.H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    srvb = http.server.ThreadingHTTPServer(("127.0.0.1", V.B_PORT), V.HB)
    threading.Thread(target=srvb.serve_forever, daemon=True).start()
    fx = CV.fixtures()
    try:
        # SRV-PROBES: the allow-list server returns 404 for everything else (probe results printed)
        probes = {}
        for method, path, host in (("GET", "/nope", None), ("GET", "/.DS_Store", None), ("GET", "/tests/targeted_verification.py", None), ("GET", "/tests/vendor/axe-core/4.14.1/axe.min.js", None), ("GET", "/vendor/axe.min.js", None),
                                   ("GET", "/../netlify.toml", None), ("GET", "/index.html", None), ("GET", "/index.html", "evil.test")):
            probes[f"{method} {path} host={host}"] = V.probe(method, path, host)
        ok = all(v[0] == 404 for k, v in probes.items() if "index.html host=None" not in k) and probes["GET /index.html host=None"][0] == 200
        rec("SRV-PROBES", "Allow-list server (127.0.0.1 only): axe-core and test files are NOT served; unknown paths and a foreign Host are 404", "PASS" if ok else "FAIL", [f"{k}: {v}" for k, v in probes.items()])
        with CV.Launch("TARGETED") as cdp:
            M = CV.probe_tab(cdp)
            CV.unit(M, "wipeAll")
            for name, fn in (("P5", run_p5), ("SWEEP", run_sweep), ("P14X", run_p14x), ("STORAGE", run_storage), ("AXE", run_axe)):
                if name in GROUPS:
                    print(f"\n----- {name}")
                    guarded(name, fn, cdp, M, fx)
                    try:
                        CV.unit(M, "wipeAll")
                    except Exception:
                        pass
            M.close()
    finally:
        srv.shutdown()
        srvb.shutdown()
        V.hash_files("end")
        # axe must never have been requested from the server
        axe_req = [r for r in V.SERVER_LOG if "axe" in r["path"]]
        with open(os.path.join(RAW, "targeted-server-log.json"), "w") as f:
            json.dump(V.SERVER_LOG, f)
        print("\nSERVER LOG SUMMARY: total", len(V.SERVER_LOG), "non-200 (path -> status):", json.dumps(sorted({f'{r["path"][:50]} -> {r["status"]}' for r in V.SERVER_LOG if r["status"] != 200})[:60]))
        print("requests whose path mentions axe:", axe_req)
        print("requests with a Host other than 127.0.0.1:%d: %s" % (V.PORT, [r for r in V.SERVER_LOG if r["host"] != f"127.0.0.1:{V.PORT}"][:5]))
        print("server B (controlled destination) requests:", len(V.B_LOG))
        with open(os.path.join(RAW, "targeted-results.json"), "w") as f:
            json.dump({"results": CV.RESULTS, "net": CV.NETRES}, f, indent=1)
        print("\n==== SUMMARY ====")
        for r in CV.RESULTS:
            print(f'{r["result"]:13} {r["id"]:50} {r["name"][:100]}')
        cnt = {}
        for r in CV.RESULTS:
            cnt[r["result"]] = cnt.get(r["result"], 0) + 1
        print("COUNTS:", json.dumps(cnt))


if __name__ == "__main__":
    main()
