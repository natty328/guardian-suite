#!/usr/bin/env python3
"""Local-only development server for the Guardian Suite static site.

- Binds to 127.0.0.1 only (never 0.0.0.0).
- Standard library only; nothing to install.
- Serves ONLY the public/ folder (resolved from this script's location, so it does
  not depend on the current directory). index.html is at http://127.0.0.1:<port>/
- Sets explicit MIME types for .js/.mjs/.wasm (and a few others).
- Sends Cache-Control: no-store so edits show on reload.
- Adds NO security headers: CSP, COOP and COEP are deliberately not set
  (see ADR-0002, which is still Proposed).

Usage: python3 scripts/dev-server.py [port]   (default port 8080)
"""
import functools
import http.server
import os
import sys

HOST = "127.0.0.1"
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public")


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".wasm": "application/wasm",
        ".css": "text/css",
        ".html": "text/html",
        ".json": "application/json",
        ".gz": "application/gzip",
    }

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    handler = functools.partial(Handler, directory=ROOT)
    with http.server.ThreadingHTTPServer((HOST, port), handler) as server:
        print(f"Serving {ROOT} at http://{HOST}:{port}/ (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
