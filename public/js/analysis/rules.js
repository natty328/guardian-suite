// Text rules (owner: Cipher). Password and PIN wording is split in two: disclosure (cred-secret) and prompt (cred-password-prompt).
// Deterministic, explainable, English-only keyword patterns.
// Every pattern uses bounded quantifiers ({m,n}) and no nested unbounded repetition, so matching
// time grows linearly with the (already capped) input. Rules describe signs, never verdicts.
import { CATEGORY, SEVERITY as S, REC, makeSign } from './signs.js';

// "Request context": a sensitive term only counts when a request verb is nearby and no negation
// ("never share", "do not share") is nearby. Both windows stop at the end of the sentence, so a negation
// in an earlier sentence ("Do not ignore this. Send your PIN now.") does not hide a later request.
const REQUEST = /\b(?:enter|provide|send|reply|text|share|submit|confirm|verify|update|type|give|supply|read\s{1,3}out|log\s{0,2}in|sign\s{0,2}in|need|needed|required|require|pay|buy|purchase|transfer|deposit|forward)\b/i;
// Code terms (verification code, OTP...) use a disclosure-only list. Entering a code on the site that sent it,
// replying STOP, or "log in" are ordinary and are not requests to hand the code to someone.
const DISCLOSE = /\b(?:send|share|forward|tell|give|provide|reply\s{1,3}with|read\s{1,3}(?:out|back|it|them|me|us|the|your|this|that))\b/i;
// Handing a password or PIN to someone: disclosure verbs only. "send/forward/give/provide/tell/share you|a|an" is the sender
// describing what THEY will do ("We will send you a link to reset your password"), so it is not disclosure.
// "a/an" is exempt only before nouns the sender typically supplies (link, code, message, email, text...), so "provide a PIN" counts.
const PW_DISCLOSE = /\b(?:(?:send|forward|give|provide|tell|share)(?!\s{1,3}(?:you\b|an?\s{1,3}(?:[a-z-]{1,15}\s{1,3})?(?:link|code|message|e-?mail|text|sms|notification|reminder)\b))|reply\s{1,3}with|read\s{1,3}(?:out|back|it|them|me|us|the|your|this|that)|(?:text|e-?mail)\s{1,3}(?:me|us))\b/i;
// Prompting for a password or PIN (confirm, enter, update...). Ordinary on genuine sites, so only a notable sign.
const PW_PROMPT = /\b(?:confirm|verify|update|enter|type|submit|(?:sign|log)\s{0,2}in\s{1,3}with|need|needs|needed|required|require)\b/i;
// "reset/change/forgot your password" is ordinary wording and gives no prompt sign (tested on the text just before the term).
const PW_RESET_BEFORE = /\b(?:reset|resetting|change|changing|forgot|forgotten)\s{1,3}(?:(?:your|the|my|a|new)\s{1,3}){0,2}$/i;
// Sender describing its own action, removed from the window before the disclosure test:
// "We will send your new password to your email", and "send us a message" (not followed by "with/containing/including").
const SENDER_ACTION = /\b(?:(?:we|will|we['’ʼ]ll|shall)\s{1,3}(?:(?:also|then|now|just|soon|automatically)\s{1,3}){0,2}(?:send|forward|give|provide|share|text|e-?mail)|send\s{1,3}us\s{1,3}an?\s{1,3}(?:message|e-?mail|text)(?!\s{1,3}(?:with|containing|including)))\b/gi;
// A code term and a named recipient. The recipient is required: "send you a verification code" is the sender's own action.
const CODE_TERM = '(?:one[- ]time\\s{1,3}(?:code|password|passcode)|otp|(?:verification|security|authentication|login)\\s{1,3}code|\\d{1,2}[- ]?digit\\s{1,3}code|code\\s{1,3}we\\s{1,3}(?:just\\s{1,3})?(?:texted|sent|emailed))';
const RECIPIENT = '(?:me|us|them|him|her|anyone|anybody|someone|(?:our|my|their|the|an?)\\s{1,3}(?:agent|representative|rep|operator|caller|person|staff|team|support|officer|colleague|advisor|adviser|technician|manager|department))';
// Straight, curly and modifier apostrophes (phones and OCR often produce the curly form; NFKC does not fold it).
const NEGATION = /\b(?:never|do\s{1,3}not|don['’ʼ]?t|won['’ʼ]?t|will\s{1,3}not|not\s{1,3}ask|no\s{1,3}one\s{1,3}will)\b/i;
// Negations that do not govern a request ("Don't worry, just send us your PIN"), removed before the negation test.
const NEG_IGNORE = /\b(?:never\s{1,3}mind|(?:do\s{1,3}not|don['’ʼ]?t)\s{1,3}(?:worry|hesitate|delay))\b/gi;
// A secrecy instruction ("... your PIN and do not tell anyone", "Do not tell anyone: send us your PIN"). Removed from BOTH windows
// before the negation test, because it forbids telling others and does not govern the request. Limited to tell/mention, so
// "Do not share your PIN" is still a negation.
const SECRECY = /\b(?:do\s{1,3}not|don['’ʼ]?t|never)\s{1,3}(?:tell|mention\s{1,3}(?:this|it)\s{1,3}to)\s{1,3}(?:anyone|anybody|others|any\s{1,3}one)\b/gi;
const BEFORE = 80;
const AFTER = 40;
// A newline followed by a capital letter also ends a sentence (OCR lines are often split with a single newline).
const SENT_END_ALL = /[.!?]+(?:\s|$)|\n[ \t\r]{0,10}\n|\n[ \t\r]{0,10}(?=[A-Z])/g;
const SENT_END_ONE = /[.!?]+(?:\s|$)|\n[ \t\r]{0,10}\n|\n[ \t\r]{0,10}(?=[A-Z])/;

// Timing words that make a duration ordinary ("ready in 5 minutes", "arrives in 2 hours").
const BENIGN_TIMING = /\b(?:ready|arrives?|arriving|delivered|delivery|takes?|taking|starts?|starting|begins?|beginning|opens?|opening|completes?|completed|done|finish(?:es|ed)?|back|home)\s{1,3}(?:[a-z]{1,12}\s{1,3}){0,2}$/i;
// "effective immediately" announces a change; it is not pressure on the reader.
const BENIGN_IMMEDIATE = /\b(?:effective|starting|starts?|begins?|beginning)\s{0,3}$/i;
// A sender subject directly before the verb ("We will send the code to your phone"): the sender's own action.
const SENDER_SUBJECT_BEFORE = /\b(?:we|we['’ʼ]ll|we\s{1,3}will|we\s{1,3}shall)\s{1,3}(?:(?:also|then|now|just|soon|automatically)\s{1,3}){0,2}$/i;
// Codes that are not secrets ("promo code", "zip code"). Only used by the bare "the code" rule.
const NOT_SECRET_CODE = /\b(?:promo(?:tion(?:al)?)?|discount|coupon|referral|voucher|zip|post(?:al)?|area|country|source|qr|bar|dress|gift)\s{1,3}code/i;

/** @type {Array<{id:string,category:string,severity:string,explanation:string,recommendation:string,pattern:RegExp,needsRequest?:boolean,requestRe?:RegExp,negationCheck?:boolean,sentenceStart?:boolean,skipBefore?:RegExp,skipMatch?:RegExp}>} */
export const TEXT_RULES = [
  {
    id: 'urgency-time-limit', category: CATEGORY.URGENCY, severity: S.MINOR, skipBefore: BENIGN_IMMEDIATE,
    pattern: /\b(?:(?:last|final)\s{1,3}(?:chance|warning|notice|reminder)|(?:today|tonight)\s{1,3}only|(?:act|respond|reply|call|pay|verify|confirm)\s{1,3}(?:now|immediately|today|urgently|asap)|immediate\s{1,3}(?:action|attention|response)|immediately|urgent(?:ly)?)\b/gi,
    explanation: 'The text asks you to act right away or says it is a last chance. Pressure to hurry can make it harder to check a request properly, although genuine messages sometimes have deadlines too.',
    recommendation: REC.PAUSE,
  },
  {
    id: 'urgency-threat', category: CATEGORY.URGENCY, severity: S.NOTABLE,
    pattern: /\b(?:(?:account|card|access|profile|service)\s{1,3}(?:(?:has\s{1,3}been|is|was|will\s{1,3}be|may\s{1,3}be|been)\s{1,3})?(?:locked|suspended|disabled|closed|restricted|blocked|deactivated|terminated|frozen)|legal\s{1,3}action|arrest\s{1,3}warrant|will\s{1,3}be\s{1,3}(?:arrested|prosecuted|charged)|unauthori[sz]ed\s{1,3}(?:login|sign[- ]?in|access|activity|transaction|attempt)|suspicious\s{1,3}activity)\b/gi,
    explanation: 'The text warns of a lock, suspension, penalty or unauthorized activity. Threats of this kind are used to push people to respond quickly, although genuine organizations send some real alerts too.',
    recommendation: REC.CONTACT,
  },
  {
    // Card and identity numbers, recovery phrases: broad request verbs (unchanged).
    id: 'cred-secret', category: CATEGORY.SENSITIVE, severity: S.SIGNIFICANT, needsRequest: true,
    pattern: /\b(?:cvv|cvc|card\s{1,3}(?:number|details)|(?:social\s{1,3}security|ssn)(?:\s{1,3}number)?|seed\s{1,3}phrase|recovery\s{1,3}phrase)\b/gi,
    explanation: 'The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.',
    recommendation: REC.NO_SHARE,
  },
  {
    // Passwords, passcodes, PINs: DISCLOSURE only (send, share, tell, "reply with", "read out", text/email me or us).
    id: 'cred-secret', category: CATEGORY.SENSITIVE, severity: S.SIGNIFICANT, needsRequest: true, requestRe: PW_DISCLOSE, requestStrip: SENDER_ACTION, skipBefore: PW_RESET_BEFORE, handover: true,
    pattern: /\b(?:password|passcode|pin(?:\s{1,3}(?:number|code))?)\b/gi,
    explanation: 'The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.',
    recommendation: REC.NO_SHARE,
  },
  {
    // Passwords, passcodes, PINs: PROMPT wording (confirm, enter, update...). Notable only, and never counted as cred-secret.
    id: 'cred-password-prompt', category: CATEGORY.SENSITIVE, severity: S.NOTABLE, needsRequest: true, requestRe: PW_PROMPT, skipBefore: PW_RESET_BEFORE,
    pattern: /\b(?:password|passcode|pin(?:\s{1,3}(?:number|code))?)\b/gi,
    explanation: 'The text mentions a password or PIN in wording that asks you to confirm, enter or update it. Genuine services use this wording too, so it is listed as something to check, not as a conclusion.',
    recommendation: REC.NO_SHARE,
  },
  {
    // Verification-style codes, disclosure with a named recipient: "send/share/tell/give ... (me|us|them|the agent|anyone) ... code".
    id: 'cred-secret', category: CATEGORY.SENSITIVE, severity: S.SIGNIFICANT, negationCheck: true, handover: true,
    pattern: new RegExp(`\\b(?:(?:send|share|forward|tell|give|provide|read(?:\\s{1,3}(?:out|back))?)\\s{1,3}${RECIPIENT}(?:\\s{1,3}[a-z]{1,15}){0,3}?|reply\\s{1,3}with\\s{1,3}(?:your|the|this|that|a)(?:\\s{1,3}[a-z]{1,15}){0,2}?)\\s{1,3}${CODE_TERM}\\b`, 'gi'),
    explanation: 'The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.',
    recommendation: REC.NO_SHARE,
  },
  {
    // Verification-style codes, "code to/with <recipient>" with a disclosure verb nearby ("Share your verification code with our agent").
    id: 'cred-secret', category: CATEGORY.SENSITIVE, severity: S.SIGNIFICANT, needsRequest: true, requestRe: DISCLOSE, handover: true,
    pattern: new RegExp(`\\b${CODE_TERM}\\s{1,3}(?:to|with)\\s{1,3}${RECIPIENT}\\b`, 'gi'),
    explanation: 'The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.',
    recommendation: REC.NO_SHARE,
  },
  {
    // Bare "code": an instruction anywhere in a sentence to read, tell, send or give the code (a disclosure verb), with no negation.
    // Not after a sender subject ("We will send the code to your phone"). Includes "the 6-digit code".
    id: 'cred-secret', category: CATEGORY.SENSITIVE, severity: S.SIGNIFICANT, negationCheck: true, handover: true, skipMatch: NOT_SECRET_CODE, skipBefore: SENDER_SUBJECT_BEFORE,
    pattern: /\b(?:(?:please|kindly|just|now|then)\s{1,3}){0,2}(?:read(?:\s{1,3}out)?|tell|send|give|forward)\s{1,3}(?:(?:me|us|him|her|them|our|my|the|that|this|your|an?)\s{1,3}){1,2}(?:[a-z0-9-]{1,15}\s{1,3}){0,2}?code\b/gi,
    explanation: 'The text appears to ask for a password, PIN, one-time code, card number or similar secret. Genuine organizations generally do not ask for these in a message.',
    recommendation: REC.NO_SHARE,
  },
  {
    // Requires a real detail noun: "log in to online banking" alone is ordinary wording.
    id: 'cred-account-details', category: CATEGORY.SENSITIVE, severity: S.NOTABLE, needsRequest: true,
    pattern: /\b(?:(?:bank|account|routing|sort)\s{1,3}(?:number|details|login|credentials)|login\s{1,3}(?:details|credentials)|sign[- ]?in\s{1,3}details|online\s{1,3}banking\s{1,3}(?:details|login|logins|credentials|password|username|user\s{1,3}id|info|information))\b/gi,
    explanation: 'The text appears to ask for bank, account or login details. These can give someone access to your money or accounts.',
    recommendation: REC.NO_SHARE,
  },
  {
    id: 'pay-untraceable', category: CATEGORY.SENSITIVE, severity: S.SIGNIFICANT, needsRequest: true,
    pattern: /\b(?:gift\s{1,3}cards?|bitcoin|btc|ethereum|usdt|crypto(?:currency)?|wallet\s{1,3}address|wire\s{1,3}transfer|western\s{1,3}union|moneygram)\b/gi,
    explanation: 'The text appears to ask for payment by gift card, cryptocurrency or a money transfer service. These methods are hard to reverse, and they are commonly used in pressure-to-pay messages.',
    recommendation: REC.PAYMENT,
  },
  {
    id: 'pay-fee-request', category: CATEGORY.SENSITIVE, severity: S.NOTABLE,
    pattern: /\b(?:(?:redelivery|customs|processing|handling|release|clearance|small)\s{1,3}fee|unpaid\s{1,3}(?:toll|fine|fee|balance)|outstanding\s{1,3}(?:toll|fine|balance))\b/gi,
    explanation: 'The text mentions a small fee, fine or unpaid balance. Unexpected requests to pay a fee are sometimes used to collect card details or money.',
    recommendation: REC.PAYMENT,
  },
];

/**
 * Expiry and duration wording ("expires in 10 minutes", "within 24 hours"). Routine in genuine messages
 * (verification codes, offers), so it is reported ONLY when another sign exists, like impersonation claims.
 * It never raises the assessment by itself.
 */
export const EXPIRY_RULE = {
  id: 'urgency-expiry', category: CATEGORY.URGENCY, severity: S.MINOR, skipBefore: BENIGN_TIMING,
  pattern: /\b(?:(?:expires?|expiring|expired)\s{1,3}(?:today|tonight|soon|in|within)|(?:within|in|before)\s{1,3}(?:the\s{1,3}next\s{1,3})?\d{1,3}\s{0,3}(?:hours?|hrs?|minutes?|mins?))\b/gi,
  explanation: 'The text mentions a time limit or that something expires. Many genuine messages do this (for example one-time codes), so it is listed only because other signs were found.',
  recommendation: REC.PAUSE,
};

/** Claim groups for the impersonation rule. Only reported together with another sign. */
export const CLAIMS = [
  { id: 'impersonation-bank', label: 'a bank',
    pattern: /\b(?:your\s{1,3}bank|bank\s{1,3}(?:security|alert|notice|team|support|account)|(?:security|fraud)\s{1,3}(?:team|department|desk)|card\s{1,3}issuer)\b/gi },
  { id: 'impersonation-delivery', label: 'a delivery or postal service',
    pattern: /\b(?:parcel|package|shipment|courier|redelivery|delivery\s{1,3}(?:service|company|attempt|notice|failed)|postal\s{1,3}service)\b/gi },
  { id: 'impersonation-government', label: 'a government body',
    pattern: /\b(?:tax\s{1,3}(?:office|agency|authority|refund)|revenue\s{1,3}(?:service|agency|office)|government\s{1,3}(?:agency|department|office|grant)|immigration|social\s{1,3}security\s{1,3}administration|court\s{1,3}(?:order|notice)|police)\b/gi },
  { id: 'impersonation-tech-support', label: 'technical support',
    pattern: /\b(?:tech(?:nical)?\s{1,3}support|help\s{1,3}desk|(?:computer|device|phone)\s{1,3}(?:is|has\s{1,3}been)\s{1,3}(?:infected|compromised|hacked)|virus\s{1,3}(?:detected|alert|warning)|security\s{1,3}alert)\b/gi },
];

function sentenceBefore(s) {
  let cut = 0;
  for (const m of s.matchAll(SENT_END_ALL)) cut = m.index + m[0].length;
  return s.slice(cut);
}

function sentenceAfter(s) {
  const m = SENT_END_ONE.exec(s);
  return m ? s.slice(0, m.index) : s;
}

function contextOk(text, index, length, rule) {
  const before = sentenceBefore(text.slice(Math.max(0, index - BEFORE), index));
  const after = sentenceAfter(text.slice(index + length, index + length + AFTER));
  if (rule.skipBefore && rule.skipBefore.test(before.slice(-40))) return false;
  if (rule.sentenceStart && before.trim() !== '') return false;
  if (rule.needsRequest || rule.negationCheck) {
    if (NEGATION.test(before.replace(NEG_IGNORE, ' ').replace(SECRECY, ' ')) || NEGATION.test(after.replace(NEG_IGNORE, ' ').replace(SECRECY, ' '))) return false;
  }
  if (rule.needsRequest) {
    const re = rule.requestRe || REQUEST;
    const b = rule.requestStrip ? before.replace(rule.requestStrip, ' ') : before;
    const a = rule.requestStrip ? after.replace(rule.requestStrip, ' ') : after;
    return re.test(b) || re.test(a);
  }
  return true;
}

function firstHit(text, rule, source) {
  for (const m of text.matchAll(rule.pattern)) {
    if (rule.skipMatch && rule.skipMatch.test(m[0])) continue;
    if (!contextOk(text, m.index, m[0].length, rule)) continue;
    return makeSign(rule, m[0], source);
  }
  return null;
}

/**
 * Run the keyword rules over one cleaned text. One example per rule id keeps the list short and readable.
 * @param {string} text already passed through prepare()
 * @param {'ocr'|'qr'} source
 */
export function runTextRules(text, source) {
  const signs = [];
  const done = new Set();
  for (const rule of TEXT_RULES) {
    if (done.has(rule.id)) continue;
    const sign = firstHit(text, rule, source);
    if (sign) { signs.push(sign); done.add(rule.id); }
  }
  // A password prompt is a weaker reading of the same wording; when a disclosure sign exists, list only that one.
  if (done.has('cred-secret') && done.has('cred-password-prompt')) return signs.filter((s) => s.id !== 'cred-password-prompt');
  return signs;
}

/** The expiry sign for one cleaned text, as a list of zero or one signs. Call only when another sign exists. */
export function findExpiry(text, source) {
  const sign = firstHit(text, EXPIRY_RULE, source);
  return sign ? [sign] : [];
}

/** Claims found in one cleaned text: [{id,label,evidence,source}]. */
export function findClaims(text, source) {
  const out = [];
  for (const c of CLAIMS) {
    for (const m of text.matchAll(c.pattern)) {
      out.push({ id: c.id, label: c.label, evidence: m[0], source });
      break;
    }
  }
  return out;
}

export function claimSign(claim) {
  return makeSign({
    id: claim.id,
    category: CATEGORY.IMPERSONATION,
    severity: S.MINOR,
    explanation: `The text refers to ${claim.label}. Together with the other signs listed, this may be an attempt to appear to come from such an organization. The text alone cannot show who really sent it.`,
    recommendation: REC.CONTACT,
  }, claim.evidence, claim.source);
}
