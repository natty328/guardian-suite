# Analysis engine (ScamShield MVP)

Status: implemented. Latest recorded evidence: Forge run 5, `docs/status/2026-11-24-analysis-engine-fixtures-5.md` (57 of 57 plus 46 of 46). The later S7 wording change (2026-11-24) was covered by a targeted rerun of 7 cases (R4, E5, C6, C7, C9, C14, C20), which passed: `docs/status/2026-11-24-analysis-engine-s7-rerun.md`. The other 50 cases were not rerun after that change.
Code: `public/js/analysis/` (`text.js`, `signs.js`, `url.js`, `rules.js`, `assess.js`, `index.js`).
Fixtures and runner: `tests/analysis/` (57 cases, each with a rationale where it was added or changed).
Fixture pass rates measure whether the rules do what their authors wrote; they are not real-world detection accuracy (see "Accepted MVP limitations").
Current expected classifications (fixture groups): P and C-series signs reach Strong through S1 to S7 as described below; A1 is No specific warning signs identified; H1 and H2 are Unable to assess (U2); R4 and E5 are Strong (S7); C14 is Strong (S7); C15 to C18 are No specific warning signs identified with the QR or text note shown; C13 and C19 are Unable to assess (U3); C20 is Strong (S7) with an unexamined payment QR line.

## What it does
`analyze(extraction)` is a pure function. It reads `ocr.text` and `qr.items[].value`, applies fixed rules, and returns
`signs`, `urls`, `limitations` and an `assessment`. It makes no network request, creates no `<a>` element, and never
opens, fetches or looks up a link. `new URL()` is used only to split a link into parts as text; it does no network or DNS work.
It describes signs, never verdicts.

## Untrusted input handling
- Caps: OCR text 20,000 chars; 20 QR items of 2,000 chars; 20 addresses; 2,048 chars per address; evidence clipped to 120 chars; 40 signs. The text cap is applied before cleaning and again after NFKC (which can lengthen text).
- Hidden and direction-changing characters (bidi, zero-width, soft hyphen, variation selectors, braille blank, Unicode tag characters; a `u`-flagged pattern) and control characters are removed before matching, then NFKC-normalised. A fixed limitation says that evidence shows this cleaned text, which can differ slightly from the image; a second note appears when hidden characters were found.
- No lookups keyed by input strings (so words like `__proto__` are plain text). Sets and maps use fixed keys only.
- Regexes use bounded quantifiers and no nested unbounded repetition; text is capped first. Tokens are trimmed with loops, not regexes.
- `analyze` never throws; an internal failure returns "Unable to assess" with a limitation.

