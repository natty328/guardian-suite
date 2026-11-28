#!/usr/bin/env python3
"""Forge: repeatable header route-coverage check, "Part A" of docs/security/headers-spec.md (stdlib only; offline; no browser, no server).

Release-verification requirement (Natty): run on EVERY change to netlify.toml or public/:
    python3 -I tests/header_coverage_check.py            # exit 0 = PASS, 1 = REVIEW (only documented known gaps), 2 = FAIL

What it checks (numbers follow "Route-coverage check, Part A" in the spec):
  1. every file under public/ (dotfiles included) -> its URL(s): the path, the extensionless alias of *.html, "/" for index.html.
  2. netlify.toml parsed with tomllib; each `for` pattern expanded under the spec's DOCUMENTED-GLOB ASSUMPTION: exact match, or
     `dir/*` = everything below dir/ at ANY depth. THIS IS OUR READING. Netlify's real wildcard depth (review F1) and its 404 header
     behaviour (review F2) are NOT settled by this script; only a hosted deploy preview (Part B) can settle them.
  3. each URL matches EXACTLY ONE rule (zero = uncovered, two = overlap).
  4. each rule matches at least one real file (a rule that matches only extensionless aliases is reported "alias only").
  5. the exact Content-Security-Policy string per URL equals the policy class in the spec's table. The six policy strings are parsed
     from headers-spec.md ("The policies"), NOT from netlify.toml, so drift between the spec and the toml is caught.
  6. only /workers/opencv/* may carry 'unsafe-eval'; 'wasm-unsafe-eval' only there and on /workers/tesseract/worker.min.js
     (the OCR worker is at /workers/tesseract/worker.min.js; the spec was reconciled to this path on 2026-11-25, step 6 included).
  7. /workers/opencv/ holds exactly one file; no public/_headers, public/_redirects, netlify/ dir; no [[redirects]],
     [[edge_functions]], [functions] in netlify.toml; no "/*" rule; no duplicate `for`.
  8. probes of unlisted names: reports which match no rule (the known fail-open set).
  Extra: companion headers per class (header-set table); Permissions-Policy / COOP / X-Frame-Options only on HTML; every rule's
  header values equal the spec's paste block (byte comparison, parsed from the ```toml fence in headers-spec.md).

Forge cannot verify its own test code. This is evidence about netlify.toml and public/, not proof that the script is right.
"""
import hashlib, os, re, sys, tomllib

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(REPO, "public")
TOML = os.path.join(REPO, "netlify.toml")
if "--toml" in sys.argv:     # used only by tests/header_coverage_selftest.py (planted-fault runs)
    TOML = sys.argv[sys.argv.index("--toml") + 1]
if "--public" in sys.argv:
    PUB = sys.argv[sys.argv.index("--public") + 1]
SPEC = os.path.join(REPO, "docs", "security", "headers-spec.md")

# The spec's route table, transcribed (headers-spec.md "Route-coverage check"). Key = policy class.
HTML_STATIC = ["/", "/index.html", "/about", "/about.html", "/how-it-works", "/how-it-works.html", "/assessments", "/assessments.html",
               "/resources", "/resources.html", "/404.html"]
HTML_SCAN = ["/scamshield", "/scamshield.html"]


def expected_class(url):
    if url in HTML_STATIC:
        return "P-STATIC"
    if url in HTML_SCAN:
        return "P-SCAN"
    if url.startswith("/workers/opencv/"):
        return "W-OPENCV"
    if url == "/workers/tesseract/worker.min.js":
        return "W-OCR"
    if url.startswith("/js/") or url.startswith("/vendor/opencv/") or url == "/vendor/tesseract/tesseract.min.js" or url.startswith("/vendor/tesseract/core/"):
        return "INERT-SCRIPT"
    if (url.startswith("/vendor/tesseract/lang/") or url in ("/vendor/README.md", "/vendor/THIRD-PARTY-NOTICES.md")
            or url.startswith("/css/") or url.startswith("/assets/") or url.startswith("/samples/")):
        return "INERT-ASSET"
    return None


