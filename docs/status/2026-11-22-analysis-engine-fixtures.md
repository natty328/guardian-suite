# Analysis engine: 22 synthetic fixtures, one run (Forge evidence)

- Date: 2026-11-22
- Type: TEST EVIDENCE (Forge). Runner and fixtures are by Cipher; Forge did not edit them or `public/`.
- Environment: macOS (Darwin 25.3.0), Google Chrome 158.0.8127.37 headless (`HeadlessChrome/158.0.0.0`), CDP over a pipe, fresh empty profile, cache disabled. Commit `ff73c0b` plus uncommitted working tree on `feat/mvp-core`.
- Chrome flags: `--headless=new --no-proxy-server --host-resolver-rules="MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"` (any non-loopback host would fail DNS), plus background-network features disabled.
- Harness: `tests/analysis_fixture_run.py` (new, test-only). It starts a loopback-only (127.0.0.1:8781) allow-list server that serves only `/tests/analysis/{run.html,run.mjs,fixtures.json}`, `/public/js/analysis/*.js`, `/public/js/contracts/*.js`. Everything else is 404. URL layout mirrors the repo, so no mapping change was needed.
- Command (run once):
  `FORGE_WORK=<scratchpad>/forge-prof python3 -B tests/analysis_fixture_run.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" 8781`
- Result: exit 0. **22 of 22 PASS, 0 FAIL.** One attempt only.

## Real output (unedited)

```
SERVER bind: ('127.0.0.1', 8781)

== EXPOSURE PROBES ==
GET /.git/HEAD -> 404
GET /CLAUDE.md -> 404
GET /docs/ -> 404
GET / -> 404
GET /public/ -> 404
GET /tests/ -> 404
GET /tests/analysis/ -> 404
GET /public/js/analysis/../../../CLAUDE.md -> 404
GET /%2e%2e/CLAUDE.md -> 404
GET /public/js/analysis/%2e%2e/%2e%2e/%2e%2e/CLAUDE.md -> 404
GET /netlify.toml -> 404
GET /tests/analysis_fixture_run.py -> 404
RAW GET /public/js/analysis/../../../CLAUDE.md -> HTTP/1.0 404 Not Found
RAW GET /tests/analysis/../../CLAUDE.md -> HTTP/1.0 404 Not Found

== UA == Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.0.0 Safari/537.36
== SUMMARY == 22 of 22 cases passed

== PER-CASE (id | expected state, expected signs | page result | details) ==
P1 | expected state=Strong warning signs signs=['cred-secret', 'urgency-threat', 'urgency-time-limit', 'url-keyword-subdomain'] | PASS | Strong warning signs [cred-secret, urgency-threat, urgency-time-limit, url-keyword-subdomain]
P2 | expected state=Worth a closer look signs=['impersonation-delivery', 'pay-fee-request', 'urgency-time-limit', 'url-shortener'] | PASS | Worth a closer look [impersonation-delivery, pay-fee-request, urgency-time-limit, url-shortener]
P3 | expected state=Strong warning signs signs=['cred-account-details', 'cred-secret', 'impersonation-bank', 'url-punycode'] | PASS | Strong warning signs [cred-account-details, cred-secret, impersonation-bank, url-punycode]
P4 | expected state=Worth a closer look signs=['impersonation-delivery', 'url-ip-host', 'url-nonhttps-scheme'] | PASS | Worth a closer look [impersonation-delivery, url-ip-host, url-nonhttps-scheme]
P5 | expected state=Strong warning signs signs=['impersonation-government', 'pay-untraceable', 'urgency-threat', 'urgency-time-limit'] | PASS | Strong warning signs [impersonation-government, pay-untraceable, urgency-threat, urgency-time-limit]
P6 | expected state=Strong warning signs signs=['urgency-time-limit', 'url-ip-host', 'url-userinfo-lookalike'] | PASS | Strong warning signs [urgency-time-limit, url-ip-host, url-userinfo-lookalike]
P7 | expected state=Strong warning signs signs=['cred-secret', 'impersonation-tech-support', 'urgency-time-limit'] | PASS | Strong warning signs [cred-secret, impersonation-tech-support, urgency-time-limit]
N1 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
N2 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
N3 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
N4 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
N5 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
N6 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
A1 | expected state=Worth a closer look signs=['urgency-time-limit'] | PASS | Worth a closer look [urgency-time-limit]
A2 | expected state=Worth a closer look signs=['url-nonhttps-scheme'] | PASS | Worth a closer look [url-nonhttps-scheme]
A3 | expected state=Worth a closer look signs=['pay-fee-request'] | PASS | Worth a closer look [pay-fee-request]
A4 | expected state=Worth a closer look signs=['cred-secret'] | PASS | Worth a closer look [cred-secret]
A5 | expected state=Worth a closer look signs=['urgency-threat', 'urgency-time-limit'] | PASS | Worth a closer look [urgency-threat, urgency-time-limit]
U1 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
U2 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
H1 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
H2 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []

== CHROME-OBSERVED REQUESTS (Network.requestWillBeSent) ==
GET http://127.0.0.1:8781/tests/analysis/run.html
GET http://127.0.0.1:8781/tests/analysis/run.mjs
GET http://127.0.0.1:8781/public/js/analysis/index.js
GET http://127.0.0.1:8781/public/js/analysis/text.js
GET http://127.0.0.1:8781/public/js/analysis/signs.js
GET http://127.0.0.1:8781/public/js/analysis/rules.js
GET http://127.0.0.1:8781/public/js/analysis/url.js
GET http://127.0.0.1:8781/public/js/analysis/assess.js
GET http://127.0.0.1:8781/tests/analysis/fixtures.json
GET http://127.0.0.1:8781/favicon.ico
non-loopback: none

== SERVER LOG (after navigation) ==
200 /tests/analysis/run.html
200 /tests/analysis/run.mjs
200 /public/js/analysis/index.js
200 /public/js/analysis/text.js
200 /public/js/analysis/signs.js
200 /public/js/analysis/rules.js
200 /public/js/analysis/assess.js
200 /public/js/analysis/url.js
200 /tests/analysis/fixtures.json
404 /favicon.ico

== console/exception events == [{"entry": {"source": "network", "level": "error", "text": "Failed to load resource: the server responded with a status of 404 (Not Found)", "timestamp": 1795388094549.713, "url": "http://127.0.0.1:8781/favicon.ico", "networkRequestId": "58887.11"}}]
```