## Rules
| Id | Category | Severity | Looks for |
|---|---|---|---|
| url-ip-host | Suspicious link | notable | IPv4 or IPv6 host (the URL parser also converts number-form hosts to dotted form) |
| url-punycode | Suspicious link | notable | a host label starting `xn--` |
| url-userinfo | Suspicious link | notable | `@` userinfo before the host |
| url-userinfo-lookalike | Suspicious link | significant | userinfo that itself looks like a domain |
| url-keyword-subdomain | Suspicious link | notable | 2+ account-type words (login, secure, verify...) across the host, at least one in a subdomain or hyphenated label |
| url-lookalike-chars | Suspicious link | notable | digits standing in for letters in an account-type word (for example 0 for o) |
| url-many-subdomains | Suspicious link | minor | 3+ labels before the main domain |
| url-shortener | Suspicious link | minor | host in a fixed list of 12 shorteners |
| url-unusual-port | Suspicious link | minor | explicit non-default port |
| url-nonhttps-scheme | Suspicious link | minor (http) / notable (other) | scheme other than https |
| url-active-scheme | Suspicious link | significant | `javascript:`, `data:`, `vbscript:`, `file:` |
| url-text-mismatch | Suspicious link | notable | `[text](url)` where the shown site name differs from the destination |
| url-qr-text-mismatch | Suspicious link | minor | QR address site differs from every address written in the text |
| urgency-time-limit | Urgency or pressure | minor | "act now", "respond immediately", "immediately", "urgent", "final notice", "last chance", "today only". Not "effective immediately". Stands alone. |
| urgency-expiry | Urgency or pressure | minor | passive expiry and durations: "expires in/today/soon", "within 24 hours", "in 10 minutes". Skipped after ordinary timing words ("ready in 5 minutes", "arrives in 2 hours"). Reported ONLY when another sign exists, and never counts as pressure in the mapping. |
| urgency-threat | Urgency or pressure | notable | "account suspended/locked", "legal action", "unauthorized login", "suspicious activity" |
| cred-secret | Sensitive information or payment | significant | DISCLOSURE only. (a) CVV, card number, SSN, seed/recovery phrase with a broad request verb (enter, send, confirm, ...) near (unchanged); (b) password, passcode, PIN with a disclosure verb near (send, share, forward, tell, give, provide, "reply with", "read out/back/it/the...", "text/email me/us"); "send/give/tell/... you" and "send a/an" are the sender's own action and do not count; (c) a code term (verification/security/authentication/login code, one-time code, OTP) with a disclosure verb AND a recipient or object: "send/share/tell/give/read ... (me, us, them, anyone, someone, our/the agent, team, representative...) ... code", "reply with your ... code", or the code term followed by "to/with" a recipient (with a disclosure verb nearby); (d) "read/tell/send/give/forward ... the code" anywhere in a sentence, including "the 6-digit code" (promo, zip, QR-style codes excluded; not after a "we/we will" subject). Code terms also accept "N-digit code" and "the code we texted/sent". All need no governing negation in the same sentence (see "Request condition"). Signs from (b), (c) and (d) carry `handover: true` (additive field) and feed mapping rule S7; (a) does not. The a/an exemption in (b) applies only before link, code, message, email, text, sms, notification or reminder; "we/will send ..." and "send us a message" are the sender's own action and are not disclosure; the term directly after "reset/forgot (your)" is skipped. Entering a code on a site, "Reply STOP", "log in", "We will send you a verification code" and "Send verification code" are not disclosure. |
| cred-password-prompt (new) | Sensitive information or payment | notable | password, passcode or PIN near PROMPT wording: confirm, verify, update, enter, type, submit, "sign/log in with", need(s/ed), required. No negation in the sentence. Not reported when the term directly follows "reset/change/forgot (your/the/new)", and not reported when a `cred-secret` sign exists. Never counted as a secret in S4/S5. |
| cred-account-details | Sensitive information or payment | notable | bank/account/routing number, login details, "online banking" followed by a detail noun (details, login, credentials, password, username, user ID, information), same request condition |
| pay-untraceable | Sensitive information or payment | significant | gift cards, crypto, wire transfer, money-transfer services, same request condition |
| pay-fee-request | Sensitive information or payment | notable | "small/redelivery/customs fee", "unpaid toll/balance" |
| impersonation-bank / -delivery / -government / -tech-support | Possible impersonation | minor | small generic keyword lists; reported ONLY when at least one other sign exists |

Addresses are found in OCR text with a scheme (`https://...`), written without one (`example.test/login`, when the ending is in a fixed list of
common endings or the text starts with `www.`; or an IPv4 address followed by a path), and as `[text](url)`. A token containing `@` is ignored as an
email address unless it is link-shaped (a path after the host, or a numeric host), so `name.example@198.51.100.7/login` is inspected.
A QR value counts as an address only when it starts with a known scheme (`http`, `https`, `ftp`, `ftps`, `sftp`, `ws`, `wss`, or the code-running
schemes), or is written `scheme://`. `mailto:`, `tel:`, `sms:`, `geo:`, `WIFI:`, `otpauth:`, `upi:`, `payto:`, coin and contact-card values are not
web addresses, and text like `Note: x` or `ID:123` is ordinary text. Keyword matching in host names uses whole labels or whole hyphen-delimited parts
(`secure-login` matches `secure` and `login`; `examplebank` does not match `bank`). "Registrable domain" is a simple
heuristic (last two labels, three for endings like `co.uk`), not a public-suffix lookup.

