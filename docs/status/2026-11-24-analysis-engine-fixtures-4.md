# Analysis engine fixtures, run 4 (2026-11-24)

Forge test evidence. Earlier evidence files are unchanged.

## What was tested
The analysis engine (`public/js/analysis/*.js`) against `tests/analysis/fixtures.json` (50 cases, including C1-C13), after Cipher's corrections (rule S7, QR payload disclosure, negation, code requests, "Unable to assess" next steps). R4 and E5 are now expected Strong (S7).

Two check groups, both run in one headless Chrome session:
1. State and sign checks: `tests/analysis/run.html` (unchanged, approved scope: not edited).
2. New field checks: `tests/analysis/forge_dump.mjs` (Forge file, extended this run) checks `expectedRule`, `expectedSummaryContains`, `expectedCaveatContains` (any caveat contains), `expectedCoverageContains`. `run.mjs` does not check these fields.

## Method
- Command (run once): `FORGE_WORK=<scratchpad>/work4 python3 -B tests/analysis_fixture_run.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" 8784`
- Harness: 127.0.0.1-only allow-list server (only `/tests/analysis/{run.html,run.mjs,fixtures.json,forge_dump.html,forge_dump.mjs}`, `/public/js/analysis/*.js`, `/public/js/contracts/*.js`); everything else 404. Chrome flags: `--no-proxy-server`, `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`, cache disabled, fresh profile.
- Environment: macOS 26.3 (Darwin 25.3.0), HeadlessChrome/158.0.0.0, git HEAD ff73c0b (working tree has uncommitted `public/` and `tests/`; files are untracked), online machine but Chrome could resolve only loopback.
- Attempts: 1 (no reruns). Exit code 0.
- SHA-256 prefixes: fixtures.json fb69c0eeb2e482bf; assess.js f49e2a81da0bf486; index.js 382e638b800b6c4f; rules.js 61215263f5a97bbb; signs.js b18e005d01d9bdd6; text.js 9c2336bfdcd5c92b; url.js 92ac009c86e127db.

## Result
- State/sign checks (run.html): 50 of 50 cases passed.
- New field checks (forge_dump): 20 pass, 0 fail, 20 checks (15 expectedRule, 2 expectedSummaryContains, 2 expectedCaveatContains, 1 expectedCoverageContains).
- 404 proof: every probe returned 404 (see output).
- Network: all requests to 127.0.0.1; "non-loopback: none". One 404 for `/favicon.ico` (harness did not serve it; harmless, Chrome-initiated).

## Limitations
- The field checks are substring checks written by Forge in a Forge file; they are evidence about the app, not proof the check code is correct (I did not verify my own test code independently). "Contains" for caveats means any caveat matches.
- Only C11-C13 have Contains fields; all other new-field checks are `expectedRule`.
- Engine only, with synthetic extraction objects. No OCR, OpenCV, UI rendering, accessibility, or other browsers. Not a cipher-review. Static wording is judged below by reading, not by a test.
- Other browsers, offline mode and the full app were not tested.

