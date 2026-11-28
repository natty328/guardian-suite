// Contracts for analysis (owner: Cipher). Types only. Shapes from ADR-0001 (proposed).
// Wording rule: describe signs, never verdicts ("safe", "fraud", "scam").

/**
 * @typedef {Object} Sign
 * @property {string} id
 * @property {string} category
 * @property {string} level        Kept for compatibility. The engine sets it equal to `severity`.
 * @property {string} severity     ADDITIVE. Descriptive tier: 'minor' | 'notable' | 'significant'. Not a probability.
 * @property {string} explanation  Plain-language text.
 * @property {string} evidence     Plain-text snippet from the input (cleaned text: hidden characters removed, NFKC applied).
 *                                  When it has several pieces they are labelled, for example "Link text: ...; Destination: ...".
 * @property {Array<{label:string,text:string}>} [evidenceParts]  ADDITIVE, optional. The same pieces as separate labelled snippets.
 * @property {string} recommendation  ADDITIVE. A practical verification step in plain language.
 * @property {'ocr'|'qr'} source
 * @property {boolean} [handover]  ADDITIVE, optional. true on a `cred-secret` sign that asks to hand a password, PIN or code to someone (mapping rule S7).
 *
 * `id` is the rule id (for example 'url-punycode'). URL rules can produce the same id once per link.
 * ADDITIVE id 'cred-password-prompt' (notable): password/PIN wording that asks to confirm, enter or update. It is not a secret request.
 * `category` is one of: 'Suspicious link', 'Urgency or pressure',
 * 'Request for sensitive information or payment', 'Possible impersonation'.
 */

/**
 * Parsed URL parts as plain strings. Never rendered as a clickable link.
 * @typedef {Object} ParsedUrl
 * @property {string} raw
 * @property {string} scheme
 * @property {string} host
 * @property {string} path
 */

/**
 * ADDITIVE. Exactly one of four rule-based states (categories, not probabilities):
 * 'Strong warning signs' | 'Worth a closer look' | 'No specific warning signs identified' | 'Unable to assess'.
 * @typedef {Object} Assessment
 * @property {string} state
 * @property {string} rule     Mapping rule id (S1..S7, W1, N1, U1..U3). See docs/architecture/analysis-engine.md.
 * @property {string} summary  Plain-language reason. Render as text.
 * @property {string} [coverage]  ADDITIVE, optional. What the rules do and do not look for. Show it with a "no signs" result.
 *                                When a QR code could not be decoded, or was decoded but is not a web address, an extra QR sentence is appended.
 * @property {'none'|'undecoded'|'unexamined'|'examined'} [qr]  ADDITIVE. QR state. 'undecoded' = could not be read (wins if mixed with 'unexamined');
 *                                'unexamined' = decoded but not a web address, so not assessed; 'examined' = decoded web addresses, inspected as text only.
 * @property {'payment'|'authenticator'|'unsupported'} [qrKind]  ADDITIVE. Present whenever a decoded QR payload was not examined (payment wins over authenticator over unsupported).
 * @property {string} [qrStatus]  ADDITIVE. Neutral status line(s) to show first, already also the start of `summary`; '' when qr is 'none' or 'examined'.
 *                                Lines: "Unable to read QR code." / "Payment QR code detected — not assessed." / "Authenticator QR code detected — not assessed." / "QR code decoded — unsupported format."
 * @property {string[]} [caveats] ADDITIVE, optional. Why the result may be incomplete (partly read, low OCR confidence,
 *                                truncated, not English). Show them next to the state, not only in the limitations list.
 */

/**
 * @typedef {Object} AnalysisResult
 * @property {Sign[]} signs
 * @property {ParsedUrl[]} urls    `scheme` is '' when the address was written without one.
 * @property {string[]} limitations  What this check cannot tell the user.
 * @property {Assessment} assessment  ADDITIVE (older consumers may ignore it).
 */

export {};