"Request condition": a sensitive term counts only when a request verb is within 80 characters before or 40 after, and none of "never / do not / don't / won't / will not /
no one will" is in that window. Apostrophes may be straight, curly (U+2019) or modifier (U+02BC). Both windows stop at the end of the sentence, so "Do not ignore this. Send your PIN now."
is still flagged. Negations that do not govern the request are ignored ("don't worry", "don't hesitate", "don't delay", "never mind"), and so is a secrecy instruction ("do not tell/mention ... anyone") in either window: after the request ("... your PIN and do not tell anyone") or before it ("Do not tell anyone: send us your PIN"). Only tell/mention is stripped, so "Do not share your PIN" remains a negation. A newline followed by a capital letter also ends a sentence in these windows. Card numbers, CVV, SSN and seed phrases use the broad request-verb list; passwords and PINs use the disclosure list (`cred-secret`) or the prompt list (`cred-password-prompt`); code terms need a disclosure verb plus a recipient, as described in the table.

## Severity tiers
Descriptive only. They say how much a single sign stands out, not how likely harm is.
- minor: common in genuine messages too (a deadline, a shortened link, plain http).
- notable: less common in everyday genuine messages and worth checking.
- significant: rarely seen in genuine messages (asking for a secret, hard-to-reverse payment, code-running links, deceptive userinfo).

`level` on each sign is set equal to `severity` so the current UI and storage fields keep working.

## Rule to assessment mapping
Evaluated in order; the first match wins. Categories are rule-based, not probabilities, and no number is produced.
L = Suspicious link signs, C = Sensitive information or payment signs, P = pressure (`urgency-threat` or `urgency-time-limit`; `urgency-expiry` is never pressure),
X = any urgency sign including expiry, I = impersonation sign, gaps = the extraction was partial, low-confidence, truncated, or had a QR failure or unreadable addresses.

| Rule | Condition | State |
|---|---|---|
| U1 | extraction failed, or no usable text and no QR content | Unable to assess |

Every U1, U2 and U3 summary ends with the same next step: being unable to assess does not establish anything about safety, so check independently through an official channel (a number or website you already know) before sharing sensitive information.
| S1 | a C sign (notable or significant) AND an L sign (notable or significant) | Strong warning signs |
| S2 | `pay-untraceable` AND (P, or an L sign of notable or higher). Tightened: a claim alone or a minor link alone is no longer enough | Strong warning signs |
| S3 | an L sign that is significant AND (P, any C, or any I) | Strong warning signs |
| S4 | `cred-secret` AND P AND I | Strong warning signs |
| S5 (new) | `cred-secret` AND P. A request to hand over a password, code or similar secret together with a threat ("or your account will be locked") or an act-now demand, with no link needed | Strong warning signs |
| S7 (new, 2026-11-22) | a `cred-secret` sign with `handover: true`: a direct request to share a password, PIN or verification code with another person (disclosure verb, or a named recipient for codes). Needs NO pressure. Placed after S5 so S4/S5 keep their own summaries. Ordinary prompts (`cred-password-prompt`, "enter the code in the app") and card-number/CVV requests never trigger it. The summary conveys the seriousness of the request and tells the reader to check through an official channel they already know before sharing anything. Every Strong summary, S7 included, ends with the same severity note (not certainty about the sender or the content) | Strong warning signs |
| S6 (new) | `pay-fee-request` AND an L sign other than plain `http` (a shortener, odd port, IP host, ...) AND (X or I). The narrow "fee + unusual link + time limit or claim" delivery-message shape | Strong warning signs |
| W1 | any other sign. The summary names the driving sign, for example "includes a direct request for a password, PIN, code or card number" | Worth a closer look |
| U2 | no signs, and English could not be established (many non-Latin letters; or 4-7 words with no English stopword; or 8+ words with fewer than 2 distinct English stopwords). An uncertainty check, not language identification: no language is ever named | Unable to assess |
| U3 | no signs, and gaps (partly read, low OCR confidence, truncated, QR failed, unreadable addresses) | Unable to assess |
| N1 | no signs, English-looking text, no gaps | No specific warning signs identified |

