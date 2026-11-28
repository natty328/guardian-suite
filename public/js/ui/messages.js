// Plain-language messages for error codes (owner: Sage). Calm wording, no blame, no verdicts.
// Pipeline codes come from the extraction contract; wording is Wren's (docs/design/ux/03-processing-and-errors.md section 4).
// Storage codes come from the storage contract. Privacy and storage wording that is pending Natty is NOT here (see copy.js).

import { own } from './dom.js';
import { P } from './copy.js';

/**
 * Error stage content for a failed run (the run produced no result to assess).
 * @type {Record<string, {what: string, next: string, retry: boolean}>}
 */
const STAGE_ERRORS = {
  DECODE_FAILED: { what: "We couldn't open this image. It may be damaged or in a format we don't support.", next: 'Try a different image.', retry: false },
  FILE_TOO_LARGE: { what: 'This image is too large to check here.', next: 'Try a smaller screenshot.', retry: false },
  ASSET_LOAD_FAILED: { what: "The tools that read images didn't start.", next: 'Try again, and if it happens again, reload the page.', retry: true },
  TIMEOUT: { what: 'This took longer than expected, so we stopped.', next: 'Try again, or try a smaller image.', retry: true },
  PROCESSING_FAILED: { what: 'Something went wrong while checking this image.', next: 'Try again, or choose a different image.', retry: true },
};

/**
 * @param {string|undefined} code  ExtractionError.code (CANCELLED not caused by the person is treated as PROCESSING_FAILED)
 * @returns {{what: string, next: string, retry: boolean, code: string}}
 */
export function describeStageError(code) {
  const safe = typeof code === 'string' && /^[A-Z_]{1,40}$/.test(code) ? code : 'UNKNOWN';
  const known = own(STAGE_ERRORS, safe);
  if (known) return { ...known, code: safe };
  // CANCELLED (not caused by the person) and every unknown code: the generic message, with the code shown.
  return { ...STAGE_ERRORS.PROCESSING_FAILED, code: safe };
}

// Which text a failed save() gets (Wren 06, "P9 and P9c: which text, and why"). P9 ("it was not added") only for codes where
// storage confirms nothing was written: QUOTA, ABORTED, INVALID_RECORD. Every other code, including BLOCKED, UNSUPPORTED, UNKNOWN
// and a missing code, gets P9c. P9 and P9c: approved (D4). P9blocked: conditionally approved; verification pending (Forge).
//
// REVISED by Natty, 2026-11-26 (F8): BLOCKED is now treated as a confirmed save failure: P9 + P9blocked, with no "Open My
// assessments" link (that link led to a misleading "deletion waiting" message). This supersedes the earlier D-A mapping, in which
// BLOCKED got P9c (with the link) + P9blocked. P9c stays for genuinely uncertain outcomes (UNSUPPORTED, UNKNOWN, missing or other
// codes). QUOTA, ABORTED and INVALID_RECORD are unchanged (P9). Other mappings are unchanged.
const CONFIRMED_NOT_WRITTEN = new Set(['QUOTA', 'ABORTED', 'INVALID_RECORD', 'BLOCKED']);

/**
 * @param {string|undefined} code StorageErrorCode
 * @returns {{text: string, base: string, blocked: string|null, notConfirmed: boolean}} text = base plus blocked (when present);
 *   base = P9 or P9c (approved); blocked = P9blocked (conditional) or null; notConfirmed = the outcome is unknown, so offer "Open My assessments".
 */
export function saveFailure(code) {
  const confirmed = typeof code === 'string' && CONFIRMED_NOT_WRITTEN.has(code);
  const base = confirmed ? P.P9 : P.P9c;
  const blocked = code === 'BLOCKED' ? P.P9blocked : null;
  return { text: blocked ? `${base} ${blocked}` : base, base, blocked, notConfirmed: !confirmed };
}

// BLOCKED here means this tab's own Reset (deleteDatabase) is queued behind other open copies, so P14 is accurate.
// Natty, 2026-11-26: P14 replaces the older A.resetBlocked text in this state. P14 is conditionally approved (conditional-d4).
const RESET = {
  BLOCKED: P.P14,
  UNSUPPORTED: 'This browser cannot store app data, so there is nothing to reset.',
  ABORTED: 'The reset was interrupted. You can try again.',
};

/** @param {string|undefined} code StorageErrorCode */
export function resetFailureMessage(code) {
  return own(RESET, code) || 'Something went wrong. Please try again.';
}
