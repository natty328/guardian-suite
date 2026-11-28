#!/usr/bin/env python3
"""Example 02: loopback-only static server with a path allowlist and per-path CSP.

STATUS: Unverified -- not yet executed. Standard library only. Run as:
    python3 -I static_server.py --root <folder> [--port 8765] [--worker-unsafe-eval]

Design (mirrors ADR-0002's non-overlapping rules, which is Proposed):
  * binds to 127.0.0.1 only; no other interface, no network calls of its own;
  * serves only the exact URL paths in ROUTES (no directory listing, no decoding
    of the path, so '..' and '%2e%2e' simply do not match and get 404);
  * every response carries Cache-Control: no-store and X-Content-Type-Options: nosniff;
  * Content-Security-Policy is set per path. No path gets two policies and no
    catch-all policy exists.
The CSP strings below are ILLUSTRATIVE. Cipher owns the real policy.
"""
import argparse
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HOST = "127.0.0.1"  # loopback only, never 0.0.0.0

# ADR-0002 shapes: strict page policy; worker entry policy (Option 1 form).
PAGE_CSP = (
    "default-src 'none'; script-src 'self'; worker-src 'self'; connect-src 'self'; "
    "img-src 'self' blob:; style-src 'self'; base-uri 'none'; form-action 'none'"
)
WORKER_CSP = (
    "default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; "
    "connect-src 'none'; base-uri 'none'; form-action 'none'"
)
# Option 2 form: 'unsafe-eval' added to script-src of the worker entry script only.
WORKER_CSP_UNSAFE_EVAL = WORKER_CSP.replace(
    "script-src 'self' 'wasm-unsafe-eval'", "script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'"
)

# URL path -> (file relative to --root, Content-Type, kind). kind picks the CSP.
ROUTES = {
    "/": ("index.html", "text/html; charset=utf-8", "page"),
    "/index.html": ("index.html", "text/html; charset=utf-8", "page"),
    "/worker.js": ("worker.js", "text/javascript; charset=utf-8", "worker"),
    "/vendor/opencv.js": ("vendor/opencv.js", "text/javascript; charset=utf-8", None),
    "/vendor/opencv.wasm": ("vendor/opencv.wasm", "application/wasm", None),
}


class Handler(BaseHTTPRequestHandler):
    root = Path(".")
    worker_unsafe_eval = False

    def version_string(self):  # fixed Server header, no Python version leak
        return "static-example"

    def _csp_for(self, kind):
        if kind == "page":
            return PAGE_CSP
        if kind == "worker":
            return WORKER_CSP_UNSAFE_EVAL if self.worker_unsafe_eval else WORKER_CSP
        return None  # other allowlisted files carry no CSP header

    def _send(self, code, ctype, body, csp, send_body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if csp:
            self.send_header("Content-Security-Policy", csp)
        self.end_headers()
        if send_body:
            self.wfile.write(body)

    def _serve(self, send_body):
        path = urlsplit(self.path).path  # query string ignored; path is NOT decoded
        route = ROUTES.get(path)
        if route is None:
            self._send(404, "text/plain; charset=utf-8", b"not found\n", None, send_body)
            return
        rel, ctype, kind = route
        f = (self.root / rel).resolve()
        if not f.is_relative_to(self.root) or not f.is_file():
            self._send(404, "text/plain; charset=utf-8", b"not found\n", None, send_body)
            return
        self._send(200, ctype, f.read_bytes(), self._csp_for(kind), send_body)

    def do_GET(self):
        self._serve(True)

    def do_HEAD(self):
        self._serve(False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--worker-unsafe-eval", action="store_true")
    a = ap.parse_args()
    if not 1024 <= a.port <= 65535:
        sys.exit("port must be 1024..65535")
    Handler.root = Path(a.root).resolve()
    Handler.worker_unsafe_eval = a.worker_unsafe_eval
    srv = HTTPServer((HOST, a.port), Handler)
    print(f"serving {Handler.root} on http://{HOST}:{a.port}/ (Ctrl+C to stop)", file=sys.stderr)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