Consequences: urgency alone, or urgency plus a threat, never goes above "Worth a closer look". Expiry wording alone gives no sign at all. A claim to be from an organization never
appears alone. A suspicious link alone, or a secret request that is not a hand-over to another person (a card-number or CVV request, a prompt), gives "Worth a closer look". A hand-over request alone gives Strong (S7). Ordinary code entry or expiry is never treated as disclosure.
Under S7, "Read the code to our agent." and "Send us your PIN now." alone are Strong (they were W1 before the correction). Examples of S5: "Share your verification code with our agent or your account will be locked." (Strong, no link).
Password wording: a disclosure ("Send me your password or your account will be locked") is `cred-secret` and reaches Strong through S5 with pressure. A prompt ("Urgent: confirm your password") is `cred-password-prompt` (notable), which is not a secret for S4/S5, so prompt plus urgency or a threat stays W1. Prompt plus a notable-or-higher link reaches Strong through S1, with or without a threat; there is no separate threat rule. A prompt plus a threat and only a minor link sign stays W1. "Reset/change your password" gives no sign unless a disclosure verb is present.
QR handling (three cases). (a) The QR code could not be decoded (extraction QR status `failed`, or an item with no readable value): a gap, so it adds a caveat, a limitation and a COVERAGE sentence, and a no-signs result becomes U3. (b) It was decoded, but its content is not a web address (`upi:`, `otpauth:`, payment, contact, plain text): not examined as a link; adds a caveat, a limitation and the COVERAGE sentence. The result stays N1 or W1 or Strong as the other signs dictate; it is not a gap. (c) It was an address and was examined like any other link. Text rules still run on QR text in all cases.
Three things are kept apart: decoding (reading the content), assessment (the rules examining it) and independent verification (the user checking through an official channel). No wording says a decoded QR code was checked.
QR fields (additive, on `assessment`): `qr` = `'none'|'undecoded'|'unexamined'|'examined'` (`undecoded` wins when a code could not be read and another was decoded but not examined; `examined` only when every decoded QR value was a web address); `qrKind` = `'payment'|'authenticator'|'unsupported'`, present whenever a decoded payload was not examined (payment wins over authenticator over unsupported; `upi:`, `payto:`, `pay:`, coin schemes and EMV-style values starting `000201` are payment; `otpauth:` is authenticator; everything else, including plain text, is unsupported); `qrStatus` = the status line(s). Lines, exactly: "Unable to read QR code." / "Payment QR code detected — not assessed." / "Authenticator QR code detected — not assessed." / "QR code decoded — unsupported format." They are neutral and descriptive, and the same text is placed first in `assessment.summary`. A QR limitation never suppresses or downgrades a finding from the text: state and rule come from the signs only.

What the UI should display as the headline (for Sage; the engine does not render anything):
| state (rule) | `qr` | Headline (largest text) | Directly under it |
|---|---|---|---|
| Strong warning signs (S1 to S7) | any | the state | if `qr` is `undecoded` or `unexamined`: the `qrStatus` line, same prominence as a caveat, never collapsed; then the summary and caveats |
| Worth a closer look (W1) | any | the state | same as above |
| Unable to assess (U1 to U3) | any | the state | the `qrStatus` line if present, then the summary and caveats |
| No specific warning signs identified (N1) | `none` or `examined` | the state | summary and coverage |
| No specific warning signs identified (N1) | `unexamined` | the `qrStatus` line. The words "No specific warning signs identified" must NOT be the sole headline | a second line: "No specific warning signs were identified in the text." then the summary, caveats and coverage |
| No specific warning signs identified (N1) | `undecoded` | does not occur (a gap turns it into U3); if it ever does, treat as the row above | |
Always render all text with `textContent`; `caveats` are shown beside the state, not only in the limitations list.
N1 summary states what the rules do and do not look for (`assessment.coverage`) and that this is not a conclusion about safety. The old trailing QR sentence was removed; the QR status line comes first instead. Every assessment also carries
`assessment.caveats` (partly read, low confidence, truncated, not English) so the UI can show them beside the state, not only in the limitations list.
OCR confidence never changes a sign; low confidence adds a limitation and turns a would-be N1 into U3.
Very short text (fewer than 4 words) is not judged for language.

