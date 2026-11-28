# Analysis engine fixtures, run 2 (27 cases) - Forge evidence

Date: 2026-11-22. Status: PARTIAL. State and sign results are recorded. Rule id, summary, coverage and caveats per fixture were NOT captured (see Limitations).
The earlier file `2026-11-22-analysis-engine-fixtures.md` is unchanged.

## Environment
- macOS (Darwin 25.3.0), Google Chrome headless, `HeadlessChrome/158.0.0.0`, branch `feat/mvp-core`.
- Cache disabled via CDP, `--no-proxy-server`, `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`, fresh profile.
- Harness `tests/analysis_fixture_run.py` unchanged (existing allow-list already covers `public/js/analysis/*.js`). `public/`, `run.mjs`, `run.html`, `fixtures.json` not edited.
- Commit: working tree on top of ff73c0b (uncommitted changes; no commit hash for the engine under test).

## Command (run once)
`FORGE_WORK=<scratchpad> python3 -B tests/analysis_fixture_run.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" 8782`

## Real output
```
SERVER bind: ('127.0.0.1', 8782)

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
== SUMMARY == 27 of 27 cases passed

== PER-CASE (id | expected state, expected signs | page result | details) ==
P1 | expected state=Strong warning signs signs=['cred-secret', 'urgency-expiry', 'urgency-threat', 'url-keyword-subdomain'] | PASS | Strong warning signs [cred-secret, urgency-expiry, urgency-threat, url-keyword-subdomain]
P2 | expected state=Strong warning signs signs=['impersonation-delivery', 'pay-fee-request', 'urgency-expiry', 'url-shortener'] | PASS | Strong warning signs [impersonation-delivery, pay-fee-request, urgency-expiry, url-shortener]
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
A1 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
A2 | expected state=Worth a closer look signs=['url-nonhttps-scheme'] | PASS | Worth a closer look [url-nonhttps-scheme]
A3 | expected state=Worth a closer look signs=['pay-fee-request'] | PASS | Worth a closer look [pay-fee-request]
A4 | expected state=Worth a closer look signs=['cred-secret'] | PASS | Worth a closer look [cred-secret]
A5 | expected state=Worth a closer look signs=['urgency-threat', 'urgency-time-limit'] | PASS | Worth a closer look [urgency-threat, urgency-time-limit]
U1 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
U2 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
H1 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
H2 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
R1 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
R2 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
R3 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
R4 | expected state=Worth a closer look signs=['cred-secret'] | PASS | Worth a closer look [cred-secret]
R5 | expected state=Strong warning signs signs=['cred-secret', 'urgency-threat'] | PASS | Strong warning signs [cred-secret, urgency-threat]

== CHROME-OBSERVED REQUESTS (Network.requestWillBeSent) ==
GET http://127.0.0.1:8782/tests/analysis/run.html
GET http://127.0.0.1:8782/tests/analysis/run.mjs
GET http://127.0.0.1:8782/public/js/analysis/index.js
GET http://127.0.0.1:8782/public/js/analysis/text.js
GET http://127.0.0.1:8782/public/js/analysis/signs.js
GET http://127.0.0.1:8782/public/js/analysis/rules.js
GET http://127.0.0.1:8782/public/js/analysis/url.js
GET http://127.0.0.1:8782/public/js/analysis/assess.js
GET http://127.0.0.1:8782/tests/analysis/fixtures.json
GET http://127.0.0.1:8782/favicon.ico
non-loopback: none

== SERVER LOG (after navigation) ==
200 /tests/analysis/run.html
200 /tests/analysis/run.mjs
200 /public/js/analysis/index.js
200 /public/js/analysis/signs.js
200 /public/js/analysis/text.js
200 /public/js/analysis/rules.js
200 /public/js/analysis/assess.js
200 /public/js/analysis/url.js
200 /tests/analysis/fixtures.json
404 /favicon.ico

== console/exception events == [{"entry": {"source": "network", "level": "error", "text": "Failed to load resource: the server responded with a status of 404 (Not Found)", "timestamp": 1795389648862.235, "url": "http://127.0.0.1:8782/favicon.ico", "networkRequestId": "59314.11"}}]
```

## Results
- 27 of 27 PASS, 0 FAIL (state and the set of sign ids match for every case; runner also checks sign field presence and banned words scam/fraud/safe in sign wording, summary and limitations).
- Changed-expectation fixtures: A1 PASS, P1 PASS, P2 PASS, H1 PASS, H2 PASS. New R1-R5: all PASS.
- 404 proof: `/.git/HEAD`, `/CLAUDE.md`, `/docs/` and the traversal probes all 404.
- Network: every request was to 127.0.0.1:8782; non-loopback none. The only 404 was the browser's `/favicon.ico`.

## Limitations / NOT recorded
- The requested per-fixture rule id, `assessment.summary`, `coverage` and `caveats` were NOT captured. The existing runner (`run.mjs`) only renders state and sign ids, and the approved scope forbade editing it or the harness beyond the allow-list. Node is not installed, so a command-line dump was not possible. A false-reassurance review by Natty from actual summary text is therefore not yet supported by evidence.
- Source reading only (not a test): `assess.js` N1 summary text is "No specific warning signs were identified by these rules. <COVERAGE> This is not a conclusion about safety: ...". The runner's banned-word check (case-insensitive `safe`) passed on the actual output for all 27 cases, yet the N1 text contains "safety" (not matched by `\bsafe\b`).
- Expected `rule` ids are not in fixtures.json, so rule id could not be compared even in principle.
- Chrome 158 headless on macOS only; one run; no flakiness check.
- Not covered: cipher-review pass, accessibility, any UI integration.
- Needs Natty's approval: a Forge-owned dump page (e.g. `tests/analysis/forge_dump.html/.mjs`) plus a harness change to load it, to capture the missing fields in one more run.
