// Rule-based assessment (owner: Cipher). Maps the set of signs to one of four states.
// The states are rule-based categories, not probabilities. No numeric score exists anywhere.
// OCR confidence is not an input to the signs; it only decides whether "no signs" can be reported as such.
import { CATEGORY } from './signs.js';

export const STATE = Object.freeze({
  STRONG: 'Strong warning signs',
  CLOSER: 'Worth a closer look',
  NONE: 'No specific warning signs identified',
  UNABLE: 'Unable to assess',
});

/** What the rules do and do not look at. Shown with every "no signs" result. */
export const COVERAGE = 'The rules only look for: requests for passwords, PINs or codes; payment by gift card, cryptocurrency or transfer; fee and unpaid-balance wording; pressure and threat wording; and unusual features of web addresses, in English text. They do not look for phone numbers to call, prizes, investment or romance approaches, job offers, messages posing as a relative, attachments, or who sent the message.';

/** Added to the coverage text whenever a QR code could not be decoded or was decoded but its format is not examined. */
export const QR_COVERAGE = 'QR codes: a QR code that could not be decoded, or whose content is not a web address (for example a payment request, an authenticator set-up value, a contact card or plain text), is not examined as a link. Decoding a QR code is not a way of checking it.';
export const QR_CAVEAT_UNDECODED = 'A QR code could not be decoded, so its content was not examined.';
const QR_CAVEAT_UNEXAMINED = 'A QR code was decoded, but its content is not a web address, so its format was not assessed (for example a payment request or authenticator set-up value). Decoding only reads the content; it does not assess it, and neither step verifies it. To verify a QR code, check independently through an official channel.';
/** Neutral, descriptive QR status lines (decoding, assessment and verification are different things; none of these says anything about the content). */
export const QR_LINE = Object.freeze({
  undecoded: 'Unable to read QR code.',
  payment: 'Payment QR code detected — not assessed.',
  authenticator: 'Authenticator QR code detected — not assessed.',
  unsupported: 'QR code decoded — unsupported format.',
});
/** Added to every Strong summary: the state rates the signs seen, not certainty about the content. */
const STRONG_NOTE = ' This rates the severity of the signs observed in the text, not certainty about the sender or the content.';

/**
 * Structured QR fields for an assessment.
 * qr: 'none' (no QR code) | 'undecoded' (could not be read; wins over 'unexamined') | 'unexamined' (decoded, not a web address, not assessed) | 'examined' (decoded web addresses, inspected as text).
 * qrKind: 'payment' | 'authenticator' | 'unsupported', present whenever a decoded QR payload was not examined.
 * qrStatus: the status line(s) to show first; '' when qr is 'none' or 'examined'.
 * @param {{undecoded?:boolean, unexamined?:boolean, examined?:boolean, kind?:string}} [q]
 */
export function qrFields(q) {
  const undecoded = Boolean(q && q.undecoded);
  const unexamined = Boolean(q && q.unexamined);
  const lines = [];
  if (undecoded) lines.push(QR_LINE.undecoded);
  if (unexamined) lines.push(q.kind === 'payment' ? QR_LINE.payment : q.kind === 'authenticator' ? QR_LINE.authenticator : QR_LINE.unsupported);
  const out = { qr: undecoded ? 'undecoded' : unexamined ? 'unexamined' : q && q.examined ? 'examined' : 'none', qrStatus: lines.join(' ') };
  if (unexamined) out.qrKind = q.kind === 'payment' || q.kind === 'authenticator' ? q.kind : 'unsupported';
  return out;
}
/** Next step for every "Unable to assess" result. No verdict about the content is implied. */
export const UNABLE_NEXT_STEP = 'Being unable to assess does not establish anything about the safety of this content. Before sharing sensitive information or acting on it, check independently through an official channel, such as a phone number or website you already know is theirs.';

const NOTABLE_UP = new Set(['notable', 'significant']);

/**
 * @param {Array<{id:string,category:string,severity:string}>} signs
 * @param {{unsupportedLanguage?:boolean, gaps?:string[], qr?:object}} [ctx]  gaps = reasons the input was only partly read or checked
 * @returns {{state:string, rule:string, summary:string, coverage:string, caveats:string[], qr:string, qrStatus:string, qrKind?:string}}
 */