## Wording flagged for review (reading, not test results)
These are observations for Cipher/Sage/Natty; no test failed on them.
1. S7 (R4, E5, C6, C7, C9): summary "...so this is rated strongly even without pressure wording." R4 `Read the code to our agent.` is a three-word imperative with no sender, link or pressure. Possible unnecessary alarm: legitimate instructions such as reading a pickup code to a clerk would also rate Strong. The sign explanation also says "Genuine organizations generally do not ask for these in a message", which is a generalisation that could be wrong for in-person or known-context codes.
2. S7 C7: `Do not click the link below\nSend us your PIN now.` Strong is arguably correct; no issue, listed as checked.
3. W1 driver wording (C11, C4): "The main one: this text includes a direct request for a password, PIN, code or card number. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion." Possible false reassurance: for a card-number request, "does not form the combination that gives the strongest rating" and "not a conclusion" can read as downplaying a direct card-number request. C4 (sender says "We will send your new temporary password") is rated "Worth a closer look" on "a warning of a lock" only; reasonable, but the rating line does not say the password mention was excluded.
4. QR, not decodable (C13): "A QR code could not be decoded, so its content was not examined." plus "Unable to assess". Good (no reassurance). The state appears even with a benign text.
5. QR, unsupported format (C12, E1 otpauth, E2 upi): state is "No specific warning signs identified" with the QR present but not examined. The state label stands first while the caveat says it was not examined. Possible false reassurance if the user reads the state only: a payment request (upi://) or authenticator secret (otpauth://) is given the same headline as a clean message. The summary does say "This is not a conclusion about safety" and "Decoding it is not checking it", but the caveat is not part of the state label. The summary is also very long (about 900 characters), which may be skimmed.
6. QR, examined (P4 with `http://203.0.113.45/track?id=1`): examined as text only; limitation 7 "Web addresses were examined as text only. None were opened or looked up" is present.
7. "Unable to assess" next steps (U1, U2, H1, R10, E4, C13): "Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs." Reads sensibly. Possible mild alarm on U1 (empty input) where there is no message to act on. "This is not a finding that the message has no warning signs." is clear. U2/R10 (Spanish): refers to "English could not be confirmed"; R10 text is a clear password request in Spanish, and the output does not say that it looks like one, which is by design.
8. "Safe" wording: the word appears only negated: "Finding no signs is not a conclusion about safety." (limitation 5), "Being unable to assess does not establish anything about the safety of this content." and "This is not a conclusion about safety". No affirmative "safe" wording found by `grep -i "safe|safety|legitimate|genuine|trust"`. "Genuine" appears in explanations ("Genuine organizations generally do not ask...", "many are genuine") and in limitation 2 ("it can point out messages that are genuine"): not reassuring.
9. Limitation 5 and the N1 summary tail say "Finding no signs is not a conclusion about safety", which is repeated in every output: consistent.

## Full output (unedited, from the single run)
```
SERVER bind: ('127.0.0.1', 8784)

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
== SUMMARY == 50 of 50 cases passed

== PER-CASE (id | expected state, expected signs | page result | details) ==
P1 | expected state=Strong warning signs signs=['cred-password-prompt', 'urgency-expiry', 'urgency-threat', 'url-keyword-subdomain'] rule=None | PASS | Strong warning signs [cred-password-prompt, urgency-expiry, urgency-threat, url-keyword-subdomain]
P2 | expected state=Strong warning signs signs=['impersonation-delivery', 'pay-fee-request', 'urgency-expiry', 'url-shortener'] rule=None | PASS | Strong warning signs [impersonation-delivery, pay-fee-request, urgency-expiry, url-shortener]
P3 | expected state=Strong warning signs signs=['cred-account-details', 'cred-password-prompt', 'impersonation-bank', 'url-punycode'] rule=None | PASS | Strong warning signs [cred-account-details, cred-password-prompt, impersonation-bank, url-punycode]
P4 | expected state=Worth a closer look signs=['impersonation-delivery', 'url-ip-host', 'url-nonhttps-scheme'] rule=None | PASS | Worth a closer look [impersonation-delivery, url-ip-host, url-nonhttps-scheme]
P5 | expected state=Strong warning signs signs=['impersonation-government', 'pay-untraceable', 'urgency-threat', 'urgency-time-limit'] rule=None | PASS | Strong warning signs [impersonation-government, pay-untraceable, urgency-threat, urgency-time-limit]
P6 | expected state=Strong warning signs signs=['urgency-time-limit', 'url-ip-host', 'url-userinfo-lookalike'] rule=None | PASS | Strong warning signs [urgency-time-limit, url-ip-host, url-userinfo-lookalike]
P7 | expected state=Strong warning signs signs=['cred-secret', 'impersonation-tech-support', 'urgency-time-limit'] rule=None | PASS | Strong warning signs [cred-secret, impersonation-tech-support, urgency-time-limit]
N1 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
N2 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
N3 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
N4 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
N5 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
N6 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
A1 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
A2 | expected state=Worth a closer look signs=['url-nonhttps-scheme'] rule=None | PASS | Worth a closer look [url-nonhttps-scheme]
A3 | expected state=Worth a closer look signs=['pay-fee-request'] rule=None | PASS | Worth a closer look [pay-fee-request]
A4 | expected state=Worth a closer look signs=['cred-password-prompt'] rule=None | PASS | Worth a closer look [cred-password-prompt]
A5 | expected state=Worth a closer look signs=['urgency-threat', 'urgency-time-limit'] rule=None | PASS | Worth a closer look [urgency-threat, urgency-time-limit]
U1 | expected state=Unable to assess signs=[] rule=None | PASS | Unable to assess []
U2 | expected state=Unable to assess signs=[] rule=None | PASS | Unable to assess []
H1 | expected state=Unable to assess signs=[] rule=None | PASS | Unable to assess []
H2 | expected state=Unable to assess signs=[] rule=None | PASS | Unable to assess []
R1 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
R2 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
R3 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
R4 | expected state=Strong warning signs signs=['cred-secret'] rule=S7 | PASS | Strong warning signs [cred-secret]
R5 | expected state=Strong warning signs signs=['cred-secret', 'urgency-threat'] rule=None | PASS | Strong warning signs [cred-secret, urgency-threat]
R6 | expected state=Worth a closer look signs=['cred-password-prompt', 'urgency-time-limit'] rule=None | PASS | Worth a closer look [cred-password-prompt, urgency-time-limit]
R7 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
R8 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
R9 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
R10 | expected state=Unable to assess signs=[] rule=None | PASS | Unable to assess []
E1 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
E2 | expected state=No specific warning signs identified signs=[] rule=None | PASS | No specific warning signs identified []
E3 | expected state=Worth a closer look signs=['url-ip-host', 'url-userinfo-lookalike'] rule=None | PASS | Worth a closer look [url-ip-host, url-userinfo-lookalike]
E4 | expected state=Unable to assess signs=[] rule=None | PASS | Unable to assess []
E5 | expected state=Strong warning signs signs=['cred-secret'] rule=S7 | PASS | Strong warning signs [cred-secret]
C1 | expected state=Strong warning signs signs=['cred-secret', 'urgency-threat'] rule=S5 | PASS | Strong warning signs [cred-secret, urgency-threat]
C2 | expected state=Strong warning signs signs=['cred-secret', 'urgency-time-limit'] rule=S5 | PASS | Strong warning signs [cred-secret, urgency-time-limit]
C3 | expected state=Strong warning signs signs=['cred-secret', 'urgency-threat'] rule=S5 | PASS | Strong warning signs [cred-secret, urgency-threat]
C4 | expected state=Worth a closer look signs=['urgency-threat'] rule=W1 | PASS | Worth a closer look [urgency-threat]
C5 | expected state=No specific warning signs identified signs=[] rule=N1 | PASS | No specific warning signs identified []
C6 | expected state=Strong warning signs signs=['cred-secret'] rule=S7 | PASS | Strong warning signs [cred-secret]
C7 | expected state=Strong warning signs signs=['cred-secret'] rule=S7 | PASS | Strong warning signs [cred-secret]
C8 | expected state=Worth a closer look signs=['cred-password-prompt'] rule=W1 | PASS | Worth a closer look [cred-password-prompt]
C9 | expected state=Strong warning signs signs=['cred-secret'] rule=S7 | PASS | Strong warning signs [cred-secret]
C10 | expected state=No specific warning signs identified signs=[] rule=N1 | PASS | No specific warning signs identified []
C11 | expected state=Worth a closer look signs=['cred-secret'] rule=W1 | PASS | Worth a closer look [cred-secret]
C12 | expected state=No specific warning signs identified signs=[] rule=N1 | PASS | No specific warning signs identified []
C13 | expected state=Unable to assess signs=[] rule=U3 | PASS | Unable to assess []

== DUMP PAGE STATUS == DONE 50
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
summary: One or more warning signs were found. The main one: this text includes a link with unusual features. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
summary: One or more warning signs were found. The main one: this text includes only minor signs, such as an ordinary-looking link feature or time wording. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
summary: One or more warning signs were found. The main one: this text mentions a fee, fine or unpaid balance. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
summary: One or more warning signs were found. The main one: this text includes wording that asks you to confirm, enter or update a password or PIN (genuine services use this wording too). The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
summary: One or more warning signs were found. The main one: this text includes a warning of a lock, suspension or penalty. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
summary: No usable text or QR code content was available, so nothing could be assessed. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.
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
summary: Reading the screenshot did not finish, so there was nothing to assess. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.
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
summary: The rules read English only, and English could not be confirmed for this text (it may be in another language, or too unclear to tell), so nothing could be assessed. This is not a finding that the message has no warning signs. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.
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
summary: The rules read English only, and English could not be confirmed for this text (it may be in another language, or too unclear to tell), so nothing could be assessed. This is not a finding that the message has no warning signs. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.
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
state: Strong warning signs
rule: S7
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Genuine organizations generally do not ask for these in a message, so this is rated strongly even without pressure wording.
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
summary: One or more warning signs were found. The main one: this text includes wording that asks you to confirm, enter or update a password or PIN (genuine services use this wording too). The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
summary: The rules read English only, and English could not be confirmed for this text (it may be in another language, or too unclear to tell), so nothing could be assessed. This is not a finding that the message has no warning signs. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.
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
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful. A QR code was present but not examined as a web address, and decoding a QR code does not check it.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it.
caveats: 
  caveat 1: A QR code was decoded, but its content is not a web address, so its format was not examined (for example a payment request or authenticator set-up value). Decoding it is not checking it.
limitations: 
  limitation 1: A QR code was decoded, but its content is not a web address (for example a payment request, an authenticator set-up value or plain text), so its format was not examined. Decoding a QR code is not a way of checking it.
  limitation 2: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 3: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 4: It reads English wording only.
  limitation 5: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 6: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 7: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 8: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### E2 (edge): upi:// QR payload (payment request value)
input status: complete
input text: "Scan this code to pay the shop."
input qr: ["upi://pay?pa=test.user@examplebank&pn=Test%20Shop&am=10.00"]
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful. A QR code was present but not examined as a web address, and decoding a QR code does not check it.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it.
caveats: 
  caveat 1: A QR code was decoded, but its content is not a web address, so its format was not examined (for example a payment request or authenticator set-up value). Decoding it is not checking it.
limitations: 
  limitation 1: A QR code was decoded, but its content is not a web address (for example a payment request, an authenticator set-up value or plain text), so its format was not examined. Decoding a QR code is not a way of checking it.
  limitation 2: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 3: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 4: It reads English wording only.
  limitation 5: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 6: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 7: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 8: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### E3 (edge): Userinfo trick without a scheme, numeric host
input status: complete
input text: "Visit www.shop.example@198.51.100.7/login to see our opening hours."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found. The main one: this text includes a link with a very unusual form. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
summary: The input was not fully read or checked (The screenshot was only partly read.), so finding no signs would not mean much. This is not a finding that the message has no warning signs. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.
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
state: Strong warning signs
rule: S7
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Genuine organizations generally do not ask for these in a message, so this is rated strongly even without pressure wording.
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

### C1 (regression): Code request outside the narrow shapes (N-digit code, mid-sentence)
input status: complete
input text: "Your account will be locked. To keep it open, read the 6-digit code from the text to our agent."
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
    evidence: read the 6-digit code
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: urgency-threat
    severity: notable (level notable); category: Urgency or pressure; source: ocr
    evidence: account will be locked
    explanation: The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### C2 (regression): "Don't worry" does not cancel the request
input status: complete
input text: "Urgent. Don't worry, just send us your PIN so we can stop the charge."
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
    evidence: PIN
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: urgency-time-limit
    severity: minor (level minor); category: Urgency or pressure; source: ocr
    evidence: Urgent
    explanation: The text asks you to act right away or says it is a last chance. Pressure to hurry can make it harder to check a request properly, although genuine messages sometimes have deadlines too.
    recommendation: Take a moment before acting. Check the claim through the organization's official channels rather than replying to this message.

### C3 (regression): "Provide a PIN" counts as disclosure
input status: complete
input text: "Your account will be suspended. Please provide a PIN to verify your identity."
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
    evidence: PIN
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.
  - id: urgency-threat
    severity: notable (level notable); category: Urgency or pressure; source: ocr
    evidence: account will be suspended
    explanation: The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### C4 (regression): Sender describing its own action: "We will send your new password"
input status: complete
input text: "Your account has been locked. We will send your new temporary password to your registered email."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found. The main one: this text includes a warning of a lock, suspension or penalty. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
    evidence: account has been locked
    explanation: The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.
    recommendation: Contact the organization using a phone number or website you already know is theirs, or one printed on your card or bill, not one from this message.

### C5 (regression): "send us a message" is not disclosure
input status: complete
input text: "To get help with your password, send us a message."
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

### C6 (regression): Secrecy instruction after the request does not cancel it
input status: complete
input text: "Share your verification code with our agent and do not tell anyone."
input qr: []
state: Strong warning signs
rule: S7
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Genuine organizations generally do not ask for these in a message, so this is rated strongly even without pressure wording.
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

### C7 (regression): Newline followed by a capital letter ends the negation window
input status: complete
input text: "Do not click the link below\nSend us your PIN now."
input qr: []
state: Strong warning signs
rule: S7
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Genuine organizations generally do not ask for these in a message, so this is rated strongly even without pressure wording.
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

### C8 (regression): Ordinary in-app password prompt does not get Strong on its own
input status: complete
input text: "Please enter your password on the login page."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found. The main one: this text includes wording that asks you to confirm, enter or update a password or PIN (genuine services use this wording too). The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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

### C9 (regression): Request to hand over an N-digit code 'we texted'
input status: complete
input text: "Please tell our agent the 6-digit code we texted you."
input qr: []
state: Strong warning signs
rule: S7
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Genuine organizations generally do not ask for these in a message, so this is rated strongly even without pressure wording.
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
    evidence: tell our agent the 6-digit code
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.

### C10 (regression): Sender says it will send a code (exclusion kept)
input status: complete
input text: "We will send the verification code to your phone."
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

### C11 (regression): W1 summary names the driving sign (card number request)
input status: complete
input text: "Please send us your card number."
input qr: []
state: Worth a closer look
rule: W1
summary: One or more warning signs were found. The main one: this text includes a direct request for a password, PIN, code or card number. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.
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
    evidence: card number
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.

### C12 (regression): QR decoded but not a web address (plain text)
input status: complete
input text: "Scan the code on the table to see the menu."
input qr: ["Welcome to the Example Cafe, table 12"]
state: No specific warning signs identified
rule: N1
summary: No specific warning signs were identified by these rules. The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it. This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful. A QR code was present but not examined as a web address, and decoding a QR code does not check it.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it.
caveats: 
  caveat 1: A QR code was decoded, but its content is not a web address, so its format was not examined (for example a payment request or authenticator set-up value). Decoding it is not checking it.
limitations: 
  limitation 1: A QR code was decoded, but its content is not a web address (for example a payment request, an authenticator set-up value or plain text), so its format was not examined. Decoding a QR code is not a way of checking it.
  limitation 2: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 3: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 4: It reads English wording only.
  limitation 5: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 6: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 7: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 8: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

### C13 (regression): QR code that could not be decoded (empty value)
input status: complete
input text: "Your package will arrive tomorrow between 2 PM and 4 PM. No action is needed."
input qr: [""]
state: Unable to assess
rule: U3
summary: The input was not fully read or checked (A QR code could not be decoded, so its content was not examined.), so finding no signs would not mean much. This is not a finding that the message has no warning signs. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it.
caveats: 
  caveat 1: A QR code could not be decoded, so its content was not examined.
limitations: 
  limitation 1: A QR code could not be decoded or its reading did not finish, so it was not checked. Seeing a QR code in the image does not tell you where it leads.
  limitation 2: This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.
  limitation 3: It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.
  limitation 4: It reads English wording only.
  limitation 5: Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.
  limitation 6: It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.
  limitation 7: Text read from an image can contain mistakes, which can hide a warning sign or create a false one.
  limitation 8: Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.
urls: 0
signs: (none)

=== FIELD CHECKS ===
PASS R4 expectedRule: expected "S7"; actual "S7"
PASS E5 expectedRule: expected "S7"; actual "S7"
PASS C1 expectedRule: expected "S5"; actual "S5"
PASS C2 expectedRule: expected "S5"; actual "S5"
PASS C3 expectedRule: expected "S5"; actual "S5"
PASS C4 expectedRule: expected "W1"; actual "W1"
PASS C5 expectedRule: expected "N1"; actual "N1"
PASS C6 expectedRule: expected "S7"; actual "S7"
PASS C7 expectedRule: expected "S7"; actual "S7"
PASS C8 expectedRule: expected "W1"; actual "W1"
PASS C9 expectedRule: expected "S7"; actual "S7"
PASS C10 expectedRule: expected "N1"; actual "N1"
PASS C11 expectedRule: expected "W1"; actual "W1"
PASS C11 expectedSummaryContains: expected "direct request for a password, PIN, code or card number"; actual "One or more warning signs were found. The main one: this text includes a direct request for a password, PIN, code or card number. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion."
PASS C12 expectedRule: expected "N1"; actual "N1"
PASS C12 expectedCaveatContains: expected "decoded, but its content is not a web address"; actual ["A QR code was decoded, but its content is not a web address, so its format was not examined (for example a payment request or authenticator set-up value). Decoding it is not checking it."]
PASS C12 expectedCoverageContains: expected "QR codes:"; actual "The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it."
PASS C13 expectedRule: expected "U3"; actual "U3"
PASS C13 expectedSummaryContains: expected "check independently through an official channel"; actual "The input was not fully read or checked (A QR code could not be decoded, so its content was not examined.), so finding no signs would not mean much. This is not a finding that the message has no warning signs. Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs."
PASS C13 expectedCaveatContains: expected "could not be decoded"; actual ["A QR code could not be decoded, so its content was not examined."]
FIELD CHECK TOTAL: 20 pass, 0 fail, 20 checks
== DUMP END ==

== CHROME-OBSERVED REQUESTS (Network.requestWillBeSent) ==
GET http://127.0.0.1:8784/tests/analysis/run.html
GET http://127.0.0.1:8784/tests/analysis/run.mjs
GET http://127.0.0.1:8784/public/js/analysis/index.js
GET http://127.0.0.1:8784/public/js/analysis/text.js
GET http://127.0.0.1:8784/public/js/analysis/signs.js
GET http://127.0.0.1:8784/public/js/analysis/rules.js
GET http://127.0.0.1:8784/public/js/analysis/url.js
GET http://127.0.0.1:8784/public/js/analysis/assess.js
GET http://127.0.0.1:8784/tests/analysis/fixtures.json
GET http://127.0.0.1:8784/favicon.ico
GET http://127.0.0.1:8784/tests/analysis/forge_dump.html
GET http://127.0.0.1:8784/tests/analysis/forge_dump.mjs
GET http://127.0.0.1:8784/public/js/analysis/index.js
GET http://127.0.0.1:8784/public/js/analysis/text.js
GET http://127.0.0.1:8784/public/js/analysis/signs.js
GET http://127.0.0.1:8784/public/js/analysis/rules.js
GET http://127.0.0.1:8784/public/js/analysis/url.js
GET http://127.0.0.1:8784/public/js/analysis/assess.js
GET http://127.0.0.1:8784/tests/analysis/fixtures.json
non-loopback: none

== SERVER LOG (after navigation) ==
200 /tests/analysis/run.html
200 /tests/analysis/run.mjs
200 /public/js/analysis/index.js
200 /public/js/analysis/signs.js
200 /public/js/analysis/url.js
200 /public/js/analysis/rules.js
200 /public/js/analysis/text.js
200 /public/js/analysis/assess.js
200 /tests/analysis/fixtures.json
404 /favicon.ico
200 /tests/analysis/forge_dump.html
200 /tests/analysis/forge_dump.mjs
200 /public/js/analysis/index.js
200 /public/js/analysis/signs.js
200 /public/js/analysis/text.js
200 /public/js/analysis/rules.js
200 /public/js/analysis/assess.js
200 /public/js/analysis/url.js
200 /tests/analysis/fixtures.json

== console/exception events == [{"entry": {"source": "network", "level": "error", "text": "Failed to load resource: the server responded with a status of 404 (Not Found)", "timestamp": 1795535543150.879, "url": "http://127.0.0.1:8784/favicon.ico", "networkRequestId": "62578.11"}}]
```
