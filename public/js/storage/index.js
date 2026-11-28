// Storage API (owner: Nexus). Schema v2. IndexedDB database "scamshield" for saved assessments, plus
// one localStorage key for the appearance preference (see appearance.js).
// Never stores images, thumbnails, previews, canvases, pixel data, blobs, file names, OCR text,
// QR contents, links or evidence text. Nothing is saved unless the user explicitly asks: save() is
// called only from the Save dialog. No network, no sync, no Cache API or service worker storage.
//
// Public API (for Sage; see contracts/storage.js for types):
//   save(analysis, { scannedAt, appVersion })  -> Promise<SavedAssessment>
//   list()                                      -> Promise<{ items: SavedAssessment[], skipped: number }>
//   get(id)                                     -> Promise<SavedAssessment|null>
//   deleteOne(id)                               -> Promise<void>           (NOT_FOUND if absent)
//   resetAppData() / reset()                    -> Promise<void>           (BLOCKED = still pending)
//   isResetPending()                            -> boolean (read-only; true only while a deleteDatabase request
//                                                  issued by THIS tab via resetAppData() has not finished. Says
//                                                  nothing about other tabs or other causes of BLOCKED.)
//   describeSaved(record)                      -> fixed approved text for a record (descriptions.js)
//   getAppearance() / setAppearance(v)          -> localStorage "guardian-suite.appearance" (appearance.js)

import { StorageError, mapError } from './errors.js';
import { DB_NAME, blockedError, closeDb, getFactory, markResetDone, markResetPending, runTx } from './db.js';
import { readRecord, toSavedAssessment } from './schema.js';

export { StorageError };
export { describeSaved } from './descriptions.js';
// Read-only re-export from db.js. True only while a deleteDatabase request issued by THIS tab (via
// resetAppData) has not finished. It says nothing about other tabs or other causes of BLOCKED.
export { isResetPending } from './db.js';
export { getAppearance, setAppearance, APPEARANCE_KEY, APPEARANCE_VALUES } from './appearance.js';

/** @typedef {import('../contracts/storage.js').SavedAssessment} SavedAssessment */

function newId() {
  const c = globalThis.crypto;
  if (c && typeof c.randomUUID === 'function') return c.randomUUID();
  const bytes = new Uint8Array(16);
  if (c && typeof c.getRandomValues === 'function') c.getRandomValues(bytes);
  else for (let i = 0; i < bytes.length; i += 1) bytes[i] = Math.floor(Math.random() * 256);
  return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
}

/**
 * Write one assessment. Only the 10 whitelisted fields are derived from `analysis`; nothing else is read.
 * `scannedAt` is the time analysis completed, captured by the UI (never defaulted to the save time).
 * `appVersion` is the app's actual current APP_VERSION; it must be on the approved list.
 * Rejects INVALID_RECORD (nothing written), QUOTA, UNSUPPORTED, BLOCKED, ABORTED or UNKNOWN.
 * @param {import('../contracts/analysis.js').AnalysisResult} analysis
 * @param {{ scannedAt: string, appVersion: string }} meta
 * @returns {Promise<SavedAssessment>}
 */
export async function save(analysis, meta) {
  const record = toSavedAssessment(analysis, meta, newId());
  await runTx('readwrite', (store) => { store.add(record); });
  return record;
}

/**
 * All readable saved assessments, newest first (by scannedAt, then id), plus how many stored records
 * could not be read (failed v2 validation, for example edited by hand) and were left out.
 * Skipped records are not passed to the UI and no content from them is returned.
 * @returns {Promise<{ items: SavedAssessment[], skipped: number }>}
 */
export async function list() {
  const out = await runTx('readonly', (store, setResult) => {
    /** @type {SavedAssessment[]} */
    const items = [];
    let skipped = 0;
    const cursorReq = store.openCursor(); // every record, so unreadable ones are counted too
    cursorReq.onsuccess = () => {
      const cursor = cursorReq.result;
      if (!cursor) {
        items.sort((a, b) => (a.scannedAt < b.scannedAt ? 1 : a.scannedAt > b.scannedAt ? -1 : a.id < b.id ? 1 : -1));
        setResult({ items, skipped });
        return;
      }
      const rec = readRecord(cursor.value);
      if (rec) items.push(rec); else skipped += 1;
      cursor.continue();
    };
  });
  return out || { items: [], skipped: 0 };
}

/**
 * One saved assessment by id, or null if it does not exist or cannot be read.
 * @param {string} id
 * @returns {Promise<SavedAssessment|null>}
 */
export async function get(id) {
  if (typeof id !== 'string' || id === '') return null;
  const rec = await runTx('readonly', (store, setResult) => {
    const req = store.get(id);
    req.onsuccess = () => { setResult(req.result === undefined ? null : readRecord(req.result)); };
  });
  return rec || null;
}

/**
 * Delete one saved assessment. Rejects NOT_FOUND if the id does not exist.
 * Works on an unreadable record too (only the key is needed).
 * @param {string} id
 * @returns {Promise<void>}
 */
export async function deleteOne(id) {
  const notFound = () => new StorageError('NOT_FOUND', 'That saved result no longer exists.');
  if (typeof id !== 'string' || id === '') throw notFound();
  const found = await runTx('readwrite', (store, setResult) => {
    const keyReq = store.getKey(id);
    keyReq.onsuccess = () => {
      if (keyReq.result === undefined) {
        setResult(false);
        return;
      }
      store.delete(id);
      setResult(true);
    };
  });
  if (!found) throw notFound();
}

/**
 * Reset app data: close this tab's connection, then delete the whole `scamshield` database (every saved
 * assessment). It deletes ONLY that database. It never calls localStorage.clear() or sessionStorage.clear(),
 * and it does not touch the appearance preference (key guardian-suite.appearance), Cache Storage or
 * any other database. The database may be recreated empty by the next open (C6a).
 *
 * BLOCKED: another tab still holds the database open. The browser keeps the delete queued and finishes
 * it when those connections close, even though this promise has already rejected. While it is queued,
 * this tab's other storage calls reject BLOCKED at once (instead of waiting behind the delete). Only a
 * resolved promise means the deletion completed; the UI must not say "deleted" on BLOCKED.
 * @returns {Promise<void>}
 */
export async function resetAppData() {
  const factory = getFactory();
  if (!factory) throw new StorageError('UNSUPPORTED', 'This browser does not provide local storage for this app.');
  await closeDb();
  return new Promise((resolve, reject) => {
    let req;
    try {
      req = factory.deleteDatabase(DB_NAME);
    } catch (e) {
      reject(mapError(e));
      return;
    }
    markResetPending();
    let settled = false;
    req.onsuccess = () => {
      markResetDone(); // always: also when the delete finishes after we reported BLOCKED
      if (settled) return;
      settled = true;
      resolve();
    };
    req.onerror = () => {
      markResetDone();
      if (settled) return;
      settled = true;
      reject(mapError(req.error));
    };
    req.onblocked = () => {
      if (settled) return;
      settled = true;
      reject(blockedError()); // the request stays queued; onsuccess above still fires later
    };
  });
}

/** Alias of resetAppData(). */
export const reset = resetAppData;