COMPANION = {  # header-set table of the spec
    "html": {"Content-Security-Policy", "X-Content-Type-Options", "Referrer-Policy", "Cross-Origin-Resource-Policy", "Permissions-Policy", "Cross-Origin-Opener-Policy", "X-Frame-Options"},
    "other": {"Content-Security-Policy", "X-Content-Type-Options", "Referrer-Policy", "Cross-Origin-Resource-Policy"},
}
FIXED = {"X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Cross-Origin-Resource-Policy": "same-origin"}
HTML_ONLY = {"Permissions-Policy": None, "Cross-Origin-Opener-Policy": "same-origin", "X-Frame-Options": "DENY"}
KNOWN_GAP_URLS = {"/.DS_Store", "/index", "/404"}   # documented in the spec (fail-open surface item 4): git-ignored local file; aliases "add only if Part B shows they are reachable"
PROBES = ["/x", "/js/x/y.js", "/workers/other/x.js", "/vendor/new.js", "/.DS_Store", "/index", "/404", "/.well-known/x", "/about/", "/ABOUT.html", "//about.html",
          "/vendor/tesseract/other.js", "/workers/tesseract/other.js", "/js/ui/dom.js", "/vendor/opencv/opencv.js", "/workers/opencv/opencv-worker.js"]


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def spec_policies():
    txt = open(SPEC, encoding="utf-8").read()
    sec = txt.split("## The policies", 1)[1].split("### Why each part", 1)[0]
    out = {}
    for name, val in re.findall(r"\*\*([A-Z][A-Z-]+)\*\*[^\n]*\n`([^`]+)`", sec):
        out[name] = val
    return out


def spec_paste_block():
    txt = open(SPEC, encoding="utf-8").read()
    block = txt.split("```toml", 1)[1].split("```", 1)[0]
    return tomllib.loads(block)["headers"]


def matches(pattern, url):
    """The spec's documented-glob assumption (NOT confirmed Netlify behaviour)."""
    if pattern.endswith("/*"):
        return url.startswith(pattern[:-1]) and len(url) > len(pattern) - 1
    return pattern == url


def files_and_urls():
    items = []
    for root, dirs, files in os.walk(PUB):
        for fn in files:
            full = os.path.join(root, fn)
            rel = "/" + os.path.relpath(full, PUB).replace(os.sep, "/")
            urls = [rel]
            if rel.endswith(".html"):
                urls.append(rel[:-5])
            if rel == "/index.html":
                urls.append("/")
            items.append((rel, urls))
    return sorted(items)


