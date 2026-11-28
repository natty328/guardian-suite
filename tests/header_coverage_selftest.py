#!/usr/bin/env python3
"""Forge: planted-fault self-test for tests/header_coverage_check.py (stdlib only, offline).
    python3 -I tests/header_coverage_selftest.py <workdir>
Writes mutated copies of netlify.toml (and of public/ for the file-level mutants, via symlink-free copy of the file list only) into <workdir>,
runs the checker on each with --toml/--public and requires exit code 2 (FAIL). The unmodified file must give 0 or 1 (never 2).
A checker that never failed on a planted fault would prove little. Forge cannot verify its own test code."""
import os, re, shutil, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = sys.argv[1]
os.makedirs(W, exist_ok=True)
src = open(os.path.join(REPO, "netlify.toml"), encoding="utf-8").read()
CHECK = os.path.join(REPO, "tests", "header_coverage_check.py")


def run(name, toml_text, public=None, want=2):
    p = os.path.join(W, name + ".toml")
    open(p, "w", encoding="utf-8").write(toml_text)
    cmd = [sys.executable, "-I", CHECK, "--toml", p] + (["--public", public] if public else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    probs = [l.strip() for l in r.stdout.splitlines() if "PROBLEM" in l][:3]
    ok = (r.returncode == want) if want is not None else (r.returncode in (0, 1))
    print(f"{'caught ' if ok else 'MISSED '} {name:34} exit={r.returncode} expected={'2' if want == 2 else '0 or 1'}  {probs}")
    return ok


def block(text, for_value):
    m = re.search(r'\[\[headers\]\]\n  for = "' + re.escape(for_value) + r'"\n(?:  .*\n|\n)*?(?=\n\[\[headers\]\]|\n#|\Z)', text)
    return m.group(0)


allok = True
allok &= run("M0-unmodified", src, want=None)
allok &= run("M1-add-slash-star-rule", src + '\n[[headers]]\n  for = "/*"\n  [headers.values]\n    Content-Security-Policy = "default-src \'none\'"\n')
b = block(src, "/css/*")
allok &= run("M2-one-char-changed-css-csp", src.replace(b, b.replace("sandbox", "sandbo")))
allok &= run("M3-rule-removed-samples", src.replace(block(src, "/samples/*"), ""))
b = block(src, "/workers/tesseract/worker.min.js")
allok &= run("M4-unsafe-eval-in-ocr-worker", src.replace(b, b.replace("'wasm-unsafe-eval'", "'wasm-unsafe-eval' 'unsafe-eval'")))
allok &= run("M5-overlapping-rule", src + '\n[[headers]]\n  for = "/js/ui/*"\n  [headers.values]\n    Content-Security-Policy = "default-src \'none\'; frame-ancestors \'none\'"\n    X-Content-Type-Options = "nosniff"\n    Referrer-Policy = "no-referrer"\n    Cross-Origin-Resource-Policy = "same-origin"\n')
allok &= run("M6-dead-rule", src + '\n[[headers]]\n  for = "/nothing/*"\n  [headers.values]\n    Content-Security-Policy = "default-src \'none\'; frame-ancestors \'none\'"\n    X-Content-Type-Options = "nosniff"\n    Referrer-Policy = "no-referrer"\n    Cross-Origin-Resource-Policy = "same-origin"\n')
b = block(src, "/scamshield")
allok &= run("M7-scan-page-gets-static-csp", src.replace(b, b.replace("connect-src 'self'", "connect-src 'none'")))
b = block(src, "/index.html")
allok &= run("M8-html-loses-permissions-policy", src.replace(b, re.sub(r'    Permissions-Policy = .*\n', "", b)))
b = block(src, "/vendor/README.md")
allok &= run("M9-data-source-added", src.replace(b, b.replace("frame-ancestors 'none'; sandbox", "img-src data:; frame-ancestors 'none'; sandbox")))
allok &= run("M10-redirects-section", src + '\n[[redirects]]\n  from = "/a"\n  to = "/b"\n')
# file-level mutants: a copy of the file LIST of public/ (empty files) plus extras
pub = os.path.join(W, "public-mut")
shutil.rmtree(pub, ignore_errors=True)
for root, _, files in os.walk(os.path.join(REPO, "public")):
    for fn in files:
        rel = os.path.relpath(os.path.join(root, fn), os.path.join(REPO, "public"))
        d = os.path.join(pub, os.path.dirname(rel)); os.makedirs(d, exist_ok=True)
        open(os.path.join(pub, rel), "wb").close()
open(os.path.join(pub, "newpage.html"), "wb").close()
allok &= run("M11-new-html-page-without-rule", src, public=pub)
shutil.rmtree(pub)
os.makedirs(pub)
for root, _, files in os.walk(os.path.join(REPO, "public")):
    for fn in files:
        rel = os.path.relpath(os.path.join(root, fn), os.path.join(REPO, "public"))
        os.makedirs(os.path.join(pub, os.path.dirname(rel)), exist_ok=True); open(os.path.join(pub, rel), "wb").close()
open(os.path.join(pub, "workers", "opencv", "second.js"), "wb").close()
allok &= run("M12-second-file-in-opencv-worker-dir", src, public=pub)
print("SELFTEST:", "all planted faults caught and the unmodified file did not FAIL" if allok else "AT LEAST ONE PLANTED FAULT WAS MISSED")
sys.exit(0 if allok else 1)
