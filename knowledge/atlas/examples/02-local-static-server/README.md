# Example 02: loopback-only static server with per-path headers

**Status: Unverified -- not yet executed.** Forge has recorded nothing for this file. It was not run, syntax-checked or requested with curl when written.

## What it shows

[static_server.py](static_server.py) is a Python standard-library server (no installs) that:

- binds to `127.0.0.1` only;
- serves only five exact URL paths from an allowlist (`/`, `/index.html`, `/worker.js`, `/vendor/opencv.js`, `/vendor/opencv.wasm`); anything else is a 404 with no CSP. Paths are not percent-decoded, so `..` tricks just fail to match;
- sends correct `Content-Type` values, including `application/wasm` and `text/javascript`, plus `Cache-Control: no-store` and `X-Content-Type-Options: nosniff` on every response;
- sets `Content-Security-Policy` per path, the non-overlapping way ADR-0002 proposes: a page policy on the HTML paths, a worker policy on the exact worker file only, nothing on the vendor files, and no catch-all. The optional `--worker-unsafe-eval` flag switches the worker policy to the Option 2 form (adds `'unsafe-eval'` to the worker's `script-src` only).

The CSP strings are **illustrative**, copied in shape from ADR-0002 (Proposed). Cipher owns the real policy. This is a local rehearsal: it cannot show how Netlify merges rules or picks MIME types (see [note 02](../../docs/02-netlify-static-deploy-and-headers.md)).

Needs Python 3.9 or newer (`Path.is_relative_to`); the installed version was not checked.

## Inputs (synthetic fixtures)

A temporary folder `<root>` holding four tiny fake files (not real OpenCV, no real data):

| File | Content | Bytes |
|---|---|---|
| `index.html` | `<!doctype html>` and a newline | 16 |
| `worker.js` | `// worker` and a newline | 10 |
| `vendor/opencv.js` | `// cv` and a newline | 6 |
| `vendor/opencv.wasm` | the 8 bytes `00 61 73 6d 01 00 00 00` (an empty Wasm module header) | 8 |

## Expected output (exact, except the `Date` line)

Start: `python3 -I static_server.py --root <root> --port 8765`. Then `curl -I http://127.0.0.1:8765<path>`. Lines end in CRLF; `Date` varies and is not compared. Every response has the same first lines (`Server: static-example`, `Date: ...`).

`/index.html` (and `/`, identical):
```
HTTP/1.0 200 OK
Server: static-example
Date: <varies>
Content-Type: text/html; charset=utf-8
Content-Length: 16
Cache-Control: no-store
X-Content-Type-Options: nosniff
Content-Security-Policy: default-src 'none'; script-src 'self'; worker-src 'self'; connect-src 'self'; img-src 'self' blob:; style-src 'self'; base-uri 'none'; form-action 'none'
```

`/worker.js` (default):
```
HTTP/1.0 200 OK
Server: static-example
Date: <varies>
Content-Type: text/javascript; charset=utf-8
Content-Length: 10
Cache-Control: no-store
X-Content-Type-Options: nosniff
Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'none'; base-uri 'none'; form-action 'none'
```

`/worker.js` with `--worker-unsafe-eval`: same, except the last line is
`Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval'; connect-src 'none'; base-uri 'none'; form-action 'none'`

`/vendor/opencv.js` (no CSP header at all):
```
HTTP/1.0 200 OK
Server: static-example
Date: <varies>
Content-Type: text/javascript; charset=utf-8
Content-Length: 6
Cache-Control: no-store
X-Content-Type-Options: nosniff
```

`/vendor/opencv.wasm`: as above with `Content-Type: application/wasm` and `Content-Length: 8`.

`/missing`, `/vendor/`, `/%2e%2e/etc/hosts`, `/worker.js/` (each 404, no CSP):
```
HTTP/1.0 404 Not Found
Server: static-example
Date: <varies>
Content-Type: text/plain; charset=utf-8
Content-Length: 10
Cache-Control: no-store
X-Content-Type-Options: nosniff
```

Also expected: exactly one `Content-Security-Policy` line on each of `/`, `/index.html` and `/worker.js`; none elsewhere; `'unsafe-eval'` appears nowhere unless the flag is set, and then only on `/worker.js`.

## How Forge could verify it

Python stdlib only plus curl, no browser needed for the header check (**requires Natty's approval to run**; not run in this task):

1. Create `<root>` with the four fixtures (for example with `python3 -I -c` writing the bytes above).
2. Start the server in the background, then run one `curl -I` per path above against `127.0.0.1` and save the raw output.
3. Compare to the blocks above, ignoring `Date`. Repeat `/worker.js` with the flag.
4. Confirm the listening address with `lsof -nP -iTCP:8765 -sTCP:LISTEN` (expect `127.0.0.1:8765`, not `*:8765`). Stop the server and delete the temporary folder.
5. Optional, with the headless Chrome harness: load a page that creates the worker from this server, and check the request log shows only `127.0.0.1`.

Record exact commands and real output in `docs/status/`.

## Known gaps

- `HEAD` and `GET` only; other methods get Python's default 501 page (not specified here).
- Header order and the `HTTP/1.0` status line follow `BaseHTTPRequestHandler` defaults, from memory, not checked.
- It does not model Netlify. Production headers still need the deploy-preview test (ADR-0002 test 8, needs Natty's approval).
- Needs a cipher-review pass before the CSP strings are reused anywhere.