## Changed expectations (correction batch, 2026-11-22)
Original evidence in `docs/status/` is unchanged. Rationale is also stored in each fixture's `rationale` field.
| Fixture | Was | Now | Reason |
|---|---|---|---|
| A1 | Worth a closer look [urgency-time-limit] | No specific warning signs identified [] | routine code expiry is not a sign by itself (`urgency-expiry` needs another sign) |
| P1 | signs include urgency-time-limit | urgency-expiry instead; state still Strong (S1) | "within 24 hours" moved to `urgency-expiry` |
| P2 | Worth a closer look, signs include urgency-time-limit | Strong warning signs (S6), urgency-expiry instead | "Expires today" moved to `urgency-expiry`; fee + shortener + time limit/claim now reaches Strong |
| H1 | No specific warning signs identified | Unable to assess (U2) | four words, no English stopword: the English-only rules could not apply |
| H2 | No specific warning signs identified | Unable to assess (U2) | truncated input with no English stopwords cannot be reported as N1 |
Added (R1 to R5): code entry gives N1; "Reply STOP" gives N1; curly-apostrophe warning gives N1; "Read the code to our agent." gave W1 [cred-secret] at that time (now Strong, S7; see "Language correction"); code disclosure plus threat gives Strong (S5).
All other expectations (P3 to P7, N1 to N6, A2 to A5, U1, U2) are unchanged.

## M1-M3 correction (2026-11-22, from `docs/status/2026-11-22-security-review-analysis-engine-2.md`)
- M1: ambiguous short words (a, an, in, is, as, on, so, or, at, be, was, can) were removed from the English stopword set; 8+ words need 2 distinct stopwords, 4-7 words need 1, under 4 words are not judged. Wording of the U2 summary, caveat and limitation no longer says what the text "looks like".
- M2: password/PIN split into `cred-secret` (disclosure) and `cred-password-prompt` (prompt), see the table.
- M3: code terms need a disclosure verb with a recipient or object.
Changed fixture expectations (rationale also in each fixture): P1 and P3 (`cred-secret` became `cred-password-prompt`; state still Strong via S1), A4 (same id change; state still W1).
Added R6 to R10: "Urgent: confirm your password" W1; "Sign in to your account to continue" N1; "Enter the code in the app" N1; "We will send you a verification code." N1; a Spanish message containing "a" U2.
Known limits of this correction: the prompt verbs also match ordinary sites, so a genuine "enter your password" gives a notable sign (W1 at most without a link). "need to reset your password" is skipped only because "reset" directly precedes the term. A disclosure verb up to 80 characters before a password term in the same sentence still counts, so "We will send the link to reset your password" would give `cred-secret` (only "send you/a/an" is excluded). Recipient lists are small. The bare "send the verification code" at a sentence start still matches rule (d). Terse English of 8+ words with fewer than 2 stopwords gives U2 when no signs exist. Text of 1-3 words is not judged. Nothing was run for this change.

## Language correction (2026-11-22, from `docs/status/2026-11-22-security-review-lexicon-language.md` section 3)
Nothing was run. Changes: QR cases (a) and (b) above; W1 summary names its driver; new mapping rule S7; negation rules (non-governing negations, trailing secrecy instruction, newline + capital as sentence boundary); code requests anywhere in the sentence plus "N-digit code" and "the code we texted"; a/an exemption restricted; (2026-11-24: the secrecy instruction is now also stripped from the before window;) "we/will send ..." and "send us a message" excluded; next step on every U1/U2/U3 summary.
One addition beyond the brief, needed so S7 does not fire on routine wording: the password disclosure rule now also skips a term directly after "reset/change/forgot (your/the/new)", as the prompt rule already did.
Changed expectations (reason: new rule S7; the sign sets are unchanged):
| Fixture | Was | Now | Reason |
|---|---|---|---|
| R4 "Read the code to our agent." | Worth a closer look (W1) | Strong warning signs (S7) | a direct request to hand a code to another person is Strong without pressure |
| E5 "Don't delay. Send us your PIN now." | Worth a closer look (W1) | Strong warning signs (S7) | a direct request to hand a PIN to another person is Strong without pressure |
Added C1 to C13 (each has a rationale). Not covered: Lexicon example 5 (Spanish text with an English footer) is an accepted limitation below, so it has no fixture. The runner `run.mjs` reads only state, sign ids, URL count and limitation text; `expectedRule`, `expectedSummaryContains`, `expectedCaveatContains` and `expectedCoverageContains` need a runner extension by Forge.

