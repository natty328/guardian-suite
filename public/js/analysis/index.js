// Analysis API (owner: Cipher). Pure function: ExtractionResult in, AnalysisResult out.
// No network, no DOM, no storage. Links are parsed as text only (new URL does no lookups).
// Describe signs, never verdicts. See docs/architecture/analysis-engine.md.

import { LIMITS, prepare, languageHint } from './text.js';
import { severityRank } from './signs.js';
import { runTextRules, findClaims, claimSign, findExpiry } from './rules.js';
import { findInText, findInQr, inspect, findMismatches } from './url.js';
import { assess, unableAssessment, QR_CAVEAT_UNDECODED } from './assess.js';

/** @typedef {import('../contracts/extraction.js').ExtractionResult} ExtractionResult */
/** @typedef {import('../contracts/analysis.js').AnalysisResult} AnalysisResult */

const LOW_CONFIDENCE = 0.6; // provisional; only controls a limitation note, never a sign or the assessment

const BASE_LIMITATIONS = [
  'This check cannot confirm who sent a message or whether a link or QR code is genuine. It only looks for common warning signs in the text it was given.',
  'It looks for known patterns, so it can miss new or unusual tricks, and it can point out messages that are genuine.',
  'It reads English wording only.',
  'Before checking, text is cleaned and standardised: hidden characters are removed and look-alike or full-width characters are converted to standard forms (Unicode NFKC). Quoted evidence therefore shows the cleaned text, which can differ slightly from what is in the image.',
  'It checks only for passwords, PINs and codes, unusual payment methods, fee wording, pressure wording and unusual web addresses. Other kinds of message (for example a phone number to call, a prize, a job offer, an investment or a message posing as a relative) are not covered. Finding no signs is not a conclusion about safety.',
  'Text read from an image can contain mistakes, which can hide a warning sign or create a false one.',
  'Web addresses were examined as text only. None were opened or looked up, so nothing is known about where they lead.',
];

// Kind of a decoded QR payload that is not a web address. Looks at the scheme text only; nothing is opened or looked up.
const PAYMENT_SCHEMES = new Set(['upi', 'payto', 'pay', 'bitcoin', 'bitcoincash', 'ethereum', 'litecoin', 'monero']);
const AUTH_SCHEMES = new Set(['otpauth', 'otpauth-migration']);
function qrKindOf(value) {
  const v = value.trim();
  const m = /^([a-z][a-z0-9+.-]{0,30}):/i.exec(v);
  const scheme = m ? m[1].toLowerCase() : '';
  if (AUTH_SCHEMES.has(scheme)) return 'authenticator';
  if (PAYMENT_SCHEMES.has(scheme) || v.startsWith('000201')) return 'payment'; // 000201 starts an EMV-style merchant payment code
  return 'unsupported';
}

function unable(reason, extra = [], qr) {
  return { signs: [], urls: [], limitations: [...extra, ...BASE_LIMITATIONS], assessment: unableAssessment(reason, 'U1', qr) };
}

/**
 * @param {ExtractionResult} extraction
 * @returns {AnalysisResult}
 */
export function analyze(extraction) {
  try {
    return run(extraction);
  } catch {
    return unable('The analysis could not run on this input.', ['The analysis step failed unexpectedly, so no signs are reported. This is not a conclusion about the screenshot.']);
  }
}

