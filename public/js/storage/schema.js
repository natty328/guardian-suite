// Strict whitelist for what may reach IndexedDB, schema v2 (owner: Nexus).
// Design: docs/storage/schema-v2-proposal.md (approved by Natty 2026-11-24).
//
// A stored record has exactly the 10 keys in RECORD_KEYS. Every value is a closed-set enum, a
// fixed-format string (id, scannedAt), a closed allow-list entry (appVersion) or an array of enums.
// Nothing that came from the screenshot, a QR code or the engine's free text is ever copied in:
// values are only looked up from, or compared by exact equality with, the frozen constants below.
// An unknown key is REJECTED (INVALID_RECORD), never silently dropped.
//
// Frozen engine labels and ids are written out here on purpose (no import from the analysis code),
// so a Forge drift test can compare these constants with what the engine really emits.

import { StorageError } from './errors.js';

export const SCHEMA_VERSION = 2;

/** Approved list of application versions (Natty 2026-11-24). Add a version only with Natty's approval. */
export const APP_VERSIONS = Object.freeze(['0.0.0-skeleton', '0.1.0']);

export const RECORD_KEYS = Object.freeze([
  'id', 'scannedAt', 'assessmentState', 'summaryCode', 'findingIds',
  'schemaVersion', 'qr', 'qrKind', 'caveatCodes', 'appVersion',
]);

