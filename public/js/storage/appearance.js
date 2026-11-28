// Appearance preference (owner: Nexus). Approved by Natty 2026-11-24 (schema-v2-proposal.md section 5).
//
// ONE localStorage key, "guardian-suite.appearance", value exactly "light", "dark" or "system".
// Nothing else is ever written to localStorage by this app. No image, OCR, QR or assessment data,
// no identifiers. It is separate from saved assessments, and Reset app data does not touch it.
// This module never calls localStorage.clear() or removes any key other than its own.
//
// Default (key absent): "system". Invalid stored value: treated as "system" and the bad key is removed
// (best effort, errors ignored, no error shown). Storage blocked or throwing (private mode, SecurityError):
// the choice works for the current page only (kept in memory) and no error is shown; it is cosmetic.
// How a user deletes it: browser site settings (clear site data), or choose another value.

import { StorageError } from './errors.js';

export const APPEARANCE_KEY = 'guardian-suite.appearance';
export const APPEARANCE_VALUES = Object.freeze(['light', 'dark', 'system']);

/** @type {string|null} the choice for this page when localStorage could not hold it */
let memory = null;

/** @param {unknown} v */
function isAllowed(v) {
  return typeof v === 'string' && (v === 'light' || v === 'dark' || v === 'system');
}

/** @returns {'light'|'dark'|'system'} never throws */
export function getAppearance() {
  let raw;
  try {
    raw = globalThis.localStorage.getItem(APPEARANCE_KEY);
  } catch {
    return /** @type {any} */ (memory) || 'system'; // storage blocked
  }
  if (raw === null) return /** @type {any} */ (memory) || 'system';
  if (isAllowed(raw)) return /** @type {any} */ (raw);
  try { globalThis.localStorage.removeItem(APPEARANCE_KEY); } catch { /* best effort */ }
  return 'system';
}

/**
 * Remember the choice. Returns true if it was written to localStorage, false if it only holds for this
 * page (storage blocked). Never shows or throws a storage error. A value other than light, dark or
 * system throws INVALID_RECORD and nothing is written.
 * @param {'light'|'dark'|'system'} value
 * @returns {boolean}
 */
export function setAppearance(value) {
  if (!isAllowed(value)) {
    throw new StorageError('INVALID_RECORD', 'That appearance setting is not one of light, dark or system.');
  }
  memory = value;
  try {
    globalThis.localStorage.setItem(APPEARANCE_KEY, value);
    return true;
  } catch {
    return false;
  }
}
