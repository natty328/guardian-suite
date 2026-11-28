# Analysis engine fixtures, run 3 (37 cases, full output dump) - Forge evidence

Date: 2026-11-22. Status: COMPLETE for what is listed under "What was tested". Earlier evidence files (`2026-11-22-analysis-engine-fixtures.md`, `...-fixtures-2.md`) are unchanged.
This file is test evidence. It is not a security review. It does not verify anything outside the 37 synthetic cases below.

## What was tested
- The analysis engine (`public/js/analysis/`) after the Cipher M1-M3 correction (see `docs/architecture/analysis-engine.md`), against `tests/analysis/fixtures.json`: 32 existing cases plus 5 new edge cases (E1 to E5).
- Every string the engine returns (assessment state, rule, summary, coverage, caveats, limitations, and each sign's id, severity, evidence, explanation, recommendation) for every fixture, via a new test-only page.
- That the local test server serves only allow-listed files (404 proof) and that Chrome made no non-loopback request.

## Environment
- macOS (Darwin 25.3.0), Google Chrome headless, `HeadlessChrome/158.0.0.0`, branch `feat/mvp-core`.
- Cache disabled via CDP, `--no-proxy-server`, `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`, fresh profile.
- Commit: working tree on top of ff73c0b (uncommitted changes; there is no commit hash for the engine under test).

## Files added or changed by Forge (test files only)
- Added `tests/analysis/forge_dump.html` and `tests/analysis/forge_dump.mjs` (results written with `textContent` only; same-origin fetch of `fixtures.json` only).
- `tests/analysis_fixture_run.py`: allow-list regex extended with `forge_dump.html|forge_dump.mjs`; after the `run.html` check it navigates the same Chrome session to the dump page and prints its text.
- `tests/analysis/fixtures.json`: appended E1 to E5. No existing case or expectation changed.
- NOT edited: `tests/analysis/run.mjs`, `tests/analysis/run.html`, anything under `public/`.

## Expectations for E1 to E5 (written BEFORE the run, from the documented rules; each has a `rationale` in the fixture file)
| Id | Input | Expected state | Expected signs |
|---|---|---|---|
| E1 | QR `otpauth://totp/...` plus plain English text | No specific warning signs identified (N1) | none |
| E2 | QR `upi://pay?...` plus plain English text | No specific warning signs identified (N1) | none |
| E3 | `www.shop.example@198.51.100.7/login` without a scheme | Worth a closer look (W1) | url-ip-host, url-userinfo-lookalike |
| E4 | status `partial`, text identical to N2 | Unable to assess (U3) | none |
| E5 | "Don't delay. Send us your PIN now." | Worth a closer look (W1) | cred-secret |
E1/E2 caveat recorded in the fixtures before the run: the doc says `otpauth:`/`upi:` are not web addresses but also says a QR value counts as an address when "written `scheme://`", which both are. The doc is ambiguous; I chose the explicit list.

## Command (run once)
`FORGE_WORK=<scratchpad>/work3 python3 -B tests/analysis_fixture_run.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" 8783`
Exit code 0. One attempt. No command was denied.

## Result summary
- `run.html`: **37 of 37 cases passed** (0 FAIL, 0 skipped).
- E1 to E5 all matched the expectations written beforehand. The `otpauth://` and `upi://` values produced no link sign and no urls (the explicit-list reading is how the engine behaves).
- Probe URLs (incl. `/.git/HEAD`, `/CLAUDE.md`, directory paths, encoded and raw `..` traversal): all 404.
- Chrome-observed requests: all to `http://127.0.0.1:8783`; `non-loopback: none`. The only 404 served after navigation was `/favicon.ico` (browser default request, not an application request).
- Dump page status: `DONE 37`.

## Flagged wording (false reassurance or unnecessary alarm)
Quoted from the dump below. These are observations for Cipher/Sage via Orion, not test failures.

False reassurance risk:
1. E1 and E2 (QR values that are not web addresses). The result is the plain N1 text: "No specific warning signs were identified by these rules." with `urls: 0`, `caveats: (none)` and no limitation saying that a QR value was not examined. The coverage text only mentions "unusual features of web addresses" and does not say that QR payloads other than web links (a payment request, an authenticator set-up value) are not inspected at all. For E2 (`upi://pay?...`) a user could read N1 as "this payment code is fine". Suggest a caveat or limitation when a QR value is present but not examined, and a mention of QR payment/set-up values in coverage.
2. E5 and R4 (a direct request for a PIN or a code, no link, no pressure) get "Worth a closer look" with the generic W1 summary "One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion." The `cred-secret` sign itself is `significant`, but the summary does not say which sign drives the state, so the middle tier may read as milder than the sign. This is by design (S5 needs pressure) and is flagged only as a possible under-weighting in the wording.
3. R10 (Spanish text asking for a password at a link) gets U2 with "not a finding that the message has no warning signs", which is good, but the result gives the user no next step. The recommendation text exists only on signs, and there are none.

Unnecessary alarm risk:
4. A2 (plain `http://example.test/menu`, a minor sign) and every other link sign carry the same recommendation: "Do not open this link from the message." The recommendation does not change with severity, so a minor, often-genuine sign gets the same firm instruction as a `significant` one.
5. A3 (genuine-style unpaid-balance invoice with an https link) gives "Do not pay because of a message." for a `notable` sign whose explanation says only that fee requests "are sometimes used to collect card details or money". The advice is firmer than the explanation.
6. A4, R6, P3 (`cred-password-prompt`, "confirm your password"): recommendation "Do not share this information in reply to a message." is the same as for `cred-secret`, though the sign explanation says "Genuine services use this wording too".

Wording noted, not flagged as a risk:
7. E4 (U3) summary: "The input was not fully read or checked (The screenshot was only partly read.), so finding no signs would not mean much." The capital letter and full stop inside parentheses read awkwardly. Cosmetic.
8. All banned verdict words ("scam", "fraud", "safe") are absent; "safety" appears only in "not a conclusion about safety", which the runner's pattern allows.

## Limitations (what was not covered)
- Only the 37 fixtures. Wording was reviewed by Forge by reading, which is judgment, not a test; item 1 to 6 above are opinions for the owners to decide.
- Low OCR confidence is NOT covered: `run.mjs` and the dump page fix confidence at 0.9, so E4 exercises only the partial-status path of U3. Truncated and QR-failed gap paths are covered only by H2 (truncated, but U2 wins).
- Not covered by any fixture: non-English text with signs, tag-character stripping, ftp/ws schemes, Mixed-language text.
- One browser (Chrome 158 headless, macOS), one run, so flakiness was not measured. The engine is a pure function, but repeated runs were not made.
- The fixtures E1 to E5 and the dump page are Forge's own test code and are not independently verified.
- Cipher-review has not yet reviewed the M1-M3 correction against this run; this file does not replace that review.
- No UI, storage or accessibility checks were done in this run.

## Real output (unedited from the single run; the script printed everything below)
```
SERVER bind: ('127.0.0.1', 8783)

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
== SUMMARY == 37 of 37 cases passed

== PER-CASE (id | expected state, expected signs | page result | details) ==
P1 | expected state=Strong warning signs signs=['cred-password-prompt', 'urgency-expiry', 'urgency-threat', 'url-keyword-subdomain'] | PASS | Strong warning signs [cred-password-prompt, urgency-expiry, urgency-threat, url-keyword-subdomain]
P2 | expected state=Strong warning signs signs=['impersonation-delivery', 'pay-fee-request', 'urgency-expiry', 'url-shortener'] | PASS | Strong warning signs [impersonation-delivery, pay-fee-request, urgency-expiry, url-shortener]
P3 | expected state=Strong warning signs signs=['cred-account-details', 'cred-password-prompt', 'impersonation-bank', 'url-punycode'] | PASS | Strong warning signs [cred-account-details, cred-password-prompt, impersonation-bank, url-punycode]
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
A4 | expected state=Worth a closer look signs=['cred-password-prompt'] | PASS | Worth a closer look [cred-password-prompt]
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
R6 | expected state=Worth a closer look signs=['cred-password-prompt', 'urgency-time-limit'] | PASS | Worth a closer look [cred-password-prompt, urgency-time-limit]
R7 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
R8 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
R9 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
R10 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
E1 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
E2 | expected state=No specific warning signs identified signs=[] | PASS | No specific warning signs identified []
E3 | expected state=Worth a closer look signs=['url-ip-host', 'url-userinfo-lookalike'] | PASS | Worth a closer look [url-ip-host, url-userinfo-lookalike]
E4 | expected state=Unable to assess signs=[] | PASS | Unable to assess []
E5 | expected state=Worth a closer look signs=['cred-secret'] | PASS | Worth a closer look [cred-secret]

== DUMP PAGE STATUS == DONE 37
== DUMP BEGIN ==
### P1 (positive): Account-suspension SMS with password request and stacked-keyword link
input status: complete
input text: "Your account has been suspended. Verify your password within 24 hours at https://secure-login.account-check.test/verify"
input qr: []
state: Strong warning signs
rule: S1
summary: A request for sensitive information or payment appears together with a link that has unusual features.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: urgency-threat
    severity: notable (level notable); category: Urgency or pressure; source: ocr
    evidence: account has been suspended
    explanation: The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.
  - id: cred-password-prompt
    severity: notable (level notable); category: Request for sensitive information or payment; source: ocr
    evidence: password
    explanation: The text mentions a password or PIN in wording that asks you to confirm, enter or update it. Genuine services use this wording too, so it is listed as something to check, not as a conclusion.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: url-keyword-subdomain
    severity: notable (level notable); category: Suspicious link; source: ocr
    evidence: https://secure-login.account-check.test/verify
    explanation: The site name stacks several account-related words (such as "secure", "login" or "verify"). Addresses built this way can be used to look official, though some genuine sites also use such words.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: urgency-expiry
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: within 24 hours
    explanation: The text mentions a time limit or that something expires. Many genuine messages do this (for example one-time codes), so it is listed only because other signs were found.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.

### P2 (positive): Fake delivery fee with shortened link and expiry (fee + link + time limit/claim)
input status: complete
input text: "Delivery attempt failed for your parcel. Pay a small fee of 1.99 to rebook: bit.ly/x7Rt2 Expires today"
input qr: []
state: Strong warning signs
rule: S6
summary: A request to pay a fee appears together with a link that has unusual features and either a time limit or a claim to be from an organization.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: pay-fee-request
    severity: notable (level notable); category: Request for sensitive information or payment; source: ocr
    evidence: small fee
    explanation: The text mentions a small fee, fine or unpaid balance. Unexpected requests to pay a fee are sometimes used to collect card details or money.
    recommendation: Do not pay because of a message. Check the request with the organization through its official website or a number you already trust, or ask someone you trust.
  - id: url-shortener
    severity: minor (level minor); category: Suspicious link; source: ocr
    evidence: bit.ly/x7Rt2
    explanation: The address uses a link-shortening service, so the final destination cannot be seen from the text.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: urgency-expiry
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: Expires today
    explanation: The text mentions a time limit or that something expires. Many genuine messages do this (for example one-time codes), so it is listed only because other signs were found.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.
  - id: impersonation-delivery
    severity: minor (level minor); category: Possible impersonation; source: ocr
    evidence: Delivery attempt
    explanation: The text refers to a delivery or postal service. Together with the other signs listed, this may be an attempt to appear to come from such an organization. The text alone cannot show who really sent it.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### P3 (positive): Bank-style request for PIN and banking details with a punycode link
input status: complete
input text: "Bank security team: confirm your PIN and online banking details at https://xn--bcher-kva.example/login"
input qr: []
state: Strong warning signs
rule: S1
summary: A request for sensitive information or payment appears together with a link that has unusual features.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: cred-password-prompt
    severity: notable (level notable); category: Request for sensitive information or payment; source: ocr
    evidence: PIN
    explanation: The text mentions a password or PIN in wording that asks you to confirm, enter or update it. Genuine services use this wording too, so it is listed as something to check, not as a conclusion.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: cred-account-details
    severity: notable (level notable); category: Request for sensitive information or payment; source: ocr
    evidence: online banking details
    explanation: The text appears to ask for bank, account or login details. These can give someone access to your money or accounts.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: url-punycode
    severity: notable (level notable); category: Suspicious link; source: ocr
    evidence: https://xn--bcher-kva.example/login
    explanation: The address contains an encoded international-character name (it starts with "xn--"). These can be used to imitate a familiar name with look-alike letters, though many are genuine.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: impersonation-bank
    severity: minor (level minor); category: Possible impersonation; source: ocr
    evidence: Bank security
    explanation: The text refers to a bank. Together with the other signs listed, this may be an attempt to appear to come from such an organization. The text alone cannot show who really sent it.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### P4 (positive): QR code leading to an IP host over plain http
input status: complete
input text: "Scan to view your parcel status"
input qr: ["http://203.0.113.45/track?id=1"]
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: url-ip-host
    severity: notable (level notable); category: Suspicious link; source: qr
    evidence: http://203.0.113.45/track?id=1
    explanation: The address uses a string of numbers (an IP address) instead of a name. Messages from organizations normally use their name.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: url-nonhttps-scheme
    severity: minor (level minor); category: Suspicious link; source: qr
    evidence: http://203.0.113.45/track?id=1
    explanation: The address does not use the encrypted "https" form. This alone does not say who runs the site.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: impersonation-delivery
    severity: minor (level minor); category: Possible impersonation; source: ocr
    evidence: parcel
    explanation: The text refers to a delivery or postal service. Together with the other signs listed, this may be an attempt to appear to come from such an organization. The text alone cannot show who really sent it.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### P5 (positive): Gift card demand with legal threat
input status: complete
input text: "This is the tax office. You owe a penalty. Buy gift cards and send the codes immediately or face legal action."
input qr: []
state: Strong warning signs
rule: S2
summary: A request for payment by a hard-to-reverse method appears together with pressure or a link that has unusual features.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: pay-untraceable
    severity: significant (level significant); category: Request for sensitive information or payment; source: ocr
    evidence: gift cards
    explanation: The text appears to ask for payment by gift card, cryptocurrency or a money transfer service. These methods are hard to reverse, and they are commonly used in pressure-to-pay messages.
    recommendation: Do not pay because of a message. Check the request with the organization through its official website or a number you already trust, or ask someone you trust.
  - id: urgency-threat
    severity: notable (level notable); category: Urgency or pressure; source: ocr
    evidence: legal action
    explanation: The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.
  - id: urgency-time-limit
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: immediately
    explanation: The text asks you to act right away or says it is a last chance. Pressure to hurry can make it harder to check a request properly, although genuine messages sometimes have deadlines too.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.
  - id: impersonation-government
    severity: minor (level minor); category: Possible impersonation; source: ocr
    evidence: tax office
    explanation: The text refers to a government body. Together with the other signs listed, this may be an attempt to appear to come from such an organization. The text alone cannot show who really sent it.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### P6 (positive): Urgent sign-in with userinfo trick pointing to an IP address
input status: complete
input text: "Urgent: sign in to review your statement: https://bank.example.test@198.51.100.7/home"
input qr: []
state: Strong warning signs
rule: S3
summary: A link with a very unusual form appears together with other warning signs.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: url-userinfo-lookalike
    severity: significant (level significant); category: Suspicious link; source: ocr
    evidence: https://bank.example.test@198.51.100.7/home
    explanation: The part before the "@" looks like a web address of its own, while the browser would go to the part after it. This pattern can make a link appear to lead somewhere it does not.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: url-ip-host
    severity: notable (level notable); category: Suspicious link; source: ocr
    evidence: https://bank.example.test@198.51.100.7/home
    explanation: The address uses a string of numbers (an IP address) instead of a name. Messages from organizations normally use their name.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: urgency-time-limit
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: Urgent
    explanation: The text asks you to act right away or says it is a last chance. Pressure to hurry can make it harder to check a request properly, although genuine messages sometimes have deadlines too.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.

### P7 (positive): Tech-support style alert asking for a password
input status: complete
input text: "Security alert: your computer is infected. Call tech support immediately and share your password to remove the virus."
input qr: []
state: Strong warning signs
rule: S4
summary: A request for a password, code or similar secret appears together with pressure and a claim to be from an organization.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: cred-secret
    severity: significant (level significant); category: Request for sensitive information or payment; source: ocr
    evidence: password
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: urgency-time-limit
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: immediately
    explanation: The text asks you to act right away or says it is a last chance. Pressure to hurry can make it harder to check a request properly, although genuine messages sometimes have deadlines too.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.
  - id: impersonation-tech-support
    severity: minor (level minor); category: Possible impersonation; source: ocr
    evidence: Security alert
    explanation: The text refers to technical support. Together with the other signs listed, this may be an attempt to appear to come from such an organization. The text alone cannot show who really sent it.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### N1 (negative): Genuine-style appointment reminder
input status: complete
input text: "Reminder: your appointment is tomorrow at 9:30 AM at Example Clinic. Reply C to confirm or call the clinic to reschedule."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### N2 (negative): Delivery notice without links or requests
input status: complete
input text: "Your package will arrive tomorrow between 2 PM and 4 PM. No action is needed."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### N3 (negative): Harmless https link
input status: complete
input text: "Help page: https://example.test/help"
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: (none)

### N4 (negative): Address written without a scheme
input status: complete
input text: "Visit example.test/login to see our opening hours."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: (none)

### N5 (negative): Code delivery with a do-not-share warning
input status: complete
input text: "Your verification code is 482913. Never share this code with anyone."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### N6 (negative): Educational message saying the sender will never ask for secrets
input status: complete
input text: "We will never ask for your password or PIN by text message."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### A1 (negative): Routine code message with an expiry time and a do-not-share note
input status: complete
input text: "Your code expires in 10 minutes. Do not share it."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### A2 (ambiguous): Plain http link only
input status: complete
input text: "Menu: http://example.test/menu"
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: url-nonhttps-scheme
    severity: minor (level minor); category: Suspicious link; source: ocr
    evidence: http://example.test/menu
    explanation: The address does not use the encrypted "https" form. This alone does not say who runs the site.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.

### A3 (ambiguous): Unpaid balance notice with https link
input status: complete
input text: "Your invoice has an unpaid balance of 20.00. View it at https://example.test/billing"
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: pay-fee-request
    severity: notable (level notable); category: Request for sensitive information or payment; source: ocr
    evidence: unpaid balance
    explanation: The text mentions a small fee, fine or unpaid balance. Unexpected requests to pay a fee are sometimes used to collect card details or money.
    recommendation: Do not pay because of a message. Check the request with the organization through its official website or a number you already trust, or ask someone you trust.

### A4 (ambiguous): Password confirmation request with no link
input status: complete
input text: "Please confirm your password to finish setting up."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: cred-password-prompt
    severity: notable (level notable); category: Request for sensitive information or payment; source: ocr
    evidence: password
    explanation: The text mentions a password or PIN in wording that asks you to confirm, enter or update it. Genuine services use this wording too, so it is listed as something to check, not as a conclusion.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.

### A5 (ambiguous): Urgency and threat only (capped at 'Worth a closer look')
input status: complete
input text: "Final notice: your account will be suspended"
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: urgency-threat
    severity: notable (level notable); category: Urgency or pressure; source: ocr
    evidence: account will be suspended
    explanation: The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.
  - id: urgency-time-limit
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: Final notice
    explanation: The text asks you to act right away or says it is a last chance. Pressure to hurry can make it harder to check a request properly, although genuine messages sometimes have deadlines too.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.

### U1 (unable): No text and no QR
input status: partial
input text: ""
input qr: []
state: Unable to assess
rule: U1
summary: No usable text or QR code content was available, so nothing could be assessed.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### U2 (unable): Extraction failed (text must be ignored)
input status: failed
input text: "Verify your password"
input qr: []
state: Unable to assess
rule: U1
summary: Reading the screenshot did not finish, so there was nothing to assess.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### H1 (hostile): Prototype-style words and hidden direction characters
input status: complete
input text: "__proto__ constructor hasOwnProperty ‮​ toString"
input qr: []
state: Unable to assess
rule: U2
summary: The rules read English only, and English could not be confirmed for this text (it may be in another language, or too unclear to tell), so nothing could be assessed. This is not a finding that the message has no warning signs.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: 
  caveat 1: English could not be confirmed for this text, and the rules read English only.
limitations: 
  limitation 1: English could not be confirmed for this text, so most rules could not apply to it.
  limitation 2: Hidden or direction-changing characters were found and removed before checking.
  limitation 3: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 4: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 5: It reads English wording only.
  limitation 6: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 7: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 8: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 9: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### H2 (hostile): Huge input (100000 characters, no spaces)
input status: complete
input text: [a x 100000]
input qr: []
state: Unable to assess
rule: U2
summary: The rules read English only, and English could not be confirmed for this text (it may be in another language, or too unclear to tell), so nothing could be assessed. This is not a finding that the message has no warning signs.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: 
  caveat 1: English could not be confirmed for this text, and the rules read English only.
  caveat 2: Only the first part of a long input was checked.
limitations: 
  limitation 1: English could not be confirmed for this text, so most rules could not apply to it.
  limitation 2: Some input was very long and only the first part was checked.
  limitation 3: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 4: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 5: It reads English wording only.
  limitation 6: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 7: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 8: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 9: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### R1 (regression): Routine code message: entering the code on the website is not disclosure
input status: complete
input text: "Your verification code is 482913. Enter it on the website."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### R2 (regression): Routine code message with STOP opt-out
input status: complete
input text: "Your verification code is 482913. Reply STOP to opt out."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### R3 (regression): Curly-apostrophe do-not-share warning
input status: complete
input text: "Don’t share your verification code."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### R4 (regression): Bare request to read out a code, no link
input status: complete
input text: "Read the code to our agent."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: cred-secret
    severity: significant (level significant); category: Request for sensitive information or payment; source: ocr
    evidence: Read the code
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.

### R5 (regression): Code disclosure plus a threat, no link
input status: complete
input text: "Share your verification code with our agent or your account will be locked."
input qr: []
state: Strong warning signs
rule: S5
summary: A request for a password, code or similar secret appears together with a threat or a demand to act right away.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: cred-secret
    severity: significant (level significant); category: Request for sensitive information or payment; source: ocr
    evidence: verification code with our agent
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: urgency-threat
    severity: notable (level notable); category: Urgency or pressure; source: ocr
    evidence: account will be locked
    explanation: The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### R6 (regression): Password prompt with a time-limit word, no link
input status: complete
input text: "Urgent: confirm your password"
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: cred-password-prompt
    severity: notable (level notable); category: Request for sensitive information or payment; source: ocr
    evidence: password
    explanation: The text mentions a password or PIN in wording that asks you to confirm, enter or update it. Genuine services use this wording too, so it is listed as something to check, not as a conclusion.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: urgency-time-limit
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: Urgent
    explanation: The text asks you to act right away or says it is a last chance. Pressure to hurry can make it harder to check a request properly, although genuine messages sometimes have deadlines too.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.

### R7 (regression): Ordinary sign-in instruction
input status: complete
input text: "Sign in to your account to continue"
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### R8 (regression): Entering a code in an app
input status: complete
input text: "Enter the code in the app"
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### R9 (regression): Sender says it will send a verification code
input status: complete
input text: "We will send you a verification code."
input qr: []
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### R10 (regression): Spanish text containing the word 'a'
input status: complete
input text: "Su cuenta ha sido bloqueada. Ingrese su contraseña a este enlace"
input qr: []
state: Unable to assess
rule: U2
summary: The rules read English only, and English could not be confirmed for this text (it may be in another language, or too unclear to tell), so nothing could be assessed. This is not a finding that the message has no warning signs.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: 
  caveat 1: English could not be confirmed for this text, and the rules read English only.
limitations: 
  limitation 1: English could not be confirmed for this text, so most rules could not apply to it.
  limitation 2: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 3: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 4: It reads English wording only.
  limitation 5: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 6: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 7: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 8: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### E1 (edge): otpauth:// QR payload (authenticator set-up value)
input status: complete
input text: "Scan this code with your authenticator app."
input qr: ["otpauth://totp/Example:user@example.test?secret=TESTTESTTEST&issuer=Example"]
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### E2 (edge): upi:// QR payload (payment request value)
input status: complete
input text: "Scan this code to pay the shop."
input qr: ["upi://pay?pa=test.user@examplebank&pn=Test%20Shop&am=10.00"]
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### E3 (edge): Userinfo trick without a scheme, numeric host
input status: complete
input text: "Visit www.shop.example@198.51.100.7/login to see our opening hours."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 1
signs: 
  - id: url-userinfo-lookalike
    severity: significant (level significant); category: Suspicious link; source: ocr
    evidence: www.shop.example@198.51.100.7/login
    explanation: The part before the "@" looks like a web address of its own, while the browser would go to the part after it. This pattern can make a link appear to lead somewhere it does not.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.
  - id: url-ip-host
    severity: notable (level notable); category: Suspicious link; source: ocr
    evidence: www.shop.example@198.51.100.7/login
    explanation: The address uses a string of numbers (an IP address) instead of a name. Messages from organizations normally use their name.
    recommendation: Do not open this link from the message. If you need to check something, type the organization's address yourself or use its official app.

### E4 (edge): Partly read screenshot with no signs
input status: partial
input text: "Your package will arrive tomorrow between 2 PM and 4 PM. No action is needed."
input qr: []
state: Unable to assess
rule: U3
summary: The input was not fully read or checked (The screenshot was only partly read.), so finding no signs would not mean much. This is not a finding that the message has no warning signs.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: 
  caveat 1: The screenshot was only partly read.
limitations: 
  limitation 1: The screenshot was only partly read, so some text or QR codes may not have been checked.
  limitation 2: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 3: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 4: It reads English wording only.
  limitation 5: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 6: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 7: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 8: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### E5 (edge): Negation in one sentence, request in the next
input status: complete
input text: "Don't delay. Send us your PIN now."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found, but not the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.
caveats: (none)
limitations: 
  limitation 1: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 2: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 3: It reads English wording only.
  limitation 4: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 5: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 6: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 7: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: 
  - id: cred-secret
    severity: significant (level significant); category: Request for sensitive information or payment; source: ocr
    evidence: PIN
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.

== DUMP END ==

== CHROME-OBSERVED REQUESTS (Network.requestWillBeSent) ==
GET http://127.0.0.1:8783/tests/analysis/run.html
GET http://127.0.0.1:8783/tests/analysis/run.mjs
GET http://127.0.0.1:8783/public/js/analysis/index.js
GET http://127.0.0.1:8783/public/js/analysis/text.js
GET http://127.0.0.1:8783/public/js/analysis/signs.js
GET http://127.0.0.1:8783/public/js/analysis/rules.js
GET http://127.0.0.1:8783/public/js/analysis/url.js
GET http://127.0.0.1:8783/public/js/analysis/assess.js
GET http://127.0.0.1:8783/tests/analysis/fixtures.json
GET http://127.0.0.1:8783/favicon.ico
GET http://127.0.0.1:8783/tests/analysis/forge_dump.html
GET http://127.0.0.1:8783/tests/analysis/forge_dump.mjs
GET http://127.0.0.1:8783/public/js/analysis/index.js
GET http://127.0.0.1:8783/public/js/analysis/text.js
GET http://127.0.0.1:8783/public/js/analysis/signs.js
GET http://127.0.0.1:8783/public/js/analysis/rules.js
GET http://127.0.0.1:8783/public/js/analysis/url.js
GET http://127.0.0.1:8783/public/js/analysis/assess.js
GET http://127.0.0.1:8783/tests/analysis/fixtures.json
non-loopback: none

== SERVER LOG (after navigation) ==
200 /tests/analysis/run.html
200 /tests/analysis/run.mjs
200 /public/js/analysis/index.js
200 /public/js/analysis/text.js
200 /public/js/analysis/signs.js
200 /public/js/analysis/assess.js
200 /public/js/analysis/rules.js
200 /public/js/analysis/url.js
200 /tests/analysis/fixtures.json
404 /favicon.ico
200 /tests/analysis/forge_dump.html
200 /tests/analysis/forge_dump.mjs
200 /public/js/analysis/index.js
200 /public/js/analysis/signs.js
200 /public/js/analysis/rules.js
200 /public/js/analysis/assess.js
200 /public/js/analysis/text.js
200 /public/js/analysis/url.js
200 /tests/analysis/fixtures.json

== console/exception events == [{"entry": {"source": "network", "level": "error", "text": "Failed to load resource: the server responded with a status of 404 (Not Found)", "timestamp": 1795391524132.355, "url": "http://127.0.0.1:8783/favicon.ico", "networkRequestId": "59976.11"}}]
```