export const ASSESSMENT_STATES = Object.freeze(['strong', 'closer', 'none', 'unable']);
export const SUMMARY_CODES = Object.freeze(['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'W1', 'N1', 'U1', 'U2', 'U3']);
export const QR_VALUES = Object.freeze(['none', 'undecoded', 'unexamined', 'examined']);
export const QR_KINDS = Object.freeze(['payment', 'authenticator', 'unsupported']);
export const CAVEAT_CODES = Object.freeze(['LANG_UNCONFIRMED', 'PARTIAL_READ', 'LOW_CONFIDENCE', 'TRUNCATED', 'ADDRESS_UNREADABLE']);

/** The 25 rule ids of the frozen engine (docs/storage/schema-v2-proposal.md, "Finding id allow-list"). */
export const FINDING_IDS = Object.freeze([
  'url-ip-host', 'url-punycode', 'url-userinfo', 'url-userinfo-lookalike', 'url-keyword-subdomain',
  'url-lookalike-chars', 'url-many-subdomains', 'url-shortener', 'url-unusual-port', 'url-nonhttps-scheme',
  'url-active-scheme', 'url-text-mismatch', 'url-qr-text-mismatch',
  'urgency-time-limit', 'urgency-expiry', 'urgency-threat',
  'cred-secret', 'cred-password-prompt', 'cred-account-details',
  'pay-untraceable', 'pay-fee-request',
  'impersonation-bank', 'impersonation-delivery', 'impersonation-government', 'impersonation-tech-support',
]);

/** Engine state label (assess.js STATE) -> stored code. Exact equality only. */
export const ENGINE_STATE_TO_CODE = Object.freeze({
  'Strong warning signs': 'strong',
  'Worth a closer look': 'closer',
  'No specific warning signs identified': 'none',
  'Unable to assess': 'unable',
});

/** Engine caveat sentence -> stored code. Exact equality only. Any other caveat string is dropped, never stored. */
export const ENGINE_CAVEAT_TO_CODE = Object.freeze({
  'English could not be confirmed for this text, and the rules read English only.': 'LANG_UNCONFIRMED',
  'The screenshot was only partly read.': 'PARTIAL_READ',
  'Text recognition was uncertain.': 'LOW_CONFIDENCE',
  'Only the first part of a long input was checked.': 'TRUNCATED',
  'Some web addresses could not be inspected.': 'ADDRESS_UNREADABLE',
});

/** Which assessment state each summary code belongs to. */
export const SUMMARY_TO_STATE = Object.freeze({
  S1: 'strong', S2: 'strong', S3: 'strong', S4: 'strong', S5: 'strong', S6: 'strong', S7: 'strong',
  W1: 'closer', N1: 'none', U1: 'unable', U2: 'unable', U3: 'unable',
});

const KEY_SET = new Set(RECORD_KEYS);
const STATE_SET = new Set(ASSESSMENT_STATES);
const SUMMARY_SET = new Set(SUMMARY_CODES);
const QR_SET = new Set(QR_VALUES);
const KIND_SET = new Set(QR_KINDS);
const CAVEAT_SET = new Set(CAVEAT_CODES);
const FINDING_SET = new Set(FINDING_IDS);
const APP_VERSION_SET = new Set(APP_VERSIONS);

const ID_UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const ID_HEX32 = /^[0-9a-f]{32}$/;
const SCANNED_AT = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/;
const FUTURE_LIMIT_MS = 5 * 60 * 1000;

function bad() {
  return new StorageError('INVALID_RECORD', 'The result to save has an invalid shape and was not stored.');
}

/** @param {unknown} v */
function isPlainObject(v) {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false;
  const proto = Object.getPrototypeOf(v);
  return proto === Object.prototype || proto === null;
}

/** @param {unknown} id */
export function isValidId(id) {
  return typeof id === 'string' && id.length <= 36 && (ID_UUID.test(id) || ID_HEX32.test(id));
}

/**
 * Format and calendar check. With `now` given, also rejects a time more than 5 minutes ahead of it.
 * @param {unknown} s @param {number} [now] epoch ms; omit to skip the future check
 */
export function isValidScannedAt(s, now) {
  if (typeof s !== 'string' || s.length !== 24 || !SCANNED_AT.test(s)) return false;
  const t = Date.parse(s);
  if (Number.isNaN(t) || new Date(t).toISOString() !== s) return false; // rejects 2026-02-31 and similar
  return now === undefined || t <= now + FUTURE_LIMIT_MS;
}

/** @param {unknown} v @param {Set<string>} allowed @param {number} max  strictly ascending (sorted, no duplicates) */
function enumList(v, allowed, max) {
  if (!Array.isArray(v)) throw bad();
  // Read the length and every element exactly once into a local copy, so an accessor or Proxy
  // cannot return one value for the check and another for the stored copy (review F8).
  const len = v.length;
  if (len > max) throw bad();
  const out = [];
  for (let i = 0; i < len; i += 1) {
    const item = v[i];
    if (typeof item !== 'string' || !allowed.has(item)) throw bad();
    if (i > 0 && !(out[i - 1] < item)) throw bad();
    out.push(item);
  }
  return out;
}

/**
 * Validate a record and return a clean copy with keys in a fixed order. Throws INVALID_RECORD.
 * Used on write (mapper output) and again on read (list/get). Nothing is coerced or defaulted.
 * @param {unknown} rec
 * @param {{ now?: number, expectedAppVersion?: string }} [opts]
 *   now: epoch ms; given on write to apply the "not more than 5 minutes in the future" rule. Not applied on read,
 *        so a later change of the device clock cannot make a legitimately saved record unreadable.
 *   expectedAppVersion: optional caller-supplied value; if given, appVersion must equal it. appVersion must always
 *        be on the allow-list. Storage cannot know the app's real version: the app must pass its actual APP_VERSION.
 * @returns {import('../contracts/storage.js').SavedAssessment}
 */
export function validateRecord(rec, opts = {}) {
  if (!isPlainObject(rec)) throw bad();
  if (Object.getOwnPropertySymbols(rec).length > 0) throw bad();
  const keys = Object.keys(rec);
  if (keys.length !== RECORD_KEYS.length) throw bad();
  for (const k of keys) {
    if (!KEY_SET.has(k)) throw bad(); // unknown key: reject, never drop
    const d = Object.getOwnPropertyDescriptor(rec, k);
    if (!d || !('value' in d)) throw bad(); // no getters
  }
  const r = /** @type {any} */ (rec);

  if (!isValidId(r.id)) throw bad();
  if (!isValidScannedAt(r.scannedAt, opts.now)) throw bad();
  if (typeof r.assessmentState !== 'string' || !STATE_SET.has(r.assessmentState)) throw bad();
  if (typeof r.summaryCode !== 'string' || !SUMMARY_SET.has(r.summaryCode)) throw bad();
  const findingIds = enumList(r.findingIds, FINDING_SET, FINDING_IDS.length);
  if (r.schemaVersion !== SCHEMA_VERSION) throw bad();
  if (typeof r.qr !== 'string' || !QR_SET.has(r.qr)) throw bad();
  if (r.qrKind !== null && (typeof r.qrKind !== 'string' || !KIND_SET.has(r.qrKind))) throw bad();
  const caveatCodes = enumList(r.caveatCodes, CAVEAT_SET, CAVEAT_CODES.length);
  if (typeof r.appVersion !== 'string' || !APP_VERSION_SET.has(r.appVersion)) throw bad();
  // Caller-supplied check only. toSavedAssessment passes the same value it put in the record, so this
  // does not prove the app's real version; the app must pass its actual APP_VERSION (review F1).
  // Storage itself enforces only the approved allow-list (APP_VERSIONS) above.
  if (opts.expectedAppVersion !== undefined && r.appVersion !== opts.expectedAppVersion) throw bad();

  // Cross-checks (catch bugs and tampering).
  if (SUMMARY_TO_STATE[r.summaryCode] !== r.assessmentState) throw bad();
  const wantsFindings = r.assessmentState === 'strong' || r.assessmentState === 'closer';
  if (wantsFindings !== (findingIds.length > 0)) throw bad();
  const qrKindAllowed = r.qr === 'unexamined' || r.qr === 'undecoded';
  if (!qrKindAllowed && r.qrKind !== null) throw bad();
  // The engine always sets qrKind when a decoded payload was not examined (assess.js qrFields).
  if (r.qr === 'unexamined' && r.qrKind === null) throw bad();

  return {
    id: r.id,
    scannedAt: r.scannedAt,
    assessmentState: r.assessmentState,
    summaryCode: r.summaryCode,
    findingIds,
    schemaVersion: SCHEMA_VERSION,
    qr: r.qr,
    qrKind: r.qrKind,
    caveatCodes,
    appVersion: r.appVersion,
  };
}

/**
 * Map an analysis result to a candidate record and validate it. This is the ONLY write path.
 * Reads only: assessment.state, .rule, .qr, .qrKind, .caveats (exact-match to five literals) and signs[].id.
 * It never reads evidence, evidenceParts, urls, summary, coverage, limitations, OCR or QR data.
 * The analysis argument may have only the engine's four top-level keys; anything else (for example an
 * old-style ocrText or qrValues) is rejected so a regression fails loudly instead of being ignored.
 * @param {any} analysis AnalysisResult from analyze()
 * @param {{ scannedAt: string, appVersion: string }} meta supplied by the caller (see contracts/storage.js)
 * @param {string} id
 * @param {{ now?: number }} [opts]
 */
export function toSavedAssessment(analysis, meta, id, opts = {}) {
  if (!isPlainObject(analysis) || !isPlainObject(meta)) throw bad();
  for (const k of Object.keys(analysis)) {
    if (k !== 'signs' && k !== 'urls' && k !== 'limitations' && k !== 'assessment') throw bad();
  }
  // Review F8: every field of the input is read exactly once into a local copy before it is checked,
  // so a Proxy or accessor cannot return different values on a later read.
  const a = analysis.assessment;
  const signs = analysis.signs;
  if (!isPlainObject(a) || !Array.isArray(signs)) throw bad();
  const aState = a.state;
  const aRule = a.rule;
  const aQr = a.qr;
  const aQrKind = a.qrKind;
  const aCaveats = a.caveats;
  const metaScannedAt = meta.scannedAt;
  const metaAppVersion = meta.appVersion;

  const ids = new Set();
  const signCount = signs.length;
  for (let i = 0; i < signCount; i += 1) {
    const s = signs[i];
    if (!s || typeof s !== 'object') throw bad();
    const sid = s.id;
    if (typeof sid !== 'string') throw bad();
    ids.add(sid); // an id not on the allow-list is rejected by validateRecord, not removed
  }

  const caveats = aCaveats === undefined ? [] : aCaveats;
  if (!Array.isArray(caveats)) throw bad();
  const caveatSet = new Set();
  const caveatCount = caveats.length;
  for (let i = 0; i < caveatCount; i += 1) {
    const c = caveats[i];
    if (typeof c === 'string' && Object.prototype.hasOwnProperty.call(ENGINE_CAVEAT_TO_CODE, c)) {
      caveatSet.add(ENGINE_CAVEAT_TO_CODE[c]);
    } // unmatched strings (including the QR caveats, covered by `qr`) are dropped
  }

  const stateCode = typeof aState === 'string' && Object.prototype.hasOwnProperty.call(ENGINE_STATE_TO_CODE, aState)
    ? ENGINE_STATE_TO_CODE[aState] : null;
  if (stateCode === null) throw bad();

  const candidate = {
    id,
    scannedAt: metaScannedAt,
    assessmentState: stateCode,
    summaryCode: aRule,
    findingIds: Array.from(ids).sort(),
    schemaVersion: SCHEMA_VERSION,
    qr: aQr,
    qrKind: aQrKind === undefined ? null : aQrKind,
    caveatCodes: Array.from(caveatSet).sort(),
    appVersion: metaAppVersion,
  };
  return validateRecord(candidate, { now: opts.now === undefined ? Date.now() : opts.now, expectedAppVersion: metaAppVersion });
}

/**
 * Re-check a record read back from disk. Returns null if it is not a valid v2 record,
 * so list() skips and counts it instead of failing or passing unknown fields to the UI.
 * @param {unknown} stored
 * @returns {import('../contracts/storage.js').SavedAssessment|null}
 */
export function readRecord(stored) {
  try {
    return validateRecord(stored);
  } catch {
    return null;
  }
}