export function assess(signs, ctx = {}) {
  const gaps = Array.isArray(ctx.gaps) ? ctx.gaps : [];
  const caveats = [...gaps];
  if (ctx.unsupportedLanguage) caveats.unshift('English could not be confirmed for this text, and the rules read English only.');
  const qrNote = ctx.qr && (ctx.qr.undecoded || ctx.qr.unexamined);
  if (ctx.qr && ctx.qr.undecoded && !caveats.includes(QR_CAVEAT_UNDECODED)) caveats.push(QR_CAVEAT_UNDECODED);
  if (ctx.qr && ctx.qr.unexamined) caveats.push(QR_CAVEAT_UNEXAMINED);
  const coverage = qrNote ? `${COVERAGE} ${QR_COVERAGE}` : COVERAGE;
  const qf = qrFields(ctx.qr);
  const out = (state, rule, summary) => ({ state, rule, summary: qf.qrStatus ? `${qf.qrStatus} ${summary}` : summary, coverage, caveats, ...qf });

  const inCat = (c) => signs.filter((s) => s.category === c);
  const link = inCat(CATEGORY.URL);
  const sens = inCat(CATEGORY.SENSITIVE);
  const hasUrgencyAny = inCat(CATEGORY.URGENCY).length > 0;
  // Pressure = a threat or an "act now" style demand. Plain expiry wording never counts as pressure.
  const pressure = signs.some((s) => s.id === 'urgency-threat' || s.id === 'urgency-time-limit');
  const hasClaim = inCat(CATEGORY.IMPERSONATION).length > 0;
  const linkNotable = link.some((s) => NOTABLE_UP.has(s.severity));
  const linkSignificant = link.some((s) => s.severity === 'significant');
  const linkBeyondPlainHttp = link.some((s) => s.severity !== 'minor' || s.id !== 'url-nonhttps-scheme');
  const sensNotable = sens.some((s) => NOTABLE_UP.has(s.severity));
  const secret = sens.some((s) => s.id === 'cred-secret');
  const untraceable = sens.some((s) => s.id === 'pay-untraceable');
  const feeRequest = sens.some((s) => s.id === 'pay-fee-request');

  if (sensNotable && linkNotable) {
    return out(STATE.STRONG, 'S1', 'A request for sensitive information or payment appears together with a link that has unusual features.' + STRONG_NOTE);
  }
  if (untraceable && (pressure || linkNotable)) {
    return out(STATE.STRONG, 'S2', 'A request for payment by a hard-to-reverse method appears together with pressure or a link that has unusual features.' + STRONG_NOTE);
  }
  if (linkSignificant && (pressure || sens.length > 0 || hasClaim)) {
    return out(STATE.STRONG, 'S3', 'A link with a very unusual form appears together with other warning signs.' + STRONG_NOTE);
  }
  if (secret && pressure && hasClaim) {
    return out(STATE.STRONG, 'S4', 'A request for a password, code or similar secret appears together with pressure and a claim to be from an organization.' + STRONG_NOTE);
  }
  if (secret && pressure) {
    return out(STATE.STRONG, 'S5', 'A request for a password, code or similar secret appears together with a threat or a demand to act right away.' + STRONG_NOTE);
  }
  if (sens.some((s) => s.handover === true)) {
    return out(STATE.STRONG, 'S7', 'The text appears to ask you to hand a password, PIN or verification code to another person. Sharing these with someone else can give them access to your accounts or money, so this is rated Strong even without pressure wording. Before sharing anything, check independently through an official channel you already know, such as the number on your card or the organization\'s own app or website typed in yourself.' + STRONG_NOTE);
  }
  if (feeRequest && linkBeyondPlainHttp && (hasUrgencyAny || hasClaim)) {
    return out(STATE.STRONG, 'S6', 'A request to pay a fee appears together with a link that has unusual features and either a time limit or a claim to be from an organization.' + STRONG_NOTE);
  }
  if (signs.length > 0) {
    return out(STATE.CLOSER, 'W1', `One or more warning signs were found. The main one: this text ${w1Driver(signs)}. The signs do not form the combination that gives the strongest rating. Treat it as a reason to check, not a conclusion.`);
  }
  // No signs. This is only reported as "no specific warning signs" when the rules could actually apply.
  if (ctx.unsupportedLanguage) {
    return out(STATE.UNABLE, 'U2', `The rules read English only, and English could not be confirmed for this text (it may be in another language, or too unclear to tell), so nothing could be assessed. This is not a finding that the message has no warning signs. ${UNABLE_NEXT_STEP}`);
  }
  if (gaps.length > 0) {
    return out(STATE.UNABLE, 'U3', `The input was not fully read or checked (${gaps.join(' ')}), so finding no signs would not mean much. This is not a finding that the message has no warning signs. ${UNABLE_NEXT_STEP}`);
  }
  return out(STATE.NONE, 'N1', `No specific warning signs were identified${qf.qr === 'unexamined' || qf.qr === 'undecoded' ? ' in the text' : ''} by these rules. ${coverage} This is not a conclusion about safety: the message, link or sender could still be unwelcome or harmful.`);
}

/** Names the sign that drives a W1 result, in plain words (highest-priority sign first). */
function w1Driver(signs) {
  const has = (id) => signs.some((s) => s.id === id);
  if (has('cred-secret')) return 'includes a direct request for a password, PIN, code or card number';
  if (has('pay-untraceable')) return 'includes a request for payment by gift card, cryptocurrency or transfer';
  if (signs.some((s) => s.category === CATEGORY.URL && s.severity === 'significant')) return 'includes a link with a very unusual form';
  if (has('cred-password-prompt')) return 'includes wording that asks you to confirm, enter or update a password or PIN (genuine services use this wording too)';
  if (has('cred-account-details')) return 'includes wording that asks for bank, account or login details';
  if (signs.some((s) => s.category === CATEGORY.URL && NOTABLE_UP.has(s.severity))) return 'includes a link with unusual features';
  if (has('pay-fee-request')) return 'mentions a fee, fine or unpaid balance';
  if (has('urgency-threat')) return 'includes a warning of a lock, suspension or penalty';
  if (has('urgency-time-limit')) return 'includes pressure to act right away';
  return 'includes only minor signs, such as an ordinary-looking link feature or time wording';
}

export function unableAssessment(reason, rule = 'U1', qr) {
  const qf = qrFields(qr);
  const caveats = qf.qr === 'undecoded' ? [QR_CAVEAT_UNDECODED] : [];
  return { state: STATE.UNABLE, rule, summary: `${qf.qrStatus ? `${qf.qrStatus} ` : ''}${reason} ${UNABLE_NEXT_STEP}`, coverage: COVERAGE, caveats, ...qf };
}
