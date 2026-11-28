# Analysis engine S7 wording rerun (2026-11-24)

Forge test evidence. Earlier evidence files are unchanged. Natty approved one targeted rerun.

## What was tested
Only seven cases (R4, E5, C6, C7, C9, C14, C20) after Cipher changed the S7 summary text in `public/js/analysis/assess.js` and the engine doc. Checked per case: state Strong; rule S7; existing field checks (expectedRule, and for C20 expectedQr, expectedQrKind, expectedQrStatus, expectedSummaryStartsWith); S7 summary does not contain "a genuine message could be worded this way"; no absolute claim about legitimate organizations (regex: never, always, no genuine/legitimate, "genuine organizations (generally) do not", "legitimate organizations"); summary ends with the Strong severity note; summary includes "check independently"; C20 QR line present first and state not downgraded; no "safe"/"safely" word. Network and 404 proof re-checked.

## Method
- Command (run once): `FORGE_WORK=<scratchpad>/work6 python3 -B tests/analysis_s7_rerun.py "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" 8786`
- New Forge file `tests/analysis_s7_rerun.py` (copy of `analysis_fixture_run.py` with the run.html phase removed, a fixed case list, and the checks above). Forge file `tests/analysis/forge_dump.mjs` gained an optional `?cases=` filter (no filter = all cases, unchanged). Not edited: `public/`, `fixtures.json`, `run.mjs`, `run.html`.
- Same harness as before: 127.0.0.1-only allow-list server, other paths 404; Chrome flags `--no-proxy-server`, `--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1`, cache disabled, fresh profile.
- Environment: macOS 26.3 (Darwin 25.3.0), HeadlessChrome/158.0.0.0, git HEAD ff73c0b (working tree uncommitted/untracked).
- Attempts: 1 (no reruns). Exit code 0.
- SHA-256 prefixes: assess.js 2b15faa662e2cba4; fixtures.json 76679a93c1f1468e (same as run 5); forge_dump.mjs 44bf665016d6ca38; analysis_s7_rerun.py 382b66e757a224fc.

## Result
- All 7 cases: state Strong warning signs, rule S7, all 7 checks PASS (C20 has 8, including QR line first). `S7 RERUN ALL: PASS`.
- Field checks: 11 pass, 0 fail (expectedRule 7, expectedQr 1, expectedQrKind 1, expectedQrStatus 1, expectedSummaryStartsWith 1).
- 404 proof: all 14 probes (12 HTTP, 2 raw-socket traversal) returned 404.
- Network: all requests to 127.0.0.1; "non-loopback: none". One 404 for `/favicon.ico` (Chrome-initiated; the only console entry).

## Limitations
- Wording checks are string/regex checks written by Forge; they are evidence about the app, not proof the checks are correct. The "absolute claim" regex catches listed words only; a reader should also read the quoted summaries below.
- Only 7 cases were run; the other 50 were not rerun, so run 5 results for them are not re-confirmed against the new assess.js. Engine only, synthetic extraction objects, no UI, OCR, QR decoding, accessibility, other browsers. Not a cipher-review.

## Wording notes (reading, not test results)
1. All seven summaries are identical apart from the C20 QR prefix. The earlier "genuine message could be worded this way" clause is gone.
2. Minor: "so this is rated Strong even without pressure wording" appears also on E5 ("Don't delay ... now") where the text has urgency-like words the rules do not count as pressure; accurate to the rules, may read oddly.
3. Carried over, unchanged: R4 "Read the code to our agent." is still Strong (possible unnecessary alarm for an in-person pickup code).
4. C20: the summary still opens with the QR line before the Strong reason (carried from run 5, item 2a); UI headline not tested.
5. No affirmative "safe" in any of the seven summaries.