def main():
    out = []
    problems, known = [], []

    def say(s=""):
        out.append(s); print(s)

    say("== header route-coverage check (Part A), local/offline ==")
    say(f"netlify.toml sha256 {sha(TOML)}")
    say(f"headers-spec.md sha256 {sha(SPEC)}")
    say("ASSUMPTION (not Netlify-confirmed): exact match, or `dir/*` = everything below dir/ at any depth. Wildcard depth (F1) and real 404 header behaviour (F2) need a deploy preview.")
    cfg = tomllib.load(open(TOML, "rb"))
    rules = cfg.get("headers", [])
    say(f"[[headers]] blocks: {len(rules)}  (spec: 25)")
    if len(rules) != 25:
        problems.append(f"rule count {len(rules)} != 25")
    pol = spec_policies()
    say(f"policies parsed from the spec: {sorted(pol)}")
    need = {"P-STATIC", "P-SCAN", "W-OPENCV", "W-OCR", "INERT-SCRIPT", "INERT-ASSET"}
    if set(pol) != need:
        problems.append(f"spec policy names {sorted(pol)} != {sorted(need)}")

    fors = [r["for"] for r in rules]
    dup = sorted({f for f in fors if fors.count(f) > 1})
    say(f"duplicate `for` patterns: {dup or 'none'}")
    if dup:
        problems.append(f"duplicate for: {dup}")
    say(f"'/*' rule present: {'/*' in fors}")
    if "/*" in fors:
        problems.append("a /* rule exists")

    # paste-block byte comparison
    spec_rules = {r["for"]: r["values"] for r in spec_paste_block()}
    toml_rules = {r["for"]: r["values"] for r in rules}
    say(f"spec paste block rules: {len(spec_rules)}; netlify.toml rules: {len(toml_rules)}")
    for f in sorted(set(spec_rules) | set(toml_rules)):
        if f not in toml_rules:
            problems.append(f"rule {f} is in the spec but not in netlify.toml")
        elif f not in spec_rules:
            problems.append(f"rule {f} is in netlify.toml but not in the spec paste block")
        elif spec_rules[f] != toml_rules[f]:
            problems.append(f"rule {f}: header values differ between the spec paste block and netlify.toml")
    say("spec paste block == netlify.toml (every rule, every header value, exact strings): " + str(not any("spec" in p for p in problems)))

    # steps 1-5
    say("\n-- steps 1-5: per URL --")
    rule_hits = {f: [] for f in fors}
    n_urls = 0
    for rel, urls in files_and_urls():
        for u in urls:
            n_urls += 1
            m = [f for f in fors if matches(f, u)]
            cls = expected_class(u)
            status = "ok"
            if u in KNOWN_GAP_URLS:
                if not m:
                    known.append(u)
                    status = "KNOWN-GAP (no rule; documented in the spec)"
                else:
                    status = f"matched {m} (was expected to be a known gap)"
            elif len(m) == 0:
                status = "UNCOVERED"; problems.append(f"{u}: matches no rule")
            elif len(m) > 1:
                status = f"OVERLAP {m}"; problems.append(f"{u}: matches several rules {m}")
            else:
                f = m[0]
                rule_hits[f].append((rel, u))
                if cls is None:
                    status = f"no expected class in the spec table (rule {f})"; problems.append(f"{u}: not in the spec's policy table")
                else:
                    got = toml_rules[f].get("Content-Security-Policy")
                    if got != pol.get(cls):
                        status = f"WRONG-CSP (class {cls})"; problems.append(f"{u}: CSP differs from {cls}")
                    else:
                        status = f"ok  rule {f!r}  class {cls}"
            say(f"  {u:48} {status}")
    say(f"URLs checked: {n_urls}")

    # step 4
    say("\n-- step 4: dead rules --")
    for f in fors:
        real = [h for h in rule_hits[f] if h[0] == h[1]]
        alias = [h for h in rule_hits[f] if h[0] != h[1] and not (h[0] == "/index.html" and h[1] == "/")]
        if not rule_hits[f]:
            problems.append(f"dead rule {f}")
            say(f"  {f:40} DEAD (no file)")
        elif not real and f != "/":
            say(f"  {f:40} alias only ({len(alias)} alias)")
        else:
            say(f"  {f:40} files: {len(real) or len(rule_hits[f])}")

    # companion headers
    say("\n-- companion headers --")
    cbad = []
    for f in fors:
        v = toml_rules[f]
        cls = expected_class(f if not f.endswith("/*") else f[:-1] + "x")
        ishtml = cls in ("P-STATIC", "P-SCAN")
        names = set(v)
        want = COMPANION["html" if ishtml else "other"]
        if names != want:
            cbad.append(f"{f}: headers {sorted(names)} != {sorted(want)}")
        for k, val in FIXED.items():
            if v.get(k) != val:
                cbad.append(f"{f}: {k}={v.get(k)!r}")
        if ishtml:
            for k, val in HTML_ONLY.items():
                if val is not None and v.get(k) != val:
                    cbad.append(f"{f}: {k}={v.get(k)!r}")
            if "camera=()" not in v.get("Permissions-Policy", ""):
                cbad.append(f"{f}: Permissions-Policy lacks camera=()")
        if "Cross-Origin-Embedder-Policy" in v:
            cbad.append(f"{f}: COEP set")
    say("  " + ("all rules carry exactly the header set of their class (Permissions-Policy, COOP, X-Frame-Options only on HTML; no COEP anywhere)" if not cbad else "; ".join(cbad)))
    problems += cbad

    # step 6
    say("\n-- step 6: eval permissions scoped --")
    ue = [f for f in fors if "'unsafe-eval'" in toml_rules[f].get("Content-Security-Policy", "")]
    wue = [f for f in fors if "'wasm-unsafe-eval'" in toml_rules[f].get("Content-Security-Policy", "")]
    say(f"  rules with 'unsafe-eval': {ue}")
    say(f"  rules with 'wasm-unsafe-eval': {wue}")
    if ue != ["/workers/opencv/*"]:
        problems.append(f"'unsafe-eval' rules: {ue}")
    if sorted(wue) != sorted(["/workers/opencv/*", "/workers/tesseract/worker.min.js"]):
        problems.append(f"'wasm-unsafe-eval' rules: {wue}")
    for f in fors:
        csp = toml_rules[f].get("Content-Security-Policy", "")
        for bad in ("'unsafe-inline'", "data:", "*", " http:", " https:"):
            if bad in csp:
                problems.append(f"{f}: CSP contains {bad!r}")
    say("  no 'unsafe-inline', data:, wildcard host, http: or https: source in any CSP: " + str(not any("CSP contains" in p for p in problems)))

    # step 7
    say("\n-- step 7: structure --")
    wdir = sorted(os.listdir(os.path.join(PUB, "workers", "opencv")))
    say(f"  /workers/opencv/ files: {wdir}")
    if len(wdir) != 1:
        problems.append(f"/workers/opencv/ has {len(wdir)} files")
    for p in ("public/_headers", "public/_redirects", "netlify", "public/netlify", "_headers", "_redirects"):
        ex = os.path.exists(os.path.join(REPO, p))
        say(f"  exists {p}: {ex}")
        if ex:
            problems.append(f"{p} exists")
    for key in ("redirects", "edge_functions", "functions"):
        say(f"  netlify.toml has [{key}]: {key in cfg}")
        if key in cfg:
            problems.append(f"netlify.toml has {key}")
    say(f"  netlify.toml top-level sections: {sorted(cfg)}")

    # step 8
    say("\n-- step 8: probes of unlisted names (known fail-open set) --")
    gaps = []
    for u in PROBES:
        m = [f for f in fors if matches(f, u)]
        say(f"  {u:40} -> {m if m else 'NO RULE (fail-open: no CSP)'}")
        if not m:
            gaps.append(u)
    expect_gaps = {"/x", "/workers/other/x.js", "/vendor/new.js", "/.DS_Store", "/index", "/404", "/.well-known/x", "/about/", "/ABOUT.html", "//about.html",
                   "/vendor/tesseract/other.js", "/workers/tesseract/other.js"}
    say(f"  unmatched probes: {gaps}")
    say(f"  matches the spec's 'everything not under a named prefix' reading: {set(gaps) == expect_gaps}  (differences: {sorted(set(gaps) ^ expect_gaps)})")
    if set(gaps) != expect_gaps:
        problems.append(f"probe gap set differs: {sorted(set(gaps) ^ expect_gaps)}")

    say("\n-- known gaps reported (not hidden) --")
    say(f"  URLs with no rule (documented known gaps): {known}")
    say("  aliases with no rule: /index, /404, /about/ (trailing slash), /ABOUT.html (case), //about.html")
    say("  UNCONFIRMED until a deploy preview: wildcard depth for every dir/* rule (F1); headers on a real 404 response (F2); pretty-URL / trailing-slash behaviour.")

    say("\n== VERDICT ==")
    if problems:
        verdict, code = "FAIL", 2
        for p in problems:
            say("  PROBLEM: " + p)
    elif known:
        verdict, code = "REVIEW", 1
        say(f"  only documented known gap(s) remain: {known}. REVIEW is not PASS.")
    else:
        verdict, code = "PASS", 0
    say(f"OVERALL: {verdict}  (local, documented-glob assumption; says nothing about Netlify's real behaviour)")
    return code


if __name__ == "__main__":
    sys.exit(main())