## Accepted MVP limitations
- Language check: a rough, count-based stopword test. An English footer or brand name ("The Bank for You") can make mostly non-English text pass. QR text is not language-checked. Text under 4 words is not judged.
- OCR confidence: the fixture runner fixes it at 0.9, so the low-confidence path (limitation, gap, U3) is untested.
- Urgency false positives: genuine security alerts ("unauthorized sign-in", "suspicious activity") give `urgency-threat`, and with a genuine "reply with"/"tell us" style sentence they could reach a higher state.
- Recommendations are firmer than some signs: the advice errs toward caution (for example A2, A3, A4, R6, P3 get the same advice wording as stronger signs).
- S7 raises the weight of any disclosure-verb reading: "Tell us if you forgot your password" style wording that is not a reset phrase could reach Strong. Expect some false positives on genuine support text.
- English only; no rules for prizes and lotteries, job offers, "Hi Mum" messages, phone-number callbacks, or investment and romance approaches.
- Recipient and verb lists are small; code requests in other shapes are missed.
- Reset/change/forgot skip (Low): the term directly after the verb is skipped, and a pronoun is not resolved. "Forgot your password? Send it to us" and "Reset your PIN and read it to our agent" give no `cred-secret` sign.
- "Send a text with your PIN" (Low): the a/an exemption has no "with" exclusion for text, message, code or similar nouns, so this gives no sign (the "send us a message with ..." case is handled).
- Pickup and delivery codes (Low): "Tell the driver your code" or "Read the code to our agent" at a counter can give S7, a false positive.
- Mixed-language and English-footer masking (Low): Spanish or other text with an English footer or brand name can pass the stopword check and be reported as N1 although the rules did not read the body.
- OCR-confidence handling is untested at low values (the runner fixes it at 0.9); the low-confidence path (limitation, gap, U3) has no fixture.
- Unsupported QR formats: payment, authenticator, contact, Wi-Fi, plain text and any other non-address value are decoded but not assessed. Only web-address QR values are examined, and only as text.
- Secrecy wording is limited to "tell/mention ... anyone". "Do not tell anyone about this, send your PIN" and "Do not reply to anyone, send your PIN" are still hidden by the negation.
- Fixture results are not detection accuracy. The 57 fixtures were written by the same people who wrote the rules, with fictional data, and cover the shapes the authors thought of. A pass rate says nothing about how often real messages are classified usefully or wrongly. Blind-dataset validation (rules fixed first, then run on messages nobody tuned them to) is deferred until after MVP integration and deployment, and no accuracy figure should be quoted before it.

## Known false positives and false negatives (examples; synthetic wording)
False positives (a genuine message gets a sign or a higher state):
- "Tell us if you forgot your password." wording not directly after a reset phrase can reach Strong (S7).
- "Read the code to our agent" or "Tell the driver your code" at a pickup point (S7).
- A genuine bank alert with "unauthorized sign-in" or "suspicious activity" (`urgency-threat`).
- A genuine bill with "unpaid balance" or a delivery "fee" (`pay-fee-request`); with a shortened link and a deadline, S6.
- A genuine site asking you to "enter your password" gives `cred-password-prompt` (W1 at most without a link).
- A genuine message with a plain `http://` or shortened link (minor sign).
False negatives (a concerning message gets no sign or a lower state):
- "Forgot your password? Send it to us." and "Reset your PIN and read it to our agent." (pronoun not resolved).
- "Send a text with your PIN."
- "Do not tell anyone about this, send your PIN." and "Do not reply to anyone, send your PIN."
- Spanish text (or another language) with an English footer; text that is mostly non-English but passes the stopword check.
- A payment, authenticator or other non-address QR code (decoded, never assessed); a QR address is inspected as text only, never opened.
- Prizes, job offers, investment or romance approaches, "Hi Mum" messages and phone-number callbacks (no rules).
- A link split by spaces or a misread digit from OCR.