## What this shows
- The 22 fixtures produce the expected assessment state and the expected set of sign ids, as checked by Cipher's `run.mjs` in the page, and the page-side checks also passed (sign fields present and non-empty, no banned verdict words, URL count and limitation checks where a fixture sets them).
- All requests (Chrome-observed and server-side) were to 127.0.0.1:8781. No non-loopback request. The 404 for `/favicon.ico` is the browser's own icon request and is harmless.
- The server exposure limit held for `/.git/HEAD`, `/CLAUDE.md`, `/docs/`, and traversal attempts (plain, percent-encoded, raw socket).

## Limitations (not covered)
- The runner is by Cipher and the Forge harness is new; neither has been independently verified. The per-case table above repeats what `run.mjs` computed in the page (Forge's harness only reads the DOM and pairs it with the fixture expectations); Forge did not recompute the assessments.
- Passing means the code matches the fixture expectations as written. It does not show the expectations are right. The cipher-review (`2026-11-22-security-review-analysis-engine.md`) raises expectation concerns (A1, P2) and missing coverage (curly apostrophe, `word:` QR text, scheme-less userinfo, non-English text, partial extraction, genuine bank notice). None of those were tested here.
- One browser (Chrome 158, headless, macOS), one run. No Firefox/Safari, no real device, no performance or hostile-input timing test.
- The analysis engine only; the UI, storage and `app.js` were not exercised. This is not the privacy verification of the full app.
- Server and Chrome were stopped by the harness; the temporary Chrome profile in the scratchpad was left in place (nothing deleted).