function run(e) {
  if (!e || typeof e !== 'object' || e.status === 'failed') {
    return unable('Reading the screenshot did not finish, so there was nothing to assess.');
  }
  const limitations = [];
  const texts = []; // { source, text }
  let truncated = false;
  let hidden = false;
  let ocrClean = null;

  const ocr = e.ocr && typeof e.ocr === 'object' ? prepare(e.ocr.text, LIMITS.OCR_CHARS) : null;
  if (ocr && /[\p{L}\p{N}]/u.test(ocr.text) && ocr.text.trim().length >= 3) {
    texts.push({ source: 'ocr', text: ocr.text });
    ocrClean = ocr.text;
    truncated = truncated || ocr.truncated;
    hidden = hidden || ocr.hidden;
  }
  const qrRaw = e.qr && Array.isArray(e.qr.items) ? e.qr.items : [];
  if (qrRaw.length > LIMITS.QR_ITEMS) truncated = true;
  let qrUndecoded = Boolean(e.qr && e.qr.status === 'failed'); // case (a): the QR code could not be decoded
  for (const item of qrRaw.slice(0, LIMITS.QR_ITEMS)) {
    const q = prepare(item && item.value, LIMITS.QR_ITEM_CHARS);
    if (q.text.trim() === '') { qrUndecoded = true; continue; }
    texts.push({ source: 'qr', text: q.text });
    truncated = truncated || q.truncated;
    hidden = hidden || q.hidden;
  }
  if (texts.length === 0) {
    return unable('No usable text or QR code content was available, so nothing could be assessed.', qrUndecoded ? ['A QR code could not be decoded or its reading did not finish, so it was not checked.'] : [], { undecoded: qrUndecoded });
  }

  let signs = [];
  for (const t of texts) signs.push(...runTextRules(t.text, t.source));

  // Links
  const candidates = [];
  const seen = new Set();
  for (const t of texts) {
    const found = t.source === 'qr' ? findInQr(t.text, 'qr') : findInText(t.text, 'ocr');
    for (const c of found) {
      const key = c.raw.toLowerCase();
      if (seen.has(key)) continue;
      if (candidates.length >= LIMITS.URLS) { truncated = true; break; }
      seen.add(key);
      candidates.push(c);
    }
  }
  const inspected = candidates.map(inspect);
  const urls = inspected.map((r) => r.parsed);
  for (const r of inspected) signs.push(...r.signs);
  signs.push(...findMismatches(candidates, inspected));
  const unreadable = inspected.filter((r) => r.unreadable).length;

  // Expiry wording and impersonation claims count only together with another sign.
  if (signs.length > 0) {
    for (const t of texts) {
      const ex = findExpiry(t.text, t.source);
      if (ex.length > 0) { signs.push(ex[0]); break; }
    }
    const claimed = new Set();
    for (const t of texts) {
      for (const c of findClaims(t.text, t.source)) {
        if (!claimed.has(c.id)) { claimed.add(c.id); signs.push(claimSign(c)); }
      }
    }
  }

  signs.sort((a, b) => severityRank(a.severity) - severityRank(b.severity));
  if (signs.length > LIMITS.SIGNS) { signs = signs.slice(0, LIMITS.SIGNS); truncated = true; }

  // Limitations. OCR confidence never changes a sign; it only adds a note and stops "no signs" being reported as such.
  const gaps = [];
  const lang = ocrClean === null ? 'unknown' : languageHint(ocrClean);
  const conf = e.ocr && typeof e.ocr.confidence === 'number' ? e.ocr.confidence : null;
  const lowConfWarn = Array.isArray(e.warnings) && e.warnings.some((w) => w && w.code === 'LOW_CONFIDENCE');
  if (e.status === 'partial') {
    limitations.push('The screenshot was only partly read, so some text or QR codes may not have been checked.');
    gaps.push('The screenshot was only partly read.');
  }
  if ((conf !== null && conf < LOW_CONFIDENCE) || lowConfWarn) {
    limitations.push('Text recognition was uncertain, so words may have been misread and some signs may be missed or wrongly reported.');
    gaps.push('Text recognition was uncertain.');
  }
  if (qrUndecoded) {
    limitations.push('A QR code could not be decoded or its reading did not finish, so it was not checked. Seeing a QR code in the image does not tell you where it leads.');
    gaps.push(QR_CAVEAT_UNDECODED);
  }
  // Case (b): decoded, but the format is not a web address, so it was not examined as a link (payment, authenticator, contact, plain text...).
  const qrTexts = texts.filter((t) => t.source === 'qr');
  const qrNonLinks = qrTexts.filter((t) => findInQr(t.text, 'qr').length === 0);
  const qrUnexamined = qrNonLinks.length > 0;
  const kinds = qrNonLinks.map((t) => qrKindOf(t.text));
  const qrKind = kinds.includes('payment') ? 'payment' : kinds.includes('authenticator') ? 'authenticator' : 'unsupported';
  if (qrUnexamined) limitations.push('A QR code was decoded, but its content is not a web address (for example a payment request, an authenticator set-up value or plain text), so its format was not examined. Decoding a QR code is not a way of checking it.');
  if (truncated) {
    limitations.push('Some input was very long and only the first part was checked.');
    gaps.push('Only the first part of a long input was checked.');
  }
  if (unreadable > 0) {
    limitations.push(`${unreadable} web address(es) could not be read as addresses and were not inspected.`);
    gaps.push('Some web addresses could not be inspected.');
  }
  if (hidden) limitations.push('Hidden or direction-changing characters were found and removed before checking.');
  const unsupportedLanguage = lang === 'unsupported';
  if (unsupportedLanguage) limitations.unshift('English could not be confirmed for this text, so most rules could not apply to it.');

  const assessment = assess(signs, { unsupportedLanguage, gaps, qr: { undecoded: qrUndecoded, unexamined: qrUnexamined, examined: qrTexts.length > qrNonLinks.length, kind: qrKind } });

  return { signs, urls, limitations: [...limitations, ...BASE_LIMITATIONS], assessment };
}