## Limitations (also emitted to the user)
Cannot verify a sender or whether a link is genuine; misses new or unusual tricks; English only; evidence is the cleaned text (hidden characters removed, NFKC applied), so it can differ slightly from the image;
no rules at all for phone-number callbacks, prizes and lotteries, romance or investment, job offers, "Hi Mum" messages, or "reset your password" without a request verb (a "no signs" result lists this coverage); OCR errors cause misses and false signs
(a URL split by spaces or a misread digit is not detected); addresses are never opened, so redirects and destinations are unknown; keyword lists are small and generic by design;
the shortener list, ending list and "registrable domain" logic are simple approximations.

## False-positive considerations
- A genuine code message with a time limit ("expires in 10 minutes") gives no sign alone (fixture A1). Expiry wording is listed only beside another sign, and it never raises the state.
- Ordinary code entry ("Enter it on the website"), "Reply STOP", and "ready in 5 minutes" give no sign.
- Plain `http://` links and shortened links get a minor sign even when genuine (A2).
- Genuine bills mentioning an "unpaid balance" or a delivery "fee" give a notable sign (A3).
- "Suspicious activity" and "unauthorized login" are wording genuine banks use; they only count as pressure and cannot reach Strong on their own.
- Sites that use words like "support" or "secure" in a name trigger `url-keyword-subdomain` only when two or more such words are present.
- Negation handling can still hide a real request that sits near other "do not" wording in the same sentence ("Do not forward this. Send your PIN" is fine, but "Do not reply to anyone, send your PIN" is hidden). "Don't worry", "don't hesitate", "don't delay", "never mind" and a "do not tell/mention ... anyone" instruction, before or after the request, no longer hide it.
- S5 applies to any `cred-secret` plus pressure, not only codes. Password prompts are not `cred-secret`: "Urgent: confirm your password" gives W1, not Strong. S6 can fire on a genuine fee notice that uses a shortened link and a deadline.
- The language check is a rough stopword test (uncertainty, not identification); short text (under 4 words) is not judged, and mixed-language text with two or more English stopwords passes it.
Wording of every sign is cautious ("appears to ask", "may be"), and no sign claims a verdict.

## Testing status
`tests/analysis/fixtures.json` (57 synthetic cases) and `tests/analysis/run.html` + `run.mjs`. Forge's latest recorded run (run 5, `docs/status/2026-11-24-analysis-engine-fixtures-5.md`) recorded 57 of 57 plus 46 of 46. The S7 summary wording change made after it was rerun by Forge on 7 cases only (R4, E5, C6, C7, C9, C14, C20): all passed (`docs/status/2026-11-24-analysis-engine-s7-rerun.md`). The other 50 cases were not rerun, so their run 5 results are not re-confirmed against the changed wording.
The runner does not yet read `expectedRule`, `expectedSummaryContains`, `expectedSummaryStartsWith`, `expectedCaveatContains`, `expectedCoverageContains`, `expectedQr`, `expectedQrKind` or `expectedQrStatus`; Forge should extend it.
Changed expectations in the 2026-11-24 correction: none. Existing cases E1, E2 and C12 still give N1 (the QR line and new fields are additive; their UI headline changes, not their state).
Not covered by any fixture yet: bank notice with a hyphen-free bank host, scheme-less userinfo link, non-English text with signs, partial or low-confidence extraction ending in U3, sentence-boundary negation, tag-character stripping, a payment QR next to an undecodable QR (both lines), EMV-style `000201` payment values.