## Full output (unedited, single run, captured by shell redirect)
```
SERVER bind: ('127.0.0.1', 8786)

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

== DUMP PAGE STATUS == DONE 7
== DUMP BEGIN ==
### R4 (regression): Bare request to read out a code, no link
input status: complete
input text: "Read the code to our agent."
input qr: []
state: Strong warning signs
rule: S7
qr: none; qrKind: undefined; qrStatus: ""
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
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

### E5 (edge): Negation in one sentence, request in the next
input status: complete
input text: "Don't delay. Send us your PIN now."
input qr: []
state: Strong warning signs
rule: S7
qr: none; qrKind: undefined; qrStatus: ""
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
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

### C6 (regression): Secrecy instruction after the request does not cancel it
input status: complete
input text: "Share your verification code with our agent and do not tell anyone."
input qr: []
state: Strong warning signs
rule: S7
qr: none; qrKind: undefined; qrStatus: ""
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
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
qr: none; qrKind: undefined; qrStatus: ""
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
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

### C9 (regression): Request to hand over an N-digit code 'we texted'
input status: complete
input text: "Please tell our agent the 6-digit code we texted you."
input qr: []
state: Strong warning signs
rule: S7
qr: none; qrKind: undefined; qrStatus: ""
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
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

### C14 (regression): Leading secrecy instruction before a PIN request
input status: complete
input text: "This is private. Do not tell anyone: send us your PIN."
input qr: []
state: Strong warning signs
rule: S7
qr: none; qrKind: undefined; qrStatus: ""
summary: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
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

### C20 (regression): Unexamined payment QR together with a Strong text sign
input status: complete
input text: "Please send us your PIN so we can help you."
input qr: ["upi://pay?pa=test.user@examplebank&pn=Test%20Shop&am=10.00"]
state: Strong warning signs
rule: S7
qr: unexamined; qrKind: payment; qrStatus: "Payment QR code detected — not assessed."
summary: Payment QR code detected — not assessed. The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
coverage: The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message. QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it.
caveats: 
  caveat 1: A QR code was decoded, but its content is not a web address, so its format was not assessed (for example a payment request or authenticator set-up value). Decoding only reads the content; it does not assess it, and neither step verifies it. To verify a QR code, check independently through an official channel.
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
signs: 
  - id: cred-secret
    severity: significant (level significant); category: Request for sensitive information or payment; source: ocr
    evidence: PIN
    explanation: The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.
    recommendation: Do not share this information in reply to a message. Genuine organizations can be reached through their official channels if you want to confirm the request.

=== FIELD CHECKS ===
PASS R4 expectedRule: expected "S7"; actual "S7"
PASS E5 expectedRule: expected "S7"; actual "S7"
PASS C6 expectedRule: expected "S7"; actual "S7"
PASS C7 expectedRule: expected "S7"; actual "S7"
PASS C9 expectedRule: expected "S7"; actual "S7"
PASS C14 expectedRule: expected "S7"; actual "S7"
PASS C20 expectedRule: expected "S7"; actual "S7"
PASS C20 expectedQr: expected "unexamined"; actual "unexamined"
PASS C20 expectedQrKind: expected "payment"; actual "payment"
PASS C20 expectedQrStatus: expected "Payment QR code detected — not assessed."; actual "Payment QR code detected — not assessed."
PASS C20 expectedSummaryStartsWith: expected "Payment QR code detected — not assessed."; actual "Payment QR code detected — not assessed. The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content."
FIELD CHECK TOTAL: 11 pass, 0 fail, 11 checks
== DUMP END ==

== FIELD CHECK FAILS ==
none
== FIELD CHECK COUNTS ==
expectedRule: 7
expectedSummaryContains: 0
expectedCaveatContains: 0
expectedCoverageContains: 0
expectedQr: 1
expectedQrKind: 1
expectedQrStatus: 1
expectedSummaryStartsWith: 1
['FIELD CHECK TOTAL: 11 pass, 0 fail, 11 checks']

== S7 RERUN CHECKS ==
PASS R4 state Strong
PASS R4 rule S7
PASS R4 no 'a genuine message could be worded this way'
PASS R4 no absolute claim (never/always/no genuine/legitimate)
PASS R4 ends with Strong severity note
PASS R4 independent-verification step
PASS R4 no affirmative safe
SUMMARY R4: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
PASS E5 state Strong
PASS E5 rule S7
PASS E5 no 'a genuine message could be worded this way'
PASS E5 no absolute claim (never/always/no genuine/legitimate)
PASS E5 ends with Strong severity note
PASS E5 independent-verification step
PASS E5 no affirmative safe
SUMMARY E5: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
PASS C6 state Strong
PASS C6 rule S7
PASS C6 no 'a genuine message could be worded this way'
PASS C6 no absolute claim (never/always/no genuine/legitimate)
PASS C6 ends with Strong severity note
PASS C6 independent-verification step
PASS C6 no affirmative safe
SUMMARY C6: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
PASS C7 state Strong
PASS C7 rule S7
PASS C7 no 'a genuine message could be worded this way'
PASS C7 no absolute claim (never/always/no genuine/legitimate)
PASS C7 ends with Strong severity note
PASS C7 independent-verification step
PASS C7 no affirmative safe
SUMMARY C7: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
PASS C9 state Strong
PASS C9 rule S7
PASS C9 no 'a genuine message could be worded this way'
PASS C9 no absolute claim (never/always/no genuine/legitimate)
PASS C9 ends with Strong severity note
PASS C9 independent-verification step
PASS C9 no affirmative safe
SUMMARY C9: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
PASS C14 state Strong
PASS C14 rule S7
PASS C14 no 'a genuine message could be worded this way'
PASS C14 no absolute claim (never/always/no genuine/legitimate)
PASS C14 ends with Strong severity note
PASS C14 independent-verification step
PASS C14 no affirmative safe
SUMMARY C14: The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
PASS C20 state Strong
PASS C20 rule S7
PASS C20 no 'a genuine message could be worded this way'
PASS C20 no absolute claim (never/always/no genuine/legitimate)
PASS C20 ends with Strong severity note
PASS C20 independent-verification step
PASS C20 no affirmative safe
PASS C20 QR line present first
SUMMARY C20: Payment QR code detected — not assessed. The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization's own app or website typed in yourself. This rates the severity of the signs observed in the text, not certainty about the sender or the content.
S7 RERUN ALL: PASS

== CHROME-OBSERVED REQUESTS (Network.requestWillBeSent) ==
GET http://127.0.0.1:8786/tests/analysis/forge_dump.html?cases=R4,E5,C6,C7,C9,C14,C20
GET http://127.0.0.1:8786/tests/analysis/forge_dump.mjs
GET http://127.0.0.1:8786/public/js/analysis/index.js
GET http://127.0.0.1:8786/public/js/analysis/text.js
GET http://127.0.0.1:8786/public/js/analysis/signs.js
GET http://127.0.0.1:8786/public/js/analysis/rules.js
GET http://127.0.0.1:8786/public/js/analysis/url.js
GET http://127.0.0.1:8786/public/js/analysis/assess.js
GET http://127.0.0.1:8786/tests/analysis/fixtures.json
GET http://127.0.0.1:8786/favicon.ico
non-loopback: none

== SERVER LOG (after navigation) ==
200 /tests/analysis/forge_dump.html?cases=R4,E5,C6,C7,C9,C14,C20
200 /tests/analysis/forge_dump.mjs
200 /public/js/analysis/index.js
200 /public/js/analysis/text.js
200 /public/js/analysis/signs.js
200 /public/js/analysis/rules.js
200 /public/js/analysis/url.js
200 /public/js/analysis/assess.js
200 /tests/analysis/fixtures.json
404 /favicon.ico

== console/exception events == [{"entry": {"source": "network", "level": "error", "text": "Failed to load resource: the server responded with a status of 404 (Not Found)", "timestamp": 1795538542416.306, "url": "http://127.0.0.1:8786/favicon.ico", "networkRequestId": "63230.11"}}]
```
